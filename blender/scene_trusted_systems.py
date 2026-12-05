"""Generate and render Scene 3: Trusted Systems (DWC-FastAuth EV charging environment)."""
import math
import os
import sys
import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from materials import (
    clear_scene, setup_cycles, new_pbr, add_noise_bump,
    set_smooth, look_at,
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


def build_scene():
    clear_scene()
    scene = setup_cycles(samples=72, width=1280, height=800)
    scene.view_settings.exposure = -0.25

    world = bpy.data.worlds.new("TrustedWorld")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(20)
    sky.sun_rotation = math.radians(60)
    bg.inputs["Strength"].default_value = 0.065
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])

    asphalt = add_noise_bump(new_pbr("ChargingAsphalt", (0.12, 0.125, 0.135, 1.0), roughness=0.76), scale=45.0, strength=0.12, rough_min=0.66, rough_max=0.88)
    concrete = add_noise_bump(new_pbr("CurbConcrete", (0.54, 0.54, 0.52, 1.0), roughness=0.80), scale=26.0, strength=0.07, rough_min=0.72, rough_max=0.90)
    verge_grass = add_noise_bump(new_pbr("VergeGrass", (0.18, 0.24, 0.14, 1.0), roughness=0.92), scale=40.0, strength=0.16, rough_min=0.85, rough_max=0.98)
    lane_white = new_pbr("BayLineWhite", (0.86, 0.86, 0.84, 1.0), roughness=0.62)
    ev_paint = new_pbr("EVPearlWhite", (0.84, 0.87, 0.90, 1.0), roughness=0.15, metallic=0.25, coat_weight=0.95)
    ev_glass = new_pbr("EVGlass", (0.03, 0.04, 0.06, 1.0), roughness=0.03, metallic=0.15, ior=1.52)
    tire_mat = new_pbr("EVTires", (0.04, 0.04, 0.045, 1.0), roughness=0.82)
    rim_mat = new_pbr("EVRims", (0.65, 0.68, 0.72, 1.0), roughness=0.22, metallic=0.92)
    headlight_mat = new_pbr("EVHeadlight", (0.96, 0.98, 1.0, 1.0), roughness=0.1, emission=(0.95, 0.97, 1.0, 1.0), emission_strength=2.6)
    taillight_mat = new_pbr("EVTaillight", (0.75, 0.06, 0.06, 1.0), roughness=0.18, emission=(0.85, 0.08, 0.08, 1.0), emission_strength=1.5)
    pad_housing = new_pbr("PadComposite", (0.16, 0.18, 0.21, 1.0), roughness=0.38, metallic=0.35)
    copper_coil = new_pbr("CopperCoil", (0.76, 0.42, 0.22, 1.0), roughness=0.24, metallic=0.94)
    rsu_metal = new_pbr("RSUMetal", (0.56, 0.58, 0.62, 1.0), roughness=0.32, metallic=0.88)
    cabinet_mat = new_pbr("BackendCabinet", (0.74, 0.75, 0.77, 1.0), roughness=0.42)
    atlas_blue = new_pbr("AuthArcBlue", (0.10, 0.42, 0.82, 1.0), roughness=0.20, emission=(0.16, 0.56, 0.98, 1.0), emission_strength=2.4)

    box("RoadBase", (-10.0, 0.0, -0.05), (320.0, 7.6, 0.10), asphalt, bevel=0.0, smooth=False)
    box("Curb", (-10.0, -3.95, 0.08), (320.0, 0.45, 0.20), concrete, bevel=0.02, smooth=False)
    box("Sidewalk", (-10.0, -6.5, 0.04), (320.0, 4.7, 0.12), concrete, bevel=0.0, smooth=False)
    box("VergeLeft", (-10.0, 82.0, -0.02), (320.0, 156.4, 0.08), verge_grass, bevel=0.0, smooth=False)
    box("VergeRight", (-10.0, -86.0, -0.02), (320.0, 154.4, 0.08), verge_grass, bevel=0.0, smooth=False)
    box("LaneEdgeR", (-10.0, -3.3, 0.003), (130.0, 0.12, 0.006), lane_white, bevel=0.0, smooth=False)
    box("LaneEdgeL", (-10.0, 3.3, 0.003), (130.0, 0.12, 0.006), lane_white, bevel=0.0, smooth=False)

    px, py = 6.2, -1.35
    box("DWCPadFrame", (px, py, 0.008), (2.3, 1.45, 0.025), pad_housing, bevel=0.015, smooth=False)
    for cw, cd in [(1.8, 1.05), (1.35, 0.72), (0.9, 0.40)]:
        box(f"Coil_{cw}", (px, py, 0.022), (cw, cd, 0.008), copper_coil, bevel=0.003, smooth=False)
    box("PadStatusBar", (px - 1.05, py, 0.024), (0.05, 1.20, 0.006), atlas_blue, bevel=0.002, smooth=False)

    build_vehicle(
        "ElectricVehicle", (1.2, -1.35, 0.0), 0.0,
        ev_paint, ev_glass, tire_mat, rim_mat, headlight_mat, taillight_mat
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
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)

    scene.render.filepath = os.path.join(out_dir, "scene-trusted-systems.png")
    bpy.ops.render.render(write_still=True)
    print("TRUSTED_SYSTEMS_DONE", scene.render.filepath)


if __name__ == "__main__":
    build_scene()
