#!/usr/bin/env python3
"""Headless Blender script to build, texture, light, save, and render
Galata Kulesi (Galata Tower) for SimCity 4 Deluxe Edition.

Calibrated to BAT4Blender camera/sun/zoom specs and Maxis Landmark palette:
  - Total height: 62.59 m (66.5 m with gilded alem finial)
  - Outer diameter: 16.45 m (tapering slightly)
  - Lot footprint: 32 m x 32 m (2x2 SC4 tiles)
  - 4 camera rotations (S, E, N, W) and 5 zoom levels (Z1..Z5)
  - Day and MaxisNite lighting rigs
  - Exports sliced OBJ LODs + RGBA PNG renders for fshgen -> SC4Model

Usage:
  blender --background --python build_galata_tower.py -- [--mode preview|full]
"""
import argparse
import math
import os
import sys
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector

SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent
ASSET_DIR = REPO_ROOT / "assets" / "galata_kulesi"
TEX_DIR = ASSET_DIR / "textures"
BLEND_PATH = ASSET_DIR / "blender" / "galata_kulesi.blend"
RENDER_DIR = ASSET_DIR / "renders"
PREVIEW_DIR = REPO_ROOT / "previews" / "galata_kulesi"
ICON_DIR = ASSET_DIR / "icon"

# BAT4Blender exact calibration constants
ANGLE_ZOOM = [math.radians(60), math.radians(55), math.radians(50), math.radians(45), math.radians(45)]
ANGLE_ROTATION = [math.radians(-67.5), math.radians(22.5), math.radians(112.5), math.radians(202.5)]
ROT_NAMES = ["S", "E", "N", "W"]
ZOOM_SIZES_SD = [8, 16, 32, 73, 146]  # Horizontal pixels per 16m tile
MAX_TILE_PX = 256
SLOP_PX = 4

# Unique GID reserved for Galata Kulesi by Kara Production
GALATA_GID = "9b400100"


def instance_id(z: int, v: int, count: int, is_night: bool = False) -> int:
    offset = ((count & 0x0380) << 5) | ((count & 0x0040) << 5) | ((count & 0x0030) << 2) | (count & 0x000F)
    return 0x30000 + (0x8000 if is_night else 0) + z * 0x100 + v * 0x10 + offset


def bat4max_sun_euler(rot_idx: int) -> Euler:
    x, y, z = -474.0, -352.0, 575.0
    pitch = math.atan2(math.hypot(x, y), z)
    yaw = math.atan2(y, x) + math.radians(90 * rot_idx)
    return Euler((0.0, pitch, yaw), 'XYZ')


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name: str, parent=None):
    coll = bpy.data.collections.new(name)
    if parent is None:
        bpy.context.scene.collection.children.link(coll)
    else:
        parent.children.link(coll)
    return coll


def link_obj(obj, coll):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    coll.objects.link(obj)
    return obj


def load_image(filename: str, colorspace: str = "sRGB"):
    path = TEX_DIR / filename
    img = bpy.data.images.load(str(path), check_existing=True)
    img.colorspace_settings.name = colorspace
    return img


def make_textured_mat(name: str, tex_file: str, bump_file: str = None,
                      roughness: float = 0.85, metallic: float = 0.0,
                      bump_strength: float = 0.35, uv_scale=(1.0, 1.0),
                      tint=(1.0, 1.0, 1.0), box_proj: bool = False):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.25 if metallic < 0.5 else 0.5

    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (uv_scale[0], uv_scale[1], uv_scale[0])
    nt.links.new(tex_coord.outputs["Object" if box_proj else "UV"], mapping.inputs["Vector"])

    img_node = nt.nodes.new("ShaderNodeTexImage")
    img_node.image = load_image(tex_file, "sRGB")
    if box_proj:
        img_node.projection = 'BOX'
        img_node.projection_blend = 0.25
    nt.links.new(mapping.outputs["Vector"], img_node.inputs["Vector"])

    if tint != (1.0, 1.0, 1.0):
        mix = nt.nodes.new("ShaderNodeMix")
        mix.data_type = 'RGBA'
        mix.blend_type = 'MULTIPLY'
        mix.inputs["Factor"].default_value = 1.0
        mix.inputs[7].default_value = (tint[0], tint[1], tint[2], 1.0)
        nt.links.new(img_node.outputs["Color"], mix.inputs[6])
        nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    else:
        nt.links.new(img_node.outputs["Color"], bsdf.inputs["Base Color"])

    if bump_file:
        b_img = nt.nodes.new("ShaderNodeTexImage")
        b_img.image = load_image(bump_file, "Non-Color")
        if box_proj:
            b_img.projection = 'BOX'
            b_img.projection_blend = 0.25
        nt.links.new(mapping.outputs["Vector"], b_img.inputs["Vector"])
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.08
        nt.links.new(b_img.outputs["Color"], bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_simple_mat(name: str, color, roughness: float = 0.65, metallic: float = 0.0,
                    emission_color=None, emission_strength: float = 0.0):
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    bsdf = mat.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (*color, 1.0)
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if emission_color and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emission_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_cyl(name, r_bot, r_top, z0, z1, segs, mat, coll, smooth=True, cap=True):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cone(
        bm,
        cap_ends=cap,
        cap_tris=False,
        segments=segs,
        radius1=r_bot,
        radius2=r_top,
        depth=(z1 - z0),
    )
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0.0, 0.0, (z0 + z1) * 0.5))
    # Cylindrical UVs
    uv_layer = bm.loops.layers.uv.new("UVMap")
    h = max(0.001, z1 - z0)
    for f in bm.faces:
        for loop in f.loops:
            v = loop.vert.co
            ang = math.atan2(v.y, v.x) / (2 * math.pi) + 0.5
            u = ang
            vv = (v.z - z0) / h
            loop[uv_layer].uv = (u, vv)
    bm.to_mesh(mesh)
    bm.free()
    if smooth:
        for p in mesh.polygons:
            p.use_smooth = True
    obj = bpy.data.objects.new(name, mesh)
    obj.data.materials.append(mat)
    return link_obj(obj, coll)


def add_box(name, size_xyz, loc_xyz, mat, coll, rot_xyz=(0, 0, 0)):
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, verts=bm.verts, vec=size_xyz)
    uv_layer = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for loop in f.loops:
            co = loop.vert.co
            loop[uv_layer].uv = (co.x * 0.25 + co.y * 0.25, co.z * 0.25)
    bm.to_mesh(mesh)
    bm.free()
    obj = bpy.data.objects.new(name, mesh)
    obj.location = loc_xyz
    obj.rotation_euler = rot_xyz
    obj.data.materials.append(mat)
    return link_obj(obj, coll)


def add_arched_window(name_prefix, angle, radius, z_base, width, height, depth,
                      mat_frame, mat_glass, coll):
    """Build a recessed round-arched window unit positioned on cylinder surface."""
    bm_f = bmesh.new()
    bm_g = bmesh.new()
    arch_r = width * 0.5
    rect_h = max(0.2, height - arch_r)
    segs = 8

    # Sill
    m_sill = Matrix.Translation((0.0, 0.16, -0.14)) @ Matrix.Diagonal((width + 0.36, depth + 0.44, 0.24, 1.0))
    bmesh.ops.create_cube(bm_f, size=1.0, matrix=m_sill)

    # Left & right stone jambs
    for sx in (-1, 1):
        m_j = Matrix.Translation((sx * (width * 0.5 + 0.11), 0.12, rect_h * 0.5)) @ Matrix.Diagonal((0.22, depth + 0.36, rect_h, 1.0))
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=m_j)

    # Arch voussoir ring
    for i in range(segs):
        a0 = math.pi * i / segs
        a1 = math.pi * (i + 1) / segs
        am = (a0 + a1) * 0.5
        seg_len = arch_r * (a1 - a0) * 1.18 + 0.06
        px = math.cos(am) * (arch_r + 0.11)
        pz = rect_h + math.sin(am) * (arch_r + 0.11)
        m_a = (Matrix.Translation((px, 0.13, pz))
               @ Matrix.Rotation(-(am - math.pi * 0.5), 4, 'Y')
               @ Matrix.Diagonal((seg_len, depth + 0.36, 0.22, 1.0)))
        bmesh.ops.create_cube(bm_f, size=1.0, matrix=m_a)

    # Window glass pane (rect + semicircle) — pushed slightly proud of curved shaft to eliminate clipping
    m_g_rect = Matrix.Translation((0.0, 0.11, rect_h * 0.5)) @ Matrix.Diagonal((width, 0.08, rect_h, 1.0))
    bmesh.ops.create_cube(bm_g, size=1.0, matrix=m_g_rect)
    # Semicircle fan
    verts_arc = [bm_g.verts.new((math.cos(math.pi * i / segs) * arch_r, 0.13, rect_h + math.sin(math.pi * i / segs) * arch_r)) for i in range(segs + 1)]
    bm_g.faces.new(verts_arc)

    # Transform to cylinder surface
    rot_m = Matrix.Rotation(angle - math.pi * 0.5, 4, 'Z')
    pos = Vector((math.cos(angle) * (radius + 0.04), math.sin(angle) * (radius + 0.04), z_base))
    xf = Matrix.Translation(pos) @ rot_m

    def finish_mesh(bm, suffix, mat):
        mesh = bpy.data.meshes.new(f"{name_prefix}_{suffix}")
        bm.to_mesh(mesh)
        bm.free()
        obj = bpy.data.objects.new(f"{name_prefix}_{suffix}", mesh)
        obj.matrix_world = xf
        obj.data.materials.append(mat)
        return link_obj(obj, coll)

    return finish_mesh(bm_f, "frame", mat_frame), finish_mesh(bm_g, "glass", mat_glass)


def build_galata_scene():
    clear_scene()
    coll_arch = make_collection("Architecture")
    coll_plaza = make_collection("Plaza")
    coll_lights_day = make_collection("DayLights")
    coll_lights_night = make_collection("NightLights")

    # Maxis-calibrated materials (dusty warm stones, muted slate lead roof, subtle bronze/iron)
    mat_rubble = make_textured_mat(
        "Galata_RubbleStone", "galata_rubble_stone.png", "galata_rubble_stone_bump.png",
        roughness=0.92, bump_strength=0.45, uv_scale=(0.14, 0.14), tint=(0.94, 0.91, 0.86), box_proj=True
    )
    mat_ashlar = make_textured_mat(
        "Galata_AshlarStone", "galata_ashlar_stone.png", "galata_ashlar_stone_bump.png",
        roughness=0.86, bump_strength=0.35, uv_scale=(0.18, 0.18), tint=(0.95, 0.92, 0.88), box_proj=True
    )
    mat_trim = make_textured_mat(
        "Galata_LimestoneTrim", "galata_ashlar_stone.png", "galata_ashlar_stone_bump.png",
        roughness=0.80, bump_strength=0.22, uv_scale=(0.24, 0.24), tint=(1.02, 0.97, 0.90), box_proj=True
    )
    mat_roof = make_textured_mat(
        "Galata_LeadRoof", "galata_lead_roof.png", "galata_lead_roof_bump.png",
        roughness=0.58, metallic=0.32, bump_strength=0.32, uv_scale=(1.0, 1.0), tint=(0.95, 0.97, 1.0), box_proj=False
    )
    mat_plaza = make_textured_mat(
        "Galata_PlazaCobble", "galata_plaza_cobble.png", "galata_plaza_cobble_bump.png",
        roughness=0.90, bump_strength=0.28, uv_scale=(1.0, 1.0), tint=(0.94, 0.92, 0.88), box_proj=False
    )
    mat_iron = make_simple_mat("Galata_WroughtIron", (0.09, 0.09, 0.10), roughness=0.48, metallic=0.72)
    mat_gold = make_simple_mat("Galata_GildedFinial", (0.76, 0.58, 0.22), roughness=0.32, metallic=0.85)
    mat_wood = make_simple_mat("Galata_HistoricTimber", (0.18, 0.11, 0.07), roughness=0.76, metallic=0.0)
    mat_foliage = make_simple_mat("Galata_MediterraneanFoliage", (0.19, 0.26, 0.15), roughness=0.86, metallic=0.0)
    mat_foliage_dark = make_simple_mat("Galata_CypressFoliage", (0.14, 0.21, 0.12), roughness=0.88, metallic=0.0)
    mat_glass_win = make_simple_mat(
        "Galata_WindowGlass", (0.08, 0.09, 0.11), roughness=0.22, metallic=0.15,
        emission_color=(1.0, 0.72, 0.34), emission_strength=0.0
    )
    mat_glass_dark = make_simple_mat("Galata_SlitDark", (0.04, 0.04, 0.05), roughness=0.65, metallic=0.0)
    mat_lamp_globe = make_simple_mat(
        "Galata_LampGlobe", (0.85, 0.80, 0.68), roughness=0.30, metallic=0.0,
        emission_color=(1.0, 0.78, 0.42), emission_strength=0.0
    )

    # ---- 1. TOWER BODY (historically accurate proportions) ----
    # Stepped base plinth
    add_cyl("BasePlinth_Lower", 8.95, 8.75, 0.0, 0.85, 48, mat_ashlar, coll_arch)
    add_cyl("BasePlinth_Upper", 8.55, 8.35, 0.85, 2.0, 48, mat_trim, coll_arch)

    # Main Genoese rubble-stone cylindrical shaft (z=2.0 -> 32.2m)
    add_cyl("Shaft_Rubble_Lower", 8.23, 8.08, 2.0, 17.5, 48, mat_rubble, coll_arch)
    add_cyl("Shaft_Rubble_Upper", 8.08, 7.95, 17.5, 32.2, 48, mat_rubble, coll_arch)

    # Horizontal stone stringcourse moldings (historic masonry divisions)
    for idx, (mz, mr, mh) in enumerate([
        (7.8, 8.30, 0.38),
        (13.6, 8.23, 0.36),
        (19.4, 8.17, 0.36),
        (25.2, 8.11, 0.36),
        (32.2, 8.16, 0.55),
    ]):
        add_cyl(f"Stringcourse_{idx}", mr, mr, mz - mh * 0.5, mz + mh * 0.5, 48, mat_trim, coll_arch)

    # Upper ashlar limestone gallery drum (z=32.2 -> 40.3m)
    add_cyl("UpperDrum_Ashlar", 7.92, 7.82, 32.2, 40.3, 48, mat_ashlar, coll_arch)

    # Arched Genoese entrance portal (South facing: angle = -90 deg / -pi/2)
    ent_ang = math.radians(-90)
    add_arched_window("EntrancePortal", ent_ang, 8.32, 0.45, 2.6, 4.1, 0.72, mat_trim, mat_wood, coll_arch)
    # Stone entrance steps
    for s in range(3):
        sz = 0.14 + s * 0.14
        add_box(f"EntranceStep_{s}", (3.8 - s * 0.28, 1.55 - s * 0.34, 0.14),
                (0.0, -(8.85 - s * 0.14), sz - 0.07), mat_trim, coll_plaza)

    # Lower narrow slit windows (3 tiers)
    for tier_idx, tz in enumerate((9.2, 15.0, 20.6)):
        count = 6
        offset = math.radians(15 * tier_idx)
        for i in range(count):
            a = offset + (2 * math.pi * i / count)
            add_arched_window(f"Slit_T{tier_idx}_{i}", a, 8.08 - tier_idx * 0.05, tz, 0.65, 1.75, 0.26,
                              mat_trim, mat_glass_dark, coll_arch)

    # Mid-level circular gun-port / oculus windows (2 rings)
    for ring_idx, rz in enumerate((23.4, 28.6)):
        count = 8
        for i in range(count):
            a = (2 * math.pi * i / count) + math.radians(22.5 if ring_idx else 0.0)
            bm_o = bmesh.new()
            bmesh.ops.create_cone(bm_o, cap_ends=True, segments=16, radius1=0.58, radius2=0.58, depth=0.32)
            bm_i = bmesh.new()
            bmesh.ops.create_cone(bm_i, cap_ends=True, segments=14, radius1=0.36, radius2=0.36, depth=0.36)
            pos = Vector((math.cos(a) * 8.00, math.sin(a) * 8.00, rz))
            rot_m = Matrix.Rotation(a - math.pi * 0.5, 4, 'Z') @ Matrix.Rotation(math.pi * 0.5, 4, 'X')
            xf = Matrix.Translation(pos) @ rot_m
            for bm_part, sfx, mt in ((bm_o, "frame", mat_trim), (bm_i, "hole", mat_glass_dark)):
                me = bpy.data.meshes.new(f"Oculus_{ring_idx}_{i}_{sfx}")
                bm_part.to_mesh(me); bm_part.free()
                ob = bpy.data.objects.new(f"Oculus_{ring_idx}_{i}_{sfx}", me)
                ob.matrix_world = xf
                ob.data.materials.append(mt)
                link_obj(ob, coll_arch)

    # Upper arcade wide arched observation windows (14 around the ashlar drum)
    for i in range(14):
        a = 2 * math.pi * i / 14
        add_arched_window(f"UpperArch_{i}", a, 7.86, 33.9, 1.82, 4.15, 0.36,
                          mat_trim, mat_glass_win, coll_arch)

    # ---- 2. CORBELED CANTILEVERED OBSERVATION BALCONY ----
    # Lower cornice ring
    add_cyl("Balcony_SupportNeck", 7.88, 8.15, 39.8, 40.3, 48, mat_trim, coll_arch)
    # 42 stone corbel brackets
    bm_corb = bmesh.new()
    for i in range(42):
        a = 2 * math.pi * i / 42
        r_c = 8.28
        pos = Vector((math.cos(a) * r_c, math.sin(a) * r_c, 40.35))
        xf = Matrix.Translation(pos) @ Matrix.Rotation(a, 4, 'Z') @ Matrix.Diagonal((0.95, 0.28, 0.92, 1.0))
        bmesh.ops.create_cube(bm_corb, size=1.0, matrix=xf)
    me_corb = bpy.data.meshes.new("Balcony_Corbels")
    bm_corb.to_mesh(me_corb); bm_corb.free()
    ob_corb = bpy.data.objects.new("Balcony_Corbels", me_corb)
    ob_corb.data.materials.append(mat_trim)
    link_obj(ob_corb, coll_arch)

    # Cantilevered stone terrace slab
    add_cyl("Balcony_Slab", 9.05, 9.15, 40.75, 41.25, 48, mat_trim, coll_arch)
    add_cyl("Balcony_Coping", 9.18, 9.18, 41.25, 41.40, 48, mat_ashlar, coll_arch)

    # Wrought-iron balustrade (top/bottom rings + 96 pickets)
    bm_rail = bmesh.new()
    for rz in (41.58, 42.38, 42.54):
        bmesh.ops.create_cone(bm_rail, cap_ends=False, segments=48, radius1=9.02, radius2=9.02, depth=0.07,
                              matrix=Matrix.Translation((0, 0, rz)))
    for i in range(96):
        a = 2 * math.pi * i / 96
        px, py = math.cos(a) * 9.00, math.sin(a) * 9.00
        rad = 0.055 if i % 6 == 0 else 0.032
        bmesh.ops.create_cone(bm_rail, cap_ends=True, segments=6, radius1=rad, radius2=rad, depth=1.16,
                              matrix=Matrix.Translation((px, py, 41.98)))
    me_rail = bpy.data.meshes.new("Balcony_Balustrade")
    bm_rail.to_mesh(me_rail); bm_rail.free()
    ob_rail = bpy.data.objects.new("Balcony_Balustrade", me_rail)
    ob_rail.data.materials.append(mat_iron)
    link_obj(ob_rail, coll_arch)

    # ---- 3. UPPER SET-BACK GALLERY / RESTAURANT TIER ----
    add_cyl("Penthouse_Drum", 7.05, 6.95, 41.35, 47.2, 42, mat_ashlar, coll_arch)
    add_cyl("Penthouse_Cornice", 7.28, 7.45, 47.0, 47.65, 42, mat_trim, coll_arch)
    for i in range(14):
        a = 2 * math.pi * i / 14 + math.pi / 14
        add_arched_window(f"PentArch_{i}", a, 6.98, 42.2, 1.55, 3.65, 0.30,
                          mat_trim, mat_glass_win, coll_arch)

    # ---- 4. LEAD-CLAD CONICAL ROOF & OTTOMAN ALEM FINIAL ----
    add_cyl("Roof_EaveFascia", 7.62, 7.55, 47.62, 47.92, 48, mat_iron, coll_arch)
    add_cyl("Roof_Cone_Main", 7.56, 0.24, 47.88, 62.59, 48, mat_roof, coll_arch)

    # Vertical raised standing-seam ribs along the conical roof for crisp silhouette readability at SC4 zooms
    bm_ribs = bmesh.new()
    for i in range(24):
        a = 2 * math.pi * i / 24
        p0 = Vector((math.cos(a) * 7.52, math.sin(a) * 7.52, 47.92))
        p1 = Vector((math.cos(a) * 0.25, math.sin(a) * 0.25, 62.45))
        mid = (p0 + p1) * 0.5
        d = p1 - p0
        rot_q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
        xf = Matrix.Translation(mid) @ rot_q @ Matrix.Diagonal((0.10, 0.14, d.length, 1.0))
        bmesh.ops.create_cube(bm_ribs, size=1.0, matrix=xf)
    me_ribs = bpy.data.meshes.new("Roof_StandingSeams")
    bm_ribs.to_mesh(me_ribs); bm_ribs.free()
    ob_ribs = bpy.data.objects.new("Roof_StandingSeams", me_ribs)
    ob_ribs.data.materials.append(mat_iron)
    link_obj(ob_ribs, coll_arch)

    # 4 authentic arched lead dormer vents on the lower cone slope
    for i in range(4):
        a = math.radians(45 + 90 * i)
        px, py = math.cos(a) * 5.60, math.sin(a) * 5.60
        rot_m = Matrix.Rotation(a - math.pi * 0.5, 4, 'Z')
        bm_d = bmesh.new()
        bmesh.ops.create_cube(bm_d, size=1.0, matrix=Matrix.Translation((0, -0.15, 0)) @ Matrix.Diagonal((0.92, 1.55, 1.05, 1.0)))
        # Pitched lead cap
        bmesh.ops.create_cone(bm_d, cap_ends=True, segments=12, radius1=0.52, radius2=0.52, depth=1.62,
                              matrix=Matrix.Translation((0, -0.12, 0.52)) @ Matrix.Rotation(math.pi * 0.5, 4, 'X'))
        me_d = bpy.data.meshes.new(f"RoofDormer_{i}")
        bm_d.to_mesh(me_d); bm_d.free()
        ob_d = bpy.data.objects.new(f"RoofDormer_{i}", me_d)
        ob_d.matrix_world = Matrix.Translation((px, py, 51.3)) @ rot_m
        ob_d.data.materials.append(mat_roof)
        link_obj(ob_d, coll_arch)
        # Recessed dark louver opening
        bm_lv = bmesh.new()
        bmesh.ops.create_cube(bm_lv, size=1.0, matrix=Matrix.Translation((0, 0.65, 0.08)) @ Matrix.Diagonal((0.58, 0.10, 0.72, 1.0)))
        me_lv = bpy.data.meshes.new(f"RoofDormerLouver_{i}")
        bm_lv.to_mesh(me_lv); bm_lv.free()
        ob_lv = bpy.data.objects.new(f"RoofDormerLouver_{i}", me_lv)
        ob_lv.matrix_world = Matrix.Translation((px, py, 51.3)) @ rot_m
        ob_lv.data.materials.append(mat_glass_dark)
        link_obj(ob_lv, coll_arch)

    # Gilded Ottoman alem finial (orbs + spire + crescent reaching ~66.6 m)
    add_cyl("Finial_Spire", 0.24, 0.06, 62.4, 66.2, 16, mat_gold, coll_arch)
    for idx, (oz, orad) in enumerate([(62.85, 0.48), (63.75, 0.36), (64.65, 0.24)]):
        me_s = bpy.data.meshes.new(f"Finial_Orb_{idx}")
        bm_s = bmesh.new()
        bmesh.ops.create_uvsphere(bm_s, u_segments=16, v_segments=10, radius=orad)
        bm_s.to_mesh(me_s); bm_s.free()
        for p in me_s.polygons:
            p.use_smooth = True
        ob_s = bpy.data.objects.new(f"Finial_Orb_{idx}", me_s)
        ob_s.location = (0, 0, oz)
        ob_s.data.materials.append(mat_gold)
        link_obj(ob_s, coll_arch)

    # Crescent at top
    bm_c = bmesh.new()
    segs = 14
    for i in range(segs):
        a = math.radians(-130 + 260 * i / (segs - 1))
        px = math.sin(a) * 0.44
        pz = 66.35 - math.cos(a) * 0.42
        r = 0.095 * (0.45 + 0.55 * math.cos(a * 0.65))
        bmesh.ops.create_uvsphere(bm_c, u_segments=8, v_segments=6, radius=r, matrix=Matrix.Translation((px, 0, pz)))
    me_c = bpy.data.meshes.new("Finial_Crescent")
    bm_c.to_mesh(me_c); bm_c.free()
    ob_c = bpy.data.objects.new("Finial_Crescent", me_c)
    ob_c.data.materials.append(mat_gold)
    link_obj(ob_c, coll_arch)

    # ---- 5. HISTORIC GALATA SQUARE PLAZA (32 m x 32 m = 2x2 SC4 tiles) ----
    bm_p = bmesh.new()
    bmesh.ops.create_grid(bm_p, x_segments=1, y_segments=1, size=15.95)
    uv_l = bm_p.loops.layers.uv.new("UVMap")
    for f in bm_p.faces:
        for lp in f.loops:
            lp[uv_l].uv = ((lp.vert.co.x / 31.9) + 0.5, (lp.vert.co.y / 31.9) + 0.5)
    me_p = bpy.data.meshes.new("Plaza_Ground")
    bm_p.to_mesh(me_p); bm_p.free()
    ob_p = bpy.data.objects.new("Plaza_Ground", me_p)
    ob_p.location = (0, 0, 0.02)
    ob_p.data.materials.append(mat_plaza)
    link_obj(ob_p, coll_plaza)

    # Decorative stone curb ring around plaza center
    add_cyl("Plaza_CenterRing", 11.4, 11.2, 0.0, 0.14, 48, mat_trim, coll_plaza)

    # 8 historic iron streetlamps
    for i in range(8):
        a = math.radians(22.5 + 45 * i)
        lx, ly = math.cos(a) * 13.0, math.sin(a) * 13.0
        add_cyl(f"LampPost_{i}", 0.14, 0.08, 0.0, 3.6, 8, mat_iron, coll_plaza)
        # Shift to (lx, ly)
        ob = bpy.data.objects[f"LampPost_{i}"]
        ob.location = (lx, ly, 0.0)
        me_g = bpy.data.meshes.new(f"LampGlobe_{i}")
        bm_g = bmesh.new()
        bmesh.ops.create_uvsphere(bm_g, u_segments=10, v_segments=8, radius=0.28)
        bm_g.to_mesh(me_g); bm_g.free()
        ob_g = bpy.data.objects.new(f"LampGlobe_{i}", me_g)
        ob_g.location = (lx, ly, 3.85)
        ob_g.data.materials.append(mat_lamp_globe)
        link_obj(ob_g, coll_plaza)

    # 4 corner stone planter beds with Mediterranean shrubs & slender cypress trees
    for i, (px, py) in enumerate([(-12.6, -12.6), (12.6, -12.6), (12.6, 12.6), (-12.6, 12.6)]):
        add_box(f"PlanterCurb_{i}", (3.4, 3.4, 0.46), (px, py, 0.23), mat_trim, coll_plaza)
        add_box(f"PlanterSoil_{i}", (2.9, 2.9, 0.36), (px, py, 0.24), mat_wood, coll_plaza)
        # Cluster of organic shrub spheres
        for s_i, (ox, oy, oz, rr) in enumerate([
            (-0.65, -0.55, 0.72, 0.78), (0.65, 0.55, 0.68, 0.72),
            (-0.55, 0.60, 0.65, 0.64), (0.62, -0.52, 0.70, 0.68),
        ]):
            me_sh = bpy.data.meshes.new(f"Shrub_{i}_{s_i}")
            bm_sh = bmesh.new()
            bmesh.ops.create_icosphere(bm_sh, subdivisions=2, radius=rr)
            for v in bm_sh.verts:
                v.co.z *= 0.78
            bm_sh.to_mesh(me_sh); bm_sh.free()
            ob_sh = bpy.data.objects.new(f"Shrub_{i}_{s_i}", me_sh)
            ob_sh.location = (px + ox, py + oy, oz)
            ob_sh.data.materials.append(mat_foliage)
            link_obj(ob_sh, coll_plaza)
        # Tall organic Mediterranean cypress (clustered ruffled foliage tufts)
        add_cyl(f"CypressTrunk_{i}", 0.14, 0.10, 0.35, 1.8, 8, mat_wood, coll_plaza)
        bpy.data.objects[f"CypressTrunk_{i}"].location = (px, py, 0.0)
        tufts = [
            (0.0, 0.0, 2.2, 0.88, 1.15), (0.28, 0.18, 2.7, 0.72, 1.10), (-0.25, 0.22, 2.9, 0.70, 1.15),
            (0.18, -0.26, 3.3, 0.68, 1.18), (-0.18, -0.20, 3.8, 0.62, 1.22), (0.05, 0.08, 4.4, 0.56, 1.25),
            (-0.10, 0.06, 5.1, 0.48, 1.20), (0.04, -0.05, 5.8, 0.38, 1.15), (0.0, 0.0, 6.45, 0.26, 1.05),
        ]
        bm_cy = bmesh.new()
        for ox, oy, cz, rad, zsc in tufts:
            bmesh.ops.create_icosphere(
                bm_cy, subdivisions=2, radius=rad,
                matrix=Matrix.Translation((ox, oy, cz)) @ Matrix.Diagonal((1.0, 1.0, zsc, 1.0))
            )
        me_cy = bpy.data.meshes.new(f"Cypress_{i}")
        bm_cy.to_mesh(me_cy); bm_cy.free()
        ob_cy = bpy.data.objects.new(f"Cypress_{i}", me_cy)
        ob_cy.location = (px, py, 0.0)
        ob_cy.data.materials.append(mat_foliage_dark)
        link_obj(ob_cy, coll_plaza)

    # 8 wooden/iron plaza benches
    for i in range(4):
        a = math.radians(45 + 90 * i)
        bx, by = math.cos(a) * 11.9, math.sin(a) * 11.9
        add_box(f"BenchSeat_{i}", (2.2, 0.56, 0.12), (bx, by, 0.48), mat_wood, coll_plaza, (0, 0, a + math.pi * 0.5))
        add_box(f"BenchBack_{i}", (2.2, 0.10, 0.44), (bx, by, 0.72), mat_wood, coll_plaza, (0, 0, a + math.pi * 0.5))

    # Low stone bollards along plaza edge
    for side in (-14.8, 14.8):
        for off in (-9.0, -4.5, 0.0, 4.5, 9.0):
            for (bx, by) in ((side, off), (off, side)):
                me_b = bpy.data.meshes.new(f"Bollard_{bx:.0f}_{by:.0f}")
                bm_b = bmesh.new()
                bmesh.ops.create_cone(bm_b, cap_ends=True, segments=10, radius1=0.18, radius2=0.15, depth=0.72)
                bm_b.to_mesh(me_b); bm_b.free()
                ob_b = bpy.data.objects.new(f"Bollard_{bx:.0f}_{by:.0f}", me_b)
                ob_b.location = (bx, by, 0.36)
                ob_b.data.materials.append(mat_trim)
                link_obj(ob_b, coll_plaza)

    # ---- 6. CYCLES RENDER SETUP (CPU/GPU auto + Maxis-calibrated color management) ----
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'  # Safe fallback; enable OPTIX/CUDA if available
    try:
        prefs = bpy.context.preferences.addons['cycles'].preferences
        for dev_type in ('OPTIX', 'CUDA'):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == dev_type]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = 'GPU'
                    print(f"[Cycles] Using {dev_type}: {[g.name for g in gpus]}")
                    break
            except Exception:
                continue
    except Exception:
        pass

    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    scene.cycles.max_bounces = 6
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGBA'

    # AgX / Filmic low-saturation look calibrated closer to Maxis SC4
    try:
        scene.view_settings.view_transform = 'Filmic'
        scene.view_settings.look = 'Medium High Contrast'
        scene.view_settings.exposure = -0.35
    except Exception:
        pass

    # ---- 7. CAMERA & LIGHTING RIGS ----
    cam_data = bpy.data.cameras.new("SC4_Cam")
    cam_data.type = 'ORTHO'
    cam_data.clip_end = 1000.0
    cam_obj = bpy.data.objects.new("SC4_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    # Day Sun (rotated per view to keep classic SC4 upper-left sun direction)
    sun_d = bpy.data.lights.new("SC4_Sun_Day", type='SUN')
    sun_d.energy = 3.2
    sun_d.color = (1.0, 0.94, 0.85)  # Warm daylight matching Maxis R>G>B
    sun_d.angle = math.radians(1.6)
    sun_obj = bpy.data.objects.new("SC4_Sun_Day", sun_d)
    link_obj(sun_obj, coll_lights_day)

    # MaxisNite warm uplights positioned wider & softer so stringcourses don't cast harsh black bands
    for i in range(4):
        a = math.radians(45 + 90 * i)
        ld = bpy.data.lights.new(f"NightUplight_{i}", type='SPOT')
        ld.energy = 62000.0
        ld.color = (1.0, 0.78, 0.46)
        ld.spot_size = math.radians(78)
        ld.spot_blend = 0.72
        ld.shadow_soft_size = 3.2
        lo = bpy.data.objects.new(f"NightUplight_{i}", ld)
        lo.location = (math.cos(a) * 15.2, math.sin(a) * 15.2, 3.2)
        direction = Vector((0, 0, 29.0)) - lo.location
        lo.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
        link_obj(lo, coll_lights_night)

    # Balcony warm ring lights
    for i in range(6):
        a = 2 * math.pi * i / 6
        ld = bpy.data.lights.new(f"NightBalcony_{i}", type='POINT')
        ld.energy = 4200.0
        ld.color = (1.0, 0.72, 0.36)
        ld.shadow_soft_size = 0.8
        lo = bpy.data.objects.new(f"NightBalcony_{i}", ld)
        lo.location = (math.cos(a) * 8.6, math.sin(a) * 8.6, 42.6)
        link_obj(lo, coll_lights_night)

    # World shader
    world = bpy.data.worlds.new("SC4_World")
    world.use_nodes = True
    scene.world = world

    # Save master .blend
    BLEND_PATH.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=str(BLEND_PATH))
    print(f"[SAVED] {BLEND_PATH}")
    return scene, cam_obj, sun_obj, coll_lights_day, coll_lights_night, mat_glass_win, mat_lamp_globe


def set_lighting_mode(scene, sun_obj, coll_day, coll_night, mat_glass, mat_lamp, mode: str, rot_idx: int):
    bg = scene.world.node_tree.nodes.get("Background")
    if mode == "day":
        coll_day.hide_render = False
        coll_night.hide_render = True
        sun_obj.rotation_euler = bat4max_sun_euler(rot_idx)
        bg.inputs["Color"].default_value = (0.58, 0.66, 0.78, 1.0)
        bg.inputs["Strength"].default_value = 0.95
        mat_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
        mat_lamp.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 0.0
        scene.view_settings.exposure = -0.45
    else:  # MaxisNite
        coll_day.hide_render = False
        coll_night.hide_render = False
        sun_obj.rotation_euler = bat4max_sun_euler(rot_idx)
        sun_obj.data.energy = 0.72
        sun_obj.data.color = (0.50, 0.60, 0.88)  # Cool MaxisNite moonlight tint
        bg.inputs["Color"].default_value = (0.14, 0.19, 0.34, 1.0)
        bg.inputs["Strength"].default_value = 0.55
        mat_glass.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 6.5
        mat_lamp.node_tree.nodes["Principled BSDF"].inputs["Emission Strength"].default_value = 9.0
        scene.view_settings.exposure = -0.25
        return
    # Reset day sun energy
    sun_obj.data.energy = 3.2
    sun_obj.data.color = (1.0, 0.94, 0.85)


def position_camera(cam_obj, rot_idx: int, zoom_idx: int, target_z: float = 28.0, dist: float = 220.0):
    pitch = ANGLE_ZOOM[zoom_idx]
    yaw = ANGLE_ROTATION[rot_idx]
    x = dist * math.sin(pitch) * math.cos(yaw)
    y = dist * math.sin(pitch) * math.sin(yaw)
    z = target_z + dist * math.cos(pitch)
    cam_obj.location = (x, y, z)
    cam_obj.rotation_euler = (pitch, 0.0, yaw + math.pi * 0.5)
    bpy.context.view_layer.update()


def round_fsh_size(px: float) -> int:
    val = int(math.ceil(px))
    cnt, rem = divmod(val, MAX_TILE_PX)
    if rem == 0:
        return max(8, cnt * MAX_TILE_PX)
    for bucket in (8, 16, 32, 64, 128, 256):
        if rem <= bucket:
            return cnt * MAX_TILE_PX + bucket
    return (cnt + 1) * MAX_TILE_PX


def fit_camera_to_box(scene, cam_obj, lod_corners, zoom_idx: int, rot_idx: int):
    """Exact BAT4Blender pixel-calibrated ortho fit for a 32x32x67m LOD box."""
    position_camera(cam_obj, rot_idx, zoom_idx, target_z=30.0, dist=260.0)
    cam_obj.data.shift_x = 0.0
    cam_obj.data.shift_y = 0.0

    # Measure 16x16 reference tile width in camera-space X
    mw_inv = cam_obj.matrix_world.inverted()
    ref = [Vector((-8, -8, 0)), Vector((-8, 8, 0)), Vector((8, -8, 0)), Vector((8, 8, 0))]
    ref_c = [mw_inv @ p for p in ref]
    ref_w = max(p.x for p in ref_c) - min(p.x for p in ref_c)
    px_per_m = ZOOM_SIZES_SD[zoom_idx] / max(0.001, ref_w)

    pts = [mw_inv @ Vector(c) for c in lod_corners]
    umin, umax = min(p.x for p in pts), max(p.x for p in pts)
    vmin, vmax = min(p.y for p in pts), max(p.y for p in pts)
    w_m = umax - umin
    h_m = vmax - vmin

    w_px = round_fsh_size(w_m * px_per_m + 2 * SLOP_PX)
    h_px = round_fsh_size(h_m * px_per_m + 2 * SLOP_PX)
    scene.render.resolution_x = w_px
    scene.render.resolution_y = h_px
    scene.render.resolution_percentage = 100

    # Set ortho scale matching exact pixel density
    cam_obj.data.ortho_scale = max(w_px, h_px) / px_per_m
    cx = (umin + umax) * 0.5
    cy = (vmin + vmax) * 0.5
    # Offset camera target cleanly in camera local XY
    world_off = cam_obj.matrix_world.to_3x3() @ Vector((cx, cy, 0.0))
    cam_obj.location += world_off
    bpy.context.view_layer.update()
    return w_px, h_px, (umin, umax, vmin, vmax), px_per_m


def make_lod_obj(name: str, bbox_min=(-16.0, -16.0, 0.0), bbox_max=(16.0, 16.0, 67.2)):
    x0, y0, z0 = bbox_min
    x1, y1, z1 = bbox_max
    verts = [
        (x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0),
        (x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1),
    ]
    faces = [
        (0, 3, 2, 1), (4, 5, 6, 7),
        (0, 1, 5, 4), (1, 2, 6, 5),
        (2, 3, 7, 6), (3, 0, 4, 7),
    ]
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], faces)
    ob = bpy.data.objects.new(name, me)
    ob.hide_render = True
    bpy.context.scene.collection.objects.link(ob)
    return ob


def export_sliced_lod_obj(scene, cam_obj, lod_corners, w_px, h_px, px_per_m, zoom_idx, rot_idx):
    """Export camera-facing simple LOD quad(s) sliced into <=256x256 tiles matching
    the exact rendered canvas UV coordinates for fshgen --with-BAT-models."""
    cols = math.ceil(w_px / MAX_TILE_PX)
    rows = math.ceil(h_px / MAX_TILE_PX)
    mw = cam_obj.matrix_world
    # Camera view plane centered at origin along view direction
    cam_pos = cam_obj.location
    cam_fwd = (mw @ Vector((0, 0, -1)) - cam_pos).normalized()
    # Plane depth matching tower center
    dist_to_origin = (Vector((0, 0, 30.0)) - cam_pos).dot(cam_fwd)
    plane_center = cam_pos + cam_fwd * dist_to_origin
    cam_right = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    cam_up = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()

    half_w_m = (w_px / px_per_m) * 0.5
    half_h_m = (h_px / px_per_m) * 0.5

    temp_objs = []
    temp_mats = []
    temp_coll = bpy.data.collections.new("tmp_lod_export")
    bpy.context.scene.collection.children.link(temp_coll)
    tile_list = []

    count = 0
    for r in range(rows):
        for c in range(cols):
            l = c * MAX_TILE_PX
            rt = min((c + 1) * MAX_TILE_PX, w_px)
            t = r * MAX_TILE_PX
            b = min((r + 1) * MAX_TILE_PX, h_px)

            x0 = -half_w_m + (l / px_per_m)
            x1 = -half_w_m + (rt / px_per_m)
            y1 = half_h_m - (t / px_per_m)
            y0 = half_h_m - (b / px_per_m)

            p_bl = plane_center + cam_right * x0 + cam_up * y0
            p_br = plane_center + cam_right * x1 + cam_up * y0
            p_tr = plane_center + cam_right * x1 + cam_up * y1
            p_tl = plane_center + cam_right * x0 + cam_up * y1

            iid = instance_id(zoom_idx, rot_idx, count, is_night=False)
            me = bpy.data.meshes.new(f"Galata_Z{zoom_idx+1}{ROT_NAMES[rot_idx]}_{count}")
            bm = bmesh.new()
            vs = [bm.verts.new(p) for p in (p_bl, p_br, p_tr, p_tl)]
            f = bm.faces.new(vs)
            uv_l = bm.loops.layers.uv.new("UVMap")
            uvs = [(0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0)]
            for lp, uv in zip(f.loops, uvs):
                lp[uv_l].uv = uv
            bm.to_mesh(me); bm.free()

            ob = bpy.data.objects.new(me.name, me)
            mat = bpy.data.materials.new(f"{iid:08X}_Galata_Z{zoom_idx+1}{ROT_NAMES[rot_idx]}")
            ob.data.materials.append(mat)
            temp_coll.objects.link(ob)
            temp_objs.append(ob)
            temp_mats.append(mat)
            tile_list.append((count, l, rt, t, b, iid))
            count += 1

    # Export OBJ with BAT4Blender coordinate transform
    stem = f"5ad0e817_{GALATA_GID}_{instance_id(zoom_idx, rot_idx, 0, False):08x}"
    obj_path = RENDER_DIR / f"{stem}.obj"
    mtl_path = RENDER_DIR / f"{stem}.mtl"
    fwd_axis = ('NEGATIVE_Z', 'X', 'Z', 'NEGATIVE_X')[rot_idx]
    bpy.ops.wm.obj_export(
        filepath=str(obj_path),
        check_existing=False,
        up_axis='Y',
        forward_axis=fwd_axis,
        export_materials=True,
        export_triangulated_mesh=True,
        collection=temp_coll.name,
    )
    if mtl_path.exists():
        mtl_path.unlink()
    for ob in temp_objs:
        bpy.data.meshes.remove(ob.data)
    for m in temp_mats:
        bpy.data.materials.remove(m)
    bpy.context.scene.collection.children.unlink(temp_coll)
    bpy.data.collections.remove(temp_coll)
    return obj_path, tile_list


def render_showcase_previews(scene, cam_obj, sun_obj, coll_day, coll_night, mat_glass, mat_lamp):
    """High-resolution hero renders (day & MaxisNite) + 4-angle sheet for visual review."""
    PREVIEW_DIR.mkdir(parents=True, exist_ok=True)
    ICON_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Hero High-Res Day (3/4 South)
    scene.cycles.samples = 48
    scene.render.resolution_x = 960
    scene.render.resolution_y = 960
    set_lighting_mode(scene, sun_obj, coll_day, coll_night, mat_glass, mat_lamp, "day", 0)
    position_camera(cam_obj, 0, 4, target_z=30.0, dist=240.0)
    cam_obj.data.ortho_scale = 82.0
    scene.render.filepath = str(PREVIEW_DIR / "galata_hero_day.png")
    bpy.ops.render.render(write_still=True)

    # 2. Hero High-Res MaxisNite (3/4 South)
    scene.cycles.samples = 48
    set_lighting_mode(scene, sun_obj, coll_day, coll_night, mat_glass, mat_lamp, "night", 0)
    position_camera(cam_obj, 0, 4, target_z=30.0, dist=240.0)
    cam_obj.data.ortho_scale = 82.0
    scene.render.filepath = str(PREVIEW_DIR / "galata_hero_night.png")
    bpy.ops.render.render(write_still=True)

    # 3. Close-up architectural detail (upper arcade, balcony, corbels, conical roof)
    set_lighting_mode(scene, sun_obj, coll_day, coll_night, mat_glass, mat_lamp, "day", 0)
    scene.render.resolution_x = 768
    scene.render.resolution_y = 768
    position_camera(cam_obj, 0, 4, target_z=46.0, dist=180.0)
    cam_obj.data.ortho_scale = 40.0
    scene.render.filepath = str(PREVIEW_DIR / "galata_detail_top.png")
    bpy.ops.render.render(write_still=True)

    # 4. Icon source render (tightly framed for 44x44 menu icon)
    scene.cycles.samples = 32
    scene.render.resolution_x = 256
    scene.render.resolution_y = 256
    position_camera(cam_obj, 0, 4, target_z=33.0, dist=220.0)
    cam_obj.data.ortho_scale = 76.0
    scene.render.filepath = str(ICON_DIR / "galata_icon_src.png")
    bpy.ops.render.render(write_still=True)


def render_all_sc4_views(scene, cam_obj, sun_obj, coll_day, coll_night, mat_glass, mat_lamp):
    """Render all 5 zooms x 4 rotations x (Day + MaxisNite) and export sliced OBJ+PNGs for fshgen."""
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    lod_corners = [
        (-16, -16, 0), (16, -16, 0), (16, 16, 0), (-16, 16, 0),
        (-16, -16, 67.2), (16, -16, 67.2), (16, 16, 67.2), (-16, 16, 67.2),
    ]
    import numpy as np

    for z_idx in range(5):
        # Faster samples at tiny distant zooms, higher samples at Z4/Z5
        samples = 16 if z_idx < 2 else (24 if z_idx < 4 else 32)
        scene.cycles.samples = samples
        for r_idx in range(4):
            w_px, h_px, _, px_per_m = fit_camera_to_box(scene, cam_obj, lod_corners, z_idx, r_idx)
            _, tile_list = export_sliced_lod_obj(scene, cam_obj, lod_corners, w_px, h_px, px_per_m, z_idx, r_idx)
            for mode, is_night, label in (("day", False, "Day"), ("night", True, "MN")):
                set_lighting_mode(scene, sun_obj, coll_day, coll_night, mat_glass, mat_lamp, mode, r_idx)
                tmp_png = RENDER_DIR / f"_tmp_z{z_idx+1}_{ROT_NAMES[r_idx]}_{label}.png"
                scene.render.filepath = str(tmp_png)
                bpy.ops.render.render(write_still=True)

                # Slice rendered PNG into exact FSH tiles matching exported OBJ UVs
                img = bpy.data.images.load(str(tmp_png))
                arr = np.asarray(img.pixels[:], dtype=np.float32).reshape((h_px, w_px, img.channels))
                # Blender pixel array is bottom-to-top; top-down flip for row slicing
                for count, l, rt, t, b, _iid_day in tile_list:
                    iid = instance_id(z_idx, r_idx, count, is_night=is_night)
                    tile_fn = RENDER_DIR / f"7ab50e44_{GALATA_GID}_{iid:08x}_{label}.png"
                    tw, th = rt - l, b - t
                    y_top = h_px - t
                    y_bot = h_px - b
                    sub = arr[y_bot:y_top, l:rt, :]
                    ti = bpy.data.images.new("_tile", width=tw, height=th, alpha=True)
                    ti.filepath_raw = str(tile_fn)
                    ti.file_format = 'PNG'
                    ti.pixels[:] = sub.ravel()
                    ti.save()
                    bpy.data.images.remove(ti)
                bpy.data.images.remove(img)
                tmp_png.unlink(missing_ok=True)
                print(f"[SC4] Z{z_idx+1} {ROT_NAMES[r_idx]} {label}: {w_px}x{h_px} ({len(tile_list)} tiles)")


def main():
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=["preview", "full", "all"], default="all")
    args = parser.parse_args(argv)

    scene, cam_obj, sun_obj, coll_day, coll_night, mat_glass, mat_lamp = build_galata_scene()
    if args.mode in ("preview", "all"):
        render_showcase_previews(scene, cam_obj, sun_obj, coll_day, coll_night, mat_glass, mat_lamp)
    if args.mode in ("full", "all"):
        render_all_sc4_views(scene, cam_obj, sun_obj, coll_day, coll_night, mat_glass, mat_lamp)
    print("[DONE] Galata Kulesi Blender pipeline completed.")


if __name__ == "__main__":
    main()
