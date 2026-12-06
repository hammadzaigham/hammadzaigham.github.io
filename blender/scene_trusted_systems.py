"""Trusted Systems (DWC-FastAuth) — Coherent modern campus/urban EV charging corridor."""
import math
import os
import sys

import bpy
import mathutils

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


def model_gltf(name):
    return os.path.join(ASSETS_DIR, "models", name, f"{name}.gltf")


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


def dashed_v2x_arc(prefix, p0, p1, p2, mat, count=10):
    """Subtle segmented V2X communication path (restrained dashes, not a giant neon tube)."""
    for i in range(count):
        t = (i + 0.5) / count
        pos = (
            (1 - t) ** 2 * p0[0] + 2 * (1 - t) * t * p1[0] + t ** 2 * p2[0],
            (1 - t) ** 2 * p0[1] + 2 * (1 - t) * t * p1[1] + t ** 2 * p2[1],
            (1 - t) ** 2 * p0[2] + 2 * (1 - t) * t * p1[2] + t ** 2 * p2[2],
        )
        t2 = min(1.0, t + 0.04)
        nxt = (
            (1 - t2) ** 2 * p0[0] + 2 * (1 - t2) * t2 * p1[0] + t2 ** 2 * p2[0],
            (1 - t2) ** 2 * p0[1] + 2 * (1 - t2) * t2 * p1[1] + t2 ** 2 * p2[1],
            (1 - t2) ** 2 * p0[2] + 2 * (1 - t2) * t2 * p1[2] + t2 ** 2 * p2[2],
        )
        bpy.ops.mesh.primitive_cylinder_add(vertices=8, radius=0.011, depth=0.16, location=pos)
        dash = bpy.context.active_object
        dash.name = f"{prefix}_{i}"
        d = mathutils.Vector(nxt) - mathutils.Vector(pos)
        if d.length > 1e-5:
            dash.rotation_euler = d.to_track_quat("Z", "Y").to_euler()
        dash.data.materials.append(mat)
        set_smooth(dash)


def build_embedded_charging_assembly(cx, cy, copper_mat, ferrite_mat, epoxy_glass_mat, concrete_mat, frame_mat, conduit_mat, field_mat):
    """Build a physically integrated, flush road-embedded wireless charging pad with technical cutaway."""
    pad_w, pad_l = 1.95, 2.85

    # 1. Precast concrete vault housing flush with road surface (top at Z=0.001)
    box("PadVaultSlab", (cx, cy, -0.065), (pad_w + 0.24, pad_l + 0.24, 0.13), concrete_mat, bevel=0.005, smooth=False)

    # Flush machined aluminum/steel inspection perimeter curb frame
    t = 0.045
    for fx, fy, sx, sy in [
        (cx, cy + pad_l / 2 + t / 2, pad_w + 2 * t, t),
        (cx, cy - pad_l / 2 - t / 2, pad_w + 2 * t, t),
        (cx - pad_w / 2 - t / 2, cy, t, pad_l),
        (cx + pad_w / 2 + t / 2, cy, t, pad_l),
    ]:
        box(f"PadTrim_{fx:.2f}_{fy:.2f}", (fx, fy, -0.004), (sx, sy, 0.012), frame_mat, bevel=0.002, smooth=False)

    # Dark structural epoxy base inside vault
    box("PadSubBase", (cx, cy, -0.045), (pad_w, pad_l, 0.04), ferrite_mat, bevel=0.0, smooth=False)

    # Ferrite flux concentrator bars beneath copper windings
    for dy in (-0.85, -0.42, 0.0, 0.42, 0.85):
        box(f"FerriteBar_{dy:.2f}", (cx, cy + dy, -0.022), (pad_w - 0.18, 0.14, 0.024), ferrite_mat, bevel=0.004, smooth=True)

    # Embedded multi-turn copper Litz-wire induction coil loops (subsurface, flush-protected)
    for k in range(4):
        w = (pad_w - 0.34) - k * 0.28
        l = (pad_l - 0.36) - k * 0.34
        z = -0.006
        bar = 0.036
        box(f"CoilN_{k}", (cx, cy + l / 2, z), (w + bar, bar, 0.022), copper_mat, bevel=0.004, smooth=True)
        box(f"CoilS_{k}", (cx, cy - l / 2, z), (w + bar, bar, 0.022), copper_mat, bevel=0.004, smooth=True)
        box(f"CoilW_{k}", (cx - w / 2, cy, z), (bar, l, 0.022), copper_mat, bevel=0.004, smooth=True)
        box(f"CoilE_{k}", (cx + w / 2, cy, z), (bar, l, 0.022), copper_mat, bevel=0.004, smooth=True)

    # Protective translucent polymer-epoxy cutaway window flush at Z=0.002
    box("PadCutawayGlass", (cx, cy, 0.001), (pad_w, pad_l, 0.006), epoxy_glass_mat, bevel=0.0, smooth=False)

    # Armored underground power feeder conduit from pad edge to roadside power cabinet (Y=-4.3)
    box("FeederConduit", (cx, cy - pad_l / 2 - 1.1, -0.018), (0.09, 2.2, 0.024), conduit_mat, bevel=0.005, smooth=True)

    # Localized inductive power transfer field (confined under EV chassis)
    for idx, (z_ring, r_xy) in enumerate([(0.035, 0.62), (0.085, 0.50), (0.135, 0.38)]):
        bpy.ops.mesh.primitive_torus_add(
            major_radius=r_xy, minor_radius=0.007, major_segments=48, minor_segments=10,
            location=(cx + 0.45, cy, z_ring)
        )
        ring = bpy.context.active_object
        ring.name = f"TorusField_{idx}"
        ring.scale = (0.92, 0.78, 1.0)
        ring.data.materials.append(field_mat)
        set_smooth(ring)


def tint_ev_satin_slate(car_root):
    """Give CarConcept a refined modern EV satin metallic slate-silver finish."""
    for mat in bpy.data.materials:
        if not mat or not mat.use_nodes:
            continue
        if mat.name in ("Paint 1 Carmine", "Paint 2 Carmine"):
            bsdf = next((n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
            if bsdf:
                if mat.name == "Paint 1 Carmine":
                    bsdf.inputs["Base Color"].default_value = (0.36, 0.40, 0.45, 1.0)
                    bsdf.inputs["Metallic"].default_value = 0.72
                    bsdf.inputs["Roughness"].default_value = 0.22
                else:
                    bsdf.inputs["Base Color"].default_value = (0.14, 0.16, 0.19, 1.0)
                    bsdf.inputs["Metallic"].default_value = 0.55
                    bsdf.inputs["Roughness"].default_value = 0.28


def build_scene(render_mode="final", samples=96):
    clear_scene()
    scene = setup_cycles(samples=samples, width=1280, height=720)
    scene.view_settings.exposure = -0.35

    load_hdri_world(scene, "wide_street_01", strength=0.95, rotation_z=math.radians(25))

    # Grounding & roadway PBR materials
    asphalt = load_pbr_texture("AsphaltCC0", "asphalt_04", scale=(0.35, 0.35, 0.35), normal_strength=0.85, rough_mult=0.95)
    pavers = load_pbr_texture("PaversCC0", "concrete_pavers_02", scale=(0.5, 0.5, 0.5), normal_strength=0.6)
    crosswalk = load_pbr_texture("CrosswalkCC0", "brick_crosswalk", scale=(0.45, 0.45, 0.45), normal_strength=0.6)
    verge_grass = load_pbr_texture("GrassCC0", "leafy_grass", scale=(0.35, 0.35, 0.35), normal_strength=0.65)
    concrete = load_pbr_texture("ConcreteCC0", "brushed_concrete_03", scale=(0.45, 0.45, 0.45), normal_strength=0.55)

    lane_white = new_pbr("LaneWhite", (0.86, 0.85, 0.82, 1.0), roughness=0.62)
    lane_yellow = new_pbr("LaneYellow", (0.84, 0.62, 0.12, 1.0), roughness=0.62)
    copper_mat = new_pbr("InductionCopper", (0.76, 0.41, 0.20, 1.0), roughness=0.22, metallic=0.96)
    ferrite_mat = new_pbr("FerriteCore", (0.09, 0.095, 0.105, 1.0), roughness=0.55, metallic=0.25)
    frame_mat = new_pbr("MachinedFrame", (0.48, 0.50, 0.53, 1.0), roughness=0.32, metallic=0.85)
    conduit_mat = new_pbr("ArmoredConduit", (0.22, 0.24, 0.26, 1.0), roughness=0.45, metallic=0.65)
    epoxy_glass_mat = new_pbr("EpoxyCutaway", (0.72, 0.80, 0.86, 1.0), roughness=0.08, transmission=0.72, ior=1.49)
    drain_iron = new_pbr("DrainGrate", (0.14, 0.15, 0.16, 1.0), roughness=0.48, metallic=0.82)

    # Restrained visualization hierarchy
    v2x_comm_mat = new_pbr("V2XCommLink", (0.14, 0.52, 0.86, 1.0), roughness=0.3, emission=(0.18, 0.62, 0.96, 1.0), emission_strength=1.4)
    auth_badge_mat = new_pbr("AuthVerified", (0.10, 0.72, 0.52, 1.0), roughness=0.2, emission=(0.12, 0.86, 0.60, 1.0), emission_strength=2.2)
    field_mat = new_pbr("InductiveField", (0.92, 0.60, 0.16, 1.0), roughness=0.2, emission=(0.98, 0.66, 0.20, 1.0), emission_strength=1.6)

    # 1. Complete modern roadway, precast sidewalks, storm drains, and crosswalk
    road = box("RoadSurface", (0.0, 0.0, -0.05), (90.0, 7.6, 0.10), asphalt, bevel=0.0, smooth=False)
    # Recessed vault cutout in asphalt so charging assembly sits flush inside roadbed
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=(1.8, -1.85, -0.02))
    cutout = bpy.context.active_object
    cutout.scale = (2.05, 2.95, 0.16)
    mod = road.modifiers.new(name="VaultCut", type="BOOLEAN")
    mod.operation = "DIFFERENCE"
    mod.object = cutout
    bpy.context.view_layer.objects.active = road
    bpy.ops.object.modifier_apply(modifier="VaultCut")
    bpy.data.objects.remove(cutout, do_unlink=True)

    # Sidewalks on both sides (CC0 precast concrete sidewalk_curb.glb)
    for sx in range(-36, 48, 12):
        import_gltf_at(model_glb("sidewalk_curb"), loc=(float(sx), -4.8, 0.0), rot_z=0.0, scale=1.0, name_prefix=f"SidewalkR_{sx}")
        import_gltf_at(model_glb("sidewalk_curb"), loc=(float(sx), 4.8, 0.0), rot_z=math.pi, scale=1.0, name_prefix=f"SidewalkL_{sx}")

    # Extended urban plaza pavers & landscaped campus lawn behind sidewalks
    box("PlazaRight", (0.0, -14.0, 0.10), (110.0, 16.5, 0.12), pavers, bevel=0.0, smooth=False)
    box("PlazaLeft", (0.0, 14.0, 0.10), (110.0, 16.5, 0.12), pavers, bevel=0.0, smooth=False)
    box("LawnBack", (0.0, 38.0, 0.02), (160.0, 32.0, 0.10), verge_grass, bevel=0.0, smooth=False)
    box("LawnFront", (0.0, -38.0, 0.02), (160.0, 32.0, 0.10), verge_grass, bevel=0.0, smooth=False)

    # Road markings & brick crosswalk
    box("EdgeLineR", (0.0, -3.45, 0.003), (88.0, 0.13, 0.006), lane_white, bevel=0.0, smooth=False)
    box("EdgeLineL", (0.0, 3.45, 0.003), (88.0, 0.13, 0.006), lane_white, bevel=0.0, smooth=False)
    for dx in range(-36, 40, 5):
        box(f"CenterDash_{dx}", (float(dx), 0.0, 0.003), (2.2, 0.13, 0.006), lane_yellow, bevel=0.0, smooth=False)
    box("Crosswalk", (-11.5, 0.0, 0.004), (2.6, 6.8, 0.008), crosswalk, bevel=0.0, smooth=False)

    # Recessed storm drain grates along curb
    for gx in (-6.5, 7.5):
        box(f"DrainGrate_{gx}", (gx, -3.55, 0.004), (0.75, 0.36, 0.012), drain_iron, bevel=0.003, smooth=False)

    # 2. Architectural Context (buildings, curtain walls, trees, planter benches) — no empty horizon!
    import_gltf_at(model_glb("campus_building_3s"), loc=(-10.0, 17.5, 0.16), rot_z=0.0, scale=0.85, name_prefix="CampusBldgL1")
    import_gltf_at(model_glb("campus_building_3s"), loc=(-34.0, 19.0, 0.16), rot_z=0.0, scale=0.95, name_prefix="CampusBldgL2")
    import_gltf_at(model_glb("curtain_wall"), loc=(11.0, 12.0, 0.16), rot_z=0.0, scale=1.0, name_prefix="CurtainWallL1")
    import_gltf_at(model_glb("curtain_wall"), loc=(17.3, 12.0, 0.16), rot_z=0.0, scale=1.0, name_prefix="CurtainWallL2")
    import_gltf_at(model_glb("campus_building_3s"), loc=(16.5, 18.0, 0.16), rot_z=0.0, scale=0.88, name_prefix="CampusBldgL3")
    import_gltf_at(model_glb("campus_building_3s"), loc=(40.0, 18.0, 0.16), rot_z=0.0, scale=0.90, name_prefix="CampusBldgL4")
    import_gltf_at(model_glb("campus_building_3s"), loc=(-16.0, -18.5, 0.16), rot_z=math.pi, scale=0.88, name_prefix="CampusBldgR1")
    import_gltf_at(model_glb("highrise_building"), loc=(-68.0, -28.0, 0.0), rot_z=0.2, scale=0.75, name_prefix="SkylineTower")

    # Campus planter benches & trees along sidewalks (clear of primary camera sightline)
    for px in (-6.5, 11.5):
        import_gltf_at(model_glb("planter_bench"), loc=(px, -5.2, 0.16), rot_z=0.0, scale=1.0, name_prefix=f"BenchR_{px}")
    for tx, ty in [(-15.5, 6.8), (4.5, 6.8), (18.5, 6.8), (-16.0, -6.8), (15.5, -6.8)]:
        import_gltf_at(model_gltf("tree_small_02"), loc=(tx, ty, 0.14), rot_z=tx * 0.3, scale=1.15, name_prefix=f"Tree_{tx}_{ty}")
    import_gltf_at(model_gltf("shrub_01"), loc=(5.5, -5.8, 0.19), rot_z=0.5, scale=0.95, name_prefix="Shrub1")

    # 3. Coherent Modern Roadside Infrastructure: Small-Cell RSU Pole + EV Charging Cabinet + Bollards
    # Position RSU pole slightly ahead of EV (-1.2) so it frames cleanly beside the car without blocking it
    import_gltf_at(model_glb("small_cell_rsu"), loc=(-2.2, -4.4, 0.16), rot_z=0.0, scale=0.85, name_prefix="RSU_Pole_Primary")
    import_gltf_at(model_glb("small_cell_rsu"), loc=(-20.0, 4.4, 0.16), rot_z=math.pi, scale=0.85, name_prefix="RSU_Pole_Opp")
    import_gltf_at(model_glb("ev_charger"), loc=(0.6, -4.65, 0.16), rot_z=0.0, scale=1.0, name_prefix="PowerCabinet")
    import_gltf_at(model_glb("steel_bollard"), loc=(-0.1, -4.25, 0.16), rot_z=0.0, scale=1.0, name_prefix="BollardL")
    import_gltf_at(model_glb("steel_bollard"), loc=(1.3, -4.25, 0.16), rot_z=0.0, scale=1.0, name_prefix="BollardR")

    # Subtle green authorization indicator on RSU electronics enclosure
    box("AuthStatusLED", (-2.2, -4.22, 2.95), (0.24, 0.04, 0.06), auth_badge_mat, bevel=0.005, smooth=False)

    # 4. Embedded Dynamic Wireless Charging Assembly (flush in lane, extending slightly ahead of EV nose)
    build_embedded_charging_assembly(
        1.8, -1.85, copper_mat, ferrite_mat, epoxy_glass_mat, concrete, frame_mat, conduit_mat, field_mat
    )

    # 5. Modern EV Sedan/Coupe in satin metallic slate-silver aligned over charging pad
    ev = import_gltf_at(
        model_glb("CarConcept"),
        loc=(2.75, -1.85, 0.135), rot_z=math.pi, scale=0.85, name_prefix="ElectricVehicle"
    )
    tint_ev_satin_slate(ev)

    # Low-profile roof V2X OBU fin + restrained segmented V2X communication path to RSU mid-pole radio unit
    box("V2XRoofFin", (2.6, -1.85, 1.12), (0.16, 0.07, 0.045), ferrite_mat, bevel=0.008, smooth=True)
    dashed_v2x_arc("V2XDash", (2.6, -1.85, 1.15), (0.2, -3.2, 2.55), (-2.2, -4.22, 3.05), v2x_comm_mat, count=11)

    # Sun light matching HDRI key
    bpy.ops.object.light_add(type="SUN", location=(12.0, -14.0, 20.0))
    sun = bpy.context.active_object
    sun.data.energy = 3.2
    sun.data.angle = math.radians(2.2)
    sun.rotation_euler = (math.radians(48), math.radians(15), math.radians(-35))

    # Camera variations (wide establishing, three-quarter charging lane, technical cutaway)
    cameras = {
        "establishing": ((14.2, -11.2, 3.8), (-1.5, 0.5, 2.2), 26.0),
        "three_quarter": ((-6.8, -6.8, 2.05), (1.6, -1.6, 0.95), 34.0),
        "cutaway": ((2.4, -4.55, 0.72), (1.35, -1.85, 0.02), 42.0),
    }
    if render_mode in ("blockout", "all"):
        for cname, (cloc, ctgt, clens) in cameras.items():
            set_camera(cloc, ctgt, lens=clens)
            tag = "blockout-" if render_mode == "blockout" else "final-"
            scene.render.filepath = os.path.join(RENDERS_DIR, f"trusted-{tag}{cname}.png")
            bpy.ops.render.render(write_still=True)
            print("RENDERED", scene.render.filepath)
    if render_mode != "blockout":
        cloc, ctgt, clens = cameras["three_quarter"]
        set_camera(cloc, ctgt, lens=clens)
        scene.render.filepath = os.path.join(RENDERS_DIR, "scene-trusted-systems.png")
        bpy.ops.render.render(write_still=True)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.join(REPO_ROOT, "blender", "trusted_systems.blend"))
        optimize_and_export_glb(
            os.path.join(PUBLIC_DIR, "trusted-systems.glb"),
            max_tex=512,
            drop_prefixes=("SkylineTower", "Lawn"),
        )
        print("TRUSTED_SYSTEMS_REBUILT", os.path.join(PUBLIC_DIR, "trusted-systems.glb"))


if __name__ == "__main__":
    mode = sys.argv[sys.argv.index("--") + 1] if "--" in sys.argv else "final"
    smp = 32 if mode == "blockout" else 96
    build_scene(render_mode=mode, samples=smp)
