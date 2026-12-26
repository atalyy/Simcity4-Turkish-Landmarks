#!/usr/bin/env python3
"""V0.4 Visual Overhaul — Museum-grade Maxis-calibrated architectural models
for Sultanahmet Camii (0x9B400500) and Atakule (0x9B400700).

Uses real 1024x1024 weathered PNG diffuse + bump textures with proper BOX/UV projection,
detailed recessed arched windows, cloister arches, carved corbels/brackets, rich landscaping,
and warm MaxisNite architectural floodlighting — eliminating flat plastic surfaces.
"""
import argparse
import math
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix, Vector
import numpy as np

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
TEX_DIR = REPO_ROOT / "assets" / "shared_textures"
sys.path.insert(0, str(SCRIPT_DIR))
from landmark_specs import BY_SLUG
from landmark_engine import (
    ANGLE_ZOOM, ANGLE_ROTATION, ROT_NAMES, ZOOM_SIZES_SD, MAX_TILE_PX, SLOP_PX,
    instance_id, clear_scene, fit_camera, export_sliced_lod_obj, position_camera,
)


def load_tex(filename: str, colorspace: str = "sRGB"):
    img = bpy.data.images.load(str(TEX_DIR / filename), check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def make_tex_mat(
    name: str,
    tex_file: str,
    bump_file: str = None,
    rough: float = 0.85,
    metal: float = 0.0,
    bump_strength: float = 0.32,
    scale=(0.14, 0.14, 0.14),
    tint=(1.0, 1.0, 1.0),
    box_proj: bool = True,
    emit_color=None,
    emit_strength: float = 0.0,
):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28 if metal < 0.4 else 0.52
    if emit_color and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emit_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object" if box_proj else "UV"], mp.inputs["Vector"])

    img = nt.nodes.new("ShaderNodeTexImage")
    img.image = load_tex(tex_file, "sRGB")
    if box_proj:
        img.projection = "BOX"
        img.projection_blend = 0.25
    nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])

    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = "RGBA"
        mix.blend_type = "MULTIPLY"
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs[7].default_value = (*tint, 1.0)
        nt.links.new(img.outputs["Color"], mix.inputs[6])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    else:
        nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_file:
        bimg = nt.nodes.new("ShaderNodeTexImage")
        bimg.image = load_tex(bump_file, "Non-Color")
        if box_proj:
            bimg.projection = "BOX"
            bimg.projection_blend = 0.25
        nt.links.new(mp.outputs["Vector"], bimg.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.08
        nt.links.new(bimg.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_solid_mat(name: str, color, rough=0.6, metal=0.0, emit_color=None, emit_strength=0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if emit_color and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emit_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength
    return mat


def build_v04_palette():
    return {
        "limestone": make_tex_mat(
            "V4_Limestone", "ottoman_limestone_ashlar.png", "ottoman_limestone_ashlar_bump.png",
            rough=0.88, bump_strength=0.40, scale=(0.14, 0.14, 0.14), tint=(0.95, 0.92, 0.87), box_proj=True
        ),
        "limestone_trim": make_tex_mat(
            "V4_LimestoneTrim", "ottoman_limestone_ashlar.png", "ottoman_limestone_ashlar_bump.png",
            rough=0.82, bump_strength=0.25, scale=(0.20, 0.20, 0.20), tint=(1.02, 0.98, 0.91), box_proj=True
        ),
        "lead": make_tex_mat(
            "V4_LeadDome", "ottoman_lead_dome.png", "ottoman_lead_dome_bump.png",
            rough=0.56, metal=0.38, bump_strength=0.34, scale=(1.0, 1.0, 1.0), tint=(0.96, 0.98, 1.02), box_proj=False
        ),
        "lead_box": make_tex_mat(
            "V4_LeadBox", "ottoman_lead_dome.png", "ottoman_lead_dome_bump.png",
            rough=0.56, metal=0.38, bump_strength=0.30, scale=(0.16, 0.16, 0.16), tint=(0.96, 0.98, 1.02), box_proj=True
        ),
        "marble": make_tex_mat(
            "V4_Marble", "marble_courtyard.png", "marble_courtyard_bump.png",
            rough=0.72, bump_strength=0.24, scale=(0.10, 0.10, 0.10), tint=(0.94, 0.91, 0.86), box_proj=True
        ),
        "concrete": make_tex_mat(
            "V4_Concrete", "ankara_concrete_panels.png", "ankara_concrete_panels_bump.png",
            rough=0.82, bump_strength=0.34, scale=(0.12, 0.12, 0.12), tint=(0.95, 0.93, 0.89), box_proj=True
        ),
        "concrete_dark": make_tex_mat(
            "V4_ConcreteDark", "ankara_concrete_panels.png", "ankara_concrete_panels_bump.png",
            rough=0.86, bump_strength=0.38, scale=(0.14, 0.14, 0.14), tint=(0.74, 0.72, 0.69), box_proj=True
        ),
        "curtain_glass": make_tex_mat(
            "V4_CurtainGlass", "curtain_wall_glass.png", "curtain_wall_glass_bump.png",
            rough=0.16, metal=0.32, bump_strength=0.22, scale=(0.18, 0.18, 0.18), tint=(0.92, 0.95, 0.98),
            box_proj=True, emit_color=(1.0, 0.78, 0.44), emit_strength=0.0
        ),
        "plaza": make_tex_mat(
            "V4_Plaza", "granite_plaza_pavers.png", "granite_plaza_pavers_bump.png",
            rough=0.88, bump_strength=0.28, scale=(0.08, 0.08, 0.08), tint=(0.95, 0.93, 0.89), box_proj=True
        ),
        "grass": make_tex_mat(
            "V4_Grass", "park_lawn_natural.png", "park_lawn_natural_bump.png",
            rough=0.94, bump_strength=0.24, scale=(0.09, 0.09, 0.09), tint=(0.94, 0.95, 0.90), box_proj=True
        ),
        "win_glass": make_solid_mat("V4_WinGlass", (0.07, 0.09, 0.11), 0.18, 0.20, (1.0, 0.74, 0.36), 0.0),
        "lamp": make_solid_mat("V4_Lamp", (0.90, 0.84, 0.68), 0.25, 0.0, (1.0, 0.76, 0.40), 0.0),
        "beacon": make_solid_mat("V4_Beacon", (0.82, 0.12, 0.10), 0.30, 0.0, (1.0, 0.16, 0.10), 0.0),
        "iron": make_solid_mat("V4_Iron", (0.09, 0.09, 0.10), 0.48, 0.78),
        "gold": make_solid_mat("V4_Gold", (0.76, 0.58, 0.22), 0.30, 0.86),
        "wood": make_solid_mat("V4_Wood", (0.22, 0.14, 0.08), 0.78, 0.0),
        "red": make_solid_mat("V4_Red", (0.64, 0.13, 0.12), 0.50, 0.0),
        "water": make_solid_mat("V4_Water", (0.10, 0.22, 0.28), 0.14, 0.10),
        "foliage_dark": make_solid_mat("V4_FoliageDark", (0.14, 0.21, 0.11), 0.88, 0.0),
        "foliage_mid": make_solid_mat("V4_FoliageMid", (0.19, 0.27, 0.14), 0.86, 0.0),
    }


def add_mesh_obj(name, bm, mat, loc=(0, 0, 0), rot=(0, 0, 0), smooth=False):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    if smooth:
        for p in me.polygons:
            p.use_smooth = True
    ob = bpy.data.objects.new(name, me)
    ob.location = loc
    ob.rotation_euler = rot
    ob.data.materials.append(mat)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def box(name, loc, size, mat, rot=(0, 0, 0)):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0, matrix=Matrix.Diagonal((*size, 1.0)))
    return add_mesh_obj(name, bm, mat, loc=loc, rot=rot)


def cyl(name, loc, r1, r2, h, segs, mat, rot=(0, 0, 0), smooth=True):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=segs, radius1=r1, radius2=r2, depth=h)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co
            lp[uv].uv = (math.atan2(v.y, v.x) / (2 * math.pi) + 0.5, (v.z / max(0.01, h)) + 0.5)
    return add_mesh_obj(name, bm, mat, loc=loc, rot=rot, smooth=smooth and segs >= 16)


def ribbed_dome(name, loc, rx, ry, rz, segs, rings, mat_dome, mat_rib, ribs=24, alem_h=0.0, mat_gold=None):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=rings, radius=1.0)
    for v in list(bm.verts):
        if v.co.z < -0.02:
            bm.verts.remove(v)
        else:
            v.co.x *= rx
            v.co.y *= ry
            v.co.z *= rz
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for lp in f.loops:
            v = lp.vert.co
            lp[uv].uv = (math.atan2(v.y, v.x) / (2 * math.pi) + 0.5, v.z / max(0.01, rz))
    ob = add_mesh_obj(name, bm, mat_dome, loc=loc, smooth=True)

    if ribs > 0:
        bm_r = bmesh.new()
        steps = 6
        for i in range(ribs):
            a = 2 * math.pi * i / ribs
            ca, sa = math.cos(a), math.sin(a)
            for s in range(steps):
                p0 = Vector((ca * math.cos(math.pi * 0.48 * s / steps) * rx, sa * math.cos(math.pi * 0.48 * s / steps) * ry, math.sin(math.pi * 0.48 * s / steps) * rz))
                p1 = Vector((ca * math.cos(math.pi * 0.48 * (s + 1) / steps) * rx, sa * math.cos(math.pi * 0.48 * (s + 1) / steps) * ry, math.sin(math.pi * 0.48 * (s + 1) / steps) * rz))
                d = p1 - p0
                q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
                w = max(0.08, rx * 0.013)
                bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation((p0 + p1) * 0.5) @ q @ Matrix.Diagonal((w, w, d.length * 1.05, 1.0)))
        add_mesh_obj(f"{name}_ribs", bm_r, mat_rib, loc=loc)

    if alem_h > 0 and mat_gold:
        az = loc[2] + rz
        cyl(f"{name}_alem", (loc[0], loc[1], az + alem_h * 0.5), 0.22, 0.05, alem_h, 10, mat_gold)
        bm_o = bmesh.new()
        bmesh.ops.create_uvsphere(bm_o, u_segments=12, v_segments=8, radius=alem_h * 0.14, matrix=Matrix.Translation((0, 0, alem_h * 0.25)))
        bmesh.ops.create_uvsphere(bm_o, u_segments=10, v_segments=8, radius=alem_h * 0.10, matrix=Matrix.Translation((0, 0, alem_h * 0.55)))
        add_mesh_obj(f"{name}_orbs", bm_o, mat_gold, loc=(loc[0], loc[1], az), smooth=True)
    return ob


def add_arched_window_flat(bm_frame, bm_glass, pos, yaw, w, h, depth):
    """Append a carved recessed arched window (sill, jambs, voussoirs, glass) into shared bmeshes."""
    arch_r = w * 0.5
    rect_h = max(0.25, h - arch_r)
    xf = Matrix.Translation(pos) @ Matrix.Rotation(yaw, 4, 'Z')
    # Sill
    bmesh.ops.create_cube(bm_frame, size=1.0, matrix=xf @ Matrix.Translation((0, depth * 0.5, -0.14)) @ Matrix.Diagonal((w + 0.34, depth + 0.24, 0.22, 1.0)))
    # Jambs
    for sx in (-1, 1):
        bmesh.ops.create_cube(bm_frame, size=1.0, matrix=xf @ Matrix.Translation((sx * (w * 0.5 + 0.11), depth * 0.35, rect_h * 0.5)) @ Matrix.Diagonal((0.22, depth + 0.16, rect_h, 1.0)))
    # Arch ring
    segs = 6
    for i in range(segs):
        a0, a1 = math.pi * i / segs, math.pi * (i + 1) / segs
        am = (a0 + a1) * 0.5
        sl = arch_r * (a1 - a0) * 1.18 + 0.06
        px = math.cos(am) * (arch_r + 0.11)
        pz = rect_h + math.sin(am) * (arch_r + 0.11)
        bmesh.ops.create_cube(
            bm_frame, size=1.0,
            matrix=xf @ Matrix.Translation((px, depth * 0.35, pz)) @ Matrix.Rotation(-(am - math.pi * 0.5), 4, 'Y') @ Matrix.Diagonal((sl, depth + 0.16, 0.22, 1.0))
        )
    # Glass rect + semicircle
    bmesh.ops.create_cube(bm_glass, size=1.0, matrix=xf @ Matrix.Translation((0, 0.12, rect_h * 0.5)) @ Matrix.Diagonal((w, 0.08, rect_h, 1.0)))
    arc_vs = [bm_glass.verts.new(xf @ Vector((math.cos(math.pi * i / segs) * arch_r, 0.14, rect_h + math.sin(math.pi * i / segs) * arch_r))) for i in range(segs + 1)]
    bm_glass.faces.new(arc_vs)


def add_organic_tree(name, x, y, z0, h, style, mats):
    cyl(f"{name}_tr", (x, y, z0 + h * 0.18), h * 0.055, h * 0.035, h * 0.36, 8, mats["wood"])
    bm = bmesh.new()
    if style == "cypress":
        tufts = [
            (0, 0, h * 0.34, h * 0.15, 1.2), (h * 0.05, h * 0.03, h * 0.46, h * 0.13, 1.2),
            (-h * 0.04, -h * 0.04, h * 0.58, h * 0.12, 1.25), (h * 0.03, -h * 0.03, h * 0.70, h * 0.09, 1.2),
            (0, 0, h * 0.84, h * 0.06, 1.15),
        ]
        mt = mats["foliage_dark"]
    else:  # Mediterranean plane/broadleaf tree
        tufts = [
            (0, 0, h * 0.56, h * 0.26, 0.85), (h * 0.18, h * 0.12, h * 0.52, h * 0.21, 0.82),
            (-h * 0.16, h * 0.14, h * 0.55, h * 0.20, 0.85), (h * 0.12, -h * 0.16, h * 0.50, h * 0.21, 0.82),
            (-h * 0.14, -h * 0.12, h * 0.54, h * 0.19, 0.88), (0, 0, h * 0.72, h * 0.20, 0.78),
        ]
        mt = mats["foliage_mid"]
    for ox, oy, cz, rad, zsc in tufts:
        bmesh.ops.create_icosphere(bm, subdivisions=2, radius=rad, matrix=Matrix.Translation((ox, oy, cz)) @ Matrix.Diagonal((1, 1, zsc, 1)))
    add_mesh_obj(f"{name}_cr", bm, mt, loc=(x, y, z0))


def add_streetlamp(name, x, y, z0, h, mats):
    cyl(f"{name}_p", (x, y, z0 + h * 0.5), 0.13, 0.07, h, 8, mats["iron"])
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=8, radius=0.26)
    add_mesh_obj(f"{name}_g", bm, mats["lamp"], loc=(x, y, z0 + h + 0.20), smooth=True)


def add_ottoman_minaret(prefix, x, y, z0, height, radius, balconies, mats):
    """Detailed Ottoman fluted minaret with carved stepped muqarnas-style serefe balconies."""
    # Stepped square stone plinth + chamfered transition boot
    box(f"{prefix}_p1", (x, y, z0 + height * 0.065), (radius * 2.7, radius * 2.7, height * 0.13), mats["limestone"])
    cyl(f"{prefix}_p2", (x, y, z0 + height * 0.155), radius * 1.48, radius * 1.02, height * 0.055, 8, mats["limestone_trim"])
    # Slender shaft
    shaft_z0 = z0 + height * 0.18
    shaft_h = height * 0.64
    cyl(f"{prefix}_sh", (x, y, shaft_z0 + shaft_h * 0.5), radius, radius * 0.78, shaft_h, 18, mats["limestone"])
    # Stepped carved serefe balconies + stone parapet + subtle night ring
    for i in range(balconies):
        frac = 0.47 + i * (0.34 / max(1, balconies))
        bz = z0 + height * frac
        r_here = radius * (1.0 - 0.22 * (frac - 0.18) / 0.64)
        cyl(f"{prefix}_corb1_{i}", (x, y, bz - height * 0.015), r_here * 1.02, r_here * 1.24, height * 0.022, 16, mats["limestone_trim"])
        cyl(f"{prefix}_corb2_{i}", (x, y, bz + height * 0.005), r_here * 1.24, r_here * 1.48, height * 0.018, 16, mats["limestone_trim"])
        cyl(f"{prefix}_rail_{i}", (x, y, bz + height * 0.025), r_here * 1.45, r_here * 1.45, height * 0.024, 16, mats["limestone"])
        cyl(f"{prefix}_glow_{i}", (x, y, bz + height * 0.014), r_here * 1.50, r_here * 1.50, height * 0.007, 16, mats["lamp"])
    # Tall lead-clad conical spire + gilded alem
    cap_z0 = z0 + height * 0.82
    cap_h = height * 0.18
    cyl(f"{prefix}_cap", (x, y, cap_z0 + cap_h * 0.5), radius * 0.82, 0.06, cap_h, 18, mats["lead"])
    cyl(f"{prefix}_fin", (x, y, cap_z0 + cap_h + height * 0.025), 0.14, 0.03, height * 0.05, 8, mats["gold"])


# ==============================================================================
# 1. SULTANAHMET CAMII (BLUE MOSQUE) — OVERHAUL V0.4
# ==============================================================================
def build_sultanahmet_v04(mats, coll_night):
    # Outer Sultanahmet Park terraced ground (62m x 62m = 4x4 SC4 lot)
    box("park_ground", (0, 0, 0.18), (61.8, 61.8, 0.36), mats["grass"])
    # Broad granite walkways framing the mosque perimeter
    box("walk_ns", (0, 0, 0.38), (46.0, 61.0, 0.12), mats["plaza"])
    box("walk_ew", (0, 0, 0.38), (61.0, 46.0, 0.12), mats["plaza"])
    # Raised Marmara marble mosque precinct terrace
    box("precinct_base", (0, 0, 0.72), (45.0, 56.0, 0.68), mats["marble"])

    # Perimeter low stone garden walls + iron fence segments
    for sx in (-30.4, 30.4):
        box(f"pwall_x_{sx}", (sx, 0, 0.85), (0.65, 58.0, 1.1), mats["limestone"])
        box(f"pfence_x_{sx}", (sx, 0, 1.75), (0.16, 56.0, 0.75), mats["iron"])
    for sy in (-30.4, 30.4):
        for seg_x in (-19.0, 19.0):
            box(f"pwall_y_{sy}_{seg_x}", (seg_x, sy, 0.85), (21.0, 0.65, 1.1), mats["limestone"])
            box(f"pfence_y_{sy}_{seg_x}", (seg_x, sy, 1.75), (20.0, 0.16, 0.75), mats["iron"])

    # ---- PRAYER HALL (North half, centered at y = +8.5) ----
    box("hall_plinth", (0, 8.5, 1.65), (34.8, 32.8, 1.3), mats["limestone_trim"])
    box("hall_main", (0, 8.5, 9.6), (33.4, 31.4, 14.8), mats["limestone"])
    box("hall_cornice", (0, 8.5, 17.3), (34.4, 32.4, 0.85), mats["limestone_trim"])

    # 4 corner stepped weight-turret piers (Ağırlık Kuleleri) flanking the central dome
    for dx in (-11.2, 11.2):
        for dy in (-10.6, 10.6):
            cyl(f"wtow_{dx}_{dy}", (dx, 8.5 + dy, 21.5), 2.35, 2.15, 9.5, 12, mats["limestone_trim"])
            ribbed_dome(f"wcap_{dx}_{dy}", (dx, 8.5 + dy, 26.2), 2.25, 2.25, 2.6, 16, 8, mats["lead"], mats["iron"], ribs=8, alem_h=1.4, mat_gold=mats["gold"])

    # 4 grand cascading semi-domes + 4 corner domes + central drum + ribbed Great Dome
    for dx, dy in ((0, -9.8), (0, 9.8), (-9.8, 0), (9.8, 0)):
        ribbed_dome(f"semi_{dx}_{dy}", (dx, 8.5 + dy, 19.2), 8.6, 8.6, 7.8, 28, 12, mats["lead"], mats["iron"], ribs=16)
    for dx in (-11.6, 11.6):
        for dy in (-11.2, 11.2):
            ribbed_dome(f"cdome_{dx}_{dy}", (dx, 8.5 + dy, 17.6), 4.8, 4.8, 4.5, 20, 10, mats["lead"], mats["iron"], ribs=12, alem_h=1.2, mat_gold=mats["gold"])

    # Central octagonal/cylindrical drum with 20 recessed arched windows
    cyl("main_drum", (0, 8.5, 24.8), 10.6, 10.3, 4.6, 36, mats["limestone_trim"])
    bm_df, bm_dg = bmesh.new(), bmesh.new()
    for i in range(20):
        a = 2 * math.pi * i / 20
        add_arched_window_flat(bm_df, bm_dg, Vector((math.cos(a) * 10.38, 8.5 + math.sin(a) * 10.38, 23.4)), a - math.pi * 0.5, 1.15, 2.35, 0.25)
    add_mesh_obj("drum_win_frames", bm_df, mats["limestone_trim"])
    add_mesh_obj("drum_win_glass", bm_dg, mats["win_glass"])

    ribbed_dome("main_dome", (0, 8.5, 27.0), 10.6, 10.6, 10.4, 36, 16, mats["lead"], mats["iron"], ribs=24, alem_h=3.4, mat_gold=mats["gold"])

    # 3 tiers of recessed arched windows on all 4 Prayer Hall facades!
    bm_wf, bm_wg = bmesh.new(), bmesh.new()
    for side_y, yaw in ((-7.25, math.pi), (24.25, 0.0)):
        for wx in (-12.0, -7.2, -2.4, 2.4, 7.2, 12.0):
            add_arched_window_flat(bm_wf, bm_wg, Vector((wx, side_y, 3.6)), yaw, 1.65, 3.2, 0.30)
            add_arched_window_flat(bm_wf, bm_wg, Vector((wx, side_y, 8.8)), yaw, 1.55, 3.0, 0.30)
            add_arched_window_flat(bm_wf, bm_wg, Vector((wx, side_y, 13.4)), yaw, 1.30, 2.2, 0.26)
    for side_x, yaw in ((-16.75, math.pi * 0.5), (16.75, -math.pi * 0.5)):
        for wy in (-3.0, 2.0, 7.0, 12.0, 17.0, 21.5):
            add_arched_window_flat(bm_wf, bm_wg, Vector((side_x, wy, 3.6)), yaw, 1.65, 3.2, 0.30)
            add_arched_window_flat(bm_wf, bm_wg, Vector((side_x, wy, 8.8)), yaw, 1.55, 3.0, 0.30)
            add_arched_window_flat(bm_wf, bm_wg, Vector((side_x, wy, 13.4)), yaw, 1.30, 2.2, 0.26)
    add_mesh_obj("hall_win_frames", bm_wf, mats["limestone_trim"])
    add_mesh_obj("hall_win_glass", bm_wg, mats["win_glass"])

    # ---- ARCHED CLOISTER COURTYARD (Revaklı Avlu, South half) ----
    # Outer cloister walls (non-overlapping corners)
    box("cw_w", (-16.2, -16.0, 4.6), (1.4, 18.0, 7.2), mats["limestone"])
    box("cw_e", (16.2, -16.0, 4.6), (1.4, 18.0, 7.2), mats["limestone"])
    box("cw_s", (0, -25.4, 4.6), (33.8, 1.4, 7.2), mats["limestone"])
    # Cloister arcade roofs (set cleanly on columns + outer walls)
    box("cr_w", (-14.8, -16.0, 8.35), (4.2, 18.2, 0.7), mats["limestone_trim"])
    box("cr_e", (14.8, -16.0, 8.35), (4.2, 18.2, 0.7), mats["limestone_trim"])
    box("cr_s", (0, -24.0, 8.35), (33.8, 4.2, 0.7), mats["limestone_trim"])
    # Individual marble cloister columns facing inner courtyard
    for cy in (-21.8, -18.0, -14.2, -10.4):
        cyl(f"ccol_w_{cy}", (-12.9, cy, 4.5), 0.38, 0.34, 6.9, 12, mats["marble"])
        cyl(f"ccol_e_{cy}", (12.9, cy, 4.5), 0.38, 0.34, 6.9, 12, mats["marble"])
    for cx in (-10.0, -5.0, 0.0, 5.0, 10.0):
        cyl(f"ccol_s_{cx}", (cx, -22.1, 4.5), 0.38, 0.34, 6.9, 12, mats["marble"])
    # Cloister lead domes
    for cy in (-19.8, -15.4, -11.0):
        ribbed_dome(f"cd_w_{cy}", (-14.8, cy, 8.7), 1.9, 1.9, 1.6, 14, 7, mats["lead"], mats["iron"], ribs=8)
        ribbed_dome(f"cd_e_{cy}", (14.8, cy, 8.7), 1.9, 1.9, 1.6, 14, 7, mats["lead"], mats["iron"], ribs=8)
    for cx in (-14.8, -10.0, -5.0, 0.0, 5.0, 10.0, 14.8):
        ribbed_dome(f"cd_s_{cx}", (cx, -24.0, 8.7), 1.9, 1.9, 1.6, 14, 7, mats["lead"], mats["iron"], ribs=8)

    # Monumental carved Taçkapı (South, West, East courtyard portal gates)
    box("portal_s", (0, -25.9, 6.2), (6.4, 2.4, 10.4), mats["limestone_trim"])
    box("portal_s_recess", (0, -27.0, 4.2), (3.0, 0.6, 5.8), mats["wood"])
    for sx in (-17.2, 17.2):
        box(f"portal_{sx}", (sx, -16.0, 5.8), (2.2, 5.8, 9.6), mats["limestone_trim"])

    # Ornate octagonal Şadırvan ablution fountain at courtyard center (0, -16.0)
    cyl("shad_base", (0, -16.0, 1.6), 3.1, 2.9, 1.1, 8, mats["marble"])
    cyl("shad_water", (0, -16.0, 2.2), 2.4, 2.4, 0.14, 8, mats["water"])
    for i in range(8):
        a = i * math.pi / 4
        cyl(f"shad_col_{i}", (math.cos(a) * 2.75, -16.0 + math.sin(a) * 2.75, 3.6), 0.18, 0.16, 3.0, 10, mats["marble"])
    cyl("shad_eave", (0, -16.0, 5.25), 3.9, 3.0, 0.55, 8, mats["lead_box"])
    ribbed_dome("shad_dome", (0, -16.0, 5.5), 2.7, 2.7, 2.1, 16, 8, mats["lead"], mats["iron"], ribs=8, alem_h=1.0, mat_gold=mats["gold"])

    # ---- 6 ICONIC OTTOMAN MINARETS ----
    add_ottoman_minaret("m1", -19.6, -7.2, 1.0, 61.0, 1.55, 3, mats)
    add_ottoman_minaret("m2", 19.6, -7.2, 1.0, 61.0, 1.55, 3, mats)
    add_ottoman_minaret("m3", -19.6, 24.8, 1.0, 61.0, 1.55, 3, mats)
    add_ottoman_minaret("m4", 19.6, 24.8, 1.0, 61.0, 1.55, 3, mats)
    add_ottoman_minaret("m5", -19.6, -26.2, 1.0, 47.0, 1.35, 2, mats)
    add_ottoman_minaret("m6", 19.6, -26.2, 1.0, 47.0, 1.35, 2, mats)

    # ---- LANDSCAPING: Sultanahmet Park trees, benches & historic streetlamps ----
    for idx, (tx, ty, h, st) in enumerate([
        (-26.5, -24.0, 8.5, "cypress"), (-26.5, -10.0, 7.6, "plane"), (-26.5, 4.0, 8.8, "cypress"), (-26.5, 18.0, 7.8, "plane"),
        (26.5, -24.0, 8.2, "cypress"), (26.5, -10.0, 7.4, "plane"), (26.5, 4.0, 8.6, "cypress"), (26.5, 18.0, 7.6, "plane"),
        (-25.5, 26.5, 7.2, "cypress"), (25.5, 26.5, 7.4, "cypress"),
    ]):
        add_organic_tree(f"stree_{idx}", tx, ty, 0.36, h, st, mats)
    for idx, (lx, ly) in enumerate([
        (-21.5, -28.0), (-8.0, -28.0), (8.0, -28.0), (21.5, -28.0),
        (-24.0, -16.0), (24.0, -16.0), (-24.0, 8.5), (24.0, 8.5),
    ]):
        add_streetlamp(f"slamp_{idx}", lx, ly, 0.45, 3.6, mats)

    # ---- MAXISNITE ARCHITECTURAL FLOODLIGHTING ----
    for i, (fx, fy, fz, tx, ty, tz, en) in enumerate([
        (-22.0, -22.0, 4.0, 0.0, 8.5, 26.0, 120000.0),
        (22.0, -22.0, 4.0, 0.0, 8.5, 26.0, 120000.0),
        (-22.0, 26.0, 4.0, 0.0, 8.5, 26.0, 95000.0),
        (22.0, 26.0, 4.0, 0.0, 8.5, 26.0, 95000.0),
    ]):
        ld = bpy.data.lights.new(f"NSpot_{i}", type="SPOT")
        ld.energy = en
        ld.color = (1.0, 0.78, 0.46)
        ld.spot_size = math.radians(78)
        ld.spot_blend = 0.70
        ld.shadow_soft_size = 3.5
        lo = bpy.data.objects.new(f"NSpot_{i}", ld)
        lo.location = (fx, fy, fz)
        lo.rotation_euler = (Vector((tx, ty, tz)) - Vector((fx, fy, fz))).to_track_quat("-Z", "Y").to_euler()
        coll_night.objects.link(lo)


# ==============================================================================
# 2. ATAKULE — OVERHAUL V0.4
# ==============================================================================
def build_atakule_v04(mats, coll_night):
    # Ankara Cankaya / Botanik Park terraced 2x2 plaza (31.6m x 31.6m)
    box("plaza_base", (0, 0, 0.18), (31.6, 31.6, 0.36), mats["plaza"])
    # Landscaped corner park lawn beds with stone retaining curbs
    for idx, (gx, gy) in enumerate([(-11.8, -11.8), (11.8, -11.8), (11.8, 11.8), (-11.8, 11.8)]):
        box(f"curb_{idx}", (gx, gy, 0.56), (7.2, 7.2, 0.44), mats["concrete_dark"])
        box(f"lawn_{idx}", (gx, gy, 0.62), (6.5, 6.5, 0.36), mats["grass"])
        add_organic_tree(f"atree_{idx}", gx + (0.6 if gx > 0 else -0.6), gy + (0.6 if gy > 0 else -0.6), 0.78, 5.8, "plane", mats)
        add_organic_tree(f"acyp_{idx}", gx - (1.4 if gx > 0 else -1.4), gy - (1.2 if gy > 0 else -1.2), 0.78, 6.8, "cypress", mats)

    # Grand stone entrance steps on South & West
    for s in range(4):
        box(f"step_s_{s}", (0, -13.6 + s * 0.45, 0.45 + s * 0.25), (8.4 - s * 0.4, 1.8, 0.28), mats["concrete_dark"])

    # ---- MODERN TERRACED SHOPPING PODIUM BASE ----
    cyl("pod_base_1", (0, 0, 2.3), 12.6, 12.2, 3.8, 32, mats["concrete"])
    cyl("pod_glass_1", (0, 0, 2.3), 12.72, 12.50, 2.3, 32, mats["curtain_glass"])
    # Vertical concrete facade fins around the circular shopping podium
    for i in range(16):
        a = 2 * math.pi * i / 16
        box(f"pfin_{i}", (math.cos(a) * 12.55, math.sin(a) * 12.55, 2.3), (0.55, 0.75, 3.9), mats["concrete_dark"], rot=(0, 0, a))
    # Upper terrace ring & glass entrance canopy (South)
    cyl("pod_terrace", (0, 0, 4.45), 13.0, 12.8, 0.55, 32, mats["concrete_dark"])
    cyl("pod_rail", (0, 0, 5.15), 12.75, 12.75, 0.90, 32, mats["iron"])
    cyl("pod_base_2", (0, 0, 5.9), 9.2, 8.4, 2.6, 32, mats["concrete"])
    cyl("pod_glass_2", (0, 0, 5.9), 9.10, 8.70, 1.6, 32, mats["curtain_glass"])
    # South entrance canopy
    box("canopy_roof", (0, -13.2, 3.6), (6.8, 3.2, 0.28), mats["iron"])
    for sx in (-2.8, 2.8):
        cyl(f"canopy_col_{sx}", (sx, -14.2, 2.0), 0.18, 0.18, 3.2, 10, mats["iron"])

    # ---- PANELIZED WEATHRED CONCRETE TOWER SHAFT ----
    cyl("shaft_core", (0, 0, 48.0), 4.55, 3.25, 86.0, 32, mats["concrete"])
    # 3 sculpted vertical structural concrete piers + panoramic glass elevator spine
    for i in range(3):
        a = math.radians(30 + 120 * i)
        box(f"spier_{i}", (math.cos(a) * 3.85, math.sin(a) * 3.85, 48.0), (1.35, 1.45, 86.0), mats["concrete_dark"], rot=(0, 0, a))
    # Panoramic glass elevator track on South face (-90 deg)
    box("elev_track", (0, -3.95, 48.0), (1.85, 1.10, 85.0), mats["curtain_glass"])
    for ez in range(12, 90, 8):
        box(f"eframe_{ez}", (0, -4.45, ez), (2.05, 0.28, 0.35), mats["iron"])

    # ---- DETAILED OBSERVATION & REVOLVING RESTAURANT CROWN ----
    # Flared structural underside cone + 16 radial structural support brackets
    cyl("crown_cone", (0, 0, 92.8), 3.35, 10.6, 4.6, 36, mats["concrete_dark"])
    bm_br = bmesh.new()
    for i in range(16):
        a = 2 * math.pi * i / 16
        p0 = Vector((math.cos(a) * 3.4, math.sin(a) * 3.4, 90.4))
        p1 = Vector((math.cos(a) * 10.8, math.sin(a) * 10.8, 95.0))
        d = p1 - p0
        q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        bmesh.ops.create_cube(bm_br, size=1.0, matrix=Matrix.Translation((p0 + p1) * 0.5) @ q @ Matrix.Diagonal((0.42, 0.65, d.length, 1.0)))
    add_mesh_obj("crown_brackets", bm_br, mats["concrete"])

    # Lower enclosed Revolving Restaurant (dark reflective mullioned curtain-wall glass!)
    cyl("rest_floor_ring", (0, 0, 95.3), 11.2, 11.4, 0.65, 36, mats["concrete"])
    cyl("rest_glass", (0, 0, 97.4), 11.15, 11.35, 3.55, 36, mats["curtain_glass"])
    # Crisp vertical exterior mullions around the restaurant glazing
    for i in range(24):
        a = 2 * math.pi * i / 24
        box(f"rmul_{i}", (math.cos(a) * 11.30, math.sin(a) * 11.30, 97.4), (0.16, 0.24, 3.65), mats["iron"], rot=(0, 0, a))

    # Mid cantilevered white-concrete structural fascia ring + warm architectural rim light
    cyl("mid_fascia", (0, 0, 99.65), 11.85, 11.85, 1.05, 36, mats["concrete"])
    cyl("mid_glow", (0, 0, 99.10), 11.90, 11.90, 0.16, 36, mats["lamp"])

    # Upper Open-Air Observation Deck + railing + set-back glazed penthouse core
    cyl("obs_rail", (0, 0, 100.75), 11.55, 11.55, 1.10, 36, mats["iron"])
    cyl("obs_glass", (0, 0, 101.6), 9.9, 9.6, 2.85, 36, mats["curtain_glass"])
    # Cantilevered upper roof disc & mechanical penthouse
    cyl("crown_roof", (0, 0, 103.5), 10.6, 6.4, 1.65, 36, mats["concrete"])
    cyl("crown_mech", (0, 0, 105.0), 4.6, 3.8, 1.6, 24, mats["concrete_dark"])

    # Segmented red-and-white broadcast spire + rings + red aviation beacon
    cyl("mast_base", (0, 0, 108.6), 1.45, 0.92, 6.2, 16, mats["concrete"])
    cyl("mast_red1", (0, 0, 114.4), 0.88, 0.56, 5.4, 14, mats["red"])
    cyl("mast_wht2", (0, 0, 119.2), 0.54, 0.30, 4.4, 12, mats["concrete"])
    cyl("mast_red2", (0, 0, 123.0), 0.28, 0.12, 3.4, 10, mats["red"])
    for mz, mr in ((111.5, 1.2), (117.0, 0.85), (121.2, 0.55)):
        cyl(f"mring_{mz}", (0, 0, mz), mr, mr, 0.25, 16, mats["iron"])
    bm_b = bmesh.new()
    bmesh.ops.create_uvsphere(bm_b, u_segments=12, v_segments=8, radius=0.42)
    add_mesh_obj("aviation_beacon", bm_b, mats["beacon"], loc=(0, 0, 125.0), smooth=True)

    # Modern plaza streetlamps & benches
    for idx, (lx, ly) in enumerate([(-6.5, -14.2), (6.5, -14.2), (-14.2, 0), (14.2, 0), (-6.5, 14.2), (6.5, 14.2)]):
        add_streetlamp(f"alamp_{idx}", lx, ly, 0.36, 3.4, mats)

    # ---- MAXISNITE ARCHITECTURAL FLOODLIGHTING ----
    for i in range(4):
        a = math.radians(45 + 90 * i)
        ld = bpy.data.lights.new(f"ASpot_{i}", type="SPOT")
        ld.energy = 85000.0
        ld.color = (1.0, 0.82, 0.54)
        ld.spot_size = math.radians(52)
        ld.spot_blend = 0.65
        ld.shadow_soft_size = 2.5
        lo = bpy.data.objects.new(f"ASpot_{i}", ld)
        lo.location = (math.cos(a) * 14.0, math.sin(a) * 14.0, 6.5)
        lo.rotation_euler = (Vector((0, 0, 62.0)) - lo.location).to_track_quat("-Z", "Y").to_euler()
        coll_night.objects.link(lo)


def setup_scene_and_render(spec, builder_fn):
    asset_dir = REPO_ROOT / "assets" / spec.slug
    render_dir = asset_dir / "renders"
    preview_dir = REPO_ROOT / "previews" / spec.slug
    icon_dir = asset_dir / "icon"
    blend_dir = asset_dir / "blender"
    for d in (render_dir, preview_dir, icon_dir, blend_dir):
        d.mkdir(parents=True, exist_ok=True)
    for p in render_dir.glob("*"):
        if p.is_file():
            p.unlink()

    clear_scene()
    scene = bpy.context.scene
    coll_night = bpy.data.collections.new("NightLights")
    scene.collection.children.link(coll_night)

    mats = build_v04_palette()
    builder_fn(mats, coll_night)

    # Cycles RTX OPTIX GPU + OPTIX denoiser + Galata-calibrated Filmic color management
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == dev]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == dev)
                    scene.cycles.device = "GPU"
                    print(f"[Cycles V0.4] Using {dev}: {[g.name for g in gpus]}")
                    break
            except Exception:
                continue
    except Exception:
        pass

    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPTIX" if scene.cycles.device == "GPU" else "OPENIMAGEDENOISE"
    except Exception:
        pass
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.025
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = -0.35

    world = bpy.data.worlds.new("SC4_World")
    world.use_nodes = True
    scene.world = world

    cam_d = bpy.data.cameras.new("SC4_Cam")
    cam_d.type = "ORTHO"
    cam_d.clip_end = 10000
    cam_obj = bpy.data.objects.new("SC4_Cam", cam_d)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    sun_d = bpy.data.lights.new("SC4_Sun", "SUN")
    sun_d.angle = math.radians(1.6)
    sun_obj = bpy.data.objects.new("SC4_Sun", sun_d)
    scene.collection.objects.link(sun_obj)

    bpy.ops.wm.save_as_mainfile(filepath=str(blend_dir / f"{spec.slug}.blend"))

    def set_light(night: bool, rot_idx: int):
        base_dir = Vector((-474.0, -352.0, 575.0)).normalized()
        ang = math.radians(rot_idx * 90)
        ca, sa = math.cos(ang), math.sin(ang)
        sd = Vector((base_dir.x * ca - base_dir.y * sa, base_dir.x * sa + base_dir.y * ca, base_dir.z))
        sun_obj.rotation_euler = (-sd).to_track_quat("-Z", "Y").to_euler()
        bg = scene.world.node_tree.nodes.get("Background")
        coll_night.hide_render = not night
        w_bsdf = mats["win_glass"].node_tree.nodes.get("Principled BSDF")
        c_bsdf = mats["curtain_glass"].node_tree.nodes.get("Principled BSDF")
        l_bsdf = mats["lamp"].node_tree.nodes.get("Principled BSDF")
        b_bsdf = mats["beacon"].node_tree.nodes.get("Principled BSDF")
        if night:
            sun_obj.data.energy = 0.62
            sun_obj.data.color = (0.46, 0.56, 0.90)
            bg.inputs["Color"].default_value = (0.14, 0.19, 0.35, 1.0)
            bg.inputs["Strength"].default_value = 0.52
            w_bsdf.inputs["Emission Strength"].default_value = 6.2
            c_bsdf.inputs["Emission Strength"].default_value = 2.6
            l_bsdf.inputs["Emission Strength"].default_value = 9.5
            b_bsdf.inputs["Emission Strength"].default_value = 12.0
            scene.view_settings.exposure = -0.22
        else:
            sun_obj.data.energy = 3.25
            sun_obj.data.color = (1.0, 0.94, 0.85)
            bg.inputs["Color"].default_value = (0.56, 0.65, 0.78, 1.0)
            bg.inputs["Strength"].default_value = 0.88
            w_bsdf.inputs["Emission Strength"].default_value = 0.0
            c_bsdf.inputs["Emission Strength"].default_value = 0.0
            l_bsdf.inputs["Emission Strength"].default_value = 0.0
            b_bsdf.inputs["Emission Strength"].default_value = 0.0
            scene.view_settings.exposure = -0.40

    # High-res showcase previews (Hero Day, Hero MaxisNite, Architectural Detail, Icon Source)
    tz = (spec.lod_min[2] + spec.lod_max[2]) * 0.5
    span = max(spec.lod_max[0] - spec.lod_min[0], spec.lod_max[1] - spec.lod_min[1], spec.lod_max[2] - spec.lod_min[2])
    dist = max(260.0, span * 3.8)
    for night, fname, res, scale, z_off, samples in (
        (False, preview_dir / f"{spec.slug}_hero_day.png", 960, span * 1.18, tz, 40),
        (True,  preview_dir / f"{spec.slug}_hero_night.png", 960, span * 1.18, tz, 40),
        (False, preview_dir / f"{spec.slug}_detail.png", 768, span * 0.52, spec.lod_max[2] * 0.65, 40),
        (False, icon_dir / f"{spec.slug}_icon_src.png", 256, span * 1.08, tz, 28),
    ):
        set_light(night, 0)
        position_camera(cam_obj, 0, 4, target_z=z_off, dist=dist)
        cam_obj.data.ortho_scale = scale
        scene.render.resolution_x = res
        scene.render.resolution_y = res
        scene.cycles.samples = samples
        scene.render.filepath = str(fname)
        bpy.ops.render.render(write_still=True)

    # All 5 zooms x 4 rotations x (Day + MaxisNite)
    gid_hex = f"{spec.ns:08x}"
    for z_idx in range(5):
        scene.cycles.samples = 14 if z_idx < 2 else (20 if z_idx < 4 else 28)
        for r_idx in range(4):
            w_px, h_px, px_per_m, tzc = fit_camera(scene, cam_obj, spec.lod_min, spec.lod_max, z_idx, r_idx)
            tile_list = export_sliced_lod_obj(render_dir, gid_hex, spec.module, cam_obj, w_px, h_px, px_per_m, tzc, z_idx, r_idx)
            for night, label in ((False, "Day"), (True, "MN")):
                set_light(night, r_idx)
                tmp = render_dir / f"_tmp_z{z_idx+1}_{ROT_NAMES[r_idx]}_{label}.png"
                scene.render.filepath = str(tmp)
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(str(tmp))
                arr = np.asarray(img.pixels[:], dtype=np.float32).reshape((h_px, w_px, img.channels))
                for count, l, rt, t, b, _ in tile_list:
                    iid = instance_id(z_idx, r_idx, count, is_night=night)
                    tile_fn = render_dir / f"7ab50e44_{gid_hex}_{iid:08x}_{label}.png"
                    sub = arr[h_px - b:h_px - t, l:rt, :]
                    ti = bpy.data.images.new("_t", width=rt - l, height=b - t, alpha=True)
                    ti.filepath_raw = str(tile_fn)
                    ti.file_format = "PNG"
                    ti.pixels[:] = sub.ravel()
                    ti.save()
                    bpy.data.images.remove(ti)
                bpy.data.images.remove(img)
                tmp.unlink(missing_ok=True)
            print(f"[V0.4 {spec.module}] Z{z_idx+1}{ROT_NAMES[r_idx]} {w_px}x{h_px} ({len(tile_list)} tiles)")
    print(f"[DONE V0.4] {spec.module} overhaul complete.")


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True, choices=["sultanahmet_camii", "atakule"])
    args = ap.parse_args(argv)
    builders = {"sultanahmet_camii": build_sultanahmet_v04, "atakule": build_atakule_v04}
    setup_scene_and_render(BY_SLUG[args.slug], builders[args.slug])
