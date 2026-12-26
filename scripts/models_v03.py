#!/usr/bin/env python3
"""V0.3 Blender architectural builders: Dolmabahçe Sarayı, Haydarpaşa Garı, Selimiye Camii,
Sazova Masal Şatosu, Çamlıca Kulesi."""
import math
import sys
from pathlib import Path
import argparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmark_engine import (
    add_box, add_cyl, add_dome, add_minaret, add_tree, run_landmark,
)
from landmark_specs import BY_SLUG


def build_dolmabahce(mats):
    # Waterfront terrace & formal Bosphorus garden
    add_box("quay", (0, 0, 0.6), (76.0, 44.0, 1.2), mats["marble"])
    add_box("garden_w", (-20.0, -14.0, 1.3), (24.0, 10.0, 0.3), mats["grass"])
    add_box("garden_e", (20.0, -14.0, 1.3), (24.0, 10.0, 0.3), mats["grass"])
    # Central ceremonial hall (Muayede Salonu) projecting neoclassical mass
    add_box("center_hall", (0, 4.0, 11.2), (24.0, 22.0, 20.0), mats["white"])
    add_box("center_attic", (0, 4.0, 22.2), (24.8, 22.8, 2.2), mats["cream"])
    add_cyl("center_drum", (0, 4.0, 24.8), 8.2, 8.0, 3.2, 24, mats["marble"])
    add_dome("center_dome", (0, 4.0, 26.4), 8.4, 8.4, 7.6, 28, 12, mats["lead"], ribs=16, rib_mat=mats["iron"])
    add_cyl("center_fin", (0, 4.0, 34.8), 0.25, 0.06, 2.2, 8, mats["gold"])
    # Symmetric east & west palace wings
    for sx in (-23.0, 23.0):
        add_box(f"wing_{sx}", (sx, 5.0, 7.6), (26.0, 17.0, 12.8), mats["white"])
        add_box(f"wing_roof_{sx}", (sx, 5.0, 14.5), (26.8, 17.8, 1.2), mats["lead"])
        # End pavilions
        px = sx + (-10.5 if sx < 0 else 10.5)
        add_box(f"pav_{sx}", (px, 4.0, 8.8), (8.2, 19.6, 15.2), mats["cream"])
        add_box(f"pav_roof_{sx}", (px, 4.0, 16.9), (8.8, 20.2, 1.4), mats["lead"])
    # Rhythmic neoclassical window colonnades
    for wx in range(-33, 34, 4):
        for wz in (5.0, 10.0):
            add_box(f"win_s_{wx}_{wz}", (wx, -3.6 if abs(wx) > 12 else -7.1, wz), (1.7, 0.4, 3.1), mats["glass"])
    # Waterfront wrought-iron balustrade
    add_box("rail_s", (0, -21.2, 1.9), (74.0, 0.5, 1.4), mats["iron"])
    for tx in (-28, -14, 14, 28):
        add_tree(f"t_{tx}", tx, -14.0, 1.4, 6.0, mats["wood"], mats["foliage"])


def build_haydarpasa(mats):
    # Stone platform
    add_box("plaza", (0, 0, 0.5), (60.0, 44.0, 1.0), mats["paving"])
    # Main neo-Renaissance sandstone terminal building
    add_box("main_body", (0, -4.0, 10.2), (52.0, 18.0, 18.4), mats["sandstone"])
    # Steep pitched slate roof
    add_cyl("main_roof", (0, -4.0, 22.8), 11.8, 2.2, 7.6, 4, mats["slate"], rot=(0, 0, math.pi / 4))
    add_box("ridge_roof", (0, -4.0, 22.6), (50.0, 11.0, 6.8), mats["slate"])
    # Side wings extending backward (U-shape)
    for sx in (-20.0, 20.0):
        add_box(f"wing_{sx}", (sx, 10.0, 9.0), (12.0, 16.0, 16.0), mats["sandstone"])
        add_box(f"wroof_{sx}", (sx, 10.0, 18.8), (12.6, 16.6, 4.2), mats["slate"])
    # Central clock pediment gable facing south (Bosphorus)
    add_box("gable", (0, -13.2, 17.5), (16.0, 2.4, 14.0), mats["cream"])
    add_cyl("gable_top", (0, -13.2, 26.8), 6.2, 0.6, 4.8, 4, mats["slate"], rot=(0, 0, math.pi / 4))
    add_cyl("clock_face", (0, -14.6, 20.8), 2.1, 2.1, 0.4, 20, mats["lamp"], rot=(math.pi / 2, 0, 0))
    # Two iconic corner circular turrets with tall conical slate roofs
    for sx in (-26.5, 26.5):
        add_cyl(f"tur_{sx}", (sx, -12.0, 12.2), 4.2, 4.0, 22.4, 20, mats["sandstone"])
        add_cyl(f"tband_{sx}", (sx, -12.0, 23.6), 4.5, 4.5, 0.8, 20, mats["cream"])
        add_cyl(f"tcap_{sx}", (sx, -12.0, 30.2), 4.6, 0.25, 12.6, 20, mats["slate"])
        add_cyl(f"tfin_{sx}", (sx, -12.0, 37.2), 0.16, 0.05, 1.8, 8, mats["gold"])
    # Arched windows across front facade
    for wx in range(-22, 23, 5):
        for wz in (6.0, 12.5):
            add_box(f"hwin_{wx}_{wz}", (wx, -13.15, wz), (2.2, 0.4, 3.8), mats["glass"])


def build_selimiye(mats):
    # Marble terrace & courtyard
    add_box("plaza", (0, 0, 0.4), (58.0, 58.0, 0.8), mats["marble"])
    # Prayer hall on north half (y = +8)
    add_box("hall", (0, 8.0, 10.5), (34.0, 32.0, 19.4), mats["limestone"])
    # Octagonal great drum with 8 heavy weight-turret flying buttresses
    add_cyl("oct_drum", (0, 8.0, 23.0), 13.8, 13.4, 6.2, 8, mats["cream"])
    for i in range(8):
        a = i * math.pi / 4
        add_cyl(f"btur_{i}", (math.cos(a) * 14.2, 8.0 + math.sin(a) * 14.2, 24.5), 1.65, 1.45, 11.0, 8, mats["limestone"])
        add_dome(f"bcap_{i}", (math.cos(a) * 14.2, 8.0 + math.sin(a) * 14.2, 30.0), 1.75, 1.75, 2.1, 10, 6, mats["lead"])
    # Monumental single great dome (Sinan's masterpiece!) with standing-seam ribs
    add_dome("great_dome", (0, 8.0, 26.0), 13.5, 13.5, 13.2, 36, 16, mats["lead"], ribs=24, rib_mat=mats["iron"])
    add_cyl("alem", (0, 8.0, 40.8), 0.34, 0.07, 3.2, 8, mats["gold"])
    # Domed courtyard (south half) — non-overlapping corners
    add_box("cw_w", (-15.5, -15.5, 4.4), (3.2, 17.0, 7.2), mats["limestone"])
    add_box("cw_e", (15.5, -15.5, 4.4), (3.2, 17.0, 7.2), mats["limestone"])
    add_box("cw_s", (0, -25.5, 4.4), (34.2, 3.2, 7.2), mats["limestone"])
    for cy in (-20.0, -15.0, -10.0):
        add_dome(f"cd_w_{cy}", (-15.5, cy, 8.15), 2.0, 2.0, 1.8, 12, 6, mats["lead"])
        add_dome(f"cd_e_{cy}", (15.5, cy, 8.15), 2.0, 2.0, 1.8, 12, 6, mats["lead"])
    for cx in (-15.5, -10.5, -5.2, 0.0, 5.2, 10.5, 15.5):
        add_dome(f"cd_s_{cx}", (cx, -25.5, 8.15), 2.0, 2.0, 1.8, 12, 6, mats["lead"])
    add_cyl("fount", (0, -16.5, 1.8), 2.8, 2.6, 2.0, 8, mats["marble"])
    # 4 towering fluted pencil minarets (3 şerefe balconies each — Edirne's signature silhouette!)
    for mx, my in ((-18.8, -8.5), (18.8, -8.5), (-18.8, 24.5), (18.8, 24.5)):
        add_minaret(f"m_{mx}_{my}", mx, my, 0.8, 70.0, 1.55, 3, mats["cream"], mats["lead"], mats["gold"], mats["lamp"])
    for wx in (-12, -6, 0, 6, 12):
        add_box(f"swin_{wx}", (wx, -8.1, 11.5), (2.2, 0.4, 4.2), mats["glass"])


def build_sazova(mats):
    # Park lawn & circular stone courtyard
    add_box("park", (0, 0, 0.3), (44.0, 44.0, 0.6), mats["grass"])
    add_cyl("court", (0, 0, 0.7), 19.0, 18.6, 0.5, 24, mats["plaza"])
    # Creamy white castle curtain wall & keep
    add_box("keep_base", (0, 1.0, 7.2), (24.0, 20.0, 12.8), mats["white"])
    add_box("upper_keep", (0, 2.0, 15.2), (14.0, 12.0, 7.6), mats["white"])
    # Central towering fairytale turret with sky-blue conical roof
    add_cyl("main_tow", (0, 2.5, 18.5), 3.4, 3.1, 15.0, 20, mats["white"])
    add_cyl("main_cone", (0, 2.5, 29.8), 4.0, 0.16, 9.2, 20, mats["castle_blue"])
    add_cyl("main_spire", (0, 2.5, 34.8), 0.16, 0.04, 1.8, 8, mats["gold"])
    # 6 whimsical corner & flank turrets of varied heights (turquoise-blue roofs!)
    for idx, (tx, ty, r, h, ch) in enumerate((
        (-11.5, -8.5, 3.1, 15.0, 8.2),
        (11.5, -8.5, 3.1, 16.5, 8.6),
        (-11.5, 10.5, 3.3, 19.0, 9.5),
        (11.5, 10.5, 2.9, 14.0, 7.4),
        (-6.2, -10.0, 2.1, 12.5, 6.6),
        (6.2, -10.0, 2.1, 12.5, 6.6),
    )):
        add_cyl(f"tur_{idx}", (tx, ty, 0.9 + h * 0.5), r, r * 0.92, h, 18, mats["white"])
        add_cyl(f"tcone_{idx}", (tx, ty, 0.9 + h + ch * 0.5), r * 1.24, 0.12, ch, 18, mats["castle_blue"])
        add_cyl(f"tfin_{idx}", (tx, ty, 0.9 + h + ch + 0.7), 0.12, 0.04, 1.4, 8, mats["gold"])
        add_box(f"twin_{idx}", (tx, ty - r * 0.9, 0.9 + h * 0.72), (0.95, 0.35, 1.7), mats["glass"])
    # Arched front gatehouse
    add_box("gate", (0, -9.8, 4.4), (6.4, 3.0, 7.2), mats["cream"])
    add_box("gate_arch", (0, -11.4, 3.0), (2.8, 0.5, 4.4), mats["dark_stone"])
    # Surrounding fairytale park trees
    for tx, ty in ((-18, -14), (18, -14), (-18, 14), (18, 14)):
        add_tree(f"t_{tx}_{ty}", tx, ty, 0.6, 6.4, mats["wood"], mats["foliage"])


def build_camlica(mats):
    # Landscaped podium base
    add_cyl("podium1", (0, 0, 2.0), 14.2, 12.4, 4.0, 28, mats["white"])
    add_cyl("podium2", (0, 0, 5.2), 9.6, 7.2, 2.6, 28, mats["cream"])
    # Sculpted tapering white concrete tulip-inspired core
    add_cyl("core_low", (0, 0, 32.0), 5.6, 3.4, 52.0, 28, mats["white"])
    add_cyl("core_mid", (0, 0, 72.0), 3.4, 4.2, 28.0, 28, mats["white"])
    # Twin curvilinear vertical side ribs (signature Çamlıca silhouette!)
    for sx in (-1, 1):
        add_box(f"rib_a_{sx}", (sx * 4.4, 0, 28.0), (1.8, 4.2, 46.0), mats["white"], rot=(0, sx * 0.08, 0))
        add_box(f"rib_b_{sx}", (sx * 3.8, 0, 68.0), (1.6, 3.6, 36.0), mats["white"], rot=(0, -sx * 0.06, 0))
    # Multi-level cantilevered glass observation & dining pods (flared tulip crown)
    add_cyl("pod1_b", (0, 0, 86.0), 4.0, 9.2, 4.6, 32, mats["white"])
    add_cyl("pod1_g", (0, 0, 90.0), 9.4, 9.8, 3.4, 32, mats["glass"])
    add_cyl("pod2_b", (0, 0, 93.0), 9.8, 10.6, 2.4, 32, mats["white"])
    add_cyl("pod2_g", (0, 0, 96.2), 10.6, 9.4, 4.0, 32, mats["glass"])
    add_cyl("pod3_g", (0, 0, 100.2), 8.8, 6.8, 3.8, 32, mats["glass"])
    add_cyl("pod_cap", (0, 0, 103.6), 7.2, 3.0, 3.2, 32, mats["white"])
    # Slender red-and-white antenna mast rising to ~147 m
    add_cyl("ant1", (0, 0, 114.0), 1.6, 0.95, 18.0, 16, mats["white"])
    add_cyl("ant2", (0, 0, 130.0), 0.90, 0.45, 14.0, 14, mats["red"])
    add_cyl("ant3", (0, 0, 141.5), 0.42, 0.14, 9.5, 12, mats["white"])
    add_cyl("beacon", (0, 0, 146.8), 0.36, 0.36, 0.9, 12, mats["lamp"])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, choices=[
        "dolmabahce_sarayi", "haydarpasa_gari", "selimiye_camii", "sazova_satosu", "camlica_kulesi"
    ])
    args = ap.parse_args(argv)
    builders = {
        "dolmabahce_sarayi": build_dolmabahce,
        "haydarpasa_gari": build_haydarpasa,
        "selimiye_camii": build_selimiye,
        "sazova_satosu": build_sazova,
        "camlica_kulesi": build_camlica,
    }
    run_landmark(BY_SLUG[args.slug], builders[args.slug], Path(__file__).resolve().parent.parent)
