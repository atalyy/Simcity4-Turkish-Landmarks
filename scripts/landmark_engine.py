#!/usr/bin/env python3
"""Shared headless Blender BAT4Blender-calibrated rendering & OBJ/PNG export engine
for SC4 Turkish Landmarks Expansion Pack.

Features:
  - Exact proven Galata Kulesi camera/zoom/sun calibration:
      * Pitches: (60, 55, 50, 45, 45)
      * Rotations: (-67.5, 22.5, 112.5, 202.5)
      * Pixel density: (8, 16, 32, 73, 146) px per 16m tile
  - RTX OPTIX/CUDA GPU acceleration + OpenImageDenoise (crisp, noise-free renders)
  - Rich procedural shader-node materials calibrated to Maxis Landmark palette
    (warm muted masonry, veined marble, standing-seam lead/slate, cobblestone, water)
  - tmp_lod_export collection properly linked BEFORE obj_export (prevents empty S3Ds!)
"""
import math
from pathlib import Path

import bmesh
import bpy
from mathutils import Euler, Matrix, Vector
import numpy as np

ANGLE_ZOOM = [math.radians(60), math.radians(55), math.radians(50), math.radians(45), math.radians(45)]
ANGLE_ROTATION = [math.radians(-67.5), math.radians(22.5), math.radians(112.5), math.radians(202.5)]
ROT_NAMES = ["S", "E", "N", "W"]
ZOOM_SIZES_SD = [8, 16, 32, 73, 146]
MAX_TILE_PX = 256
SLOP_PX = 4


def instance_id(z: int, v: int, count: int, is_night: bool = False) -> int:
    offset = ((count & 0x0380) << 5) | ((count & 0x0040) << 5) | ((count & 0x0030) << 2) | (count & 0x000F)
    return 0x30000 + (0x8000 if is_night else 0) + z * 0x100 + v * 0x10 + offset


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def make_collection(name: str):
    coll = bpy.data.collections.new(name)
    bpy.context.scene.collection.children.link(coll)
    return coll


def _make_proc_mat(
    name: str,
    col_a,
    col_b,
    rough: float = 0.80,
    metal: float = 0.0,
    noise_scale: float = 3.5,
    bump_strength: float = 0.22,
    brick_scale: float = 0.0,
    brick_mortar=(0.35, 0.32, 0.28),
    emit_color=None,
    emit_strength: float = 0.0,
):
    mat = bpy.data.materials.get(name)
    if mat:
        return mat
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()

    out = nt.nodes.new("ShaderNodeOutputMaterial")
    bsdf = nt.nodes.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = rough
    bsdf.inputs["Metallic"].default_value = metal
    if "Specular IOR Level" in bsdf.inputs:
        bsdf.inputs["Specular IOR Level"].default_value = 0.28 if metal < 0.4 else 0.50
    if emit_color is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = (*emit_color, 1.0)
        bsdf.inputs["Emission Strength"].default_value = emit_strength

    tc = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = noise_scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.62
    nt.links.new(tc.outputs["Object"], noise.inputs["Vector"])

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = "RGBA"
    mix.inputs[6].default_value = (*col_a, 1.0)
    mix.inputs[7].default_value = (*col_b, 1.0)
    nt.links.new(noise.outputs["Fac"], mix.inputs["Factor"])

    color_out = mix.outputs[2]
    height_out = noise.outputs["Fac"]

    if brick_scale > 0.0:
        brick = nt.nodes.new("ShaderNodeTexBrick")
        brick.inputs["Scale"].default_value = brick_scale
        brick.inputs["Mortar Size"].default_value = 0.025
        brick.inputs["Mortar Smooth"].default_value = 0.20
        brick.inputs["Color1"].default_value = (*col_a, 1.0)
        brick.inputs["Color2"].default_value = (*col_b, 1.0)
        brick.inputs["Mortar"].default_value = (*brick_mortar, 1.0)
        nt.links.new(tc.outputs["Object"], brick.inputs["Vector"])
        # Blend weathering noise over brick masonry
        mix2 = nt.nodes.new("ShaderNodeMix")
        mix2.data_type = "RGBA"
        mix2.blend_type = "MIX"
        mix2.inputs["Factor"].default_value = 0.35
        nt.links.new(brick.outputs["Color"], mix2.inputs[6])
        nt.links.new(color_out, mix2.inputs[7])
        color_out = mix2.outputs[2]
        height_out = brick.outputs["Fac"]

    nt.links.new(color_out, bsdf.inputs["Base Color"])

    if bump_strength > 0.0:
        bump = nt.nodes.new("ShaderNodeBump")
        bump.inputs["Strength"].default_value = bump_strength
        bump.inputs["Distance"].default_value = 0.08
        nt.links.new(height_out, bump.inputs["Height"])
        nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])

    nt.links.new(bsdf.outputs["BSDF"], out.inputs["Surface"])
    return mat


def make_palette():
    """Maxis-calibrated procedural material library (dusty warm stone, marble, lead, water)."""
    return {
        "limestone": _make_proc_mat("limestone", (0.64, 0.59, 0.49), (0.50, 0.45, 0.37), 0.84, 0.0, 1.8, 0.28, brick_scale=0.55),
        "warm_stone": _make_proc_mat("warm_stone", (0.55, 0.47, 0.36), (0.41, 0.35, 0.27), 0.88, 0.0, 2.2, 0.32, brick_scale=0.65),
        "dark_stone": _make_proc_mat("dark_stone", (0.29, 0.27, 0.25), (0.20, 0.19, 0.17), 0.88, 0.0, 2.5, 0.35, brick_scale=0.75, brick_mortar=(0.15, 0.14, 0.13)),
        "marble": _make_proc_mat("marble", (0.78, 0.75, 0.69), (0.66, 0.63, 0.57), 0.48, 0.0, 1.4, 0.12, brick_scale=0.40, brick_mortar=(0.50, 0.48, 0.44)),
        "cream": _make_proc_mat("cream", (0.73, 0.67, 0.56), (0.60, 0.54, 0.44), 0.78, 0.0, 1.6, 0.20, brick_scale=0.50),
        "white": _make_proc_mat("white", (0.81, 0.79, 0.75), (0.71, 0.69, 0.64), 0.56, 0.0, 1.4, 0.10),
        "ochre": _make_proc_mat("ochre", (0.67, 0.50, 0.35), (0.53, 0.38, 0.26), 0.82, 0.0, 2.0, 0.24, brick_scale=0.55),
        "terracotta": _make_proc_mat("terracotta", (0.60, 0.32, 0.24), (0.46, 0.23, 0.17), 0.80, 0.0, 2.4, 0.28, brick_scale=0.70),
        "sandstone": _make_proc_mat("sandstone", (0.62, 0.52, 0.40), (0.48, 0.39, 0.30), 0.82, 0.0, 1.8, 0.26, brick_scale=0.60),
        "lead": _make_proc_mat("lead", (0.28, 0.31, 0.36), (0.20, 0.23, 0.27), 0.52, 0.42, 3.2, 0.22),
        "blue_lead": _make_proc_mat("blue_lead", (0.26, 0.34, 0.44), (0.19, 0.26, 0.35), 0.50, 0.40, 3.0, 0.22),
        "slate": _make_proc_mat("slate", (0.20, 0.22, 0.27), (0.14, 0.16, 0.20), 0.58, 0.25, 3.6, 0.24),
        "copper": _make_proc_mat("copper", (0.25, 0.38, 0.34), (0.18, 0.29, 0.26), 0.48, 0.52, 2.8, 0.18),
        "castle_blue": _make_proc_mat("castle_blue", (0.18, 0.44, 0.68), (0.13, 0.34, 0.56), 0.44, 0.22, 3.0, 0.18),
        "gold": _make_proc_mat("gold", (0.80, 0.62, 0.22), (0.68, 0.50, 0.16), 0.28, 0.88, 4.0, 0.06),
        "iron": _make_proc_mat("iron", (0.11, 0.12, 0.13), (0.07, 0.08, 0.09), 0.46, 0.78, 5.0, 0.10),
        "wood": _make_proc_mat("wood", (0.26, 0.17, 0.10), (0.18, 0.11, 0.07), 0.78, 0.0, 3.5, 0.22),
        "red": _make_proc_mat("red", (0.64, 0.12, 0.12), (0.50, 0.09, 0.09), 0.52, 0.0, 2.5, 0.08),
        "flag_red": _make_proc_mat("flag_red", (0.72, 0.07, 0.09), (0.62, 0.05, 0.07), 0.68, 0.0, 2.0, 0.06),
        "paving": _make_proc_mat("paving", (0.50, 0.48, 0.43), (0.39, 0.37, 0.33), 0.88, 0.0, 2.6, 0.26, brick_scale=1.20),
        "plaza": _make_proc_mat("plaza", (0.60, 0.57, 0.51), (0.49, 0.46, 0.41), 0.84, 0.0, 2.2, 0.20, brick_scale=0.90),
        "grass": _make_proc_mat("grass", (0.23, 0.33, 0.16), (0.17, 0.25, 0.12), 0.92, 0.0, 3.2, 0.22),
        "foliage": _make_proc_mat("foliage", (0.16, 0.25, 0.12), (0.11, 0.18, 0.09), 0.86, 0.0, 4.5, 0.30),
        "water": _make_proc_mat("water", (0.10, 0.24, 0.32), (0.07, 0.18, 0.26), 0.16, 0.12, 5.0, 0.18),
        "glass": _make_proc_mat("glass", (0.13, 0.20, 0.26), (0.09, 0.14, 0.19), 0.16, 0.22, 4.0, 0.04, emit_color=(1.0, 0.78, 0.42), emit_strength=0.0),
        "lamp": _make_proc_mat("lamp", (0.92, 0.85, 0.68), (0.85, 0.78, 0.60), 0.25, 0.0, 2.0, 0.0, emit_color=(1.0, 0.76, 0.38), emit_strength=0.0),
    }


def add_box(name, loc, size, mat, rot=(0, 0, 0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = size
    bpy.ops.object.transform_apply(scale=True)
    ob.data.materials.append(mat)
    if bevel > 0:
        mod = ob.modifiers.new("bev", "BEVEL")
        mod.width = bevel
        mod.segments = 1
    return ob


def add_cyl(name, loc, r_bot, r_top, depth, segs, mat, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cone_add(vertices=segs, radius1=r_bot, radius2=r_top, depth=depth, location=loc, rotation=rot)
    ob = bpy.context.active_object
    ob.name = name
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = segs >= 16
    return ob


def add_dome(name, loc, rx, ry, rz, segs, rings, mat, ribs: int = 0, rib_mat=None):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=segs, ring_count=rings, radius=1.0, location=(0, 0, 0))
    ob = bpy.context.active_object
    ob.name = name
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    for v in list(bm.verts):
        if v.co.z < -0.02:
            bm.verts.remove(v)
        else:
            v.co.x *= rx
            v.co.y *= ry
            v.co.z *= rz
    bm.to_mesh(ob.data)
    bm.free()
    ob.location = loc
    ob.data.materials.append(mat)
    for p in ob.data.polygons:
        p.use_smooth = True
    if ribs > 0:
        # Subtle radial standing-seam ribs along the dome meridian
        bm_r = bmesh.new()
        steps = 6
        for i in range(ribs):
            ang = 2 * math.pi * i / ribs
            ca, sa = math.cos(ang), math.sin(ang)
            for s in range(steps):
                phi0 = (math.pi * 0.47) * (s / steps)
                phi1 = (math.pi * 0.47) * ((s + 1) / steps)
                p0 = Vector((ca * math.cos(phi0) * rx, sa * math.cos(phi0) * ry, math.sin(phi0) * rz))
                p1 = Vector((ca * math.cos(phi1) * rx, sa * math.cos(phi1) * ry, math.sin(phi1) * rz))
                mid = (p0 + p1) * 0.5
                d = p1 - p0
                q = Vector((0, 0, 1)).rotation_difference(d.normalized()).to_matrix().to_4x4()
                w = max(0.08, rx * 0.015)
                bmesh.ops.create_cube(bm_r, size=1.0, matrix=Matrix.Translation(mid) @ q @ Matrix.Diagonal((w, w, d.length * 1.05, 1.0)))
        me_r = bpy.data.meshes.new(f"{name}_ribs")
        bm_r.to_mesh(me_r); bm_r.free()
        ob_r = bpy.data.objects.new(f"{name}_ribs", me_r)
        ob_r.location = loc
        ob_r.data.materials.append(rib_mat or mat)
        bpy.context.scene.collection.objects.link(ob_r)
    return ob


def add_minaret(prefix, x, y, z0, height, radius, balconies, mat_stone, mat_cap, mat_gold, mat_lamp=None):
    add_box(f"{prefix}_plinth", (x, y, z0 + height * 0.08), (radius * 2.5, radius * 2.5, height * 0.16), mat_stone)
    shaft_h = height * 0.68
    add_cyl(f"{prefix}_shaft", (x, y, z0 + height * 0.16 + shaft_h * 0.5),
            radius, radius * 0.78, shaft_h, 16, mat_stone)
    for i in range(balconies):
        frac = 0.50 + i * (0.44 / max(1, balconies))
        bz = z0 + height * frac
        add_cyl(f"{prefix}_bal_{i}", (x, y, bz), radius * 1.15, radius * 1.38, height * 0.032, 16, mat_stone)
        add_cyl(f"{prefix}_rail_{i}", (x, y, bz + height * 0.028), radius * 1.35, radius * 1.35, height * 0.022, 16, mat_stone)
        if mat_lamp:
            add_cyl(f"{prefix}_glow_{i}", (x, y, bz + height * 0.015), radius * 1.18, radius * 1.18, height * 0.008, 12, mat_lamp)
    cap_z = z0 + height * 0.84
    cap_h = height * 0.16
    add_cyl(f"{prefix}_cap", (x, y, cap_z + cap_h * 0.5), radius * 0.82, 0.05, cap_h, 16, mat_cap)
    add_cyl(f"{prefix}_fin", (x, y, cap_z + cap_h + height * 0.02), 0.14, 0.04, height * 0.04, 8, mat_gold)


def add_tree(prefix, x, y, z0, h, mat_wood, mat_leaf):
    """Organic multi-tuft Mediterranean cypress tree (matches Galata Kulesi style)."""
    add_cyl(f"{prefix}_tr", (x, y, z0 + h * 0.16), h * 0.05, h * 0.035, h * 0.32, 8, mat_wood)
    bm = bmesh.new()
    tufts = [
        (0.0, 0.0, h * 0.34, h * 0.16, 1.15),
        (h * 0.05, h * 0.04, h * 0.44, h * 0.14, 1.18),
        (-h * 0.05, -h * 0.03, h * 0.52, h * 0.13, 1.20),
        (h * 0.03, -h * 0.04, h * 0.62, h * 0.11, 1.22),
        (-h * 0.02, h * 0.03, h * 0.74, h * 0.09, 1.20),
        (0.0, 0.0, h * 0.86, h * 0.06, 1.15),
    ]
    for ox, oy, cz, rad, zsc in tufts:
        bmesh.ops.create_icosphere(
            bm, subdivisions=2, radius=rad,
            matrix=Matrix.Translation((ox, oy, cz)) @ Matrix.Diagonal((1.0, 1.0, zsc, 1.0))
        )
    me = bpy.data.meshes.new(f"{prefix}_cr")
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(f"{prefix}_cr", me)
    ob.location = (x, y, z0)
    ob.data.materials.append(mat_leaf)
    bpy.context.scene.collection.objects.link(ob)


def add_turkish_flag(prefix, x, y, z0, pole_h, flag_w, flag_h, mat_pole, mat_red, mat_white, mat_gold):
    """Turkish flagpole with crescent and 5-pointed star."""
    add_cyl(f"{prefix}_pole", (x, y, z0 + pole_h * 0.5), 0.24, 0.13, pole_h, 12, mat_pole)
    add_dome(f"{prefix}_fin", (x, y, z0 + pole_h), 0.28, 0.28, 0.28, 10, 6, mat_gold)
    fz = z0 + pole_h - flag_h * 0.58
    fx = x + flag_w * 0.52
    add_box(f"{prefix}_cloth", (fx, y, fz), (flag_w, 0.14, flag_h), mat_red)
    # Crescent built from arc of small discs on both sides of flag cloth
    cx = x + flag_w * 0.36
    cr = flag_h * 0.25
    bm_c = bmesh.new()
    segs = 14
    for i in range(segs):
        a = math.radians(38 + (284.0 * i / (segs - 1)))
        px = cx + math.cos(a) * cr
        pz = fz + math.sin(a) * cr
        rad = flag_h * (0.045 + 0.042 * (1.0 - abs(math.cos(a))))
        bmesh.ops.create_uvsphere(bm_c, u_segments=8, v_segments=6, radius=rad,
                                  matrix=Matrix.Translation((px, y, pz)) @ Matrix.Diagonal((1.0, 0.35, 1.0, 1.0)))
    # 5-pointed star slightly right of crescent
    sx = cx + cr * 1.15
    sr_out = flag_h * 0.12
    for i in range(5):
        a = math.radians(18 + i * 72)
        px = sx + math.cos(a) * sr_out * 0.55
        pz = fz + math.sin(a) * sr_out * 0.55
        bmesh.ops.create_cube(bm_c, size=1.0,
                              matrix=Matrix.Translation((px, y, pz)) @ Matrix.Rotation(-a, 4, 'Y') @ Matrix.Diagonal((sr_out, 0.20, sr_out * 0.32, 1.0)))
    me_c = bpy.data.meshes.new(f"{prefix}_emblem")
    bm_c.to_mesh(me_c); bm_c.free()
    ob_c = bpy.data.objects.new(f"{prefix}_emblem", me_c)
    ob_c.data.materials.append(mat_white)
    bpy.context.scene.collection.objects.link(ob_c)


def setup_render_rig(scene, size_hint):
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for dev_type in ("OPTIX", "CUDA"):
            try:
                prefs.compute_device_type = dev_type
                prefs.get_devices()
                gpus = [d for d in prefs.devices if d.type == dev_type]
                if gpus:
                    for d in prefs.devices:
                        d.use = (d.type == dev_type)
                    scene.cycles.device = "GPU"
                    print(f"[Cycles] Using {dev_type}: {[g.name for g in gpus]}")
                    break
            except Exception:
                continue
    except Exception:
        pass

    scene.cycles.use_denoising = True
    try:
        scene.cycles.denoiser = "OPTIX" if scene.cycles.device == "GPU" else "OPENIMAGEDENOISE"
    except Exception:
        try:
            scene.cycles.denoiser = "OPENIMAGEDENOISE"
        except Exception:
            pass
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.03
    scene.cycles.max_bounces = 5
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 2
    scene.cycles.pixel_filter_type = "BLACKMAN_HARRIS"
    scene.cycles.filter_width = 1.25
    scene.render.film_transparent = True
    scene.render.image_settings.file_format = "PNG"
    scene.render.image_settings.color_mode = "RGBA"
    scene.view_settings.view_transform = "Filmic"
    scene.view_settings.look = "Medium High Contrast"
    scene.view_settings.exposure = -0.30
    scene.view_settings.gamma = 1.0

    world = bpy.data.worlds.new("SC4_World")
    world.use_nodes = True
    scene.world = world

    cam_data = bpy.data.cameras.new("SC4_Cam")
    cam_data.type = "ORTHO"
    cam_data.clip_end = 10000
    cam_obj = bpy.data.objects.new("SC4_Cam", cam_data)
    scene.collection.objects.link(cam_obj)
    scene.camera = cam_obj

    sun_data = bpy.data.lights.new("SC4_Sun", "SUN")
    sun_data.angle = math.radians(1.6)
    sun_obj = bpy.data.objects.new("SC4_Sun", sun_data)
    scene.collection.objects.link(sun_obj)
    return cam_obj, sun_obj


def set_lighting(scene, sun_obj, mats, night: bool, rot_idx: int):
    base = Vector((-474.0, -352.0, 575.0)).normalized()
    ang = math.radians(rot_idx * 90)
    ca, sa = math.cos(ang), math.sin(ang)
    sun_dir = Vector((base.x * ca - base.y * sa, base.x * sa + base.y * ca, base.z))
    sun_obj.rotation_euler = (-sun_dir).to_track_quat("-Z", "Y").to_euler()
    bg = scene.world.node_tree.nodes.get("Background")
    glass_bsdf = mats["glass"].node_tree.nodes.get("Principled BSDF")
    lamp_bsdf = mats["lamp"].node_tree.nodes.get("Principled BSDF")
    if night:
        sun_obj.data.energy = 0.65
        sun_obj.data.color = (0.45, 0.56, 0.92)
        bg.inputs["Color"].default_value = (0.14, 0.19, 0.36, 1.0)
        bg.inputs["Strength"].default_value = 0.55
        glass_bsdf.inputs["Emission Strength"].default_value = 6.0
        lamp_bsdf.inputs["Emission Strength"].default_value = 9.5
        scene.view_settings.exposure = -0.22
    else:
        sun_obj.data.energy = 3.4
        sun_obj.data.color = (1.0, 0.94, 0.85)
        bg.inputs["Color"].default_value = (0.56, 0.65, 0.78, 1.0)
        bg.inputs["Strength"].default_value = 0.88
        glass_bsdf.inputs["Emission Strength"].default_value = 0.0
        lamp_bsdf.inputs["Emission Strength"].default_value = 0.0
        scene.view_settings.exposure = -0.35


def position_camera(cam_obj, rot_idx: int, zoom_idx: int, target_z: float, dist: float = 320.0):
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


def fit_camera(scene, cam_obj, lod_min, lod_max, zoom_idx: int, rot_idx: int):
    target_z = (lod_min[2] + lod_max[2]) * 0.5
    dist = max(260.0, (lod_max[2] - lod_min[2]) * 3.5)
    position_camera(cam_obj, rot_idx, zoom_idx, target_z=target_z, dist=dist)
    mw_inv = cam_obj.matrix_world.inverted()
    ref = [Vector((-8, -8, 0)), Vector((-8, 8, 0)), Vector((8, -8, 0)), Vector((8, 8, 0))]
    ref_c = [mw_inv @ p for p in ref]
    ref_w = max(p.x for p in ref_c) - min(p.x for p in ref_c)
    px_per_m = ZOOM_SIZES_SD[zoom_idx] / max(0.001, ref_w)
    corners = [Vector((x, y, z)) for x in (lod_min[0], lod_max[0]) for y in (lod_min[1], lod_max[1]) for z in (lod_min[2], lod_max[2])]
    pts = [mw_inv @ c for c in corners]
    umin, umax = min(p.x for p in pts), max(p.x for p in pts)
    vmin, vmax = min(p.y for p in pts), max(p.y for p in pts)
    w_px = round_fsh_size((umax - umin) * px_per_m + 2 * SLOP_PX)
    h_px = round_fsh_size((vmax - vmin) * px_per_m + 2 * SLOP_PX)
    scene.render.resolution_x = w_px
    scene.render.resolution_y = h_px
    scene.render.resolution_percentage = 100
    cam_obj.data.ortho_scale = max(w_px, h_px) / px_per_m
    cx, cy = (umin + umax) * 0.5, (vmin + vmax) * 0.5
    cam_obj.location += cam_obj.matrix_world.to_3x3() @ Vector((cx, cy, 0.0))
    bpy.context.view_layer.update()
    return w_px, h_px, px_per_m, target_z


def export_sliced_lod_obj(render_dir: Path, gid_hex: str, label: str, cam_obj, w_px, h_px, px_per_m, target_z, zoom_idx, rot_idx):
    """Export properly linked, triangulated OBJ LOD quads matching exact PNG tiles."""
    cols = math.ceil(w_px / MAX_TILE_PX)
    rows = math.ceil(h_px / MAX_TILE_PX)
    mw = cam_obj.matrix_world
    cam_pos = cam_obj.location
    cam_fwd = (mw @ Vector((0, 0, -1)) - cam_pos).normalized()
    dist_to_origin = (Vector((0, 0, target_z)) - cam_pos).dot(cam_fwd)
    plane_center = cam_pos + cam_fwd * dist_to_origin
    cam_right = (mw.to_3x3() @ Vector((1, 0, 0))).normalized()
    cam_up = (mw.to_3x3() @ Vector((0, 1, 0))).normalized()
    half_w_m = (w_px / px_per_m) * 0.5
    half_h_m = (h_px / px_per_m) * 0.5

    temp_coll = bpy.data.collections.new("tmp_lod_export")
    bpy.context.scene.collection.children.link(temp_coll)  # CRITICAL: must be linked!
    temp_objs, temp_mats, tile_list = [], [], []
    count = 0
    for r in range(rows):
        for c in range(cols):
            l, rt = c * MAX_TILE_PX, min((c + 1) * MAX_TILE_PX, w_px)
            t, b = r * MAX_TILE_PX, min((r + 1) * MAX_TILE_PX, h_px)
            x0, x1 = -half_w_m + (l / px_per_m), -half_w_m + (rt / px_per_m)
            y1, y0 = half_h_m - (t / px_per_m), half_h_m - (b / px_per_m)
            p_bl = plane_center + cam_right * x0 + cam_up * y0
            p_br = plane_center + cam_right * x1 + cam_up * y0
            p_tr = plane_center + cam_right * x1 + cam_up * y1
            p_tl = plane_center + cam_right * x0 + cam_up * y1
            iid = instance_id(zoom_idx, rot_idx, count, False)
            me = bpy.data.meshes.new(f"{label}_Z{zoom_idx+1}{ROT_NAMES[rot_idx]}_{count}")
            bm = bmesh.new()
            vs = [bm.verts.new(p) for p in (p_bl, p_br, p_tr, p_tl)]
            f = bm.faces.new(vs)
            uv_l = bm.loops.layers.uv.new("UVMap")
            for lp, uv in zip(f.loops, ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))):
                lp[uv_l].uv = uv
            bm.to_mesh(me)
            bm.free()
            ob = bpy.data.objects.new(me.name, me)
            mat = bpy.data.materials.new(f"{iid:08X}_{label}_Z{zoom_idx+1}{ROT_NAMES[rot_idx]}")
            ob.data.materials.append(mat)
            temp_coll.objects.link(ob)
            temp_objs.append(ob)
            temp_mats.append(mat)
            tile_list.append((count, l, rt, t, b, iid))
            count += 1

    stem = f"5ad0e817_{gid_hex}_{instance_id(zoom_idx, rot_idx, 0, False):08x}"
    obj_path = render_dir / f"{stem}.obj"
    mtl_path = render_dir / f"{stem}.mtl"
    fwd_axis = ('NEGATIVE_Z', 'X', 'Z', 'NEGATIVE_X')[rot_idx]
    bpy.ops.wm.obj_export(
        filepath=str(obj_path), check_existing=False, up_axis='Y', forward_axis=fwd_axis,
        export_materials=True, export_triangulated_mesh=True, collection=temp_coll.name,
    )
    if mtl_path.exists():
        mtl_path.unlink()
    for ob in temp_objs:
        bpy.data.meshes.remove(ob.data)
    for m in temp_mats:
        bpy.data.materials.remove(m)
    bpy.context.scene.collection.children.unlink(temp_coll)
    bpy.data.collections.remove(temp_coll)
    assert obj_path.exists() and obj_path.stat().st_size > 150, f"Empty OBJ generated: {obj_path}"
    return tile_list


def run_landmark(spec, builder_fn, repo_root: Path):
    asset_dir = repo_root / "assets" / spec.slug
    render_dir = asset_dir / "renders"
    preview_dir = repo_root / "previews" / spec.slug
    icon_dir = asset_dir / "icon"
    blend_dir = asset_dir / "blender"
    for d in (render_dir, preview_dir, icon_dir, blend_dir):
        d.mkdir(parents=True, exist_ok=True)
    for p in render_dir.glob("*"):
        if p.is_file():
            p.unlink()

    clear_scene()
    scene = bpy.context.scene
    mats = make_palette()
    builder_fn(mats)
    cam_obj, sun_obj = setup_render_rig(scene, spec.size_m)
    gid_hex = f"{spec.ns:08x}"

    bpy.ops.wm.save_as_mainfile(filepath=str(blend_dir / f"{spec.slug}.blend"))

    target_z = (spec.lod_min[2] + spec.lod_max[2]) * 0.5
    span = max(spec.lod_max[0] - spec.lod_min[0], spec.lod_max[1] - spec.lod_min[1], spec.lod_max[2] - spec.lod_min[2])
    dist = max(240.0, span * 3.8)
    for mode, fname, res, scale, samples in (
        (False, preview_dir / f"{spec.slug}_hero_day.png", 768, span * 1.18, 32),
        (True,  preview_dir / f"{spec.slug}_hero_night.png", 768, span * 1.18, 32),
        (False, icon_dir / f"{spec.slug}_icon_src.png", 256, span * 1.08, 24),
    ):
        set_lighting(scene, sun_obj, mats, mode, 0)
        position_camera(cam_obj, 0, 4, target_z=target_z, dist=dist)
        cam_obj.data.ortho_scale = scale
        scene.render.resolution_x = res
        scene.render.resolution_y = res
        scene.cycles.samples = samples
        scene.render.filepath = str(fname)
        bpy.ops.render.render(write_still=True)

    for z_idx in range(5):
        scene.cycles.samples = 12 if z_idx < 2 else (16 if z_idx < 4 else 24)
        for r_idx in range(4):
            w_px, h_px, px_per_m, tz = fit_camera(scene, cam_obj, spec.lod_min, spec.lod_max, z_idx, r_idx)
            tile_list = export_sliced_lod_obj(render_dir, gid_hex, spec.module, cam_obj, w_px, h_px, px_per_m, tz, z_idx, r_idx)
            for night, label in ((False, "Day"), (True, "MN")):
                set_lighting(scene, sun_obj, mats, night, r_idx)
                tmp = render_dir / f"_tmp_z{z_idx+1}_{ROT_NAMES[r_idx]}_{label}.png"
                scene.render.filepath = str(tmp)
                bpy.ops.render.render(write_still=True)
                img = bpy.data.images.load(str(tmp))
                arr = np.asarray(img.pixels[:], dtype=np.float32).reshape((h_px, w_px, img.channels))
                for count, l, rt, t, b, _ in tile_list:
                    iid = instance_id(z_idx, r_idx, count, is_night=night)
                    tile_fn = render_dir / f"7ab50e44_{gid_hex}_{iid:08x}_{label}.png"
                    tw, th = rt - l, b - t
                    sub = arr[h_px - b:h_px - t, l:rt, :]
                    ti = bpy.data.images.new("_t", width=tw, height=th, alpha=True)
                    ti.filepath_raw = str(tile_fn)
                    ti.file_format = "PNG"
                    ti.pixels[:] = sub.ravel()
                    ti.save()
                    bpy.data.images.remove(ti)
                bpy.data.images.remove(img)
                tmp.unlink(missing_ok=True)
            print(f"[{spec.module}] Z{z_idx+1}{ROT_NAMES[r_idx]} {w_px}x{h_px} ({len(tile_list)} tiles)")
    print(f"[DONE] {spec.module} Blender export complete.")
