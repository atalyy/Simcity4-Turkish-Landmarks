#!/usr/bin/env python3
"""V0.1 Blender architectural builders: Kız Kulesi & Anıtkabir."""
import math
import sys
from pathlib import Path
import argparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmark_engine import (
    add_box, add_cyl, add_dome, add_tree, add_turkish_flag, run_landmark,
)
from landmark_specs import BY_SLUG


def build_kiz_kulesi(mats):
    # Bosphorus water ring base + rocky islet + octagonal stone sea wall
    add_cyl("water_base", (0, 0, 0.2), 15.2, 15.0, 0.4, 32, mats["water"])
    add_cyl("rock_shelf", (0, 0, 0.9), 12.8, 11.2, 1.4, 16, mats["dark_stone"])
    add_cyl("seawall", (0, 0, 2.3), 10.6, 10.2, 2.0, 8, mats["warm_stone"])
    # Parapet battlements around octagonal wall
    for i in range(8):
        a = i * math.pi / 4 + math.pi / 8
        add_box(f"wall_cap_{i}", (math.cos(a) * 9.8, math.sin(a) * 9.8, 3.6), (7.6, 0.9, 0.9), mats["limestone"], rot=(0, 0, a + math.pi / 2))
    # Wooden pier / landing dock on south side
    add_box("pier_deck", (0, -12.6, 1.6), (4.2, 5.2, 0.45), mats["wood"])
    for px in (-1.7, 1.7):
        for py in (-14.8, -12.8, -10.8):
            add_cyl(f"piling_{px}_{py}", (px, py, 0.9), 0.22, 0.20, 1.6, 8, mats["wood"])
    # Pier bollards & warm lamps
    for px in (-1.8, 1.8):
        add_cyl(f"lamp_p_{px}", (px, -14.8, 2.9), 0.10, 0.08, 2.2, 8, mats["iron"])
        add_cyl(f"lamp_g_{px}", (px, -14.8, 4.1), 0.22, 0.22, 0.35, 10, mats["lamp"])
    # Main square stone bastion house
    add_box("bastion", (0, 0.5, 5.4), (10.4, 9.2, 4.2), mats["cream"])
    add_box("bastion_cornice", (0, 0.5, 7.6), (11.0, 9.8, 0.45), mats["limestone"])
    # Side wings
    for sx in (-6.2, 6.2):
        add_box(f"wing_{sx}", (sx, 0.2, 4.7), (3.4, 7.0, 2.8), mats["limestone"])
        add_box(f"wing_roof_{sx}", (sx, 0.2, 6.2), (3.7, 7.3, 0.35), mats["terracotta"])
    # Windows on bastion
    for side_y, ang in ((-4.15, 0), (5.15, 0)):
        for wx in (-3.2, -1.1, 1.1, 3.2):
            add_box(f"bwin_{side_y}_{wx}", (wx, side_y, 5.6), (1.05, 0.25, 1.65), mats["glass"])
    # Cylindrical tapered white/cream tower shaft
    add_cyl("tower_lower", (0, 0.2, 11.2), 3.4, 3.05, 7.2, 24, mats["white"])
    add_cyl("tower_band1", (0, 0.2, 14.9), 3.45, 3.45, 0.45, 24, mats["limestone"])
    # Upper arched watch gallery + glass windows
    add_cyl("watch_core", (0, 0.2, 16.6), 2.75, 2.70, 3.0, 24, mats["cream"])
    for i in range(8):
        a = i * math.pi / 4
        add_box(f"tw_win_{i}", (math.cos(a) * 2.72, 0.2 + math.sin(a) * 2.72, 16.7), (0.95, 0.25, 1.75), mats["glass"], rot=(0, 0, a + math.pi / 2))
    # Balcony cornice & iron rail
    add_cyl("balcony", (0, 0.2, 15.1), 3.85, 3.85, 0.32, 24, mats["limestone"])
    add_cyl("balcony_rail", (0, 0.2, 15.65), 3.80, 3.80, 0.72, 24, mats["iron"])
    # Upper lantern room
    add_cyl("lantern_ring", (0, 0.2, 18.2), 3.15, 3.15, 0.4, 24, mats["limestone"])
    add_cyl("lantern_glass", (0, 0.2, 19.6), 1.9, 1.85, 2.4, 20, mats["lamp"])
    # Copper/lead dome & gilded finial
    add_dome("dome", (0, 0.2, 20.8), 2.35, 2.35, 2.6, 24, 12, mats["lead"])
    add_cyl("finial_shaft", (0, 0.2, 24.4), 0.14, 0.05, 2.2, 8, mats["gold"])
    add_dome("finial_orb", (0, 0.2, 23.6), 0.36, 0.36, 0.36, 12, 8, mats["gold"])
    # Accent garden trees on terrace
    add_tree("t1", -7.2, -5.0, 3.3, 4.2, mats["wood"], mats["foliage"])
    add_tree("t2", 7.2, -5.0, 3.3, 3.8, mats["wood"], mats["foliage"])


def build_anitkabir(mats):
    # Full ceremonial complex: 78m x 62m
    # Ground terrace & landscaped edges
    add_box("terrace_base", (0, 0, 0.4), (76.0, 60.0, 0.8), mats["grass"])
    # Ceremonial Plaza (Tören Meydanı) — wide travertine paved square
    add_box("plaza", (-8.0, 0, 1.0), (46.0, 42.0, 0.5), mats["plaza"])
    # Subtle geometric plaza border bands
    add_box("plaza_band_n", (-8.0, 20.2, 1.28), (45.0, 1.2, 0.1), mats["ochre"])
    add_box("plaza_band_s", (-8.0, -20.2, 1.28), (45.0, 1.2, 0.1), mats["ochre"])
    # Road of Lions (Aslanlı Yol) leading from east edge (+34) into plaza (+15)
    add_box("lions_road", (24.5, -10.0, 1.15), (24.0, 11.0, 0.6), mats["paving"])
    for i in range(6):
        lx = 16.0 + i * 3.5
        for side_y in (-14.2, -5.8):
            add_box(f"lion_ped_{i}_{side_y}", (lx, side_y, 1.85), (1.4, 0.9, 0.9), mats["limestone"])
            add_box(f"lion_bdy_{i}_{side_y}", (lx, side_y, 2.55), (1.1, 0.6, 0.55), mats["warm_stone"])
    # Arcade colonnades around the Ceremonial Plaza (north, south, east)
    for cx in range(-26, 13, 4):
        add_box(f"col_n_{cx}", (cx, 18.8, 4.1), (0.85, 0.85, 5.6), mats["limestone"])
        add_box(f"col_s_{cx}", (cx, -18.8, 4.1), (0.85, 0.85, 5.6), mats["limestone"])
    add_box("arcade_n_roof", (-7.0, 18.8, 7.2), (41.0, 4.2, 1.2), mats["cream"])
    add_box("arcade_s_roof", (-7.0, -18.8, 7.2), (41.0, 4.2, 1.2), mats["cream"])
    # Corner symbolic towers (4 square stone towers with pyramidal caps)
    for tx, ty in ((12.5, 18.8), (12.5, -18.8), (34.0, -15.5), (34.0, -4.5)):
        add_box(f"ctow_{tx}_{ty}", (tx, ty, 5.6), (5.2, 5.2, 9.6), mats["limestone"])
        add_cyl(f"ccap_{tx}_{ty}", (tx, ty, 11.1), 3.6, 0.4, 1.5, 4, mats["ochre"], rot=(0, 0, math.pi / 4))
    # Grand staircase rising west toward the Mausoleum (Hall of Honor / Şeref Holü)
    for step in range(5):
        add_box(f"stair_{step}", (-21.0 - step * 1.1, 0, 1.3 + step * 0.65), (1.4, 24.0, 0.7), mats["marble"])
    # Mausoleum podium
    add_box("maus_podium", (-30.5, 0, 2.7), (15.0, 32.0, 3.8), mats["limestone"])
    # Hall of Honor inner stone cella
    add_box("cella", (-31.0, 0, 10.6), (11.2, 22.0, 12.2), mats["warm_stone"])
    # Bronze/golden entrance portal facing east onto the plaza
    add_box("portal", (-25.2, 0, 9.0), (0.6, 5.4, 8.6), mats["gold"])
    add_box("portal_glow", (-25.0, 0, 8.2), (0.4, 3.6, 6.2), mats["lamp"])
    # Monumental rectangular limestone colonnade (peristyle)
    for cy in range(-14, 15, 4):
        add_box(f"pcol_e_{cy}", (-24.2, cy, 10.5), (1.25, 1.25, 12.0), mats["cream"])
        add_box(f"pcol_w_{cy}", (-36.8, cy, 10.5), (1.25, 1.25, 12.0), mats["cream"])
    for cx in (-34.0, -30.5, -27.0):
        add_box(f"pcol_n_{cx}", (cx, 14.0, 10.5), (1.25, 1.25, 12.0), mats["cream"])
        add_box(f"pcol_s_{cx}", (cx, -14.0, 10.5), (1.25, 1.25, 12.0), mats["cream"])
    # Heavy flat classical entablature & roofline frieze
    add_box("entablature", (-30.5, 0, 17.6), (15.2, 31.0, 2.4), mats["cream"])
    add_box("roof_slab", (-30.5, 0, 19.1), (13.8, 29.6, 0.8), mats["ochre"])
    # Tall Turkish flagpole with real crescent & 5-pointed star in Ceremonial Plaza
    add_turkish_flag("flag", 6.5, 0.0, 1.25, 21.6, 5.4, 3.4, mats["white"], mats["flag_red"], mats["white"], mats["gold"])
    # Peace Park cypress trees framing outer edges
    for ty in (-25.0, -21.0, 21.0, 25.0):
        for tx in (-26.0, -14.0, -2.0, 10.0, 22.0):
            add_tree(f"cyp_{tx}_{ty}", tx, ty, 0.8, 7.0, mats["wood"], mats["foliage"])


def build_anitkabir_kompakt(mats):
    """Compact 3x3 (46m x 46m) Anıtkabir option focusing on the Mausoleum, stairs,
    Ceremonial Plaza, and Turkish flagpole for tighter urban layouts."""
    add_box("terrace_base", (0, 0, 0.4), (44.0, 44.0, 0.8), mats["grass"])
    add_box("plaza", (3.5, 0, 1.0), (26.0, 32.0, 0.5), mats["plaza"])
    add_box("plaza_band_n", (3.5, 15.2, 1.28), (25.0, 1.0, 0.1), mats["ochre"])
    add_box("plaza_band_s", (3.5, -15.2, 1.28), (25.0, 1.0, 0.1), mats["ochre"])
    # Side colonnade edges
    for cx in (-6, -2, 2, 6, 10, 14):
        add_box(f"col_n_{cx}", (cx, 15.0, 3.8), (0.75, 0.75, 5.0), mats["limestone"])
        add_box(f"col_s_{cx}", (cx, -15.0, 3.8), (0.75, 0.75, 5.0), mats["limestone"])
    add_box("arcade_n_roof", (4.0, 15.0, 6.6), (24.0, 3.4, 1.0), mats["cream"])
    add_box("arcade_s_roof", (4.0, -15.0, 6.6), (24.0, 3.4, 1.0), mats["cream"])
    # Entrance symbolic twin towers on east side
    for ty in (-15.0, 15.0):
        add_box(f"ctow_{ty}", (16.5, ty, 5.2), (4.4, 4.4, 8.8), mats["limestone"])
        add_cyl(f"ccap_{ty}", (16.5, ty, 10.2), 3.0, 0.35, 1.3, 4, mats["ochre"], rot=(0, 0, math.pi / 4))
    # Grand staircase rising west to Mausoleum
    for step in range(5):
        add_box(f"stair_{step}", (-5.5 - step * 1.0, 0, 1.3 + step * 0.62), (1.3, 20.0, 0.68), mats["marble"])
    # Mausoleum podium & Hall of Honor
    add_box("maus_podium", (-14.5, 0, 2.6), (13.6, 28.0, 3.6), mats["limestone"])
    add_box("cella", (-15.0, 0, 10.2), (10.0, 19.6, 11.6), mats["warm_stone"])
    add_box("portal", (-9.8, 0, 8.6), (0.6, 4.8, 8.0), mats["gold"])
    add_box("portal_glow", (-9.6, 0, 7.9), (0.4, 3.2, 5.8), mats["lamp"])
    for cy in range(-12, 13, 4):
        add_box(f"pcol_e_{cy}", (-9.0, cy, 10.2), (1.15, 1.15, 11.4), mats["cream"])
        add_box(f"pcol_w_{cy}", (-20.0, cy, 10.2), (1.15, 1.15, 11.4), mats["cream"])
    for cx in (-17.5, -14.5, -11.5):
        add_box(f"pcol_n_{cx}", (cx, 12.2, 10.2), (1.15, 1.15, 11.4), mats["cream"])
        add_box(f"pcol_s_{cx}", (cx, -12.2, 10.2), (1.15, 1.15, 11.4), mats["cream"])
    add_box("entablature", (-14.5, 0, 16.9), (14.0, 27.6, 2.2), mats["cream"])
    add_box("roof_slab", (-14.5, 0, 18.3), (12.8, 26.2, 0.7), mats["ochre"])
    # Turkish flagpole
    add_turkish_flag("flag", 11.0, 0.0, 1.25, 19.5, 4.8, 3.0, mats["white"], mats["flag_red"], mats["white"], mats["gold"])
    for ty in (-19.5, 19.5):
        for tx in (-16.0, -6.0, 4.0, 14.0):
            add_tree(f"cyp_{tx}_{ty}", tx, ty, 0.8, 6.4, mats["wood"], mats["foliage"])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, choices=["kiz_kulesi", "kiz_kulesi_kara", "anitkabir", "anitkabir_kompakt"])
    args = ap.parse_args(argv)
    builders = {
        "kiz_kulesi": build_kiz_kulesi,
        "kiz_kulesi_kara": build_kiz_kulesi,
        "anitkabir": build_anitkabir,
        "anitkabir_kompakt": build_anitkabir_kompakt,
    }
    run_landmark(BY_SLUG[args.slug], builders[args.slug], Path(__file__).resolve().parent.parent)
