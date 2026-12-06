"""Generate, render, and export Scene 3: Trusted Systems (EV + DWC pad + GLB)."""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import (
    clear_scene, setup_cycles, load_hdri_world,
    load_pbr_texture, new_pbr, set_smooth, look_at,
)
from scene_intelligent_mobility import box, build_vehicle


def bezier_arc(name, pts, radius, mat):
    curve_data = bpy.data.curves.new(name + "_curve", type='CURVE')
    curve_data.dimensions = '3D'
    curve_data.bevel_depth = radius
    curve_data.bevel_resolution = 5
    spline = curve_data.splines.new('BEZIER')
    spline.bezier_points.add(len(pts) - 1)
    for i, p in enumerate(pts):
        bp = spline.bezier_points[i]
        bp.co = p
        bp.handle_left_type = 'AUTO'
        bp.handle_right_type = 'AUTO'
    obj = bpy.data.objects.new(name, curve_data)
    obj.data.materials.append(mat)
    bpy.context.collection.objects.link(obj)
    return obj


def build_scene(render_still=True):
    clear_scene()
    scene = setup_cycles(samples=72, width=1280, height=800)
    scene.view_settings.exposure = -0.15

    load_hdri_world(scene, "aristea_wreck_puresky", strength=0.80, rotation_z=math.radians(110))

    asphalt = load_pbr_texture("ChargingAsphaltCC0", "asphalt_04", scale=(0.35, 0.35, 0.35), normal_strength=0.75)
    concrete = load_pbr_texture("CurbConcreteCC0", "brushed_concrete_03", scale=(0.45, 0.45, 0.45), normal_strength=0.6)
    verge_grass = load_pbr_texture("GrassCC0", "leafy_grass", scale=(0.28, 0.28, 0.28), normal_strength=0.7)
    lane_white = new_pbr("BayLineWhite", (0.86, 0.86, 0.84, 1.0), roughness=0.62)
    ev_paint = new_pbr("EVPearlWhite", (0.86, 0.89, 0.92, 1.0), roughness=0.14, metallic=0.25, coat_weight=0.95)
    ev_glass = new_pbr("EVGlass", (0.04, 0.06, 0.09, 1.0), roughness=0.04, metallic=0.20, ior=1.52)
    tire_mat = new_pbr("EVTires", (0.05, 0.05, 0.055, 1.0), roughness=0.82)
    rim_mat = new_pbr("EVRims", (0.72, 0.74, 0.77, 1.0), roughness=0.20, metallic=0.92)
    trim_mat = new_pbr("EVTrim", (0.06, 0.06, 0.07, 1.0), roughness=0.45)
    headlight_mat = new_pbr("EVHeadlight", (0.96, 0.98, 1.0, 1.0), roughness=0.1, emission=(0.95, 0.97, 1.0, 1.0), emission_strength=2.6)
    taillight_mat = new_pbr("EVTaillight", (0.75, 0.06, 0.06, 1.0), roughness=0.18, emission=(0.85, 0.08, 0.08, 1.0), emission_strength=1.5)
    pad_housing = new_pbr("PadComposite", (0.16, 0.18, 0.21, 1.0), roughness=0.38, metallic=0.35)
    copper_coil = new_pbr("CopperCoil", (0.76, 0.42, 0.22, 1.0), roughness=0.24, metallic=0.94)
    rsu_metal = new_pbr("RSUMetal", (0.56, 0.58, 0.62, 1.0), roughness=0.32, metallic=0.88)
    cabinet_mat = new_pbr("BackendCabinet", (0.74, 0.75, 0.77, 1.0), roughness=0.42)
    atlas_blue = new_pbr("AuthArcBlue", (0.10, 0.42, 0.82, 1.0), roughness=0.20, emission=(0.16, 0.56, 0.98, 1.0), emission_strength=2.4)

    box("RoadBase", (4.0, 0.0, -0.05), (40.0, 7.6, 0.10), asphalt, bevel=0.0, smooth=False)
    box("Curb", (4.0, -3.95, 0.08), (40.0, 0.45, 0.20), concrete, bevel=0.02, smooth=False)
    box("Sidewalk", (4.0, -6.5, 0.04), (40.0, 4.7, 0.12), concrete, bevel=0.0, smooth=False)
    box("VergeLeft", (4.0, 12.0, -0.02), (40.0, 16.4, 0.08), verge_grass, bevel=0.0, smooth=False)
    box("VergeRight", (4.0, -14.0, -0.02), (40.0, 11.4, 0.08), verge_grass, bevel=0.0, smooth=False)
    box("LaneEdgeR", (4.0, -3.3, 0.003), (38.0, 0.12, 0.006), lane_white, bevel=0.0, smooth=False)
    box("LaneEdgeL", (4.0, 3.3, 0.003), (38.0, 0.12, 0.006), lane_white, bevel=0.0, smooth=False)

    px, py = 6.2, -1.35
    box("DWCPadFrame", (px, py, 0.008), (2.3, 1.45, 0.025), pad_housing, bevel=0.015, smooth=False)
    for cw, cd in [(1.8, 1.05), (1.35, 0.72), (0.9, 0.40)]:
        box(f"Coil_{cw}", (px, py, 0.022), (cw, cd, 0.008), copper_coil, bevel=0.003, smooth=False)
    box("PadStatusBar", (px - 1.05, py, 0.024), (0.05, 1.20, 0.006), atlas_blue, bevel=0.002, smooth=False)

    # Concentric induction / authorization rings on pad surface
    for r in [1.15, 1.55]:
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r, minor_radius=0.012, major_segments=48, minor_segments=8,
            location=(px, py, 0.025)
        )
        ring = bpy.context.active_object
        ring.scale = (1.15, 0.82, 1.0)
        ring.data.materials.append(atlas_blue)

    build_vehicle(
        "ElectricVehicle", (1.2, -1.35, 0.0), 0.0,
        ev_paint, ev_glass, tire_mat, rim_mat, headlight_mat, taillight_mat, trim_mat
    )

    rsu_x, rsu_y = 4.6, -4.35
    bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.075, depth=3.6, location=(rsu_x, rsu_y, 1.8))
    pole = bpy.context.active_object
    pole.data.materials.append(rsu_metal)
    set_smooth(pole)
    box("RSUEnclosure", (rsu_x, rsu_y + 0.12, 2.55), (0.34, 0.22, 0.46), cabinet_mat, bevel=0.02, smooth=False)
    box("RSUAntenna", (rsu_x, rsu_y + 0.08, 3.55), (0.42, 0.10, 0.28), rsu_metal, bevel=0.015, smooth=False)
    box("RSUStatusLED", (rsu_x, rsu_y + 0.23, 2.70), (0.18, 0.02, 0.03), atlas_blue, bevel=0.004, smooth=False)

    box("BackendCabinet", (6.6, -4.85, 0.70), (1.15, 0.65, 1.40), cabinet_mat, bevel=0.025, smooth=False)
    box("CabinetBase", (6.6, -4.85, 0.06), (1.25, 0.75, 0.12), concrete, bevel=0.01, smooth=False)

    bezier_arc("PreAuthArc", [(1.9, -1.35, 1.38), (3.3, -2.8, 2.75), (rsu_x, rsu_y + 0.12, 3.45)], 0.022, atlas_blue)
    bezier_arc("PadKeyArc", [(rsu_x, rsu_y + 0.12, 3.35), (5.5, -2.9, 1.85), (px - 0.5, py, 0.15)], 0.020, atlas_blue)

    bpy.ops.object.light_add(type='SUN', location=(-8, -10, 12))
    sun = bpy.context.active_object
    sun.data.energy = 2.6
    sun.data.angle = math.radians(2.0)
    look_at(sun, (4.5, -2.0, 0.0))

    bpy.ops.object.camera_add(location=(11.2, -0.35, 2.25))
    cam = bpy.context.active_object
    cam.data.lens = 32.0
    cam.data.dof.use_dof = True
    cam.data.dof.focus_distance = 6.8
    cam.data.dof.aperture_fstop = 6.3
    look_at(cam, (3.8, -2.2, 0.90))
    scene.camera = cam

    out_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "renders")
    os.makedirs(out_dir, exist_ok=True)
    blend_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "trusted_systems.blend")

    if render_still:
        scene.render.filepath = os.path.join(out_dir, "scene-trusted-systems.png")
        bpy.ops.render.render(write_still=True)

    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    asphalt.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.14, 0.15, 0.16, 1.0)
    concrete.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.48, 0.47, 0.45, 1.0)
    verge_grass.node_tree.nodes["Principled BSDF"].inputs["Base Color"].default_value = (0.24, 0.31, 0.20, 1.0)

    glb_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "public", "research", "trusted-systems.glb")
    bpy.ops.export_scene.gltf(
        filepath=glb_path, export_format='GLB', export_apply=True,
        export_lights=False, export_cameras=True,
        export_image_format='NONE', export_draco_mesh_compression_enable=False,
    )
    print("TRUSTED_SYSTEMS_GLB_DONE", glb_path)


if __name__ == "__main__":
    build_scene(render_still=True)
