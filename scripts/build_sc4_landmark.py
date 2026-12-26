#!/usr/bin/env python3
"""Build genuine SimCity 4 Deluxe Edition landmark files (.SC4Model, .SC4Desc, .SC4Lot)
for Galata Kulesi by Kara Production.

Uses:
  - fshgen.jar (via Java) to compile sliced OBJ LODs + RGBA PNGs into .SC4Model (S3D + FSH DXT1)
  - Pure-Python DBPF 1.0 + Binary Exemplar (EQZB) + LTEXT + PNG Icon encoder for .SC4Desc & .SC4Lot
"""
import os
import shutil
import struct
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

REPO_ROOT = Path(__file__).resolve().parent.parent
ASSET_DIR = REPO_ROOT / "assets" / "galata_kulesi"
RENDER_DIR = ASSET_DIR / "renders"
ICON_DIR = ASSET_DIR / "icon"
SC4_OUT = ASSET_DIR / "sc4"
DIST_OUT = REPO_ROOT / "dist" / "TurkishLandmarks" / "GalataKulesi"

FSHGEN_JAR = Path(r"C:\Users\Excalibur\.gemini\antigravity-cli\brain\123559d7-546c-42e0-bbf8-63250cc0412d\scratch\fshgen\fshgen.jar")
JAVA_EXE = Path(r"C:\Program Files\Android\Android Studio\jbr\bin\java.exe")

# Unique TGI namespace reserved for Kara Production - Turkish Landmarks - Galata Kulesi
TID_EXEMPLAR = 0x6534284A
TID_S3D = 0x5AD0E817
TID_FSH = 0x7AB50E44
TID_LTEXT = 0x2026960B
TID_PNG = 0x856DDBAC

MODEL_GID = 0x9B400100
MODEL_BASE_IID = 0x00030000

META_GID = 0x9B400101
BLDG_GID = 0xCA386E22   # Standard Maxis Landmark Building Exemplar Group ID
LOT_GID = 0xA8FBD372    # Standard Maxis LotConfig Exemplar Group ID (required for PlopLotConfig lookup)
BLDG_EXEMPLAR_IID = 0x9B400110
LOT_EXEMPLAR_IID = 0x9B400120
NAME_LTEXT_IID = 0x9B400130
DESC_LTEXT_IID = 0x9B400140
ICON_PNG_IID = 0x9B400150

# Verified read-only from SimCity_1.dat (Maxis Big Ben & Taj Mahal parent cohorts)
LANDMARK_COHORT = (0x05342861, 0xCA386E22, 0x0A64ED55)
LOT_COHORT = (0x05342861, 0xA8FBD372, 0xAA1B5001)


class DBPFWriter:
    def __init__(self):
        self.entries = []  # (type, group, instance, bytes)

    def add(self, t: int, g: int, i: int, data: bytes):
        self.entries.append((t & 0xFFFFFFFF, g & 0xFFFFFFFF, i & 0xFFFFFFFF, data))

    def write(self, path: Path):
        path.parent.mkdir(parents=True, exist_ok=True)
        header_size = 96
        body = bytearray()
        index_rows = []
        offset = header_size
        for t, g, i, data in self.entries:
            body.extend(data)
            index_rows.append(struct.pack("<5I", t, g, i, offset, len(data)))
            offset += len(data)
        index_bytes = b"".join(index_rows)
        index_offset = header_size + len(body)
        # DBPF 1.0 header (96 bytes)
        hdr = bytearray(96)
        hdr[0:4] = b"DBPF"
        struct.pack_into("<II", hdr, 4, 1, 0)       # major=1, minor=0
        struct.pack_into("<I", hdr, 32, 7)          # index type = 7 (5 uint32 entries)
        struct.pack_into("<I", hdr, 36, len(self.entries))
        struct.pack_into("<I", hdr, 40, index_offset)
        struct.pack_into("<I", hdr, 44, len(index_bytes))
        with path.open("wb") as fp:
            fp.write(hdr)
            fp.write(body)
            fp.write(index_bytes)


def _prop_hdr(pid: int, vtype_be: int, multi: bool = False) -> bytes:
    # Verified against SimCity_1.dat BigBen & TajMahal: <I pid, >H vtype, B ktype, <H unused
    return struct.pack("<I", pid) + struct.pack(">H", vtype_be) + struct.pack("<BH", 0x80 if multi else 0x00, 0)


def prop_u32(pid: int, val: int) -> bytes:
    return _prop_hdr(pid, 0x0003, False) + struct.pack("<I", val & 0xFFFFFFFF)


def prop_u32_list(pid: int, vals) -> bytes:
    return _prop_hdr(pid, 0x0003, True) + struct.pack("<I", len(vals)) + b"".join(struct.pack("<I", v & 0xFFFFFFFF) for v in vals)


def prop_s32_list(pid: int, vals) -> bytes:
    return _prop_hdr(pid, 0x0007, True) + struct.pack("<I", len(vals)) + b"".join(struct.pack("<i", int(v)) for v in vals)


def prop_s64(pid: int, val: int) -> bytes:
    return _prop_hdr(pid, 0x0008, False) + struct.pack("<q", int(val))


def prop_s64_list(pid: int, vals) -> bytes:
    return _prop_hdr(pid, 0x0008, True) + struct.pack("<I", len(vals)) + b"".join(struct.pack("<q", int(v)) for v in vals)


def prop_f32_list(pid: int, vals) -> bytes:
    return _prop_hdr(pid, 0x0009, True) + struct.pack("<I", len(vals)) + b"".join(struct.pack("<f", float(v)) for v in vals)


def prop_u8(pid: int, val: int) -> bytes:
    return _prop_hdr(pid, 0x0001, False) + struct.pack("<B", val & 0xFF)


def prop_u8_list(pid: int, vals) -> bytes:
    return _prop_hdr(pid, 0x0001, True) + struct.pack("<I", len(vals)) + bytes(v & 0xFF for v in vals)


def prop_bool(pid: int, val: bool) -> bytes:
    return _prop_hdr(pid, 0x000B, False) + struct.pack("<B", 1 if val else 0)


def prop_str(pid: int, text: str) -> bytes:
    b = text.encode("latin-1", errors="replace")
    return _prop_hdr(pid, 0x000C, True) + struct.pack("<I", len(b)) + b


def build_eqzb(cohort, props: list) -> bytes:
    hdr = b"EQZB1###" + struct.pack("<4I", cohort[0], cohort[1], cohort[2], len(props))
    return hdr + b"".join(props)


def encode_ltext(text: str) -> bytes:
    # SC4 LTEXT: uint32 char_count (with 0x1000 flags in high word? Standard UTF-16LE header: len + 0x1000)
    utf16 = text.encode("utf-16-le")
    return struct.pack("<HH", len(text), 0x1000) + utf16


def build_menu_icon():
    """Create a crisp 4-state SimCity 4 Landmark menu icon strip (176x44 RGBA PNG)."""
    src_path = ICON_DIR / "galata_icon_src.png"
    out_path = ICON_DIR / "galata_menu_icon.png"
    src = Image.open(src_path).convert("RGBA")

    # Warm historic parchment-to-sky backdrop matching Maxis landmark icons
    def make_state(mode: str) -> Image.Image:
        bg = Image.new("RGBA", (44, 44), (62, 76, 98, 255))
        draw = ImageDraw.Draw(bg)
        for y in range(44):
            t = y / 43.0
            if mode == "disabled":
                c = (int(90 + 25 * t), int(94 + 24 * t), int(102 + 22 * t), 255)
            elif mode == "hover":
                c = (int(82 + 48 * t), int(108 + 52 * t), int(146 + 44 * t), 255)
            elif mode == "selected":
                c = (int(98 + 42 * t), int(124 + 46 * t), int(152 + 38 * t), 255)
            else:
                c = (int(66 + 42 * t), int(88 + 48 * t), int(122 + 46 * t), 255)
            draw.line([(0, y), (43, y)], fill=c)

        fg = src.copy().resize((40, 40), Image.Resampling.LANCZOS)
        if mode == "disabled":
            fg = ImageEnhance.Color(fg).enhance(0.25)
            fg = ImageEnhance.Brightness(fg).enhance(0.85)
        elif mode == "hover":
            fg = ImageEnhance.Brightness(fg).enhance(1.16)
        elif mode == "selected":
            fg = ImageEnhance.Contrast(fg).enhance(1.12)
        bg.alpha_composite(fg, (2, 2))
        border = (242, 210, 120, 255) if mode in ("hover", "selected") else (38, 44, 54, 255)
        draw.rectangle([0, 0, 43, 43], outline=border, width=2 if mode == "selected" else 1)
        return bg

    strip = Image.new("RGBA", (176, 44), (0, 0, 0, 0))
    for idx, mode in enumerate(("disabled", "normal", "hover", "selected")):
        strip.paste(make_state(mode), (idx * 44, 0))
    out_path.parent.mkdir(parents=True, exist_ok=True)
    strip.save(out_path)
    print(f"[ICON] Saved {out_path} (176x44 4-state SC4 icon strip)")
    return out_path


def build_sc4model():
    """Compile sliced Blender OBJ LODs + Day/MaxisNite PNGs into GalataKulesi.SC4Model via fshgen."""
    SC4_OUT.mkdir(parents=True, exist_ok=True)
    out_model = SC4_OUT / "GalataKulesi.SC4Model"
    objs = sorted(RENDER_DIR.glob("*.obj"))
    day_pngs = sorted(RENDER_DIR.glob("*_Day.png"))
    mn_pngs = sorted(RENDER_DIR.glob("*_MN.png"))
    if not objs or not day_pngs:
        raise RuntimeError(f"Missing rendered OBJ/PNG files in {RENDER_DIR}. Run build_galata_tower.py first.")
    if not JAVA_EXE.exists():
        raise RuntimeError(f"Java executable not found: {JAVA_EXE}")
    if not FSHGEN_JAR.exists():
        raise RuntimeError(f"fshgen.jar not found: {FSHGEN_JAR}")

    files = [str(p) for p in objs + day_pngs + mn_pngs]
    cmd = [
        str(JAVA_EXE), "-jar", str(FSHGEN_JAR),
        "import",
        "--output", str(out_model),
        "--force",
        "--with-BAT-models",
        "--format", "Dxt1",
        "--gid", f"0x{MODEL_GID:08x}",
    ]
    proc = subprocess.run(cmd, input="\n".join(files).encode("utf-8"), capture_output=True)
    if proc.returncode != 0:
        print(proc.stdout.decode("utf-8", "replace"))
        print(proc.stderr.decode("utf-8", "replace"))
        raise RuntimeError(f"fshgen failed with exit code {proc.returncode}")
    print(f"[SC4Model] Built {out_model} ({out_model.stat().st_size:,} bytes) from {len(objs)} OBJs, {len(day_pngs)} Day + {len(mn_pngs)} MN PNGs")
    return out_model


def build_sc4desc(icon_path: Path):
    """Build GalataKulesi.SC4Desc with Building Exemplar, bilingual LTEXT, and menu icon."""
    out_desc = SC4_OUT / "GalataKulesi.SC4Desc"
    name_text = "Galata Kulesi / Galata Tower"
    desc_text = (
        "1348 yılında Cenevizliler tarafından İstanbul'da inşa edilen tarihi taş kule. "
        "62,59 metre yüksekliği, konik kurşun çatısı ve panoramik seyir terasıyla kentin en ikonik simgesidir.\n"
        "Historic stone tower built by the Genoese in Istanbul in 1348. "
        "Rising 62.59 m with its iconic lead-clad conical roof and panoramic gallery."
    )

    bldg_props = [
        prop_u32(0x00000010, 0x02),                                  # ExemplarType = Building
        prop_str(0x00000020, "Kara_GalataKulesi_Landmark"),          # ExemplarName
        prop_s64(0x099AFACD, 4000),                                  # BulldozeCost
        prop_f32_list(0x27812810, [31.9, 66.8, 31.9]),               # OccupantSize (W, H, D)
        prop_u32_list(0x27812821, [TID_S3D, MODEL_GID, MODEL_BASE_IID]),  # RKT1 -> SC4Model
        prop_u8(0x27812832, 0x03),                                   # Wealth = High (UINT8 matching Maxis)
        prop_s32_list(0x2781284F, [55, 22]),                         # LandmarkEffect (magnitude, radius)
        prop_s32_list(0x27812850, [25, 16]),                         # ParkEffect (magnitude, radius)
        prop_s32_list(0x27812851, [0, 1, 2, 0]),                     # Pollution (air, water, garbage, rad)
        prop_u32(0x27812854, 18),                                    # PowerConsumed
        prop_u8(0x29244DB5, 10),                                     # Flammability (UINT8 matching Maxis)
        prop_u8(0x49BEDA31, 3),                                      # MaxFireStage (UINT8 matching Maxis)
        prop_s64(0x49CAC341, 45000),                                 # PlopCost
        prop_f32_list(0x68EE9764, [1.0, 2.0, 0.0, 0.0]),             # Query/Budget effect range
        prop_u32(0x8A2602B8, ICON_PNG_IID),                          # ItemIcon
        prop_u32(0x8A2602B9, 0x00000300),                            # ItemOrder
        prop_u32_list(0x8A416A99, [TID_LTEXT, META_GID, NAME_LTEXT_IID]),  # UserVisibleNameKey
        prop_u32_list(0xAA1DD396, [0x0000150A, 0x00001920, 0x00001935]),   # OccupantGroups = Landmarks (no unlock gate)
        prop_u32(0xC8ED2D84, 12),                                    # WaterConsumed
        prop_u32(0xC9B93A56, 0x6A5EC589),                            # Landmark query UI key (same as Maxis Big Ben)
        prop_u32_list(0xCA416AB5, [TID_LTEXT, META_GID, DESC_LTEXT_IID]),  # ItemDescriptionKey
        prop_u32(0xEA260589, LOT_EXEMPLAR_IID),                      # PlopLotConfig link (found in Group 0xA8FBD372)
        prop_s64_list(0xEA54D286, [120]),                            # BudgetItemCost (monthly maintenance)
    ]

    db = DBPFWriter()
    db.add(TID_EXEMPLAR, BLDG_GID, BLDG_EXEMPLAR_IID, build_eqzb(LANDMARK_COHORT, bldg_props))
    db.add(TID_LTEXT, META_GID, NAME_LTEXT_IID, encode_ltext(name_text))
    db.add(TID_LTEXT, META_GID, DESC_LTEXT_IID, encode_ltext(desc_text))
    db.add(TID_PNG, 0x6A386D26, ICON_PNG_IID, icon_path.read_bytes())
    db.write(out_desc)
    print(f"[SC4Desc] Built {out_desc} ({out_desc.stat().st_size:,} bytes)")
    return out_desc


def build_sc4lot():
    """Build 2x2 ploppable GalataKulesi.SC4Lot matching Maxis Big Ben/Taj Mahal structure."""
    out_lot = SC4_OUT / "GalataKulesi.SC4Lot"
    # SC4 LotConfig uses 0x100000 (1,048,576) fixed-point units per 16m TILE (i.e. 0x10000 per meter).
    TILE = 0x00100000

    def fp(m: float) -> int:
        return int(round(m * (TILE / 16.0)))

    lot_obj_building = [
        0x00000000,   # Type 0 = Building
        0x00000000,   # Level
        0x00000002,   # Orientation (2=South, matching Maxis Big Ben)
        fp(16.0),     # X center of 2x2 lot (0x00100000)
        fp(0.0),      # Y
        fp(16.0),     # Z center of 2x2 lot (0x00100000)
        0x00000CCC,   # MinX
        0x00000CCC,   # MinZ
        0x001FF333,   # MaxX (2 tiles - small margin)
        0x001FF333,   # MaxZ
        0x00000000,   # Usage
        0x9B4001A0,   # Unique Object ID
        BLDG_EXEMPLAR_IID,
    ]

    lot_props = [
        prop_u32(0x00000010, 0x10),                                  # ExemplarType = LotConfigurations
        prop_str(0x00000020, "Kara_GalataKulesi_2x2_LandmarkLot"),   # ExemplarName
        prop_u8(0x27812837, 0x01),                                   # GrowthStage = 1 (matching Maxis landmark lots)
        prop_u8(0x4A4A88F0, 0x08),                                   # LotConfigPropertyVersion (matching Maxis)
        prop_u8(0x88EDC789, 0x02),                                   # LotConfigPropertyPriority (matching Maxis)
        prop_u8_list(0x88EDC790, [2, 2]),                            # LotConfigPropertySize (2x2 tiles)
        prop_u8_list(0x88EDC793, [0x0F]),                            # ZoneTypes = Ploppable (0x0F)
        prop_u8(0x88EDC795, 0x00),                                   # WealthTypes = 0 (single UINT8, matching Maxis)
        prop_u8(0x88EDC796, 0x00),                                   # PurposeTypes = 0 (single UINT8, matching Maxis)
        prop_u32_list(0x88EDC900, lot_obj_building),                 # Building placement
    ]

    # 4 base texture tiles covering the full 2x2 lot (Maxis plaza paving 0x25273000)
    idx = 0
    for row in range(2):
        for col in range(2):
            left, top = col * TILE, row * TILE
            lot_props.append(prop_u32_list(0x88EDC901 + idx, [
                0x00000002, 0x00000000, 0x00000000,
                left + TILE // 2, 0, top + TILE // 2,
                left, top, left + TILE, top + TILE,
                0x00000000, 0x9B4001B0 + idx,
                0x25273000,
            ]))
            idx += 1

    db = DBPFWriter()
    db.add(TID_EXEMPLAR, LOT_GID, LOT_EXEMPLAR_IID, build_eqzb(LOT_COHORT, lot_props))
    db.write(out_lot)
    print(f"[SC4Lot] Built {out_lot} ({out_lot.stat().st_size:,} bytes)")
    return out_lot


def stage_dist(files):
    DIST_OUT.mkdir(parents=True, exist_ok=True)
    for f in files:
        shutil.copy2(f, DIST_OUT / f.name)
    print(f"[DIST] Staged {len(files)} files in {DIST_OUT}")


def main():
    icon = build_menu_icon()
    model = build_sc4model()
    desc = build_sc4desc(icon)
    lot = build_sc4lot()
    stage_dist([model, desc, lot])
    print("[DONE] Galata Kulesi SC4 package built successfully.")


if __name__ == "__main__":
    main()
