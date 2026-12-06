"""Intelligent Mobility (RoadWatch) — Coherent modern urban roadway inspection corridor."""
import math
import os
import sys

import bmesh
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import (
    ASSETS_DIR,
    add_noise_bump,
    clear_scene,
    import_gltf_at,
    load_hdri_world,
    load_pbr_texture,
    look_at,
    new_pbr,
    optimize_and_export_glb,
    set_smooth,
    setup_cycles,
)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RENDERS_DIR = os.path.join(REPO_ROOT, "blender", "renders")
PUBLIC_DIR = os.path.join(REPO_ROOT, "public", "research")
os.makedirs(RENDERS_DIR, exist_ok=True)
os.makedirs(PUBLIC_DIR, exist_ok=True)


def model_glb(name):
    return os.path.join(ASSETS_DIR, "models", f"{name}.glb")


def model_gltf(name):
    return os.path.join(ASSETS_DIR, "models", name, f"{name}.gltf")


def set_camera(loc, target, lens=35.0):
    cam = bpy.data.objects.get("Camera")
    if cam is None:
        bpy.ops.object.camera_add(location=loc)
        cam = bpy.context.active_object
    cam.location = loc
    cam.data.lens = lens
    cam.data.clip_end = 500.0
    look_at(cam, target)
    bpy.context.scene.camera = cam
    return cam


def box(name, loc, scale, mat, bevel=0.0, smooth=True):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = scale
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        b = obj.modifiers.new("Bevel", "BEVEL")
        b.width = bevel
        b.segments = 2
    obj.data.materials.append(mat)
    if smooth:
        set_smooth(obj)
    return obj


def build_realistic_pothole(loc, aggregate_mat, rim_asphalt_mat):
    """Build a physically recessed irregular broken-asphalt pothole with exposed aggregate sub-base."""
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=48, y_subdivisions=48, size=1.6, location=loc)
    crater = bpy.context.active_object
    crater.name = "PotholeCrater"
    bm = bmesh.new()
    bm.from_mesh(crater.data)
    for v in bm.verts:
        ang = math.atan2(v.co.y, v.co.x)
        r = math.hypot(v.co.x * 0.88, v.co.y * 1.18)
        edge = 0.42 + 0.09 * math.sin(3 * ang + 0.4) + 0.06 * math.cos(5 * ang) + 0.03 * math.sin(9 * ang)
        if r < edge:
            t = r / edge
            depth = (1.0 - t ** 3) * 0.11
            rough = 0.018 * math.sin(19 * v.co.x) * math.cos(17 * v.co.y)
            v.co.z -= (depth + rough)
        elif r < edge + 0.12:
            v.co.z += 0.012 * (1.0 - (r - edge) / 0.12) * abs(math.sin(7 * ang))
        else:
            v.co.z -= 0.006
    bm.to_mesh(crater.data)
    bm.free()
    crater.data.materials.append(rim_asphalt_mat)
    set_smooth(crater)

    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.33, depth=0.04, location=(loc[0], loc[1], loc[2] - 0.085))
    subbase = bpy.context.active_object
    subbase.name = "PotholeAggregate"
    subbase.scale = (1.12, 0.86, 1.0)
    subbase.data.materials.append(aggregate_mat)
    set_smooth(subbase)
    return crater, subbase


def tint_inspection_vehicle():
    """Give CarConcept a clean municipal pearl-white inspection fleet finish."""
    for mat in bpy.data.materials:
        if not mat or not mat.use_nodes:
            continue
        if mat.name in ("Paint 1 Carmine", "Paint 2 Carmine"):
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                if mat.name == "Paint 1 Carmine":
                    bsdf.inputs["Base Color"].default_value = (0.86, 0.88, 0.90, 1.0)
                    bsdf.inputs["Metallic"].default_value = 0.25
                    bsdf.inputs["Roughness"].default_value = 0.20
                else:
                    bsdf.inputs["Base Color"].default_value = (0.15, 0.17, 0.20, 1.0)
                    bsdf.inputs["Metallic"].default_value = 0.45
                    bsdf.inputs["Roughness"].default_value = 0.30


def build_scene(render_still=True):
    clear_scene()
    scene = setup_cycles(samples=96, width=1280, height=720)
    scene.view_settings.exposure = -0.32

    load_hdri_world(scene, "wide_street_01", strength=0.95, rotation_z=math.radians(35))

    asphalt = load_pbr_texture("AsphaltCC0", "asphalt_04", scale=(0.35, 0.35, 0.35), normal_strength=0.9, rough_mult=0.95)
    pavers = load_pbr_texture("PaversCC0", "concrete_pavers_02", scale=(0.5, 0.5, 0.5), normal_strength=0.6)
    crosswalk = load_pbr_texture("CrosswalkCC0", "brick_crosswalk", scale=(0.45, 0.45, 0.45), normal_strength=0.6)
    verge_grass = load_pbr_texture("GrassCC0", "leafy_grass", scale=(0.35, 0.35, 0.35), normal_strength=0.65)
    aggregate_mat = add_noise_bump(new_pbr("CrushedAggregate", (0.11, 0.105, 0.10, 1.0), roughness=0.94), scale=80.0, strength=0.35, rough_min=0.85, rough_max=0.98)
    patch_asphalt = add_noise_bump(new_pbr("PatchedAsphalt", (0.075, 0.08, 0.085, 1.0), roughness=0.78), scale=40.0, strength=0.18, rough_min=0.70, rough_max=0.88)
    crack_tar = new_pbr("CrackSealant", (0.03, 0.032, 0.035, 1.0), roughness=0.45)

    lane_white = new_pbr("LaneWhite", (0.86, 0.85, 0.82, 1.0), roughness=0.62)
    lane_yellow = new_pbr("LaneYellow", (0.84, 0.62, 0.12, 1.0), roughness=0.62)
    sensor_dark = new_pbr("SensorHousing", (0.14, 0.16, 0.18, 1.0), roughness=0.32, metallic=0.6)
    lens_glass = new_pbr("SensorLens", (0.04, 0.06, 0.10, 1.0), roughness=0.06, metallic=0.2)
    drain_iron = new_pbr("DrainGrate", (0.14, 0.15, 0.16, 1.0), roughness=0.48, metallic=0.82)
    cv_blue = new_pbr("CVDetectionBlue", (0.12, 0.48, 0.88, 1.0), roughness=0.25, emission=(0.16, 0.56, 0.96, 1.0), emission_strength=1.4)
    cv_amber = new_pbr("CVDetectionAmber", (0.88, 0.52, 0.12, 1.0), roughness=0.25, emission=(0.94, 0.58, 0.16, 1.0), emission_strength=1.2)

    # 1. Roadway with recessed cutout for primary pothole
    road = box("RoadSurface", (0.0, 0.0, -0.05), (90.0, 7.6, 0.10), asphalt, bevel=0.0, smooth=False)
    bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.40, depth=0.30, location=(6.8, -1.85, -0.02))
    cutout = bpy.context.active_object
    cutout.scale = (1.10, 0.84, 1.0)
    mod = road.modifiers.new(name="PotholeHole", type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutout
    bpy.context.view_layer.objects.active = road
    bpy.ops.object.modifier_apply(modifier="PotholeHole")
    bpy.data.objects.remove(cutout, do_unlink=True)

    # Sidewalks, urban plazas, lawns, crosswalk, storm drains
    for sx in range(-36, 48, 12):
        import_gltf_at(model_glb("sidewalk_curb"), loc=(float(sx), -4.8, 0.0), rot_z=0.0, scale=1.0, name_prefix=f"SidewalkR_{sx}")
        import_gltf_at(model_glb("sidewalk_curb"), loc=(float(sx), 4.8, 0.0), rot_z=math.pi, scale=1.0, name_prefix=f"SidewalkL_{sx}")

    box("PlazaRight", (0.0, -14.0, 0.10), (110.0, 16.5, 0.12), pavers, bevel=0.0, smooth=False)
    box("PlazaLeft", (0.0, 14.0, 0.10), (110.0, 16.5, 0.12), pavers, bevel=0.0, smooth=False)
    box("LawnBack", (0.0, 38.0, 0.02), (160.0, 32.0, 0.10), verge_grass, bevel=0.0, smooth=False)
    box("LawnFront", (0.0, -38.0, 0.02), (160.0, 32.0, 0.10), verge_grass, bevel=0.0, smooth=False)

    box("EdgeLineR", (0.0, -3.45, 0.003), (88.0, 0.13, 0.006), lane_white, bevel=0.0, smooth=False)
    box("EdgeLineL", (0.0, 3.45, 0.003), (88.0, 0.13, 0.006), lane_white, bevel=0.0, smooth=False)
    for dx in range(-36, 40, 5):
        box(f"CenterDash_{dx}", (float(dx), 0.0, 0.003), (2.2, 0.13, 0.006), lane_yellow, bevel=0.0, smooth=False)
    box("Crosswalk", (-11.0, 0.0, 0.004), (2.6, 6.8, 0.008), crosswalk, bevel=0.0, smooth=False)
    for gx in (-5.0, 8.5):
        box(f"DrainGrate_{gx}", (gx, -3.55, 0.004), (0.75, 0.36, 0.012), drain_iron, bevel=0.003, smooth=False)

    # 2. Architectural Urban Corridor + Modern Streetlights + Trees
    import_gltf_at(model_glb("campus_building_3s"), loc=(-10.0, 17.5, 0.16), rot_z=0.0, scale=0.85, name_prefix="UrbanBldgL1")
    import_gltf_at(model_glb("campus_building_3s"), loc=(-34.0, 19.0, 0.16), rot_z=0.0, scale=0.95, name_prefix="UrbanBldgL2")
    import_gltf_at(model_glb("curtain_wall"), loc=(11.0, 12.0, 0.16), rot_z=0.0, scale=1.0, name_prefix="CurtainWallL1")
    import_gltf_at(model_glb("campus_building_3s"), loc=(-16.0, -18.5, 0.16), rot_z=math.pi, scale=0.88, name_prefix="UrbanBldgR1")
    import_gltf_at(model_glb("highrise_building"), loc=(-68.0, -28.0, 0.0), rot_z=0.2, scale=0.75, name_prefix="SkylineTower")

    for px in (-6.5, 11.5):
        import_gltf_at(model_glb("planter_bench"), loc=(px, -5.2, 0.16), rot_z=0.0, scale=1.0, name_prefix=f"BenchR_{px}")
    import_gltf_at(model_glb("small_cell_rsu"), loc=(-2.5, -4.4, 0.16), rot_z=0.0, scale=0.85, name_prefix="StreetLightR1")
    import_gltf_at(model_glb("small_cell_rsu"), loc=(-20.0, 4.4, 0.16), rot_z=math.pi, scale=0.85, name_prefix="StreetLightL1")
    for tx, ty in [(-15.5, 6.8), (4.5, 6.8), (18.5, 6.8), (-16.0, -6.8)]:
        import_gltf_at(model_gltf("tree_small_02"), loc=(tx, ty, 0.14), rot_z=tx * 0.3, scale=1.15, name_prefix=f"Tree_{tx}_{ty}")

    # 3. Realistic Road Distress: Primary Recessed Pothole + Organic Bitumen-Sealed Cracks
    build_realistic_pothole((6.8, -1.85, 0.0), aggregate_mat, asphalt)
    for idx, (cx, cy, sx, sy, rz) in enumerate([
        (4.5, -1.45, 0.65, 0.018, 0.28),
        (5.05, -1.32, 0.55, 0.016, -0.18),
        (5.45, -1.42, 0.42, 0.015, 0.45),
        (8.3, -2.15, 0.62, 0.018, 0.22),
        (8.8, -2.05, 0.48, 0.015, -0.32),
    ]):
        c = box(f"RoadCrack_{idx}", (cx, cy, 0.002), (sx, sy, 0.002), crack_tar, bevel=0.0, smooth=False)
        c.rotation_euler.z = rz

    # Restrained RoadWatch CV bounding reticle around primary pothole
    for rx, ry, sx, sy in [
        (6.8, -2.38, 1.12, 0.018), (6.8, -1.32, 1.12, 0.018),
        (6.24, -1.85, 0.018, 1.08), (7.36, -1.85, 0.018, 1.08),
    ]:
        box(f"HazardFrame_{rx}_{ry}", (rx, ry, 0.011), (sx, sy, 0.008), cv_blue, bevel=0.002, smooth=False)

    # 4. Municipal Pearl-White Inspection Vehicle with Roof-Mounted Dashcam/Sensor Pod
    import_gltf_at(
        model_glb("CarConcept"),
        loc=(1.2, -1.85, 0.135), rot_z=math.pi / 2, scale=0.85, name_prefix="InspectionCar"
    )
    tint_inspection_vehicle()
    box("RoofSensorPod", (1.85, -1.85, 1.13), (0.28, 0.24, 0.075), sensor_dark, bevel=0.015, smooth=True)
    box("RoofSensorLens", (1.99, -1.85, 1.13), (0.04, 0.14, 0.04), lens_glass, bevel=0.005, smooth=True)

    # Sun light matching HDRI
    bpy.ops.object.light_add(type="SUN", location=(12.0, -14.0, 20.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.2
    sun.data.angle = math.radians(2.2)
    sun.rotation_euler = (math.radians(48), math.radians(15), math.radians(-35))

    set_camera((10.8, -6.2, 2.25), (3.6, -1.65, 0.55), lens=34.0)
    if render_still:
        scene.render.filepath = os.path.join(RENDERS_DIR, "scene-intelligent-mobility.png")
        bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(REPO_ROOT, "blender", "intelligent_mobility.blend"))
    optimize_and_export_glb(
        os.path.join(PUBLIC_DIR, "intelligent-mobility.glb"),
        max_tex=512,
        drop_prefixes=("SkylineTower", "Lawn"),
    )
    print("INTELLIGENT_MOBILITY_REBUILT", os.path.join(PUBLIC_DIR, "intelligent-mobility.glb"))


if __name__ == "__main__":
    build_scene(render_still=True)
