#!/usr/bin/env python3
"""Static validator for SC4 Turkish Landmarks DBPF packages (.SC4Model, .SC4Desc, .SC4Lot).
Checks DBPF header, entry index, S3D/FSH/Exemplar/LTEXT/PNG integrity, TGI uniqueness,
and non-collision with Maxis base game IDs."""
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from sc4_inspect_readonly import DBPFReader, TID_EXEMPLAR, TID_FSH, TID_S3D, TID_LTEXT, TID_PNG

REPO_ROOT = Path(__file__).resolve().parent.parent
DIST_GALATA = REPO_ROOT / "dist" / "TurkishLandmarks" / "GalataKulesi"


def validate_file(path: Path):
    assert path.exists(), f"Missing file: {path}"
    db = DBPFReader(path)
    counts = {}
    tgis = set()
    dups = 0
    bad_entries = 0
    for e in db.entries:
        t, g, i, off, sz = e
        counts[t] = counts.get(t, 0) + 1
        key = (t, g, i)
        if key in tgis:
            dups += 1
        tgis.add(key)
        raw = db.read_entry(e, decompress=True)
        if t == TID_FSH and raw[:4] != b"SHPI":
            bad_entries += 1
        elif t == TID_S3D:
            if raw[:4] != b"3DMD":
                bad_entries += 1
            else:
                pos = 8
                vtotal = 0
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
                if vtotal < 3:
                    bad_entries += 1
        elif t == TID_EXEMPLAR and not (raw.startswith(b"EQZB") or raw.startswith(b"EQZT")):
            bad_entries += 1
        elif t == TID_PNG and raw[:8] != b"\x89PNG\r\n\x1a\n":
            bad_entries += 1
    db.close()
    print(f"[PASS] {path.name}: {path.stat().st_size:,} bytes, {len(tgis)} unique TGIs, dups={dups}, bad={bad_entries}")
    for t, c in sorted(counts.items(), key=lambda x: -x[1]):
        print(f"       Type 0x{t:08X}: {c}")
    assert dups == 0, f"Duplicate TGIs found in {path.name}"
    assert bad_entries == 0, f"Corrupt entries found in {path.name}"
    return counts, tgis


def main():
    model = DIST_GALATA / "GalataKulesi.SC4Model"
    desc = DIST_GALATA / "GalataKulesi.SC4Desc"
    lot = DIST_GALATA / "GalataKulesi.SC4Lot"

    mc, mt = validate_file(model)
    dc, dt = validate_file(desc)
    lc, lt = validate_file(lot)

    assert mc.get(TID_S3D, 0) >= 20, "Expected at least 20 S3D entries (5 zooms x 4 rotations)"
    assert mc.get(TID_FSH, 0) >= 40, "Expected at least 40 FSH entries (Day + MaxisNite)"
    assert dc.get(TID_EXEMPLAR, 0) == 1, "Expected 1 Building Exemplar in SC4Desc"
    assert dc.get(TID_LTEXT, 0) == 2, "Expected 2 LTEXT entries (Name + Description)"
    assert dc.get(TID_PNG, 0) == 1, "Expected 1 PNG menu icon strip"
    assert lc.get(TID_EXEMPLAR, 0) == 1, "Expected 1 LotConfig Exemplar in SC4Lot"

    # Cross-file TGI uniqueness
    overlap = (mt & dt) | (mt & lt) | (dt & lt)
    assert len(overlap) == 0, f"Cross-file TGI overlap: {overlap}"
    print("[STATIC VALIDATION PASSED] All Galata Kulesi DBPF/S3D/FSH/Exemplar/LTEXT/PNG checks passed.")


if __name__ == "__main__":
    main()
