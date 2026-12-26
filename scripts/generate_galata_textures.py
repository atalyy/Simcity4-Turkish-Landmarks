#!/usr/bin/env python3
"""Generate authentic, Maxis-calibrated seamless textures for Galata Kulesi.
All textures are original procedural works by Kara Production."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

OUT_DIR = Path(__file__).resolve().parent.parent / "assets" / "galata_kulesi" / "textures"


def fbm_noise(h: int, w: int, seed: int, octaves=(4, 8, 16, 32, 64)) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    total_amp = 0.0
    for freq in octaves:
        grid = rng.random((freq, freq), dtype=np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BICUBIC)
        acc += (np.asarray(im, dtype=np.float32) / 255.0) * amp
        total_amp += amp
        amp *= 0.52
    return acc / total_amp


def make_rubble_stone(size: int = 1024):
    """Lower Genoese rubble masonry: irregular coursed warm-gray limestone blocks."""
    rng = np.random.default_rng(1348)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    bump = np.zeros((size, size), dtype=np.float32)

    # Warm dusty mortar base (Maxis warm palette)
    rgb[:, :, 0] = 112
    rgb[:, :, 1] = 102
    rgb[:, :, 2] = 90
    bump[:, :] = 0.18

    y = 0
    row_idx = 0
    while y < size:
        rh = int(rng.integers(26, 46))
        if y + rh > size:
            rh = size - y
        x = -int(rng.integers(0, 40)) if row_idx % 2 else 0
        while x < size:
            bw = int(rng.integers(38, 92))
            gap_x = int(rng.integers(3, 6))
            gap_y = int(rng.integers(3, 6))
            x0, x1 = max(0, x + gap_x // 2), min(size, x + bw - gap_x // 2)
            y0, y1 = max(0, y + gap_y // 2), min(size, y + rh - gap_y // 2)
            if x1 > x0 and y1 > y0:
                tone = rng.uniform(-20, 22)
                warm = rng.uniform(-8, 12)
                r = np.clip(148 + tone + warm, 82, 198)
                g = np.clip(134 + tone + warm * 0.45, 74, 182)
                b = np.clip(116 + tone - warm * 0.35, 64, 162)
                rgb[y0:y1, x0:x1, 0] = r
                rgb[y0:y1, x0:x1, 1] = g
                rgb[y0:y1, x0:x1, 2] = b
                bump[y0:y1, x0:x1] = rng.uniform(0.55, 0.92)
            x += bw
        y += rh
        row_idx += 1

    # Add multi-scale weathering, vertical water streaking, and moss/soot near bottom
    n1 = fbm_noise(size, size, 101, (4, 8, 16, 32, 64))
    n2 = fbm_noise(size, size, 202, (8, 32, 64, 128))
    streak = fbm_noise(size, size, 303, (2, 4, 8))
    streak = np.repeat(streak[:1, :], size, axis=0) * 0.45 + streak * 0.55

    # Vertical gradient: slightly darker & sootier at base
    yy = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None]
    ao_base = 0.78 + 0.22 * np.clip(yy * 2.2, 0.0, 1.0)  # y=0 is top in image

    rgb *= (0.82 + 0.36 * n1)[:, :, None]
    rgb *= (0.90 + 0.20 * n2)[:, :, None]
    rgb *= (0.88 + 0.20 * streak)[:, :, None]
    rgb *= ao_base[:, :, None]

    # Soften block edges slightly
    im_rgb = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB")
    im_bump = Image.fromarray(np.clip((bump * 0.7 + n2 * 0.3) * 255, 0, 255).astype(np.uint8), mode="L")
    im_bump = im_bump.filter(ImageFilter.GaussianBlur(radius=1.1))
    im_rgb.save(OUT_DIR / "galata_rubble_stone.png")
    im_bump.save(OUT_DIR / "galata_rubble_stone_bump.png")


def make_ashlar_limestone(size: int = 1024):
    """Upper tower finely dressed limestone blocks (slightly warmer/brighter than base)."""
    rng = np.random.default_rng(1453)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    bump = np.zeros((size, size), dtype=np.float32)

    rgb[:, :, :] = (128, 117, 102)
    bump[:, :] = 0.22

    rows = 24
    rh = size // rows
    for r_i in range(rows):
        y0 = r_i * rh
        y1 = size if r_i == rows - 1 else (r_i + 1) * rh
        cols = 12
        bw = size // cols
        off = (bw // 2) if (r_i % 2) else 0
        for c_i in range(-1, cols + 1):
            x0 = max(0, c_i * bw + off + 2)
            x1 = min(size, (c_i + 1) * bw + off - 2)
            if x1 <= x0:
                continue
            tone = rng.uniform(-14, 15)
            warm = rng.uniform(-5, 9)
            rgb[y0 + 2:y1 - 2, x0:x1, 0] = np.clip(168 + tone + warm, 105, 210)
            rgb[y0 + 2:y1 - 2, x0:x1, 1] = np.clip(152 + tone + warm * 0.4, 96, 195)
            rgb[y0 + 2:y1 - 2, x0:x1, 2] = np.clip(130 + tone - warm * 0.3, 82, 174)
            bump[y0 + 2:y1 - 2, x0:x1] = rng.uniform(0.65, 0.90)

    n = fbm_noise(size, size, 404, (4, 8, 16, 32, 64))
    rgb *= (0.85 + 0.30 * n)[:, :, None]

    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").save(OUT_DIR / "galata_ashlar_stone.png")
    Image.fromarray(np.clip((bump * 0.78 + n * 0.22) * 255, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=0.9)
    ).save(OUT_DIR / "galata_ashlar_stone_bump.png")


def make_lead_roof(size: int = 1024):
    """Weathered Ottoman/1967 lead-clad conical roof with standing seams."""
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    bump = np.full((size, size), 0.5, dtype=np.float32)

    # Muted blue-slate lead tone (calibrated for SC4 daylight)
    rgb[:, :, 0] = 92
    rgb[:, :, 1] = 96
    rgb[:, :, 2] = 102

    # Standing seams vertically (wrapped around cone circumference)
    seams = 32
    step = size // seams
    for s in range(seams):
        x = s * step
        rgb[:, x:x + 3, :] *= 0.62
        rgb[:, x + 3:x + 5, :] *= 1.15
        bump[:, x:x + 4] = 0.96
    # Horizontal overlap bands
    for h in range(0, size, 128):
        rgb[h:h + 3, :, :] *= 0.74
        bump[h:h + 3, :] = 0.85

    n1 = fbm_noise(size, size, 505, (4, 8, 16, 32))
    rgb *= (0.84 + 0.32 * n1)[:, :, None]
    # Subtle patina variation
    rgb[:, :, 1] *= (0.97 + 0.08 * n1)
    rgb[:, :, 2] *= (0.97 + 0.09 * n1)

    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").save(OUT_DIR / "galata_lead_roof.png")
    Image.fromarray(np.clip(bump * 255, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=0.8)
    ).save(OUT_DIR / "galata_lead_roof_bump.png")


def make_cobblestone_plaza(size: int = 1024):
    """Historic Beyoglu / Galata granite cobblestone plaza paving with subtle radial rings."""
    rng = np.random.default_rng(1967)
    rgb = np.full((size, size, 3), (88, 82, 76), dtype=np.float32)
    bump = np.full((size, size), 0.16, dtype=np.float32)

    cx = cy = size / 2.0
    yy, xx = np.mgrid[0:size, 0:size]
    dx = xx - cx
    dy = yy - cy
    r = np.sqrt(dx * dx + dy * dy)
    ang = np.arctan2(dy, dx)

    # Base warm-gray stone grid + radial band accent around tower
    ring_w = 18.0
    ring_idx = np.floor(r / ring_w).astype(np.int32)
    in_ring_gap = (r % ring_w) < 2.2
    seg_count = np.maximum(12, (2 * np.pi * np.maximum(ring_idx, 1) * ring_w / 22.0).astype(np.int32))
    theta = (ang + np.pi) / (2 * np.pi)
    seg_pos = theta * seg_count
    seg_idx = np.floor(seg_pos).astype(np.int32)
    in_seg_gap = (seg_pos % 1.0) < 0.09

    # Deterministic per-stone hash variation
    hval = ((ring_idx * 73856093) ^ (seg_idx * 19349663)) & 0xFF
    hnorm = hval.astype(np.float32) / 255.0 - 0.5

    # Alternating decorative light limestone ring every 4 rings
    is_accent = (ring_idx % 4 == 0) & (r > 180) & (r < 420)
    base_r = np.where(is_accent, 152.0, 128.0)
    base_g = np.where(is_accent, 141.0, 118.0)
    base_b = np.where(is_accent, 126.0, 108.0)

    is_stone = ~(in_ring_gap | in_seg_gap)
    rgb[:, :, 0] = np.where(is_stone, base_r + hnorm * 26.0, 76.0)
    rgb[:, :, 1] = np.where(is_stone, base_g + hnorm * 24.0, 71.0)
    rgb[:, :, 2] = np.where(is_stone, base_b + hnorm * 22.0, 66.0)
    bump[:, :] = np.where(is_stone, 0.72 + hnorm * 0.25, 0.16)

    n = fbm_noise(size, size, 606, (4, 8, 16, 32))
    rgb *= (0.86 + 0.26 * n)[:, :, None]

    # Soft vignette toward lot edge to blend naturally with SC4 sidewalk/roads
    edge = np.clip((size * 0.52 - np.maximum(np.abs(dx), np.abs(dy))) / 90.0, 0.0, 1.0)
    rgb = rgb * (0.90 + 0.10 * edge[:, :, None])

    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").save(OUT_DIR / "galata_plaza_cobble.png")
    Image.fromarray(np.clip(bump * 255, 0, 255).astype(np.uint8), mode="L").filter(
        ImageFilter.GaussianBlur(radius=0.8)
    ).save(OUT_DIR / "galata_plaza_cobble_bump.png")


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    make_rubble_stone()
    make_ashlar_limestone()
    make_lead_roof()
    make_cobblestone_plaza()
    print(f"Generated textures in {OUT_DIR}")


if __name__ == "__main__":
    main()
