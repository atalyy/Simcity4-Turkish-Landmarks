#!/usr/bin/env python3
"""Create visual review sheets for Galata Kulesi:
  1. 4-rotation sheet (South, East, North, West) at game Zoom 5 Day
  2. Day vs MaxisNite side-by-side comparison at game Zoom 5 South
  3. 5-zoom pixel-scale progression sheet (Z1..Z5)
  4. Side-by-side calibration comparison vs local read-only Maxis Landmark refs
     (Saved ONLY inside scratch/ for local user review; NOT committed if it contains Maxis sprites!)
"""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
RENDER_DIR = REPO_ROOT / "assets" / "galata_kulesi" / "renders"
PREVIEW_DIR = REPO_ROOT / "previews" / "galata_kulesi"
SCRATCH_MAXIS = Path(r"C:\Users\Excalibur\.gemini\antigravity-cli\brain\123559d7-546c-42e0-bbf8-63250cc0412d\scratch\maxis_ref")

GALATA_GID = "9b400100"
ROT_LABELS = ["South", "East", "North", "West"]


def iid(z: int, v: int, count: int, night: bool = False) -> int:
    off = ((count & 0x0380) << 5) | ((count & 0x0040) << 5) | ((count & 0x0030) << 2) | (count & 0x000F)
    return 0x30000 + (0x8000 if night else 0) + z * 0x100 + v * 0x10 + off


def stitch_view(z: int, v: int, night: bool = False) -> Image.Image:
    """Stitch sliced FSH PNG tiles for a given zoom/rotation back into one preview image."""
    lbl = "MN" if night else "Day"
    tiles = []
    for c in range(16):
        p = RENDER_DIR / f"7ab50e44_{GALATA_GID}_{iid(z, v, c, night):08x}_{lbl}.png"
        if p.exists():
            tiles.append(Image.open(p).convert("RGBA"))
        else:
            break
    if not tiles:
        return None
    if len(tiles) == 1:
        return tiles[0]
    # Reconstruct grid assuming max tile size 256 in row-major order
    # Determine cols: consecutive tiles of width 256 plus final narrower tile
    # Determine columns cleanly:
    # A multi-column row ends with a tile narrower than 256 (or same height in row 0).
    # If all tiles have width 256 (e.g. 256x288 split into 1 col x 2 rows), cols = 1!
    if all(t.width == 256 for t in tiles) and len(tiles) > 1 and tiles[-1].height < 256:
        cols = 1
    else:
        cols = 1
        if tiles[0].width == 256:
            for t in tiles[1:]:
                if t.height != tiles[0].height:
                    break
                cols += 1
                if t.width < 256:
                    break
    rows = (len(tiles) + cols - 1) // cols
    row_hs = [max(tiles[r * cols].height, 1) for r in range(rows)]
    col_ws = [max(tiles[c].width, 1) for c in range(cols)]
    canvas = Image.new("RGBA", (sum(col_ws), sum(row_hs)), (0, 0, 0, 0))
    y = 0
    for r in range(rows):
        x = 0
        for c in range(cols):
            idx = r * cols + c
            if idx < len(tiles):
                canvas.paste(tiles[idx], (x, y))
            x += col_ws[c]
        y += row_hs[r]
    return canvas


def measure_stats(img: Image.Image, label: str):
    arr = np.asarray(img.convert("RGBA"))
    mask = arr[:, :, 3] > 200
    rgb = arr[:, :, :3][mask].astype(np.float32)
    if len(rgb) == 0:
        return
    lum = 0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]
    sat = (rgb.max(axis=1) - rgb.min(axis=1)) / np.maximum(rgb.max(axis=1), 1.0)
    print(f"[STATS] {label:22s} RGB=({rgb[:,0].mean():5.1f},{rgb[:,1].mean():5.1f},{rgb[:,2].mean():5.1f}) "
          f"Lum={lum.mean():5.1f} p95={np.percentile(lum,95):5.1f} Sat={sat.mean():.2f}")


def build_sheets():
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    bg_day = (108, 122, 102, 255)   # Muted SC4 grass green neutral backdrop
    bg_night = (22, 28, 44, 255)    # MaxisNite backdrop

    # 1. 4-rotation sheet (Z5 Day)
    views_d = [stitch_view(4, v, False) for v in range(4)]
    if all(v is not None for v in views_d):
        cw = max(v.width for v in views_d) + 24
        ch = max(v.height for v in views_d) + 44
        sheet = Image.new("RGBA", (cw * 4, ch), bg_day)
        draw = ImageDraw.Draw(sheet)
        for i, im in enumerate(views_d):
            ox = i * cw + (cw - im.width) // 2
            oy = 32 + (ch - 44 - im.height) // 2
            sheet.alpha_composite(im, (ox, oy))
            draw.text((i * cw + 12, 10), f"Z5 {ROT_LABELS[i]} (Day)", fill=(245, 240, 225, 255))
        sheet.save(PREVIEW_DIR / "galata_4rotations_z5_day.png")
        measure_stats(views_d[0], "Galata Z5 S (Day)")

    # 2. Day vs MaxisNite sheet (Z5 South)
    z5s_d = stitch_view(4, 0, False)
    z5s_n = stitch_view(4, 0, True)
    if z5s_d and z5s_n:
        cw = max(z5s_d.width, z5s_n.width) + 32
        ch = max(z5s_d.height, z5s_n.height) + 48
        sheet = Image.new("RGBA", (cw * 2, ch), bg_day)
        draw = ImageDraw.Draw(sheet)
        draw.rectangle([cw, 0, cw * 2, ch], fill=bg_night)
        sheet.alpha_composite(z5s_d, ((cw - z5s_d.width) // 2, 34))
        sheet.alpha_composite(z5s_n, (cw + (cw - z5s_n.width) // 2, 34))
        draw.text((14, 10), "Galata Z5 South — Day", fill=(248, 244, 232, 255))
        draw.text((cw + 14, 10), "Galata Z5 South — MaxisNite", fill=(248, 214, 148, 255))
        sheet.save(PREVIEW_DIR / "galata_day_vs_night_z5.png")
        measure_stats(z5s_n, "Galata Z5 S (MN)")

    # 3. 5-zoom pixel-scale sheet (Z1..Z5 South Day)
    zooms = [stitch_view(z, 0, False) for z in range(5)]
    if all(z is not None for z in zooms):
        pad = 24
        total_w = sum(im.width + pad for im in zooms) + pad
        max_h = max(im.height for im in zooms) + 54
        sheet = Image.new("RGBA", (total_w, max_h), bg_day)
        draw = ImageDraw.Draw(sheet)
        x = pad
        for z_idx, im in enumerate(zooms):
            y = max_h - 14 - im.height
            sheet.alpha_composite(im, (x, y))
            draw.text((x, 12), f"Z{z_idx+1} ({im.width}x{im.height}px)", fill=(245, 240, 225, 255))
            x += im.width + pad
        sheet.save(PREVIEW_DIR / "galata_5zooms_south_day.png")

    # 4. Local-only Maxis comparison (saved to scratch so Maxis sprites are NEVER committed)
    bb_path = SCRATCH_MAXIS / "bigben_z5_s.png"
    tj_path = SCRATCH_MAXIS / "taj_z5_s.png"
    if z5s_d and bb_path.exists() and tj_path.exists():
        bb = Image.open(bb_path).convert("RGBA")
        tj = Image.open(tj_path).convert("RGBA")
        items = [("Galata Tower (Ours)", z5s_d), ("Maxis Big Ben (Ref)", bb), ("Maxis Taj Mahal (Ref)", tj)]
        cw = max(im.width for _, im in items) + 32
        ch = max(im.height for _, im in items) + 54
        sheet = Image.new("RGBA", (cw * 3, ch), bg_day)
        draw = ImageDraw.Draw(sheet)
        for i, (label, im) in enumerate(items):
            ox = i * cw + (cw - im.width) // 2
            oy = ch - 14 - im.height
            sheet.alpha_composite(im, (ox, oy))
            draw.text((i * cw + 12, 12), label, fill=(245, 240, 225, 255))
        out_cmp = SCRATCH_MAXIS / "galata_vs_maxis_comparison.png"
        sheet.save(out_cmp)
        print(f"[COMPARISON] Saved local-only Maxis comparison: {out_cmp}")


if __name__ == "__main__":
    build_sheets()
