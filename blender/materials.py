"""Shared procedural & CC0-textured PBR material helpers for Research Atlas 3D scenes."""
import glob
import os
import bpy

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")


def clear_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)


def setup_cycles(samples=72, width=1280, height=800):
    scene = bpy.context.scene
    scene.render.engine = 'CYCLES'
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'OPTIX'
    prefs.get_devices()
    for d in prefs.devices:
        d.use = (d.type == 'OPTIX')
    scene.cycles.device = 'GPU'
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.cycles.denoiser = 'OPTIX'
    scene.cycles.max_bounces = 8
    scene.cycles.diffuse_bounces = 3
    scene.cycles.glossy_bounces = 4
    scene.cycles.transmission_bounces = 6
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.resolution_percentage = 100
    scene.render.image_settings.media_type = 'IMAGE'
    scene.render.image_settings.file_format = 'PNG'
    scene.view_settings.view_transform = 'AgX'
    scene.view_settings.look = 'AgX - Medium High Contrast'
    scene.view_settings.exposure = 0.0
    return scene


def setup_webm_render(scene, out_path, width=960, height=600, fps=24, samples=24):
    scene.render.resolution_x = width
    scene.render.resolution_y = height
    scene.render.fps = fps
    scene.cycles.samples = samples
    scene.render.image_settings.media_type = 'VIDEO'
    scene.render.ffmpeg.format = 'WEBM'
    scene.render.ffmpeg.codec = 'WEBM'
    scene.render.ffmpeg.constant_rate_factor = 'MEDIUM'
    scene.render.ffmpeg.ffmpeg_preset = 'GOOD'
    scene.render.ffmpeg.audio_codec = 'NONE'
    scene.render.filepath = out_path


def load_hdri_world(scene, hdri_id, strength=1.0, rotation_z=0.0):
    world = bpy.data.worlds.new(f"World_{hdri_id}")
    scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputWorld")
    bg = nt.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = strength

    hdr_path = os.path.join(ASSETS_DIR, "hdris", f"{hdri_id}_1k.hdr")
    if os.path.exists(hdr_path):
        tc = nt.nodes.new("ShaderNodeTexCoord")
        mp = nt.nodes.new("ShaderNodeMapping")
        mp.inputs["Rotation"].default_value = (0.0, 0.0, rotation_z)
        env = nt.nodes.new("ShaderNodeTexEnvironment")
        env.image = bpy.data.images.load(hdr_path)
        nt.links.new(tc.outputs["Generated"], mp.inputs["Vector"])
        nt.links.new(mp.outputs["Vector"], env.inputs["Vector"])
        nt.links.new(env.outputs["Color"], bg.inputs["Color"])
    else:
        bg.inputs["Color"].default_value = (0.72, 0.78, 0.86, 1.0)
    nt.links.new(bg.outputs["Background"], out.inputs["Surface"])
    return world


def load_pbr_texture(name, tex_id, scale=(1.0, 1.0, 1.0), normal_strength=0.65, rough_mult=1.0):
    """Build a PBR material using downloaded CC0 Poly Haven Diffuse, Rough, and nor_gl maps."""
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")

    tex_dir = os.path.join(ASSETS_DIR, "textures", tex_id)
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mp = nt.nodes.new("ShaderNodeMapping")
    mp.inputs["Scale"].default_value = scale
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])

    def find_map(prefix):
        hits = glob.glob(os.path.join(tex_dir, f"{prefix}.*"))
        return hits[0] if hits else None

    diff_path = find_map("Diffuse")
    if diff_path:
        img = nt.nodes.new("ShaderNodeTexImage")
        img.image = bpy.data.images.load(diff_path)
        img.projection = 'BOX'
        img.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], img.inputs["Vector"])
        nt.links.new(img.outputs["Color"], bsdf.inputs["Base Color"])

    rough_path = find_map("Rough")
    if rough_path:
        rimg = nt.nodes.new("ShaderNodeTexImage")
        rimg.image = bpy.data.images.load(rough_path)
        rimg.image.colorspace_settings.name = 'Non-Color'
        rimg.projection = 'BOX'
        rimg.projection_blend = 0.2
        nt.links.new(mp.outputs["Vector"], rimg.inputs["Vector"])
        if rough_mult != 1.0:
            math_node = nt.nodes.new("ShaderNodeMath")
            math_node.operation = 'MULTIPLY'
            math_node.inputs[1].default_value = rough_mult
            math_node.use_clamp = True
            nt.links.new(rimg.outputs["Color"], math_node.inputs[0])
            nt.links.new(math_node.outputs["Value"], bsdf.inputs["Roughness"])
        else:
            nt.links.new(rimg.outputs["Color"], bsdf.inputs["Roughness"])

    nor_path = find_map("nor_gl")
    if nor_path:
        nimg = nt.nodes.new("ShaderNodeTexImage")
        nimg.image = bpy.data.images.load(nor_path)
        nimg.image.colorspace_settings.name = 'Non-Color'
        nimg.projection = 'BOX'
        nimg.projection_blend = 0.2
        nmap = nt.nodes.new("ShaderNodeNormalMap")
        nmap.inputs["Strength"].default_value = normal_strength
        nt.links.new(mp.outputs["Vector"], nimg.inputs["Vector"])
        nt.links.new(nimg.outputs["Color"], nmap.inputs["Color"])
        nt.links.new(nmap.outputs["Normal"], bsdf.inputs["Normal"])

    return mat


def new_pbr(name, base_color=(0.8, 0.8, 0.8, 1.0), roughness=0.5, metallic=0.0,
            ior=1.45, coat_weight=0.0, transmission=0.0, emission=None, emission_strength=0.0):
    mat = bpy.data.materials.new(name=name)
    mat.use_nodes = True
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = base_color
    bsdf.inputs["Roughness"].default_value = roughness
    bsdf.inputs["Metallic"].default_value = metallic
    if "IOR" in bsdf.inputs:
        bsdf.inputs["IOR"].default_value = ior
    if "Coat Weight" in bsdf.inputs and coat_weight > 0:
        bsdf.inputs["Coat Weight"].default_value = coat_weight
        bsdf.inputs["Coat Roughness"].default_value = 0.06
    if "Transmission Weight" in bsdf.inputs and transmission > 0:
        bsdf.inputs["Transmission Weight"].default_value = transmission
    if emission is not None and "Emission Color" in bsdf.inputs:
        bsdf.inputs["Emission Color"].default_value = emission
        bsdf.inputs["Emission Strength"].default_value = emission_strength
    return mat


def add_noise_bump(mat, scale=18.0, strength=0.06, rough_min=0.35, rough_max=0.65):
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tex_coord = nt.nodes.new("ShaderNodeTexCoord")
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = scale
    noise.inputs["Detail"].default_value = 6.0
    noise.inputs["Roughness"].default_value = 0.6

    ramp = nt.nodes.new("ShaderNodeMapRange")
    ramp.inputs["From Min"].default_value = 0.3
    ramp.inputs["From Max"].default_value = 0.7
    ramp.inputs["To Min"].default_value = rough_min
    ramp.inputs["To Max"].default_value = rough_max

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = strength
    bump.inputs["Distance"].default_value = 0.01

    nt.links.new(tex_coord.outputs["Object"], noise.inputs["Vector"])
    nt.links.new(noise.outputs["Fac"], ramp.inputs["Value"])
    nt.links.new(ramp.outputs["Result"], bsdf.inputs["Roughness"])
    nt.links.new(noise.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_wood_material(name="OakWood", color_a=(0.36, 0.23, 0.13, 1.0), color_b=(0.24, 0.14, 0.08, 1.0),
                      roughness=0.42, scale=4.0):
    mat = new_pbr(name, base_color=color_a, roughness=roughness)
    nt = mat.node_tree
    bsdf = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord")
    mapping = nt.nodes.new("ShaderNodeMapping")
    mapping.inputs["Scale"].default_value = (scale, scale * 6.0, scale)

    wave = nt.nodes.new("ShaderNodeTexWave")
    wave.wave_type = 'RINGS'
    wave.rings_direction = 'X'
    wave.inputs["Scale"].default_value = 2.5
    wave.inputs["Distortion"].default_value = 5.0
    wave.inputs["Detail"].default_value = 4.0

    mix = nt.nodes.new("ShaderNodeMix")
    mix.data_type = 'RGBA'
    mix.inputs[6].default_value = color_a
    mix.inputs[7].default_value = color_b

    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.05
    bump.inputs["Distance"].default_value = 0.005

    nt.links.new(tc.outputs["Object"], mapping.inputs["Vector"])
    nt.links.new(mapping.outputs["Vector"], wave.inputs["Vector"])
    nt.links.new(wave.outputs["Fac"], mix.inputs[0])
    nt.links.new(mix.outputs[2], bsdf.inputs["Base Color"])
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], bsdf.inputs["Normal"])
    return mat


def add_bevel(obj, width=0.012, segments=2):
    mod = obj.modifiers.new(name="Bevel", type='BEVEL')
    mod.width = width
    mod.segments = segments
    mod.limit_method = 'ANGLE'
    return mod


def set_smooth(obj):
    if obj.type == 'MESH':
        for p in obj.data.polygons:
            p.use_smooth = True


def look_at(obj, target):
    from mathutils import Vector
    direction = Vector(target) - obj.location
    rot_quat = direction.to_track_quat('-Z', 'Y')
    obj.rotation_euler = rot_quat.to_euler()


def import_gltf_at(filepath, loc=(0, 0, 0), rot_z=0.0, scale=1.0, name_prefix="Asset"):
    """Import a glTF/GLB asset under a clean parent Empty at the requested transform."""
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=filepath)
    added = [o for o in bpy.data.objects if o not in before]
    parent = bpy.data.objects.new(name_prefix, None)
    bpy.context.collection.objects.link(parent)
    parent.location = loc
    parent.rotation_euler.z = rot_z
    if isinstance(scale, (int, float)):
        parent.scale = (scale, scale, scale)
    else:
        parent.scale = scale
    for o in added:
        if o.parent is None:
            o.parent = parent
    return parent


def optimize_and_export_glb(filepath, max_tex=512, drop_prefixes=()):
    """Downscale textures, decimate high-poly meshes, remove heavy props, and export Draco GLB."""
    for o in list(bpy.data.objects):
        if any(o.name.startswith(p) for p in drop_prefixes):
            bpy.data.objects.remove(o, do_unlink=True)
    for o in list(bpy.data.objects):
        if o.type == 'MESH' and o.data and len(o.data.polygons) > 12000:
            ratio = min(1.0, 12000.0 / len(o.data.polygons))
            mod = o.modifiers.new(name='WebDecimate', type='DECIMATE')
            mod.ratio = ratio
    for img in bpy.data.images:
        if img.size[0] > max_tex or img.size[1] > max_tex:
            try:
                img.scale(min(max_tex, img.size[0]), min(max_tex, img.size[1]))
            except Exception:
                pass
    bpy.ops.export_scene.gltf(
        filepath=filepath,
        export_format='GLB',
        export_apply=True,
        export_lights=False,
        export_cameras=True,
        export_image_format='JPEG',
        export_image_quality=68,
        export_draco_mesh_compression_enable=True,
        export_draco_mesh_compression_level=6,
    )
