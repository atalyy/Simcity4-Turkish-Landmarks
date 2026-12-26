#!/usr/bin/env python3
"""Read-only SimCity 4 DBPF inspector & Maxis Landmark analyzer.
Strictly read-only: never modifies any game file."""
import struct
import sys
from pathlib import Path
from typing import Dict, List, Tuple, Optional

TID_EXEMPLAR = 0x6534284A
TID_FSH = 0x7AB50E44
TID_S3D = 0x5AD0E817
TID_LTEXT = 0x2026960B
TID_DIR = 0xE86B1EEF
TID_PNG = 0x856DDBAC

PROP_NAMES = {
    0x00000010: "ExemplarType",
    0x00000020: "ExemplarName",
    0x27812810: "OccupantSize",
    0x27812820: "RKT0",
    0x27812821: "RKT1",
    0x27812822: "RKT2",
    0x27812825: "RKT3",
    0x27812826: "RKT4",
    0x27812832: "Wealth",
    0x27812834: "Purpose",
    0x2781284F: "LandmarkEffect",
    0x27812850: "ParkEffect",
    0x27812851: "PollutionAir",
    0x27812852: "PollutionWater",
    0x27812853: "PollutionGarbage",
    0x27812854: "PowerConsumed",
    0x27812857: "Flammability",
    0x27812858: "MaxFireStage",
    0x49CAC341: "PlopCost",
    0x099AFACD: "BulldozeCost",
    0x8A416A99: "UserVisibleNameKey",
    0xC9B93A56: "ItemDescriptionKey",
    0x8A2602B8: "ItemOrder",
    0x8A2602B9: "ItemIcon",
    0x8A2602BB: "ItemButtonID",
    0xAA1DD396: "OccupantGroups",
    0xC8ED2D84: "WaterConsumed",
    0xEA54D286: "BudgetItemCost",
    0xEA54D285: "BudgetItemPurpose",
    0xEA54D284: "BudgetItemDept",
    0x2A499F85: "QueryExemplarGUID",
    0x4A4A88F0: "SFXQuerySound",
    0x29244DB5: "SFXDefaultPlopSound",
    0x09B61A61: "Worth",
    0xCA416AB5: "LotResourceKey",
    0x690F693F: "Light",
    0xE91A0B5F: "NightWindows",
}


def qfs_decompress(data: bytes) -> bytes:
    if len(data) < 9:
        return data
    if data[4:6] == b'\x10\xFB':
        offset = 4
    elif data[0:2] == b'\x10\xFB':
        offset = 0
    else:
        return data
    flags = (data[offset] << 8) | data[offset + 1]
    pos = offset + 2
    if flags & 0x8000:
        pos += 4
    else:
        pos += 3
    out = bytearray()
    n = len(data)
    while pos < n:
        c0 = data[pos]
        pos += 1
        if not (c0 & 0x80):
            if pos >= n:
                break
            c1 = data[pos]; pos += 1
            num_plain = c0 & 0x03
            num_copy = ((c0 & 0x1C) >> 2) + 3
            copy_off = ((c0 & 0x60) << 3) + c1 + 1
            out.extend(data[pos:pos + num_plain]); pos += num_plain
            for _ in range(num_copy):
                out.append(out[-copy_off])
        elif not (c0 & 0x40):
            if pos + 1 >= n:
                break
            c1 = data[pos]; c2 = data[pos + 1]; pos += 2
            num_plain = (c1 >> 6) & 0x03
            num_copy = (c0 & 0x3F) + 4
            copy_off = ((c1 & 0x3F) << 8) + c2 + 1
            out.extend(data[pos:pos + num_plain]); pos += num_plain
            for _ in range(num_copy):
                out.append(out[-copy_off])
        elif not (c0 & 0x20):
            if pos + 2 >= n:
                break
            c1 = data[pos]; c2 = data[pos + 1]; c3 = data[pos + 2]; pos += 3
            num_plain = c0 & 0x03
            num_copy = ((c0 & 0x0C) << 6) + c3 + 5
            copy_off = ((c0 & 0x10) << 12) + (c1 << 8) + c2 + 1
            out.extend(data[pos:pos + num_plain]); pos += num_plain
            for _ in range(num_copy):
                out.append(out[-copy_off])
        elif c0 < 0xFC:
            num_plain = ((c0 & 0x1F) + 1) * 4
            out.extend(data[pos:pos + num_plain]); pos += num_plain
        else:
            num_plain = c0 & 0x03
            out.extend(data[pos:pos + num_plain]); pos += num_plain
            break
    return bytes(out)


class DBPFReader:
    def __init__(self, path: Path):
        self.path = Path(path)
        self.entries: List[Tuple[int, int, int, int, int]] = []
        self.compressed: Dict[Tuple[int, int, int], int] = {}
        self._fp = self.path.open("rb")
        self._read_header_and_index()

    def close(self):
        self._fp.close()

    def _read_header_and_index(self):
        hdr = self._fp.read(96)
        if hdr[:4] != b"DBPF":
            raise ValueError(f"Not a DBPF file: {self.path}")
        idx_count = struct.unpack_from("<I", hdr, 36)[0]
        idx_offset = struct.unpack_from("<I", hdr, 40)[0]
        self._fp.seek(idx_offset)
        raw = self._fp.read(idx_count * 20)
        for k in range(idx_count):
            t, g, i, off, sz = struct.unpack_from("<5I", raw, k * 20)
            self.entries.append((t, g, i, off, sz))
        for t, g, i, off, sz in self.entries:
            if t == TID_DIR:
                self._fp.seek(off)
                d = self._fp.read(sz)
                for m in range(0, len(d) - 15, 16):
                    dt, dg, di, uncomp = struct.unpack_from("<4I", d, m)
                    self.compressed[(dt, dg, di)] = uncomp
                break

    def read_entry(self, entry: Tuple[int, int, int, int, int], decompress: bool = True) -> bytes:
        t, g, i, off, sz = entry
        self._fp.seek(off)
        raw = self._fp.read(sz)
        if decompress and (t, g, i) in self.compressed:
            return qfs_decompress(raw)
        return raw


def parse_exemplar(data: bytes) -> Optional[dict]:
    if len(data) < 24 or not data.startswith(b"EQZB"):
        return None
    pc_t, pc_g, pc_i, prop_count = struct.unpack_from("<4I", data, 8)
    pos = 24
    props = {}
    sizes = {0x0100: 1, 0x0200: 2, 0x0300: 4, 0x0700: 4, 0x0800: 8, 0x0900: 4, 0x0B00: 1, 0x0C00: 1}
    for _ in range(prop_count):
        if pos + 9 > len(data):
            break
        pid, vtype_be, ktype, _unused = struct.unpack_from("<IHBH", data, pos)
        pos += 9
        if ktype == 0x80:
            reps = struct.unpack_from("<I", data, pos)[0]
            pos += 4
            if vtype_be == 0x0C00:
                props[pid] = data[pos:pos + reps].decode("latin-1", errors="replace")
                pos += reps
            else:
                sz = sizes.get(vtype_be, 0)
                if sz == 0:
                    break
                vals = []
                for _r in range(reps):
                    if pos + sz > len(data):
                        break
                    if vtype_be == 0x0300:
                        vals.append(struct.unpack_from("<I", data, pos)[0])
                    elif vtype_be == 0x0700:
                        vals.append(struct.unpack_from("<i", data, pos)[0])
                    elif vtype_be == 0x0800:
                        vals.append(struct.unpack_from("<q", data, pos)[0])
                    elif vtype_be == 0x0900:
                        vals.append(struct.unpack_from("<f", data, pos)[0])
                    elif vtype_be in (0x0100, 0x0B00):
                        vals.append(data[pos])
                    elif vtype_be == 0x0200:
                        vals.append(struct.unpack_from("<H", data, pos)[0])
                    pos += sz
                props[pid] = vals
        else:
            sz = sizes.get(vtype_be, 0)
            if sz == 0:
                break
            if vtype_be == 0x0300:
                val = struct.unpack_from("<I", data, pos)[0]
            elif vtype_be == 0x0700:
                val = struct.unpack_from("<i", data, pos)[0]
            elif vtype_be == 0x0800:
                val = struct.unpack_from("<q", data, pos)[0]
            elif vtype_be == 0x0900:
                val = struct.unpack_from("<f", data, pos)[0]
            elif vtype_be in (0x0100, 0x0B00):
                val = data[pos]
            elif vtype_be == 0x0200:
                val = struct.unpack_from("<H", data, pos)[0]
            else:
                val = data[pos:pos + sz]
            pos += sz
            props[pid] = val
    return {"cohort": (pc_t, pc_g, pc_i), "props": props}


def dump_exemplar(name: str, tgi, ex):
    print(f"\n--- {name} TGI=({tgi[0]:08X},{tgi[1]:08X},{tgi[2]:08X}) Cohort=({ex['cohort'][0]:08X},{ex['cohort'][1]:08X},{ex['cohort'][2]:08X}) ---")
    for pid, val in ex["props"].items():
        pname = PROP_NAMES.get(pid, f"0x{pid:08X}")
        if isinstance(val, list) and val and isinstance(val[0], int):
            print(f"  0x{pid:08X} ({pname:20s}): {[hex(x) for x in val]}")
        elif isinstance(val, list) and val and isinstance(val[0], float):
            print(f"  0x{pid:08X} ({pname:20s}): {[round(x, 3) for x in val]}")
        elif isinstance(val, int) and pid not in (0x49CAC341, 0x099AFACD, 0x27812854, 0xC8ED2D84):
            print(f"  0x{pid:08X} ({pname:20s}): 0x{val:08X} ({val})")
        else:
            print(f"  0x{pid:08X} ({pname:20s}): {val!r}")


def main():
    sc4_dir = Path(r"C:\Program Files (x86)\Steam\steamapps\common\SimCity 4 Deluxe")
    db = DBPFReader(sc4_dir / "SimCity_1.dat")
    print(f"Opened SimCity_1.dat: {len(db.entries)} entries (READ-ONLY)")
    targets = ["BigBen", "Empire", "Eiffel", "Pisa", "TajMahal"]
    found = 0
    for e in db.entries:
        if e[0] != TID_EXEMPLAR:
            continue
        raw = db.read_entry(e)
        ex = parse_exemplar(raw)
        if not ex:
            continue
        name = ex["props"].get(0x00000020, "")
        if isinstance(name, str) and any(t in name for t in targets) and ex["props"].get(0x00000010) == 0x02:
            dump_exemplar(name, e[:3], ex)
            found += 1
            if found >= 4:
                break
    db.close()


if __name__ == "__main__":
    main()
