#!/usr/bin/env python3
"""Generate complete V0.4 visual review sheets for any overhauled landmark:
  - 4-rotation Z5 Day sheet
  - 4-rotation Z5 MaxisNite sheet
  - 5-zoom pixel-scale progression sheet (Z1..Z5)
  - Local-only Maxis comparison vs Big Ben & Taj Mahal (saved to scratch, never committed!)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw

REPO_ROOT = Path(__file__).resolve().parent.parent
SCRATCH_MAXIS = Path(r"C:\Users\Excalibur\.gemini\antigravity-cli\brain\123559d7-546c-42e0-bbf8-63250cc0412d\scratch\maxis_ref")
ROT_LABELS = ["South", "East", "North", "West"]


def iid(z: int, v: int, count: int, night: bool = False) -> int:
    off = ((count & 0x0380) << 5) | ((count & 0x0040) << 5) | ((count & 0x0030) << 2) | (count & 0x000F)
    return 0x30000 + (0x8000 if night else 0) + z * 0x100 + v * 0x10 + off


def stitch_view(render_dir: Path, gid_hex: str, z: int, v: int, night: bool = False):
    lbl = "MN" if night else "Day"
    tiles = []
    for c in range(24):
        p = render_dir / f"7ab50e44_{gid_hex}_{iid(z, v, c, night):08x}_{lbl}.png"
        if p.exists():
            tiles.append(Image.open(p).convert("RGBA"))
        else:
            break
    if not tiles:
        return None
    if len(tiles) == 1:
        return tiles[0]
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


def measure(img: Image.Image, label: str):
    arr = np.asarray(img.convert("RGBA"))
    mask = arr[:, :, 3] > 200
    rgb = arr[:, :, :3][mask].astype(np.float32)
    if len(rgb) == 0:
        return
    lum = 0.2126 * rgb[:, 0] + 0.7152 * rgb[:, 1] + 0.0722 * rgb[:, 2]
    sat = (rgb.max(axis=1) - rgb.min(axis=1)) / np.maximum(rgb.max(axis=1), 1.0)
    print(f"[STATS] {label:28s} RGB=({rgb[:,0].mean():5.1f},{rgb[:,1].mean():5.1f},{rgb[:,2].mean():5.1f}) "
          f"Lum={lum.mean():5.1f} Sat={sat.mean():.2f}")


def make_sheets(slug: str, gid_hex: str):
    render_dir = REPO_ROOT / "assets" / slug / "renders"
    preview_dir = REPO_ROOT / "previews" / slug
    preview_dir.mkdir(parents=True, exist_ok=True)
    bg_day = (108, 122, 102, 255)
    bg_night = (22, 28, 44, 255)

    for night, sfx, bg in ((False, "day", bg_day), (True, "night", bg_night)):
        views = [stitch_view(render_dir, gid_hex, 4, v, night) for v in range(4)]
        if all(views):
            cw = max(v.width for v in views) + 24
            ch = max(v.height for v in views) + 44
            sheet = Image.new("RGBA", (cw * 4, ch), bg)
            draw = ImageDraw.Draw(sheet)
            for i, im in enumerate(views):
                sheet.alpha_composite(im, (i * cw + (cw - im.width) // 2, 32 + (ch - 44 - im.height) // 2))
                draw.text((i * cw + 12, 10), f"Z5 {ROT_LABELS[i]} ({'MN' if night else 'Day'})", fill=(245, 240, 225, 255))
            sheet.save(preview_dir / f"{slug}_4rotations_z5_{sfx}.png")
            measure(views[0], f"{slug} Z5 S ({sfx})")

    zooms = [stitch_view(render_dir, gid_hex, z, 0, False) for z in range(5)]
    if all(zooms):
        pad = 24
        tw = sum(im.width + pad for im in zooms) + pad
        mh = max(im.height for im in zooms) + 54
        sheet = Image.new("RGBA", (tw, mh), bg_day)
        draw = ImageDraw.Draw(sheet)
        x = pad
        for zi, im in enumerate(zooms):
            sheet.alpha_composite(im, (x, mh - 14 - im.height))
            draw.text((x, 12), f"Z{zi+1} ({im.width}x{im.height}px)", fill=(245, 240, 225, 255))
            x += im.width + pad
        sheet.save(preview_dir / f"{slug}_5zooms_south_day.png")

        # Local-only Maxis comparison
        bb_p, tj_p = SCRATCH_MAXIS / "bigben_z5_s.png", SCRATCH_MAXIS / "taj_z5_s.png"
        if bb_p.exists() and tj_p.exists():
            bb, tj = Image.open(bb_p).convert("RGBA"), Image.open(tj_p).convert("RGBA")
            items = [(f"{slug} (V0.4 Ours)", zooms[4]), ("Maxis Big Ben (Ref)", bb), ("Maxis Taj Mahal (Ref)", tj)]
            cw = max(im.width for _, im in items) + 32
            ch = max(im.height for _, im in items) + 54
            sheet = Image.new("RGBA", (cw * 3, ch), bg_day)
            draw = ImageDraw.Draw(sheet)
            for i, (lbl, im) in enumerate(items):
                sheet.alpha_composite(im, (i * cw + (cw - im.width) // 2, ch - 14 - im.height))
                draw.text((i * cw + 12, 12), lbl, fill=(245, 240, 225, 255))
            out_cmp = SCRATCH_MAXIS / f"{slug}_vs_maxis_v04.png"
            sheet.save(out_cmp)
            print(f"[COMPARISON] Saved local-only Maxis comparison: {out_cmp}")


if __name__ == "__main__":
    make_sheets(sys.argv[1], sys.argv[2])
