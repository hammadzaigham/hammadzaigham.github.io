"""Generate and render Scene 1: Embodied AI (DyGRAV Figure 4 indoor environment)."""
import math
import os
import sys
import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import (
    clear_scene, setup_cycles, new_pbr, add_noise_bump,
    add_wood_material, add_bevel, set_smooth, look_at,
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


def lathe_bowl(name, loc, radius, height, mat):
    """Create a realistic thick-walled ceramic or matte bowl via spin/lathe."""
    mesh = bpy.data.meshes.new(name + "_mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc

    bm = bmesh.new()
    profile = [
        (0.0, 0.0),
        (radius * 0.42, 0.0),
        (radius * 0.62, height * 0.14),
        (radius * 0.88, height * 0.52),
        (radius, height * 0.96),
        (radius * 0.96, height),
        (radius * 0.91, height * 0.94),
        (radius * 0.78, height * 0.48),
        (radius * 0.44, height * 0.14),
        (0.0, height * 0.10),
    ]
    verts = [bm.verts.new((r, 0.0, z)) for (r, z) in profile]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(
        bm,
        geom=verts + edges,
        cent=(0.0, 0.0, 0.0),
        axis=(0.0, 0.0, 1.0),
        angle=2.0 * math.pi,
        steps=48,
        use_merge=True,
    )
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(mesh)
    bm.free()

    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def build_scene():
    clear_scene()
    scene = setup_cycles(samples=72, width=1280, height=800)
    scene.view_settings.exposure = -0.35

    # World: crisp morning daylight sky (scaled for physical sky radiance)
    world = bpy.data.worlds.new("EmbodiedWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(24)
    sky.sun_rotation = math.radians(125)
    sky.air_density = 1.1
    bg.inputs["Strength"].default_value = 0.08
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])

    # Materials
    oak_floor = add_wood_material("OakFloor", (0.34, 0.22, 0.13, 1.0), (0.21, 0.13, 0.07, 1.0), roughness=0.40, scale=4.5)
    oak_furniture = add_wood_material("OakFurniture", (0.42, 0.28, 0.16, 1.0), (0.28, 0.18, 0.10, 1.0), roughness=0.35, scale=5.5)
    plaster_wall = add_noise_bump(new_pbr("PlasterWall", (0.86, 0.84, 0.80, 1.0), roughness=0.84), scale=28.0, strength=0.025, rough_min=0.78, rough_max=0.92)
    trim_white = new_pbr("TrimWhite", (0.92, 0.91, 0.89, 1.0), roughness=0.42)
    sage_fabric = add_noise_bump(new_pbr("SageFabric", (0.24, 0.34, 0.30, 1.0), roughness=0.88), scale=65.0, strength=0.08, rough_min=0.82, rough_max=0.95)
    ochre_rug = add_noise_bump(new_pbr("OchreRug", (0.66, 0.54, 0.37, 1.0), roughness=0.92), scale=75.0, strength=0.10, rough_min=0.86, rough_max=0.97)
    ivory_ceramic = new_pbr("IvoryCeramic", (0.95, 0.93, 0.88, 1.0), roughness=0.10, coat_weight=0.85)
    terracotta_matte = add_noise_bump(new_pbr("TerracottaMatte", (0.62, 0.26, 0.17, 1.0), roughness=0.68), scale=30.0, strength=0.04, rough_min=0.62, rough_max=0.76)
    counter_stone = add_noise_bump(new_pbr("CounterStone", (0.76, 0.75, 0.72, 1.0), roughness=0.28), scale=22.0, strength=0.02, rough_min=0.22, rough_max=0.35)
    brass_mat = new_pbr("BrushedBrass", (0.72, 0.56, 0.30, 1.0), roughness=0.28, metallic=0.92)
    plant_leaf = new_pbr("PlantLeaf", (0.15, 0.31, 0.16, 1.0), roughness=0.45)
    lamp_shade = new_pbr("LampShade", (0.95, 0.89, 0.78, 1.0), roughness=0.7, emission=(1.0, 0.86, 0.65, 1.0), emission_strength=1.0)
    atlas_blue = new_pbr("AtlasBluePath", (0.09, 0.36, 0.68, 1.0), roughness=0.25, emission=(0.12, 0.44, 0.84, 1.0), emission_strength=1.1)

    # Architectural thin glass (no refraction blob)
    glass_mat = bpy.data.materials.new("ArchitecturalGlass")
    glass_mat.use_nodes = True
    gnt = glass_mat.node_tree
    gnt.nodes.clear()
    g_out = gnt.nodes.new("ShaderNodeOutputMaterial")
    g_mix = gnt.nodes.new("ShaderNodeMixShader")
    g_trans = gnt.nodes.new("ShaderNodeBsdfTransparent")
    g_gloss = gnt.nodes.new("ShaderNodeBsdfGlossy")
    g_gloss.inputs["Roughness"].default_value = 0.04
    g_mix.inputs["Fac"].default_value = 0.08
    gnt.links.new(g_trans.outputs["BSDF"], g_mix.inputs[1])
    gnt.links.new(g_gloss.outputs["BSDF"], g_mix.inputs[2])
    gnt.links.new(g_mix.outputs["Shader"], g_out.inputs["Surface"])

    # Room shell (flat shading on architectural planes so no corner shading artifacts)
    box("Floor", (0.0, 2.75, -0.05), (9.2, 11.0, 0.10), oak_floor, bevel=0.0, smooth=False)
    box("Ceiling", (0.0, 2.75, 3.05), (9.2, 11.0, 0.10), plaster_wall, bevel=0.0, smooth=False)
    box("WallLeft", (-4.55, 2.75, 1.5), (0.12, 11.0, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("WallRight", (4.55, 2.75, 1.5), (0.12, 11.0, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallLeft", (-1.75, 7.55, 1.5), (5.5, 0.14, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallRight", (4.1, 7.55, 1.5), (1.0, 0.14, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallBelowWin", (2.3, 7.55, 0.375), (2.6, 0.14, 0.75), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallAboveWin", (2.3, 7.55, 2.775), (2.6, 0.14, 0.45), plaster_wall, bevel=0.0, smooth=False)

    # Window frame + mullions + thin architectural glass
    box("WinFrameTop", (2.3, 7.53, 2.53), (2.64, 0.16, 0.06), trim_white, bevel=0.004, smooth=False)
    box("WinFrameBot", (2.3, 7.53, 0.77), (2.68, 0.20, 0.06), trim_white, bevel=0.004, smooth=False)
    box("WinFrameL", (1.02, 7.53, 1.65), (0.06, 0.16, 1.80), trim_white, bevel=0.004, smooth=False)
    box("WinFrameR", (3.58, 7.53, 1.65), (0.06, 0.16, 1.80), trim_white, bevel=0.004, smooth=False)
    box("WinMullion", (2.3, 7.53, 1.65), (0.04, 0.10, 1.76), trim_white, bevel=0.003, smooth=False)
    box("WinGlass", (2.3, 7.55, 1.65), (2.52, 0.008, 1.72), glass_mat, bevel=0.0, smooth=False)

    # Baseboards
    box("BaseboardL", (-4.48, 2.75, 0.06), (0.02, 10.8, 0.12), trim_white, bevel=0.003, smooth=False)
    box("BaseboardR", (4.48, 2.75, 0.06), (0.02, 10.8, 0.12), trim_white, bevel=0.003, smooth=False)
    box("BaseboardBack", (-1.75, 7.47, 0.06), (5.5, 0.02, 0.12), trim_white, bevel=0.003, smooth=False)

    # Living room: Area rug + Sage couch (left foreground, clearly visible in frame)
    box("LivingRug", (-1.85, 1.65, 0.012), (2.6, 2.2, 0.024), ochre_rug, bevel=0.008)
    box("CouchBase", (-2.65, 1.65, 0.22), (0.95, 2.20, 0.16), sage_fabric, bevel=0.02)
    for i, cy in enumerate([0.95, 1.65, 2.35]):
        box(f"CouchSeat_{i}", (-2.58, cy, 0.36), (0.82, 0.68, 0.14), sage_fabric, bevel=0.03)
        box(f"CouchBack_{i}", (-2.96, cy, 0.62), (0.20, 0.67, 0.44), sage_fabric, bevel=0.03)
    box("CouchArmL", (-2.62, 0.50, 0.46), (0.92, 0.14, 0.44), sage_fabric, bevel=0.025)
    box("CouchArmR", (-2.62, 2.80, 0.46), (0.92, 0.14, 0.44), sage_fabric, bevel=0.025)
    for lx, ly in [(-2.22, 0.62), (-2.22, 2.68), (-3.04, 0.62), (-3.04, 2.68)]:
        box(f"CouchLeg_{lx}_{ly}", (lx, ly, 0.07), (0.05, 0.05, 0.14), oak_furniture, bevel=0.006)

    # Floor lamp beside couch
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=0.16, depth=0.03, location=(-3.25, 3.15, 0.015))
    bpy.context.active_object.data.materials.append(brass_mat)
    bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=0.018, depth=1.50, location=(-3.25, 3.15, 0.76))
    bpy.context.active_object.data.materials.append(brass_mat)
    bpy.ops.mesh.primitive_cone_add(vertices=32, radius1=0.22, radius2=0.14, depth=0.28, location=(-3.25, 3.15, 1.56))
    bpy.context.active_object.data.materials.append(lamp_shade)

    # Distractor zone: Kitchen counter (left-back) with terracotta/plastic bowl
    box("CounterBody", (-2.45, 5.75, 0.44), (1.80, 0.78, 0.88), trim_white, bevel=0.012, smooth=False)
    box("CounterTop", (-2.45, 5.75, 0.90), (1.86, 0.84, 0.05), counter_stone, bevel=0.01)
    lathe_bowl("PlasticBowl", (-2.05, 5.68, 0.925), radius=0.145, height=0.11, mat=terracotta_matte)

    # Target zone: Dining table + oak chairs + ivory ceramic bowl next to the window
    tx, ty = 2.05, 5.55
    box("DiningTableTop", (tx, ty, 0.76), (1.75, 1.08, 0.055), oak_furniture, bevel=0.012)
    for lx in [tx - 0.75, tx + 0.75]:
        for ly in [ty - 0.42, ty + 0.42]:
            box(f"TableLeg_{lx}_{ly}", (lx, ly, 0.37), (0.06, 0.06, 0.74), oak_furniture, bevel=0.006)

    for idx, (cx, cy, rot_z) in enumerate([
        (tx - 0.38, ty - 0.72, 0.08),
        (tx + 0.42, ty - 0.72, -0.06),
        (tx - 0.38, ty + 0.72, math.pi - 0.05),
        (tx + 1.08, ty, -math.pi / 2),
    ]):
        seat = box(f"ChairSeat_{idx}", (cx, cy, 0.45), (0.44, 0.44, 0.04), oak_furniture, bevel=0.008)
        seat.rotation_euler.z = rot_z
        back = box(f"ChairBack_{idx}", (cx - 0.19 * math.sin(rot_z), cy - 0.19 * math.cos(rot_z), 0.72), (0.42, 0.035, 0.48), oak_furniture, bevel=0.008)
        back.rotation_euler.z = rot_z
        for dx in [-0.18, 0.18]:
            for dy in [-0.18, 0.18]:
                rx = cx + dx * math.cos(rot_z) - dy * math.sin(rot_z)
                ry = cy + dx * math.sin(rot_z) + dy * math.cos(rot_z)
                leg = box(f"ChairLeg_{idx}_{dx}_{dy}", (rx, ry, 0.225), (0.035, 0.035, 0.45), oak_furniture, bevel=0.004)
                leg.rotation_euler.z = rot_z

    # Target: Ivory ceramic bowl on dining table next to the window
    bowl_pos = (1.58, 5.38, 0.788)
    lathe_bowl("CeramicBowl", bowl_pos, radius=0.16, height=0.115, mat=ivory_ceramic)

    # Subtle target indicator ring around ceramic bowl on table surface
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.23, minor_radius=0.006,
        major_segments=48, minor_segments=12,
        location=(bowl_pos[0], bowl_pos[1], 0.791)
    )
    bpy.context.active_object.data.materials.append(atlas_blue)

    # Potted plant in dining corner
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.18, depth=0.36, location=(3.85, 6.75, 0.18))
    bpy.context.active_object.data.materials.append(terracotta_matte)
    for a in range(7):
        ang = a * (2 * math.pi / 7)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.16, location=(3.85 + 0.14 * math.cos(ang), 6.75 + 0.14 * math.sin(ang), 0.58 + (a % 3) * 0.11))
        leaf = bpy.context.active_object
        leaf.scale = (1.1, 0.45, 1.8)
        leaf.rotation_euler = (0.35 * math.sin(ang), -0.35 * math.cos(ang), ang)
        leaf.data.materials.append(plant_leaf)
        set_smooth(leaf)

    # Navigation trajectory curving past the couch toward the dining table (clear of chair legs)
    curve_data = bpy.data.curves.new("NavPath", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.015
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new('BEZIER')
    pts = [(-1.35, 0.4, 0.025), (-1.15, 2.4, 0.025), (-0.2, 3.85, 0.025), (0.85, 5.10, 0.025)]
    spline.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = spline.bezier_points[i]
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    path_obj = bpy.data.objects.new("NavPathObj", curve_data)
    path_obj.data.materials.append(atlas_blue)
    bpy.context.collection.objects.link(path_obj)

    # Lighting: Warm sun through window + balanced interior fill
    bpy.ops.object.light_add(type='SUN', location=(4.5, 9.5, 4.2))
    sun = bpy.context.active_object
    sun.data.energy = 2.6
    sun.data.angle = math.radians(3.5)
    look_at(sun, (1.2, 4.2, 0.5))

    bpy.ops.object.light_add(type='AREA', location=(2.3, 7.3, 1.7))
    win_area = bpy.context.active_object
    win_area.data.energy = 120.0
    win_area.data.size = 2.2
    win_area.data.color = (0.94, 0.97, 1.0)
    look_at(win_area, (0.0, 3.2, 0.8))

    bpy.ops.object.light_add(type='AREA', location=(-1.5, 1.2, 2.7))
    fill_area = bpy.context.active_object
    fill_area.data.energy = 65.0
    fill_area.data.size = 3.5
    fill_area.data.color = (1.0, 0.96, 0.90)
    look_at(fill_area, (-0.2, 4.2, 0.8))

    # Camera: wider 24mm lens pulled back so couch, navigation path, counter bowl, dining table bowl, and window are all clearly framed
    bpy.ops.object.camera_add(location=(-0.75, -1.65, 1.65))
    cam = bpy.context.active_object
    cam.data.lens = 24.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 6.4
    cam.data.dof.aperture_fstop = 6.3
    look_at(cam, (-0.10, 4.45, 0.78))
    scene.camera = cam

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "embodied_ai.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    scene.render.filepath = os.path.join(out_dir, "scene-embodied-ai.png")
    bpy.ops.render.render(write_still=True)

    glb_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "research", "embodied-ai.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path,
        export_format='GLB',
        export_apply=True,
        export_lights=False,
        export_cameras=True,
        export_draco_mesh_compression_enable=False,
    )
    print("EMBODIED_AI_DONE", scene.render.filepath, glb_path)


if __name__ == "__main__":
    build_scene()
