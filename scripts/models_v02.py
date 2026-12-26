#!/usr/bin/env python3
"""V0.2 Blender architectural builders: Ayasofya, Sultanahmet Camii, İzmir Saat Kulesi, Atakule."""
import math
import sys
from pathlib import Path
import argparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from landmark_engine import (
    add_box, add_cyl, add_dome, add_minaret, add_tree, run_landmark,
)
from landmark_specs import BY_SLUG


def build_ayasofya(mats):
    # Marble courtyard plaza
    add_box("plaza", (0, 0, 0.4), (58.0, 58.0, 0.8), mats["plaza"])
    # Main monumental ochre-terracotta basilica body
    add_box("nave_base", (0, 0, 9.5), (36.0, 42.0, 17.4), mats["ochre"])
    # Heavy outer buttress piers
    for bx in (-19.2, 19.2):
        for by in (-12.0, 0.0, 12.0):
            add_box(f"butt_{bx}_{by}", (bx, by, 10.5), (4.6, 5.4, 19.4), mats["sandstone"])
    # Upper gallery box & clerestory
    add_box("upper_nave", (0, 0, 21.5), (26.0, 30.0, 7.6), mats["cream"])
    # Arched clerestory windows (glow at night)
    for sx in (-13.2, 13.2):
        for wy in (-9.0, -4.5, 0.0, 4.5, 9.0):
            add_box(f"win_{sx}_{wy}", (sx, wy, 21.8), (0.5, 2.2, 3.6), mats["glass"])
    # Two grand semi-domes along N/S axis + exedrae
    for sy in (-14.5, 14.5):
        add_dome(f"semi_{sy}", (0, sy, 23.8), 11.2, 11.2, 9.5, 28, 12, mats["lead"])
        add_dome(f"exe1_{sy}", (-7.0, sy * 1.32, 18.0), 4.8, 4.8, 4.6, 18, 10, mats["lead"])
        add_dome(f"exe2_{sy}", (7.0, sy * 1.32, 18.0), 4.8, 4.8, 4.6, 18, 10, mats["lead"])
    # Drum with 40-window ring illusion
    add_cyl("drum", (0, 0, 27.6), 13.4, 13.2, 4.6, 36, mats["terracotta"])
    for i in range(20):
        a = i * math.pi / 10
        add_box(f"dwin_{i}", (math.cos(a) * 13.25, math.sin(a) * 13.25, 27.6), (1.1, 0.4, 2.2), mats["glass"], rot=(0, 0, a + math.pi / 2))
    # Iconic flattened Great Dome with standing-seam ribs + finial
    add_dome("great_dome", (0, 0, 29.8), 13.3, 13.3, 10.6, 36, 16, mats["lead"], ribs=24, rib_mat=mats["iron"])
    add_cyl("alem", (0, 0, 41.8), 0.35, 0.08, 3.2, 8, mats["gold"])
    # 4 corner Ottoman minarets (differing thicknesses/heights authentically)
    add_minaret("m1", -21.5, -21.5, 0.8, 52.0, 1.85, 1, mats["terracotta"], mats["lead"], mats["gold"], mats["lamp"])
    add_minaret("m2", 21.5, -21.5, 0.8, 54.0, 1.95, 1, mats["cream"], mats["lead"], mats["gold"], mats["lamp"])
    add_minaret("m3", -21.5, 21.5, 0.8, 55.0, 2.05, 1, mats["limestone"], mats["lead"], mats["gold"], mats["lamp"])
    add_minaret("m4", 21.5, 21.5, 0.8, 53.0, 1.90, 1, mats["sandstone"], mats["lead"], mats["gold"], mats["lamp"])
    # Garden trees framing courtyard
    for tx, ty in ((-25, -8), (-25, 8), (25, -8), (25, 8)):
        add_tree(f"t_{tx}_{ty}", tx, ty, 0.8, 7.2, mats["wood"], mats["foliage"])


def build_sultanahmet(mats):
    # Marble courtyard plaza
    add_box("plaza", (0, 0, 0.4), (58.0, 58.0, 0.8), mats["marble"])
    # Prayer hall (north-center y = +9)
    add_box("hall", (0, 8.5, 9.0), (34.0, 32.0, 16.4), mats["limestone"])
    # 4 cascading semi-domes around central dome
    for dx, dy in ((0, -10.5), (0, 10.5), (-10.5, 0), (10.5, 0)):
        add_dome(f"semi_{dx}_{dy}", (dx, 8.5 + dy, 19.5), 8.8, 8.8, 8.0, 24, 12, mats["blue_lead"])
    # 4 smaller corner domes
    for dx in (-11.5, 11.5):
        for dy in (-11.5, 11.5):
            add_dome(f"cdome_{dx}_{dy}", (dx, 8.5 + dy, 17.5), 5.0, 5.0, 4.8, 18, 10, mats["blue_lead"])
    # Central drum + monumental blue-grey lead dome with ribs
    add_cyl("drum", (0, 8.5, 25.0), 10.4, 10.2, 4.4, 32, mats["marble"])
    for i in range(16):
        a = i * math.pi / 8
        add_box(f"mdwin_{i}", (math.cos(a) * 10.3, 8.5 + math.sin(a) * 10.3, 25.0), (1.0, 0.35, 2.0), mats["glass"], rot=(0, 0, a + math.pi / 2))
    add_dome("main_dome", (0, 8.5, 27.2), 10.5, 10.5, 10.2, 32, 16, mats["blue_lead"], ribs=24, rib_mat=mats["iron"])
    add_cyl("alem", (0, 8.5, 38.8), 0.30, 0.06, 3.0, 8, mats["gold"])
    # Arcade windows
    for wx in (-12, -6, 0, 6, 12):
        add_box(f"win_s_{wx}", (wx, -7.6, 10.5), (2.2, 0.4, 4.0), mats["glass"])
        add_box(f"win_n_{wx}", (wx, 24.6, 10.5), (2.2, 0.4, 4.0), mats["glass"])
    # Domed courtyard (south half y = -16) — non-overlapping corners (fixes black z-fighting!)
    add_box("cw_w", (-15.5, -15.5, 4.5), (3.4, 17.0, 7.4), mats["limestone"])
    add_box("cw_e", (15.5, -15.5, 4.5), (3.4, 17.0, 7.4), mats["limestone"])
    add_box("cw_s", (0, -25.5, 4.5), (34.4, 3.4, 7.4), mats["limestone"])
    for cy in (-20.0, -15.0, -10.0):
        add_dome(f"cwd_w_{cy}", (-15.5, cy, 8.25), 2.0, 2.0, 1.75, 12, 6, mats["blue_lead"])
        add_dome(f"cwd_e_{cy}", (15.5, cy, 8.25), 2.0, 2.0, 1.75, 12, 6, mats["blue_lead"])
    for cx in (-15.5, -10.5, -5.2, 0.0, 5.2, 10.5, 15.5):
        add_dome(f"cwd_s_{cx}", (cx, -25.5, 8.25), 2.0, 2.0, 1.75, 12, 6, mats["blue_lead"])
    # Şadırvan ablution fountain
    add_cyl("fount_base", (0, -16.5, 1.8), 3.0, 2.8, 2.0, 8, mats["marble"])
    add_dome("fount_dome", (0, -16.5, 4.2), 2.6, 2.6, 2.0, 12, 8, mats["blue_lead"])
    # 6 iconic Ottoman minarets (4 tall with 3 balconies, 2 shorter with 2 balconies)
    add_minaret("m1", -19.5, -7.5, 0.8, 60.0, 1.55, 3, mats["cream"], mats["blue_lead"], mats["gold"], mats["lamp"])
    add_minaret("m2", 19.5, -7.5, 0.8, 60.0, 1.55, 3, mats["cream"], mats["blue_lead"], mats["gold"], mats["lamp"])
    add_minaret("m3", -19.5, 25.0, 0.8, 60.0, 1.55, 3, mats["cream"], mats["blue_lead"], mats["gold"], mats["lamp"])
    add_minaret("m4", 19.5, 25.0, 0.8, 60.0, 1.55, 3, mats["cream"], mats["blue_lead"], mats["gold"], mats["lamp"])
    add_minaret("m5", -19.5, -26.5, 0.8, 46.0, 1.35, 2, mats["cream"], mats["blue_lead"], mats["gold"], mats["lamp"])
    add_minaret("m6", 19.5, -26.5, 0.8, 46.0, 1.35, 2, mats["cream"], mats["blue_lead"], mats["gold"], mats["lamp"])


def build_izmir_saat_kulesi(mats):
    # Konak square octagonal marble platform
    add_cyl("plaza", (0, 0, 0.4), 6.6, 6.2, 0.8, 8, mats["marble"])
    add_cyl("step1", (0, 0, 1.2), 5.0, 4.7, 0.9, 8, mats["limestone"])
    add_cyl("step2", (0, 0, 2.1), 4.0, 3.8, 0.9, 8, mats["marble"])
    # 4 corner Moorish fountain pavilions with columns & domed canopies
    for i in range(4):
        a = i * math.pi / 2 + math.pi / 4
        fx, fy = math.cos(a) * 3.85, math.sin(a) * 3.85
        add_cyl(f"fbasin_{i}", (fx, fy, 1.65), 1.15, 1.05, 1.0, 8, mats["marble"])
        add_cyl(f"fwater_{i}", (fx, fy, 2.2), 0.85, 0.85, 0.14, 8, mats["water"])
        # 4 slender Moorish columns supporting each fountain canopy
        for c_i in range(4):
            ca = c_i * math.pi / 2
            add_cyl(f"fcol_{i}_{c_i}", (fx + math.cos(ca) * 0.72, fy + math.sin(ca) * 0.72, 3.1), 0.11, 0.09, 1.8, 8, mats["cream"])
        add_dome(f"fcap_{i}", (fx, fy, 4.0), 0.96, 0.96, 0.72, 12, 6, mats["copper"])
    # Lower Moorish arch pavilion with recessed niches & molding bands
    add_cyl("base_pav", (0, 0, 4.8), 2.85, 2.55, 4.6, 8, mats["warm_stone"])
    add_cyl("base_cornice", (0, 0, 7.25), 2.95, 2.65, 0.45, 8, mats["marble"])
    # Slender octagonal tower shaft with decorative vertical corner pilasters & stringcourses
    add_cyl("shaft", (0, 0, 12.2), 1.92, 1.68, 10.6, 8, mats["cream"])
    for sz in (9.5, 12.5, 15.5):
        add_cyl(f"sband_{sz}", (0, 0, sz), 2.02, 2.02, 0.28, 8, mats["limestone"])
    for i in range(4):
        a = i * math.pi / 2
        add_box(f"arch_win_{i}", (math.cos(a) * 1.82, math.sin(a) * 1.82, 12.4), (0.68, 0.28, 2.8), mats["glass"], rot=(0, 0, a + math.pi / 2))
    # Clock gallery with 4 glowing circular clock faces, bronze rims & dark hands
    add_cyl("clock_box", (0, 0, 19.0), 2.05, 2.05, 3.2, 8, mats["limestone"])
    for idx, a in enumerate((0, math.pi / 2, math.pi, 3 * math.pi / 2)):
        cx, cy = math.cos(a) * 2.04, math.sin(a) * 2.04
        add_cyl(f"clock_rim_{idx}", (cx, cy, 19.1), 0.94, 0.94, 0.18, 18, mats["gold"], rot=(0, math.pi / 2, a))
        add_cyl(f"clock_{idx}", (math.cos(a) * 2.12, math.sin(a) * 2.12, 19.1), 0.78, 0.78, 0.14, 18, mats["lamp"], rot=(0, math.pi / 2, a))
        # Clock hands
        add_box(f"ch1_{idx}", (math.cos(a) * 2.21, math.sin(a) * 2.21, 19.3), (0.08, 0.10, 0.55), mats["iron"], rot=(0, 0, a))
        add_box(f"ch2_{idx}", (math.cos(a) * 2.21, math.sin(a) * 2.21, 19.1), (0.08, 0.45, 0.10), mats["iron"], rot=(0, 0, a))
    # Crown balcony, Moorish arcade & ribbed lead dome finial
    add_cyl("crown_bal", (0, 0, 20.9), 2.42, 2.42, 0.45, 8, mats["marble"])
    add_cyl("top_pav", (0, 0, 22.3), 1.48, 1.38, 2.4, 8, mats["cream"])
    add_dome("top_dome", (0, 0, 23.5), 1.55, 1.55, 1.85, 16, 8, mats["lead"], ribs=8, rib_mat=mats["iron"])
    add_cyl("finial", (0, 0, 25.9), 0.10, 0.03, 1.8, 8, mats["gold"])


def build_atakule(mats):
    # Modern stepped podium base
    add_cyl("podium1", (0, 0, 2.2), 14.0, 13.5, 4.4, 24, mats["cream"])
    add_cyl("podium2", (0, 0, 5.4), 10.8, 10.2, 2.2, 24, mats["white"])
    add_cyl("podium_gl", (0, 0, 2.4), 14.1, 14.1, 1.4, 24, mats["glass"])
    # Sleek tapered white concrete shaft
    add_cyl("shaft", (0, 0, 50.0), 4.6, 3.2, 88.0, 28, mats["white"])
    # Ribbed vertical elevator accent strips
    for i in range(3):
        a = i * 2 * math.pi / 3
        add_box(f"rib_{i}", (math.cos(a) * 3.85, math.sin(a) * 3.85, 48.0), (0.85, 0.9, 86.0), mats["dark_stone"], rot=(0, 0, a))
    # Iconic cantilevered observation pod & revolving restaurant crown
    add_cyl("pod_under", (0, 0, 93.5), 3.4, 10.8, 4.8, 32, mats["white"])
    add_cyl("pod_glass1", (0, 0, 97.4), 11.1, 11.4, 3.2, 32, mats["glass"])
    add_cyl("pod_ring", (0, 0, 99.6), 11.7, 11.7, 1.2, 32, mats["white"])
    add_cyl("pod_glass2", (0, 0, 101.4), 10.6, 10.2, 2.5, 32, mats["glass"])
    add_cyl("pod_top", (0, 0, 103.4), 10.4, 6.2, 1.8, 32, mats["white"])
    # Tall tapering red-and-white communications mast
    add_cyl("mast1", (0, 0, 109.0), 1.4, 0.75, 9.5, 16, mats["white"])
    add_cyl("mast2", (0, 0, 118.0), 0.70, 0.18, 9.5, 12, mats["red"])
    add_cyl("beacon", (0, 0, 123.6), 0.35, 0.35, 0.7, 12, mats["lamp"])


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, choices=["ayasofya", "sultanahmet_camii", "izmir_saat_kulesi", "atakule"])
    args = ap.parse_args(argv)
    builders = {
        "ayasofya": build_ayasofya,
        "sultanahmet_camii": build_sultanahmet,
        "izmir_saat_kulesi": build_izmir_saat_kulesi,
        "atakule": build_atakule,
    }
    run_landmark(BY_SLUG[args.slug], builders[args.slug], Path(__file__).resolve().parent.parent)
