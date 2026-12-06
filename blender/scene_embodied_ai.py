"""Scene 1: Embodied AI — Contemporary indoor living & dining room with real CC0 Poly Haven furniture."""
import math
import os
import sys
import bpy
import bmesh

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import (
    ASSETS_DIR, clear_scene, setup_cycles,
    load_hdri_world, load_pbr_texture, new_pbr, add_noise_bump,
    add_bevel, set_smooth, look_at, import_gltf_at, optimize_and_export_glb,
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
    mesh = bpy.data.meshes.new(name + "_mesh")
    obj = bpy.data.objects.new(name, mesh)
    bpy.context.collection.objects.link(obj)
    obj.location = loc

    bm = bmesh.new()
    profile = [
        (0.0, 0.0), (radius * 0.42, 0.0), (radius * 0.62, height * 0.14),
        (radius * 0.88, height * 0.52), (radius, height * 0.96),
        (radius * 0.96, height), (radius * 0.91, height * 0.94),
        (radius * 0.78, height * 0.48), (radius * 0.44, height * 0.14), (0.0, height * 0.10),
    ]
    verts = [bm.verts.new((r, 0.0, z)) for (r, z) in profile]
    edges = [bm.edges.new((verts[i], verts[i + 1])) for i in range(len(verts) - 1)]
    bmesh.ops.spin(bm, geom=verts + edges, cent=(0.0, 0.0, 0.0), axis=(0.0, 0.0, 1.0), angle=2.0 * math.pi, steps=48, use_merge=True)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=0.0005)
    bm.to_mesh(mesh)
    bm.free()
    obj.data.materials.append(mat)
    set_smooth(obj)
    return obj


def model(name):
    return os.path.join(ASSETS_DIR, "models", name, f"{name}.gltf")


def build_scene(render_still=True):
    clear_scene()
    scene = setup_cycles(samples=96, width=1280, height=800)
    scene.view_settings.exposure = -0.1

    # Warm sunny courtyard HDRI outside + interior studio bounce
    load_hdri_world(scene, "quadrangle_sunny", strength=0.85, rotation_z=math.radians(125))

    # Materials
    oak_floor = load_pbr_texture("OakFloorCC0", "wood_floor", scale=(0.45, 0.45, 0.45), normal_strength=0.75, rough_mult=0.92)
    plaster_wall = add_noise_bump(new_pbr("PlasterWall", (0.91, 0.89, 0.86, 1.0), roughness=0.85), scale=28.0, strength=0.02, rough_min=0.78, rough_max=0.92)
    trim_white = new_pbr("TrimWhite", (0.94, 0.93, 0.91, 1.0), roughness=0.38)
    mullion_black = new_pbr("SteelMullion", (0.07, 0.075, 0.08, 1.0), roughness=0.34, metallic=0.85)
    ochre_rug = add_noise_bump(new_pbr("WovenRug", (0.76, 0.72, 0.65, 1.0), roughness=0.93), scale=85.0, strength=0.11, rough_min=0.88, rough_max=0.97)
    ivory_ceramic = new_pbr("IvoryCeramic", (0.95, 0.93, 0.88, 1.0), roughness=0.09, coat_weight=0.9)
    terracotta_matte = add_noise_bump(new_pbr("TerracottaMatte", (0.62, 0.26, 0.17, 1.0), roughness=0.68), scale=30.0, strength=0.04, rough_min=0.62, rough_max=0.76)
    counter_stone = add_noise_bump(new_pbr("CounterStone", (0.78, 0.77, 0.74, 1.0), roughness=0.25), scale=22.0, strength=0.02, rough_min=0.20, rough_max=0.32)
    exterior_grass = load_pbr_texture("ExteriorGrass", "leafy_grass", scale=(0.25, 0.25, 0.25), normal_strength=0.6)
    atlas_blue = new_pbr("AtlasBluePath", (0.09, 0.36, 0.68, 1.0), roughness=0.25, emission=(0.12, 0.44, 0.84, 1.0), emission_strength=1.2)

    # Architectural thin glass
    glass_mat = bpy.data.materials.new("ArchitecturalGlass")
    glass_mat.use_nodes = True
    gnt = glass_mat.node_tree
    gnt.nodes.clear()
    g_out = gnt.nodes.new("ShaderNodeOutputMaterial")
    g_mix = gnt.nodes.new("ShaderNodeMixShader")
    g_trans = gnt.nodes.new("ShaderNodeBsdfTransparent")
    g_gloss = gnt.nodes.new("ShaderNodeBsdfGlossy")
    g_gloss.inputs["Roughness"].default_value = 0.03
    g_mix.inputs["Fac"].default_value = 0.07
    gnt.links.new(g_trans.outputs["BSDF"], g_mix.inputs[1])
    gnt.links.new(g_gloss.outputs["BSDF"], g_mix.inputs[2])
    gnt.links.new(g_mix.outputs["Shader"], g_out.inputs["Surface"])

    # Exterior courtyard patio, landscaping & campus building outside the floor-to-ceiling window
    pavers = load_pbr_texture("ExteriorPavers", "concrete_pavers_02", scale=(0.45, 0.45, 0.45), normal_strength=0.6)
    box("ExteriorPatio", (2.5, 9.2, -0.04), (10.0, 3.4, 0.08), pavers, bevel=0.0, smooth=False)
    box("ExteriorGround", (2.5, 22.0, -0.08), (36.0, 26.0, 0.10), exterior_grass, bevel=0.0, smooth=False)
    import_gltf_at(model("tree_small_02"), loc=(3.2, 11.8, -0.03), rot_z=0.5, scale=0.95, name_prefix="WindowTree1")
    import_gltf_at(model("tree_small_02"), loc=(-0.8, 13.5, -0.03), rot_z=1.8, scale=1.05, name_prefix="WindowTree2")
    import_gltf_at(os.path.join(ASSETS_DIR, "models", "campus_building_3s.glb"), loc=(3.5, 24.5, -0.03), rot_z=math.pi, scale=0.85, name_prefix="ExteriorCourtyardBldg")

    # Room shell (hardwood floor + plaster walls + floor-to-ceiling architectural window)
    box("Floor", (0.0, 2.75, -0.05), (9.4, 11.0, 0.10), oak_floor, bevel=0.0, smooth=False)
    box("Ceiling", (0.0, 2.75, 3.05), (9.4, 11.0, 0.10), plaster_wall, bevel=0.0, smooth=False)
    box("WallLeft", (-4.65, 2.75, 1.5), (0.14, 11.0, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("WallRight", (4.65, 2.75, 1.5), (0.14, 11.0, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallLeft", (-1.95, 7.55, 1.5), (5.4, 0.16, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallRight", (4.25, 7.55, 1.5), (0.9, 0.16, 3.0), plaster_wall, bevel=0.0, smooth=False)
    box("BackWallHeader", (2.25, 7.55, 2.82), (3.1, 0.16, 0.36), plaster_wall, bevel=0.0, smooth=False)

    # Floor-to-ceiling black steel window frame + mullions + glass (X: 0.75..3.80, Z: 0.0..2.64)
    box("WinFrameTop", (2.275, 7.54, 2.63), (3.08, 0.18, 0.06), mullion_black, bevel=0.003, smooth=False)
    box("WinFrameBot", (2.275, 7.54, 0.03), (3.08, 0.18, 0.06), mullion_black, bevel=0.003, smooth=False)
    for mx in [0.76, 1.77, 2.78, 3.79]:
        box(f"WinMullion_{mx}", (mx, 7.54, 1.33), (0.05, 0.14, 2.60), mullion_black, bevel=0.003, smooth=False)
    box("WinGlass", (2.275, 7.55, 1.33), (3.0, 0.008, 2.58), glass_mat, bevel=0.0, smooth=False)

    # Baseboards
    box("BaseboardL", (-4.57, 2.75, 0.055), (0.02, 10.8, 0.11), trim_white, bevel=0.003, smooth=False)
    box("BaseboardR", (4.57, 2.75, 0.055), (0.02, 10.8, 0.11), trim_white, bevel=0.003, smooth=False)
    box("BaseboardBack", (-1.95, 7.46, 0.055), (5.4, 0.02, 0.11), trim_white, bevel=0.003, smooth=False)

    # Living room: Woven rug + CC0 Sofa_02 + CC0 Round Coffee Table + CC0 Potted Plant
    box("LivingRug", (-1.85, 1.65, 0.008), (2.7, 2.4, 0.016), ochre_rug, bevel=0.006)
    import_gltf_at(model("sofa_02"), loc=(-2.55, 1.65, 0.0), rot_z=-math.pi / 2, scale=1.06, name_prefix="LivingSofa")
    import_gltf_at(model("coffee_table_round_01"), loc=(-1.35, 1.65, 0.0), rot_z=0.3, scale=0.80, name_prefix="CoffeeTable")
    import_gltf_at(model("ceramic_pot"), loc=(-1.35, 1.65, 0.40), rot_z=0.0, scale=0.75, name_prefix="CoffeeDecor")
    import_gltf_at(model("potted_plant_01"), loc=(-3.55, 3.15, 0.0), rot_z=0.4, scale=1.15, name_prefix="LivingPlant")

    # Distractor zone: Kitchen counter (left-back) + framed wall art + terracotta bowl
    box("CounterBody", (-2.45, 5.75, 0.44), (1.85, 0.78, 0.88), trim_white, bevel=0.012, smooth=False)
    box("CounterTop", (-2.45, 5.75, 0.90), (1.92, 0.84, 0.05), counter_stone, bevel=0.01)
    lathe_bowl("PlasticBowl", (-2.05, 5.68, 0.925), radius=0.145, height=0.11, mat=terracotta_matte)
    import_gltf_at(model("fancy_picture_frame_01"), loc=(-2.35, 7.44, 1.68), rot_z=0.0, scale=1.15, name_prefix="WallArt")

    # Target zone: CC0 Dining Table + 4× CC0 Dining Chairs + Ivory Ceramic Bowl next to window
    tx, ty = 2.05, 5.45
    import_gltf_at(model("dining_table"), loc=(tx, ty, 0.0), rot_z=0.0, scale=0.92, name_prefix="DiningTable")
    for idx, (cx, cy, rz) in enumerate([
        (tx - 0.55, ty - 0.82, 0.08),
        (tx + 0.45, ty - 0.82, -0.06),
        (tx - 0.55, ty + 0.82, math.pi - 0.05),
        (tx + 0.45, ty + 0.82, math.pi + 0.06),
    ]):
        import_gltf_at(model("dining_chair_02"), loc=(cx, cy, 0.0), rot_z=rz, scale=1.0, name_prefix=f"DiningChair_{idx}")

    # Dining table top is at ~0.81m after 0.92 scale
    bowl_pos = (1.92, 5.15, 0.81)
    lathe_bowl("CeramicBowl", bowl_pos, radius=0.155, height=0.11, mat=ivory_ceramic)
    bpy.ops.mesh.primitive_torus_add(
        major_radius=0.22, minor_radius=0.006, major_segments=48, minor_segments=12,
        location=(bowl_pos[0], bowl_pos[1], 0.814)
    )
    bpy.context.active_object.data.materials.append(atlas_blue)

    # CC0 Calathea plant in dining corner + Right-wall credenza & armchair for architectural depth
    import_gltf_at(model("calathea_orbifolia_01"), loc=(3.95, 6.75, 0.0), rot_z=0.2, scale=1.35, name_prefix="DiningPlant")
    import_gltf_at(model("modern_wooden_cabinet"), loc=(4.15, 3.6, 0.0), rot_z=-math.pi / 2, scale=1.05, name_prefix="Sideboard")
    import_gltf_at(model("book_encyclopedia_set_01"), loc=(4.15, 3.25, 0.74), rot_z=-math.pi / 2, scale=1.0, name_prefix="SideboardBooks")
    import_gltf_at(model("potted_plant_02"), loc=(4.15, 4.15, 0.74), rot_z=0.4, scale=0.85, name_prefix="SideboardPlant")
    import_gltf_at(model("modern_arm_chair_01"), loc=(-0.15, 2.55, 0.0), rot_z=-2.35, scale=1.0, name_prefix="AccentChair")

    # Recessed architectural ceiling downlights
    for lx, ly in [(-1.8, 2.2), (1.8, 2.2), (-1.8, 5.2), (1.8, 5.2)]:
        box(f"Downlight_{lx}_{ly}", (lx, ly, 2.99), (0.14, 0.14, 0.02), mullion_black, bevel=0.003, smooth=False)

    # Subtle navigation trajectory curve from living room past sofa toward dining table
    curve_data = bpy.data.curves.new("NavPath", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = 0.015
    curve_data.bevel_resolution = 4
    spline = curve_data.splines.new('BEZIER')
    pts = [(-1.0, 0.35, 0.022), (-0.75, 2.25, 0.022), (-0.05, 3.85, 0.022), (0.88, 5.05, 0.022)]
    spline.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = spline.bezier_points[i]
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    path_obj = bpy.data.objects.new("NavPathObj", curve_data)
    path_obj.data.materials.append(atlas_blue)
    bpy.context.collection.objects.link(path_obj)

    # Sunlight streaming through floor-to-ceiling window + soft interior bounce
    bpy.ops.object.light_add(type='SUN', location=(4.5, 11.5, 4.5))
    sun = bpy.context.active_object
    sun.data.energy = 3.2
    sun.data.angle = math.radians(2.8)
    look_at(sun, (0.5, 4.2, 0.5))

    bpy.ops.object.light_add(type='AREA', location=(2.25, 7.3, 1.5))
    win_area = bpy.context.active_object
    win_area.data.energy = 115.0
    win_area.data.size = 2.6
    win_area.data.color = (0.94, 0.97, 1.0)
    look_at(win_area, (-0.2, 3.2, 0.8))

    bpy.ops.object.light_add(type='AREA', location=(-1.4, 1.8, 2.75))
    fill_area = bpy.context.active_object
    fill_area.data.energy = 60.0
    fill_area.data.size = 3.5
    fill_area.data.color = (1.0, 0.96, 0.91)
    look_at(fill_area, (-0.3, 4.0, 0.8))

    # Editorial architectural camera
    bpy.ops.object.camera_add(location=(-0.75, -1.65, 1.80))
    cam = bpy.context.active_object
    cam.data.lens = 24.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 6.5
    cam.data.dof.aperture_fstop = 6.3
    look_at(cam, (-0.10, 4.5, 0.82))
    scene.camera = cam

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "embodied_ai.blend")

    if render_still:
        scene.render.filepath = os.path.join(out_dir, "scene-embodied-ai.png")
        bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    glb_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "research", "embodied-ai.glb")
    optimize_and_export_glb(glb_path, max_tex=512, drop_prefixes=("WindowTree",))
    print("EMBODIED_AI_REBUILT", glb_path)


if __name__ == "__main__":
    build_scene(render_still=True)
