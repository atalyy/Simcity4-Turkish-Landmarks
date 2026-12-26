#!/usr/bin/env python3
"""Generate high-resolution (1024x1024) Maxis-calibrated architectural diffuse + bump
textures for SC4 Turkish Landmarks V0.4 Visual Overhaul.
Eliminates flat white/blue plastic surfaces with real masonry, weathering, lead seams,
architectural concrete formwork, dark mullioned curtain-wall glass, and natural landscaping."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageFilter

TEX_DIR = Path(__file__).resolve().parent.parent / "assets" / "shared_textures"


def fbm(h: int, w: int, seed: int, octaves=(4, 8, 16, 32, 64)) -> np.ndarray:
    rng = np.random.default_rng(seed)
    acc = np.zeros((h, w), dtype=np.float32)
    amp = 1.0
    tot = 0.0
    for f in octaves:
        grid = rng.random((f, f), dtype=np.float32)
        im = Image.fromarray((grid * 255).astype(np.uint8), mode="L").resize((w, h), Image.Resampling.BICUBIC)
        acc += (np.asarray(im, dtype=np.float32) / 255.0) * amp
        tot += amp
        amp *= 0.52
    return acc / tot


def save_pair(name: str, rgb: np.ndarray, bump: np.ndarray, blur: float = 0.8):
    Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), mode="RGB").save(TEX_DIR / f"{name}.png")
    b = Image.fromarray(np.clip(bump * 255, 0, 255).astype(np.uint8), mode="L")
    if blur > 0:
        b = b.filter(ImageFilter.GaussianBlur(radius=blur))
    b.save(TEX_DIR / f"{name}_bump.png")


def make_ottoman_limestone(size: int = 1024):
    """Authentic Istanbul Kufeki cut limestone ashlar with warm beige/weathered variation,
    dark mortar joints, rain streaks, and base patina."""
    rng = np.random.default_rng(1616)
    rgb = np.full((size, size, 3), (96, 88, 76), dtype=np.float32)
    bump = np.full((size, size), 0.18, dtype=np.float32)

    rows = 22
    rh = size // rows
    for r in range(rows):
        y0 = r * rh
        y1 = size if r == rows - 1 else (r + 1) * rh
        cols = 10 if r % 3 != 0 else 12
        bw = size // cols
        off = (bw // 2) if (r % 2) else 0
        for c in range(-1, cols + 1):
            x0 = max(0, c * bw + off + 2)
            x1 = min(size, (c + 1) * bw + off - 2)
            if x1 <= x0:
                continue
            tone = rng.uniform(-16, 16)
            warm = rng.uniform(-6, 10)
            rgb[y0 + 2:y1 - 2, x0:x1, 0] = np.clip(164 + tone + warm, 108, 204)
            rgb[y0 + 2:y1 - 2, x0:x1, 1] = np.clip(150 + tone + warm * 0.45, 98, 188)
            rgb[y0 + 2:y1 - 2, x0:x1, 2] = np.clip(129 + tone - warm * 0.25, 82, 168)
            bump[y0 + 2:y1 - 2, x0:x1] = rng.uniform(0.62, 0.90)

    n1 = fbm(size, size, 11, (4, 8, 16, 32, 64))
    n2 = fbm(size, size, 22, (16, 64, 128))
    streak = fbm(size, size, 33, (2, 4, 8, 16))
    streak = np.repeat(streak[:1, :], size, axis=0) * 0.45 + streak * 0.55

    rgb *= (0.82 + 0.34 * n1)[:, :, None]
    rgb *= (0.91 + 0.18 * n2)[:, :, None]
    rgb *= (0.88 + 0.22 * streak)[:, :, None]
    save_pair("ottoman_limestone_ashlar", rgb, bump * 0.72 + n2 * 0.28, blur=0.9)


def make_ottoman_lead_dome(size: int = 1024):
    """Weathered Ottoman pewter-grey lead dome sheeting (NO bright cartoon blue!)."""
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    bump = np.full((size, size), 0.48, dtype=np.float32)

    # Authentic dusty charcoal-pewter with subtle cool patina
    rgb[:, :, 0] = 94
    rgb[:, :, 1] = 99
    rgb[:, :, 2] = 106

    seams = 36
    step = size // seams
    for s in range(seams):
        x = s * step
        rgb[:, x:x + 3, :] *= 0.60
        rgb[:, x + 3:x + 5, :] *= 1.16
        bump[:, x:x + 4] = 0.95
    for h in range(0, size, 96):
        rgb[h:h + 3, :, :] *= 0.76
        bump[h:h + 3, :] = 0.82

    n1 = fbm(size, size, 44, (4, 8, 16, 32, 64))
    n2 = fbm(size, size, 55, (16, 64, 128))
    rgb *= (0.80 + 0.38 * n1)[:, :, None]
    rgb *= (0.92 + 0.16 * n2)[:, :, None]
    save_pair("ottoman_lead_dome", rgb, bump * 0.75 + n2 * 0.25, blur=0.7)


def make_marble_courtyard(size: int = 1024):
    """Warm weathered Marmara marble courtyard stone with subtle dark bands."""
    rng = np.random.default_rng(1609)
    rgb = np.full((size, size, 3), (104, 98, 90), dtype=np.float32)
    bump = np.full((size, size), 0.20, dtype=np.float32)

    tiles = 16
    tw = size // tiles
    for r in range(tiles):
        for c in range(tiles):
            y0, y1 = r * tw + 2, (r + 1) * tw - 2
            x0, x1 = c * tw + 2, (c + 1) * tw - 2
            is_band = (r % 4 == 0) or (c % 4 == 0)
            tone = rng.uniform(-12, 12)
            base = (132, 125, 114) if is_band else (162, 154, 140)
            rgb[y0:y1, x0:x1, 0] = base[0] + tone
            rgb[y0:y1, x0:x1, 1] = base[1] + tone
            rgb[y0:y1, x0:x1, 2] = base[2] + tone * 0.9
            bump[y0:y1, x0:x1] = rng.uniform(0.68, 0.88)

    n = fbm(size, size, 66, (4, 8, 16, 32))
    rgb *= (0.86 + 0.28 * n)[:, :, None]
    save_pair("marble_courtyard", rgb, bump, blur=0.8)


def make_ankara_concrete(size: int = 1024):
    """Weathered architectural concrete panels for Atakule (warm buff-gray, formwork seams,
    tie holes, subtle rain streaks — zero flat plastic white!)."""
    rng = np.random.default_rng(1989)
    rgb = np.full((size, size, 3), (112, 108, 101), dtype=np.float32)
    bump = np.full((size, size), 0.22, dtype=np.float32)

    rows, cols = 16, 8
    rh, cw = size // rows, size // cols
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * rh + 2, (r + 1) * rh - 2
            x0, x1 = c * cw + 2, (c + 1) * cw - 2
            tone = rng.uniform(-10, 10)
            rgb[y0:y1, x0:x1, 0] = 166 + tone
            rgb[y0:y1, x0:x1, 1] = 160 + tone
            rgb[y0:y1, x0:x1, 2] = 150 + tone
            bump[y0:y1, x0:x1] = 0.72 + rng.uniform(-0.08, 0.08)
            # Subtle formwork tie-rod dimples
            for ty in (y0 + 12, y1 - 12):
                for tx in (x0 + 18, x1 - 18):
                    if 0 <= ty < size - 3 and 0 <= tx < size - 3:
                        rgb[ty:ty + 3, tx:tx + 3, :] *= 0.72
                        bump[ty:ty + 3, tx:tx + 3] = 0.30

    n1 = fbm(size, size, 77, (4, 8, 16, 32, 64))
    streak = fbm(size, size, 88, (2, 4, 8, 16))
    streak = np.repeat(streak[:1, :], size, axis=0) * 0.50 + streak * 0.50
    rgb *= (0.85 + 0.30 * n1)[:, :, None]
    rgb *= (0.90 + 0.18 * streak)[:, :, None]
    save_pair("ankara_concrete_panels", rgb, bump * 0.75 + n1 * 0.25, blur=0.8)


def make_curtain_wall_glass(size: int = 1024):
    """Dark architectural reflective curtain-wall glass with crisp aluminum mullions
    and interior floor/spandrel depth bands."""
    rng = np.random.default_rng(1990)
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    bump = np.full((size, size), 0.40, dtype=np.float32)

    # Dark bronze-blue architectural glass base
    rgb[:, :, 0] = 44
    rgb[:, :, 1] = 56
    rgb[:, :, 2] = 68

    # Subtle interior horizontal floor/blind variation
    rows, cols = 8, 24
    rh, cw = size // rows, size // cols
    for r in range(rows):
        y0, y1 = r * rh, (r + 1) * rh
        # Dark spandrel band at bottom of each floor
        rgb[y1 - rh // 4:y1, :, :] = (32, 38, 44)
        for c in range(cols):
            x0, x1 = c * cw, (c + 1) * cw
            v = rng.uniform(-9, 14)
            rgb[y0 + 4:y1 - rh // 4, x0 + 3:x1 - 3, 0] = np.clip(48 + v, 24, 90)
            rgb[y0 + 4:y1 - rh // 4, x0 + 3:x1 - 3, 1] = np.clip(62 + v, 32, 108)
            rgb[y0 + 4:y1 - rh // 4, x0 + 3:x1 - 3, 2] = np.clip(74 + v, 40, 122)
        # Horizontal transom
        rgb[y0:y0 + 4, :, :] = (76, 80, 84)
        bump[y0:y0 + 4, :] = 0.90
    for c in range(cols):
        x0 = c * cw
        rgb[:, x0:x0 + 4, :] = (82, 86, 90)
        bump[:, x0:x0 + 4] = 0.92

    n = fbm(size, size, 99, (4, 8, 16))
    rgb *= (0.88 + 0.24 * n)[:, :, None]
    save_pair("curtain_wall_glass", rgb, bump, blur=0.5)


def make_granite_plaza(size: int = 1024):
    """Warm Ankara/Istanbul granite & andesite plaza pavers."""
    rng = np.random.default_rng(2026)
    rgb = np.full((size, size, 3), (86, 81, 75), dtype=np.float32)
    bump = np.full((size, size), 0.18, dtype=np.float32)

    rows, cols = 32, 32
    rh, cw = size // rows, size // cols
    for r in range(rows):
        for c in range(cols):
            y0, y1 = r * rh + 2, (r + 1) * rh - 2
            x0, x1 = c * cw + 2, (c + 1) * cw - 2
            is_border = (r % 8 == 0) or (c % 8 == 0)
            tone = rng.uniform(-14, 14)
            base = (114, 106, 98) if is_border else (138, 130, 120)
            rgb[y0:y1, x0:x1, 0] = base[0] + tone
            rgb[y0:y1, x0:x1, 1] = base[1] + tone * 0.95
            rgb[y0:y1, x0:x1, 2] = base[2] + tone * 0.90
            bump[y0:y1, x0:x1] = rng.uniform(0.60, 0.88)

    n = fbm(size, size, 123, (4, 8, 16, 32))
    rgb *= (0.86 + 0.28 * n)[:, :, None]
    save_pair("granite_plaza_pavers", rgb, bump, blur=0.7)


def make_park_lawn(size: int = 1024):
    """Natural mottled SimCity 4 terrain-calibrated grass lawn (NOT flat green!)."""
    n1 = fbm(size, size, 234, (4, 8, 16, 32, 64))
    n2 = fbm(size, size, 345, (16, 32, 64, 128))
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    # Calibrated to Maxis SC4 warm olive-meadow grass
    rgb[:, :, 0] = 74 + 34 * n1 + 16 * n2
    rgb[:, :, 1] = 94 + 38 * n1 + 18 * n2
    rgb[:, :, 2] = 56 + 22 * n1 + 12 * n2
    save_pair("park_lawn_natural", rgb, n2, blur=0.6)


def main():
    TEX_DIR.mkdir(parents=True, exist_ok=True)
    make_ottoman_limestone()
    make_ottoman_lead_dome()
    make_marble_courtyard()
    make_ankara_concrete()
    make_curtain_wall_glass()
    make_granite_plaza()
    make_park_lawn()
    print(f"[OK] Generated 7 high-res diffuse+bump texture pairs in {TEX_DIR}")


if __name__ == "__main__":
    main()
