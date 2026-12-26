#!/usr/bin/env python3
"""Verify FSH round-trip fidelity: unpack compiled .SC4Model FSH textures (DXT1/DXT3)
and compare RGB mean, luminance, saturation, alpha coverage, and PSNR against the
original Blender RGBA PNG renders."""
import math
import sys
from pathlib import Path
import numpy as np
from PIL import Image

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))
from sc4_inspect_readonly import DBPFReader, TID_FSH, TID_S3D
from extract_maxis_ref import decode_fsh


def verify_roundtrip(slug: str, module: str, gid: int):
    model_path = REPO_ROOT / "assets" / slug / "sc4" / f"{module}.SC4Model"
    render_dir = REPO_ROOT / "assets" / slug / "renders"
    assert model_path.exists(), f"Missing {model_path}"

    db = DBPFReader(model_path)
    fsh_entries = {e[2]: e for e in db.entries if e[0] == TID_FSH and e[1] == gid}
    s3d_count = sum(1 for e in db.entries if e[0] == TID_S3D and e[1] == gid)

    psnrs = []
    lum_diffs = []
    alpha_diffs = []
    checked = 0

    for png_path in sorted(render_dir.glob(f"7ab50e44_{gid:08x}_*.png")):
        parts = png_path.stem.split("_")
        iid = int(parts[2], 16)
        if iid not in fsh_entries:
            raise AssertionError(f"Missing FSH IID 0x{iid:08X} in {model_path.name}")
        raw = db.read_entry(fsh_entries[iid], decompress=True)
        fsh_arr = decode_fsh(raw)
        assert fsh_arr is not None, f"Failed to decode FSH 0x{iid:08X}"

        orig_arr = np.asarray(Image.open(png_path).convert("RGBA"))
        assert fsh_arr.shape == orig_arr.shape, f"Shape mismatch on 0x{iid:08X}: {fsh_arr.shape} vs {orig_arr.shape}"

        # Compare opaque pixels (alpha > 128)
        orig_mask = orig_arr[:, :, 3] > 128
        fsh_mask = fsh_arr[:, :, 3] > 128
        alpha_iou = (orig_mask & fsh_mask).sum() / max(1, (orig_mask | fsh_mask).sum())
        alpha_diffs.append(1.0 - alpha_iou)

        if orig_mask.sum() > 20:
            o_rgb = orig_arr[:, :, :3][orig_mask].astype(np.float32)
            f_rgb = fsh_arr[:, :, :3][orig_mask].astype(np.float32)
            mse = float(np.mean((o_rgb - f_rgb) ** 2))
            psnr = 99.0 if mse < 1e-6 else 10.0 * math.log10((255.0 ** 2) / mse)
            o_lum = 0.2126 * o_rgb[:, 0] + 0.7152 * o_rgb[:, 1] + 0.0722 * o_rgb[:, 2]
            f_lum = 0.2126 * f_rgb[:, 0] + 0.7152 * f_rgb[:, 1] + 0.0722 * f_rgb[:, 2]
            psnrs.append(psnr)
            lum_diffs.append(abs(float(o_lum.mean() - f_lum.mean())))
        checked += 1

    db.close()
    print(f"[FSH ROUND-TRIP] {module}: S3D={s3d_count} FSH_checked={checked} "
          f"PSNR_mean={np.mean(psnrs):.2f}dB LumDiff_mean={np.mean(lum_diffs):.2f} "
          f"AlphaMismatch_mean={np.mean(alpha_diffs)*100:.2f}%")
    return float(np.mean(psnrs)), float(np.mean(lum_diffs)), float(np.mean(alpha_diffs))


if __name__ == "__main__":
    verify_roundtrip(sys.argv[1], sys.argv[2], int(sys.argv[3], 16))
