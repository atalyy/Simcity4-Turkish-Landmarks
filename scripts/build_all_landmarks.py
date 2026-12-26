#!/usr/bin/env python3
"""Package, strictly validate, zip, and install any landmark(s) in SC4-Turkish-Landmarks.
Uses the exact verified Galata Kulesi DBPF/EQZB/fshgen pipeline (Maxis Big Ben & Taj Mahal matched).
"""
import argparse
import shutil
import struct
import subprocess
import sys
import zipfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageEnhance

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from landmark_specs import LANDMARKS, BY_SLUG, BY_VERSION
from sc4_inspect_readonly import DBPFReader, TID_S3D, TID_FSH, TID_EXEMPLAR, TID_LTEXT, TID_PNG
import build_sc4_landmark as base

PLUGINS_ROOT = Path(r"C:\Users\Excalibur\OneDrive\Belgeler\SimCity 4\Plugins\KaraProduction\TurkishLandmarks")
RELEASES_DIR = REPO_ROOT / "releases"


def make_icon(spec):
    icon_dir = REPO_ROOT / "assets" / spec.slug / "icon"
    src_path = icon_dir / f"{spec.slug}_icon_src.png"
    out_path = icon_dir / f"{spec.slug}_menu_icon.png"
    src = Image.open(src_path).convert("RGBA")

    def state(mode):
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
            fg = ImageEnhance.Brightness(ImageEnhance.Color(fg).enhance(0.25)).enhance(0.85)
        elif mode == "hover":
            fg = ImageEnhance.Brightness(fg).enhance(1.16)
        elif mode == "selected":
            fg = ImageEnhance.Contrast(fg).enhance(1.12)
        bg.alpha_composite(fg, (2, 2))
        border = (242, 210, 120, 255) if mode in ("hover", "selected") else (38, 44, 54, 255)
        draw.rectangle([0, 0, 43, 43], outline=border, width=2 if mode == "selected" else 1)
        return bg

    strip = Image.new("RGBA", (176, 44), (0, 0, 0, 0))
    for i, m in enumerate(("disabled", "normal", "hover", "selected")):
        strip.paste(state(m), (i * 44, 0))
    strip.save(out_path)
    return out_path


def package_one(spec, install=True):
    asset_dir = REPO_ROOT / "assets" / spec.slug
    render_dir = asset_dir / "renders"
    sc4_dir = asset_dir / "sc4"
    dist_dir = REPO_ROOT / "dist" / "TurkishLandmarks" / spec.module
    sc4_dir.mkdir(parents=True, exist_ok=True)
    dist_dir.mkdir(parents=True, exist_ok=True)

    icon_path = make_icon(spec)
    model_path = sc4_dir / f"{spec.module}.SC4Model"
    desc_path = sc4_dir / f"{spec.module}.SC4Desc"
    lot_path = sc4_dir / f"{spec.module}.SC4Lot"

    objs = sorted(render_dir.glob("*.obj"))
    day_pngs = sorted(render_dir.glob("*_Day.png"))
    mn_pngs = sorted(render_dir.glob("*_MN.png"))
    assert len(objs) == 20, f"{spec.module}: expected 20 OBJs, got {len(objs)}"
    assert len(day_pngs) == len(mn_pngs) >= 20, f"{spec.module}: mismatched PNG counts"

    files = [str(p) for p in objs + day_pngs + mn_pngs]
    cmd = [
        str(base.JAVA_EXE), "-jar", str(base.FSHGEN_JAR),
        "import", "--output", str(model_path), "--force",
        "--with-BAT-models", "--format", "Dxt1", "--gid", f"0x{spec.ns:08x}",
    ]
    proc = subprocess.run(cmd, input="\n".join(files).encode("utf-8"), capture_output=True)
    if proc.returncode != 0:
        raise RuntimeError(f"fshgen failed for {spec.module}:\n{proc.stderr.decode('utf-8','replace')}")

    # Unique IDs derived from namespace
    meta_gid = spec.ns + 0x01
    bldg_iid = spec.ns + 0x10
    lot_iid  = spec.ns + 0x20
    name_iid = spec.ns + 0x30
    desc_iid = spec.ns + 0x40
    icon_iid = spec.ns + 0x50
    obj_id_b = spec.ns + 0xA0
    obj_id_t = spec.ns + 0xB0

    bldg_props = [
        base.prop_u32(0x00000010, 0x02),
        base.prop_str(0x00000020, f"Kara_{spec.module}_Landmark"),
        base.prop_s64(0x099AFACD, spec.bulldoze_cost),
        base.prop_f32_list(0x27812810, list(spec.size_m)),
        base.prop_u32_list(0x27812821, [TID_S3D, spec.ns, 0x00030000]),
        base.prop_u8(0x27812832, 0x03),
        base.prop_s32_list(0x2781284F, list(spec.landmark_effect)),
        base.prop_s32_list(0x27812850, list(spec.park_effect)),
        base.prop_s32_list(0x27812851, [0, 1, 2, 0]),
        base.prop_u32(0x27812854, spec.power),
        base.prop_u8(0x29244DB5, 10),
        base.prop_u8(0x49BEDA31, 3),
        base.prop_s64(0x49CAC341, spec.plop_cost),
        base.prop_f32_list(0x68EE9764, [1.0, 2.0, 0.0, 0.0]),
        base.prop_u32(0x8A2602B8, icon_iid),
        base.prop_u32(0x8A2602B9, spec.item_order),
        base.prop_u32_list(0x8A416A99, [TID_LTEXT, meta_gid, name_iid]),
        base.prop_u32_list(0xAA1DD396, [0x0000150A, 0x00001920, 0x00001935]),
        base.prop_u32(0xC8ED2D84, spec.water),
        base.prop_u32(0xC9B93A56, 0x6A5EC589),
        base.prop_u32_list(0xCA416AB5, [TID_LTEXT, meta_gid, desc_iid]),
        base.prop_u32(0xEA260589, lot_iid),
        base.prop_s64_list(0xEA54D286, [spec.monthly_cost]),
    ]
    db = base.DBPFWriter()
    db.add(TID_EXEMPLAR, base.BLDG_GID, bldg_iid, base.build_eqzb(base.LANDMARK_COHORT, bldg_props))
    db.add(TID_LTEXT, meta_gid, name_iid, base.encode_ltext(spec.name))
    db.add(TID_LTEXT, meta_gid, desc_iid, base.encode_ltext(spec.desc))
    db.add(TID_PNG, 0x6A386D26, icon_iid, icon_path.read_bytes())
    db.write(desc_path)

    TILE = 0x00100000
    w, d = spec.lot_tiles
    cx, cz = (w * TILE) // 2, (d * TILE) // 2
    lot_props = [
        base.prop_u32(0x00000010, 0x10),
        base.prop_str(0x00000020, f"Kara_{spec.module}_{w}x{d}_LandmarkLot"),
        base.prop_u8(0x27812837, 0x01),
        base.prop_u8(0x4A4A88F0, 0x08),
        base.prop_u8(0x88EDC789, 0x02),
        base.prop_u8_list(0x88EDC790, [w, d]),
        base.prop_u8_list(0x88EDC793, [0x0F]),
        base.prop_u8(0x88EDC795, 0x00),
        base.prop_u8(0x88EDC796, 0x00),
        base.prop_u32_list(0x88EDC900, [
            0, 0, 2, cx, 0, cz,
            0x00000CCC, 0x00000CCC, w * TILE - 0x00000CCC, d * TILE - 0x00000CCC,
            0, obj_id_b, bldg_iid,
        ]),
    ]
    if spec.water_placeable:
        # 0x88EDC79C LotConfigPropertyWater: 0x02 = Land or Water (works at any water depth & shoreline!)
        lot_props.append(base.prop_u8(0x88EDC79C, 0x02))
    idx = 0
    for row in range(d):
        for col in range(w):
            left, top = col * TILE, row * TILE
            lot_props.append(base.prop_u32_list(0x88EDC901 + idx, [
                2, 0, 0, left + TILE // 2, 0, top + TILE // 2,
                left, top, left + TILE, top + TILE,
                0, obj_id_t + idx, spec.base_tex,
            ]))
            idx += 1
    db = base.DBPFWriter()
    db.add(TID_EXEMPLAR, base.LOT_GID, lot_iid, base.build_eqzb(base.LOT_COHORT, lot_props))
    db.write(lot_path)

    # Strict validation: non-empty S3Ds, FSH resolution, no dupes
    validate_module(model_path, desc_path, lot_path, spec.module)

    for p in (model_path, desc_path, lot_path):
        shutil.copy2(p, dist_dir / p.name)

    # Per-landmark standalone ZIP
    RELEASES_DIR.mkdir(parents=True, exist_ok=True)
    zpath = RELEASES_DIR / f"SC4-{spec.module}-{spec.version}.zip"
    with zipfile.ZipFile(zpath, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in (model_path, desc_path, lot_path):
            zf.write(p, f"Plugins/KaraProduction/TurkishLandmarks/{spec.module}/{p.name}")

    if install:
        plug = PLUGINS_ROOT / spec.module
        plug.mkdir(parents=True, exist_ok=True)
        for p in (model_path, desc_path, lot_path):
            shutil.copy2(p, plug / p.name)

    print(f"[PACKAGED] {spec.module} ({spec.version}): model={model_path.stat().st_size:,}B desc={desc_path.stat().st_size:,}B lot={lot_path.stat().st_size:,}B -> {zpath.name}")


def validate_module(model_path, desc_path, lot_path, name):
    tgis = set()
    fsh_iids = set()
    s3d_count = 0
    fsh_count = 0
    # Model
    db = DBPFReader(model_path)
    for e in db.entries:
        key = (e[0], e[1], e[2])
        assert key not in tgis, f"{name}: dup TGI {key}"
        tgis.add(key)
        raw = db.read_entry(e, decompress=True)
        if e[0] == TID_FSH:
            assert raw[:4] == b"SHPI", f"{name}: bad FSH"
            fsh_iids.add(e[2]); fsh_count += 1
        elif e[0] == TID_S3D:
            assert raw[:4] == b"3DMD", f"{name}: bad S3D"
            pos = 8; vtotal = 0
            while pos < len(raw):
                tag, sz = struct.unpack_from("<4sI", raw, pos)
                if tag == b"VERT":
                    groups = struct.unpack_from("<I", raw, pos + 8)[0]
                    vp = pos + 12
                    for _ in range(groups):
                        _, vc, _ = struct.unpack_from("<HHI", raw, vp)
                        vtotal += vc
                        vp += 8 + vc * 20
                pos += sz
            assert vtotal >= 4, f"{name}: EMPTY S3D 0x{e[2]:08X}!"
            s3d_count += 1
    db.close()
    assert s3d_count == 20, f"{name}: expected 20 S3D, got {s3d_count}"
    assert fsh_count >= 40, f"{name}: expected >=40 FSH, got {fsh_count}"
    # Verify desc & lot
    for p, exp_ex in ((desc_path, 1), (lot_path, 1)):
        db = DBPFReader(p)
        ex = 0
        for e in db.entries:
            key = (e[0], e[1], e[2])
            assert key not in tgis, f"{name}: cross-file dup TGI {key}"
            tgis.add(key)
            raw = db.read_entry(e, decompress=True)
            if e[0] == TID_EXEMPLAR:
                assert raw[:4] == b"EQZB", f"{name}: bad EQZB"
                ex += 1
            elif e[0] == TID_PNG:
                assert raw[:8] == b"\x89PNG\r\n\x1a\n", f"{name}: bad PNG"
        db.close()
        assert ex == exp_ex, f"{name}: wrong exemplar count in {p.name}"
    print(f"[PASS] {name}: 20 non-empty S3Ds, {fsh_count} FSH, {len(tgis)} unique TGIs")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--version", choices=["v0.1", "v0.2", "v0.3"])
    ap.add_argument("--slug", action="append")
    ap.add_argument("--no-install", action="store_true")
    args = ap.parse_args()
    targets = [BY_SLUG[s] for s in args.slug] if args.slug else (BY_VERSION[args.version] if args.version else LANDMARKS)
    for spec in targets:
        package_one(spec, install=not args.no_install)


if __name__ == "__main__":
    main()
