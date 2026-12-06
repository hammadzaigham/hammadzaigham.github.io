"""Generate, render, and export Scene 2: Intelligent Mobility (realistic vehicle + GLB)."""
import math
import os
import sys
import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import (
    clear_scene, setup_cycles, load_hdri_world,
    load_pbr_texture, new_pbr, add_noise_bump, add_bevel, set_smooth, look_at,
)


def box(name, loc, dim, mat, bevel=0.01, smooth=True):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    if bevel > 0:
        add_bevel(obj, width=bevel, segments=2)
    obj.data.materials.append(mat)
    if smooth:
        set_smooth(obj)
    return obj


def build_vehicle(name, loc, yaw, paint_mat, glass_mat, tire_mat, rim_mat, light_mat, tail_mat, trim_mat):
    """Create a sleek, multi-section sculpted sedan/coupe silhouette with bmesh + subsurf."""
    parent = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(parent)
    parent.location = loc
    parent.rotation_euler.z = yaw

    # Lower sculpted chassis with tapered front/rear & wheel-arch cutouts approximated cleanly
    profile = [
        (-2.12, 0.34), (-2.18, 0.56), (-2.04, 0.88), (-1.45, 0.94),
        (-0.92, 1.36), (0.36, 1.38), (1.02, 0.94), (1.96, 0.80),
        (2.16, 0.54), (2.08, 0.30), (1.68, 0.28), (-1.68, 0.28),
    ]
    mesh = bpy.data.meshes.new(name + "_BodyMesh")
    body = bpy.data.objects.new(name + "_Body", mesh)
    bpy.context.collection.objects.link(body)
    body.parent = parent

    bm = bmesh.new()
    # Build 4 cross-sections across Y (-0.88, -0.68, +0.68, +0.88) so the roof/hood taper naturally!
    y_slices = [(-0.88, 0.92), (-0.64, 1.0), (0.64, 1.0), (0.88, 0.92)]
    rings = []
    for y_pos, z_scale in y_slices:
        ring = []
        for (x, z) in profile:
            # Taper cabin inward near top
            taper_y = y_pos * (0.86 if z > 1.05 else 1.0)
            taper_z = 0.28 + (z - 0.28) * z_scale if z > 0.7 else z
            ring.append(bm.verts.new((x, taper_y, taper_z)))
        rings.append(ring)

    n = len(profile)
    # Side caps
    bm.faces.new(rings[0])
    bm.faces.new(list(reversed(rings[-1])))
    # Bridge rings
    for r in range(len(rings) - 1):
        for i in range(n):
            j = (i + 1) % n
            bm.faces.new([rings[r][i], rings[r][j], rings[r + 1][j], rings[r + 1][i]])

    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    sub = body.modifiers.new("Subsurf", 'SUBSURF')
    sub.levels = 2
    sub.render_levels = 2
    body.data.materials.append(paint_mat)
    set_smooth(body)

    # Flush tinted greenhouse glass
    glass_profile = [(-1.32, 0.95), (-0.88, 1.31), (0.34, 1.33), (0.94, 0.96)]
    gmesh = bpy.data.meshes.new(name + "_GlassMesh")
    glass = bpy.data.objects.new(name + "_Glass", gmesh)
    bpy.context.collection.objects.link(glass)
    glass.parent = parent
    gbm = bmesh.new()
    gf = [gbm.verts.new((x, -0.76, z)) for (x, z) in glass_profile]
    gb = [gbm.verts.new((x, 0.76, z)) for (x, z) in glass_profile]
    gbm.faces.new(gf)
    gbm.faces.new(list(reversed(gb)))
    for i in range(len(glass_profile)):
        j = (i + 1) % len(glass_profile)
        gbm.faces.new([gf[i], gf[j], gb[j], gb[i]])
    gbm.normal_update()
    gbm.to_mesh(gmesh)
    gbm.free()
    add_bevel(glass, width=0.03, segments=2)
    glass.data.materials.append(glass_mat)
    set_smooth(glass)

    # Grille, rocker trim, mirrors, headlights, taillights
    grille = box(f"{name}_Grille", (2.06, 0.0, 0.44), (0.08, 0.96, 0.16), trim_mat, bevel=0.02)
    grille.parent = parent
    for sy in [-0.90, 0.90]:
        mir = box(f"{name}_Mirror_{sy}", (0.76, sy, 0.94), (0.15, 0.14, 0.08), paint_mat, bevel=0.02)
        mir.parent = parent
    for sy in [-0.56, 0.56]:
        hl = box(f"{name}_Headlight_{sy}", (2.04, sy, 0.60), (0.08, 0.34, 0.09), light_mat, bevel=0.02)
        hl.parent = parent
        tl = box(f"{name}_Taillight_{sy}", (-2.05, sy, 0.66), (0.08, 0.36, 0.09), tail_mat, bevel=0.02)
        tl.parent = parent

    # 4 Wheels
    for wx in [1.30, -1.28]:
        for wy in [-0.84, 0.84]:
            bpy.ops.mesh.primitive_cylinder_add(vertices=32, radius=0.34, depth=0.22, location=(wx, wy, 0.34), rotation=(math.pi / 2, 0, 0))
            tire = bpy.context.active_object
            tire.name = f"{name}_Tire_{wx}_{wy}"
            add_bevel(tire, width=0.028, segments=2)
            tire.data.materials.append(tire_mat)
            set_smooth(tire)
            tire.parent = parent

            bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.21, depth=0.23, location=(wx, wy, 0.34), rotation=(math.pi / 2, 0, 0))
            rim = bpy.context.active_object
            rim.name = f"{name}_Rim_{wx}_{wy}"
            rim.data.materials.append(rim_mat)
            set_smooth(rim)
            rim.parent = parent
    return parent


def build_pothole(loc, dark_pit_mat):
    bpy.ops.mesh.primitive_grid_add(x_subdivisions=28, y_subdivisions=28, size=1.45, location=loc)
    obj = bpy.context.active_object
    obj.name = "RoadPothole"
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    for v in bm.verts:
        r = math.hypot(v.co.x * 0.9, v.co.y * 1.25)
        ang = math.atan2(v.co.y, v.co.x)
        edge = 0.44 + 0.08 * math.sin(3 * ang) + 0.05 * math.cos(5 * ang)
        if r < edge:
            depth = (1.0 - (r / edge) ** 2) * 0.095
            rough = 0.015 * math.sin(14 * v.co.x) * math.cos(14 * v.co.y)
            v.co.z -= (depth + rough)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.materials.append(dark_pit_mat)
    set_smooth(obj)
    return obj


def build_scene(render_still=True):
    clear_scene()
    scene = setup_cycles(samples=72, width=1280, height=800)
    scene.view_settings.exposure = -0.15

    load_hdri_world(scene, "aristea_wreck_puresky", strength=0.85, rotation_z=math.radians(40))

    asphalt = load_pbr_texture("AsphaltCC0", "asphalt_04", scale=(0.35, 0.35, 0.35), normal_strength=0.8, rough_mult=0.95)
    concrete = load_pbr_texture("ConcreteCC0", "brushed_concrete_03", scale=(0.45, 0.45, 0.45), normal_strength=0.6)
    verge_grass = load_pbr_texture("GrassCC0", "leafy_grass", scale=(0.28, 0.28, 0.28), normal_strength=0.7)
    pit_mat = add_noise_bump(new_pbr("PotholeInterior", (0.04, 0.04, 0.045, 1.0), roughness=0.90), scale=55.0, strength=0.22, rough_min=0.80, rough_max=0.96)
    lane_white = new_pbr("LaneWhite", (0.86, 0.85, 0.82, 1.0), roughness=0.65)
    lane_yellow = new_pbr("LaneYellow", (0.86, 0.62, 0.12, 1.0), roughness=0.65)
    car_paint = new_pbr("CarSlatePaint", (0.72, 0.28, 0.16, 1.0), roughness=0.14, metallic=0.72, coat_weight=0.95)
    car_glass = new_pbr("CarGlass", (0.04, 0.06, 0.09, 1.0), roughness=0.04, metallic=0.20, ior=1.52)
    tire_mat = new_pbr("TireRubber", (0.05, 0.05, 0.055, 1.0), roughness=0.82)
    rim_mat = new_pbr("AlloyRim", (0.76, 0.78, 0.80, 1.0), roughness=0.20, metallic=0.94)
    trim_mat = new_pbr("CarTrim", (0.06, 0.06, 0.07, 1.0), roughness=0.45)
    headlight_mat = new_pbr("Headlight", (0.98, 0.98, 1.0, 1.0), roughness=0.1, emission=(0.95, 0.97, 1.0, 1.0), emission_strength=2.5)
    taillight_mat = new_pbr("Taillight", (0.75, 0.06, 0.06, 1.0), roughness=0.18, emission=(0.85, 0.08, 0.08, 1.0), emission_strength=1.5)
    galvanized = new_pbr("GalvanizedSteel", (0.52, 0.54, 0.56, 1.0), roughness=0.36, metallic=0.88)
    camera_body = new_pbr("SensorHousing", (0.88, 0.88, 0.86, 1.0), roughness=0.32)
    atlas_blue = new_pbr("AtlasBlueReticle", (0.10, 0.40, 0.76, 1.0), roughness=0.25, emission=(0.14, 0.50, 0.92, 1.0), emission_strength=1.8)

    box("RoadSurface", (4.0, 0.0, -0.05), (42.0, 8.2, 0.10), asphalt, bevel=0.0, smooth=False)
    box("CurbRight", (4.0, -4.25, 0.06), (42.0, 0.35, 0.16), concrete, bevel=0.02, smooth=False)
    box("CurbLeft", (4.0, 4.25, 0.06), (42.0, 0.35, 0.16), concrete, bevel=0.02, smooth=False)
    box("VergeRight", (4.0, -12.0, -0.02), (42.0, 15.2, 0.08), verge_grass, bevel=0.0, smooth=False)
    box("VergeLeft", (4.0, 12.0, -0.02), (42.0, 15.2, 0.08), verge_grass, bevel=0.0, smooth=False)

    box("EdgeLineR", (4.0, -3.7, 0.003), (40.0, 0.13, 0.006), lane_white, bevel=0.0, smooth=False)
    box("EdgeLineL", (4.0, 3.7, 0.003), (40.0, 0.13, 0.006), lane_white, bevel=0.0, smooth=False)
    for dx in range(-12, 24, 5):
        box(f"CenterDash_{dx}", (float(dx), 0.0, 0.003), (2.3, 0.13, 0.006), lane_yellow, bevel=0.0, smooth=False)

    for gx in range(-12, 24, 4):
        box(f"GuardPost_{gx}", (float(gx), 4.65, 0.38), (0.10, 0.10, 0.76), galvanized, bevel=0.01, smooth=False)
    box("GuardRail", (4.0, 4.58, 0.62), (38.0, 0.08, 0.24), galvanized, bevel=0.02, smooth=False)

    build_pothole((7.6, -1.85, 0.002), pit_mat)

    for rx, ry, sx, sy in [
        (7.6, -2.52, 1.38, 0.028), (7.6, -1.18, 1.38, 0.028),
        (6.91, -1.85, 0.028, 1.38), (8.29, -1.85, 0.028, 1.38),
    ]:
        box(f"HazardFrame_{rx}_{ry}", (rx, ry, 0.014), (sx, sy, 0.012), atlas_blue, bevel=0.003, smooth=False)

    build_vehicle(
        "InspectionCar", (1.6, -1.85, 0.0), 0.02,
        car_paint, car_glass, tire_mat, rim_mat, headlight_mat, taillight_mat, trim_mat
    )

    bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.075, depth=3.8, location=(5.6, -4.55, 1.9))
    mast = bpy.context.active_object
    mast.data.materials.append(galvanized)
    set_smooth(mast)
    box("MastArm", (5.6, -3.9, 3.65), (0.08, 1.35, 0.08), galvanized, bevel=0.01, smooth=False)
    cam_box = box("RoadsideCamera", (5.6, -3.28, 3.55), (0.34, 0.22, 0.18), camera_body, bevel=0.02, smooth=False)
    cam_box.rotation_euler = (0.25, 0.35, -0.45)

    bpy.ops.object.light_add(type='SUN', location=(-10, -12, 14))
    sun = bpy.context.active_object
    sun.data.energy = 2.6
    sun.data.angle = math.radians(1.8)
    look_at(sun, (5.0, -1.5, 0.0))

    bpy.ops.object.camera_add(location=(12.6, -4.4, 2.25))
    cam = bpy.context.active_object
    cam.data.lens = 35.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 6.8
    cam.data.dof.aperture_fstop = 6.3
    look_at(cam, (4.8, -1.5, 0.55))
    scene.camera = cam

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "intelligent_mobility.blend")

    if render_still:
        scene.render.filepath = os.path.join(out_dir, "scene-intelligent-mobility.png")
        bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    # Set clean base colors on CC0-textured materials for lightweight web GLB
    asphalt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.15, 0.16, 1.0)
    concrete.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.47, 0.45, 1.0)
    verge_grass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.31, 0.20, 1.0)

    glb_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "research", "intelligent-mobility.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format='GLB', export_apply=True,
        export_lights=False, export_cameras=True,
        export_image_format='NONE', export_draco_mesh_compression_enable=False,
    )
    print("INTELLIGENT_MOBILITY_GLB_DONE", glb_path)


if __name__ == "__main__":
    build_scene(render_still=True)
