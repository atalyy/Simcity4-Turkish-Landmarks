#!/usr/bin/env python3
"""Extract local read-only Maxis Landmark reference FSH sprites to scratch dir
for color/contrast/luminance calibration and side-by-side comparison ONLY.
Never writes inside the git repository or redistributes game assets."""
import struct
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
from sc4_inspect_readonly import DBPFReader, TID_FSH


def decode_dxt1(data: bytes, w: int, h: int) -> np.ndarray:
    img = np.zeros((h, w, 4), dtype=np.uint8)
    bw = max(1, (w + 3) // 4)
    bh = max(1, (h + 3) // 4)
    pos = 0
    for by in range(bh):
        for bx in range(bw):
            if pos + 8 > len(data):
                break
            c0, c1, bits = struct.unpack_from("<HHI", data, pos)
            pos += 8
            def rgb565(c):
                r = ((c >> 11) & 31) * 255 // 31
                g = ((c >> 5) & 63) * 255 // 63
                b = (c & 31) * 255 // 31
                return (r, g, b, 255)
            p0 = rgb565(c0)
            p1 = rgb565(c1)
            if c0 > c1:
                p2 = ((2*p0[0]+p1[0])//3, (2*p0[1]+p1[1])//3, (2*p0[2]+p1[2])//3, 255)
                p3 = ((p0[0]+2*p1[0])//3, (p0[1]+2*p1[1])//3, (p0[2]+2*p1[2])//3, 255)
            else:
                p2 = ((p0[0]+p1[0])//2, (p0[1]+p1[1])//2, (p0[2]+p1[2])//2, 255)
                p3 = (0, 0, 0, 0)
            pal = [p0, p1, p2, p3]
            for py in range(4):
                for px in range(4):
                    idx = (bits >> (2 * (py * 4 + px))) & 3
                    yy, xx = by * 4 + py, bx * 4 + px
                    if yy < h and xx < w:
                        img[yy, xx] = pal[idx]
    return img


def decode_dxt3(data: bytes, w: int, h: int) -> np.ndarray:
    img = np.zeros((h, w, 4), dtype=np.uint8)
    bw = max(1, (w + 3) // 4)
    bh = max(1, (h + 3) // 4)
    pos = 0
    for by in range(bh):
        for bx in range(bw):
            if pos + 16 > len(data):
                break
            abits = struct.unpack_from("<Q", data, pos)[0]
            c0, c1, cbits = struct.unpack_from("<HHI", data, pos + 8)
            pos += 16
            def rgb565(c):
                return (((c >> 11) & 31) * 255 // 31,
                        ((c >> 5) & 63) * 255 // 63,
                        (c & 31) * 255 // 31)
            p0, p1 = rgb565(c0), rgb565(c1)
            p2 = ((2*p0[0]+p1[0])//3, (2*p0[1]+p1[1])//3, (2*p0[2]+p1[2])//3)
            p3 = ((p0[0]+2*p1[0])//3, (p0[1]+2*p1[1])//3, (p0[2]+2*p1[2])//3)
            pal = [p0, p1, p2, p3]
            for py in range(4):
                for px in range(4):
                    k = py * 4 + px
                    idx = (cbits >> (2 * k)) & 3
                    a = ((abits >> (4 * k)) & 0xF) * 17
                    yy, xx = by * 4 + py, bx * 4 + px
                    if yy < h and xx < w:
                        img[yy, xx] = (*pal[idx], a)
    return img


def decode_fsh(raw: bytes):
    if raw[:4] != b"SHPI":
        return None
    fsh_size, num_entries = struct.unpack_from("<II", raw, 4)
    if num_entries < 1:
        return None
    # First entry offset at 16 + 4 (tag) + 4 (offset)
    off = struct.unpack_from("<I", raw, 20)[0]
    code = raw[off]
    w, h = struct.unpack_from("<HH", raw, off + 4)
    pix = raw[off + 16:]
    if code == 0x60:  # DXT1
        arr = decode_dxt1(pix, w, h)
    elif code == 0x61:  # DXT3
        arr = decode_dxt3(pix, w, h)
    elif code == 0x7D:  # 32-bit ARGB
        a = np.frombuffer(pix[:w*h*4], dtype=np.uint8).reshape((h, w, 4))
        arr = a[:, :, [2, 1, 0, 3]]
    elif code == 0x7F:  # 24-bit RGB
        a = np.frombuffer(pix[:w*h*3], dtype=np.uint8).reshape((h, w, 3))
        alpha = np.full((h, w, 1), 255, dtype=np.uint8)
        arr = np.concatenate([a[:, :, [2, 1, 0]], alpha], axis=2)
    else:
        return None
    return arr


def main():
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    db = DBPFReader(Path(r"C:\Program Files (x86)\Steam\steamapps\common\SimCity 4 Deluxe\SimCity_4.dat"))
    targets = {
        "bigben_z5_s": (TID_FSH, 0x1ABE787D, 0x04CD0400),
        "taj_z5_s": (TID_FSH, 0x1ABE787D, 0x04CC0400),
    }
    for label, tgi in targets.items():
        # Find highest-res entry in that zoom/rotation range
        best = None
        for e in db.entries:
            if e[0] == tgi[0] and e[1] == tgi[1] and (e[2] & 0xFFFFFFF0) == tgi[2]:
                raw = db.read_entry(e)
                arr = decode_fsh(raw)
                if arr is not None:
                    if best is None or arr.shape[0]*arr.shape[1] > best[0].shape[0]*best[0].shape[1]:
                        best = (arr, e[2])
        if best is None:
            print(f"[MISS] {label}")
            continue
        arr, iid = best
        # Mask opaque pixels for palette stats
        mask = arr[:, :, 3] > 200
        rgb = arr[:, :, :3][mask].astype(np.float32)
        if len(rgb) > 0:
            lum = 0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]
            sat = (rgb.max(axis=1) - rgb.min(axis=1)) / np.maximum(rgb.max(axis=1), 1.0)
            print(f"[OK] {label} IID=0x{iid:08X} size={arr.shape[1]}x{arr.shape[0]} "
                  f"RGB_mean=({rgb[:,0].mean():.1f},{rgb[:,1].mean():.1f},{rgb[:,2].mean():.1f}) "
                  f"Lum_mean={lum.mean():.1f} Lum_p95={np.percentile(lum,95):.1f} "
                  f"Sat_mean={sat.mean():.2f}")
        Image.fromarray(arr, mode="RGBA").save(out_dir / f"{label}.png")
    db.close()


if __name__ == "__main__":
    main()
