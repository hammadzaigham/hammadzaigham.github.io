"""Controlled MCP Benchmark for Candidate A: mcp-for-blender (ahujasid)."""
import asyncio
import json
import os
import subprocess
import time
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

ART_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
START_SCRIPT = os.path.join(ART_DIR, "start_blender_mcp.py")
BLEND_PATH = os.path.join(ART_DIR, "benchmark_scene.blend").replace("\\", "/")
GLB_PATH = os.path.join(ART_DIR, "benchmark_scene.glb").replace("\\", "/")
PREVIEW_INIT = os.path.join(ART_DIR, "preview_initial.png").replace("\\", "/")
PREVIEW_FINAL = os.path.join(ART_DIR, "preview_final.png").replace("\\", "/")
REIMPORT_IMG = os.path.join(ART_DIR, "preview_reimported.png").replace("\\", "/")
REPORT_JSON = os.path.join(ART_DIR, "results.json")


async def run_benchmark():
    # Launch fresh GUI Blender with blender_mcp auto-started on localhost:9876
    proc = subprocess.Popen(
        [BLENDER_EXE, "--factory-startup", "--python", START_SCRIPT],
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    t0 = time.perf_counter()
    # Wait for localhost:9876 to listen
    import socket
    connected = False
    while time.perf_counter() - t0 < 25.0:
        try:
            with socket.create_connection(("127.0.0.1", 9876), timeout=0.5):
                connected = True
                break
        except OSError:
            await asyncio.sleep(0.3)
    blender_boot_s = round(time.perf_counter() - t0, 3)
    if not connected:
        proc.terminate()
        raise RuntimeError("BlenderMCP failed to listen on localhost:9876")

    metrics = {
        "candidate": "mcp-for-blender",
        "blender_boot_s": blender_boot_s,
        "tools_discovered": [],
        "calls": [],
        "failures": [],
    }

    server_params = StdioServerParameters(
        command="uvx",
        args=["mcp-for-blender"],
        env={**os.environ, "BLENDER_HOST": "localhost", "BLENDER_PORT": "9876"},
    )

    t_mcp0 = time.perf_counter()
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            metrics["mcp_connect_s"] = round(time.perf_counter() - t_mcp0, 3)
            tools_res = await session.list_tools()
            metrics["tools_discovered"] = [t.name for t in tools_res.tools]
            metrics["tool_schema_chars"] = len(json.dumps([t.model_dump() for t in tools_res.tools]))

            async def call(name, args=None, label=None):
                tc0 = time.perf_counter()
                try:
                    res = await session.call_tool(name, args or {})
                    dt = round(time.perf_counter() - tc0, 3)
                    text = "\n".join(getattr(c, "text", f"[{type(c).__name__}: {len(getattr(c, 'data', b''))} bytes]") for c in res.content)
                    is_err = bool(getattr(res, "is_error", False))
                    metrics["calls"].append({
                        "label": label or name,
                        "tool": name,
                        "elapsed_s": dt,
                        "is_error": is_err,
                        "response_chars": len(text),
                        "preview": text[:240],
                    })
                    if is_err:
                        metrics["failures"].append({"label": label or name, "error": text[:300]})
                    return res, text
                except Exception as exc:
                    dt = round(time.perf_counter() - tc0, 3)
                    metrics["failures"].append({"label": label or name, "error": str(exc)})
                    metrics["calls"].append({"label": label or name, "tool": name, "elapsed_s": dt, "is_error": True, "response_chars": 0})
                    return None, ""

            # Test A: Scene inspection
            await call("get_scene_info", {}, "Test A: get_scene_info")

            # Test B: Modeling (clear default cube, create Ground, Wall with opening, Table, Props, organize collection, bevels)
            code_modeling = """
import bpy
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete()

col = bpy.data.collections.new('BenchmarkEnv')
bpy.context.scene.collection.children.link(col)

def link_only(obj):
    for c in list(obj.users_collection):
        c.objects.unlink(obj)
    col.objects.link(obj)

def make_box(name, loc, dim, bevel_w=0.01):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc)
    o = bpy.context.active_object
    o.name = name
    o.scale = dim
    bpy.ops.object.transform_apply(scale=True)
    if bevel_w > 0:
        m = o.modifiers.new('Bevel', 'BEVEL')
        m.width = bevel_w
        m.segments = 2
    link_only(o)
    return o

ground = make_box('Env_Ground', (0, 0, -0.05), (10, 10, 0.1), bevel_w=0)
wall_back = make_box('Env_Wall_Back', (0, 3.0, 1.5), (8.0, 0.2, 3.0), bevel_w=0.005)
cut = make_box('WinCut', (0, 3.0, 1.6), (2.2, 0.6, 1.4), bevel_w=0)
b = wall_back.modifiers.new('WinOpen', 'BOOLEAN')
b.operation = 'DIFFERENCE'
b.object = cut
bpy.context.view_layer.objects.active = wall_back
bpy.ops.object.modifier_apply(modifier='WinOpen')
bpy.data.objects.remove(cut, do_unlink=True)

wall_left = make_box('Env_Wall_Left', (-4.0, 0.0, 1.5), (0.2, 6.2, 3.0), bevel_w=0.005)
table_top = make_box('Prop_Table_Top', (0, 0, 0.75), (1.8, 1.0, 0.06), bevel_w=0.012)
for lx, ly in [(-0.8, -0.4), (0.8, -0.4), (-0.8, 0.4), (0.8, 0.4)]:
    make_box(f'Prop_Table_Leg_{lx}_{ly}', (lx, ly, 0.36), (0.06, 0.06, 0.72), bevel_w=0.005)
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.14, location=(-0.3, 0.1, 0.92))
sph = bpy.context.active_object
sph.name = 'Prop_Sphere'
link_only(sph)
print('MODELING_OK', len(col.objects))
"""
            await call("execute_blender_code", {"code": code_modeling}, "Test B: modeling & collections")

            # Test C: Create 3 PBR materials and assign
            code_mats = """
import bpy
def pbr(name, color, rough, metal=0.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get('Principled BSDF')
    bsdf.inputs['Base Color'].default_value = color
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    return m

m_floor = pbr('Mat_Concrete_Floor', (0.42, 0.43, 0.44, 1.0), 0.75, 0.0)
m_wall = pbr('Mat_Plaster_Wall', (0.88, 0.86, 0.82, 1.0), 0.85, 0.0)
m_metal = pbr('Mat_Brushed_Steel', (0.72, 0.74, 0.76, 1.0), 0.25, 0.92)
m_wood = pbr('Mat_Walnut_Table', (0.34, 0.20, 0.11, 1.0), 0.42, 0.0)

bpy.data.objects['Env_Ground'].data.materials.append(m_floor)
bpy.data.objects['Env_Wall_Back'].data.materials.append(m_wall)
bpy.data.objects['Env_Wall_Left'].data.materials.append(m_wall)
bpy.data.objects['Prop_Table_Top'].data.materials.append(m_wood)
bpy.data.objects['Prop_Sphere'].data.materials.append(m_metal)
for o in bpy.data.objects:
    if o.name.startswith('Prop_Table_Leg'):
        o.data.materials.append(m_metal)
print('MATERIALS_OK', len(bpy.data.materials))
"""
            await call("execute_blender_code", {"code": code_mats}, "Test C: 3+ PBR materials")

            # Test D: Search & import external CC0 asset via Poly Haven unified tool
            await call("search_assets", {"source": "polyhaven", "query": "ceramic_pot", "asset_type": "models"}, "Test D: search_assets (Poly Haven)")
            await call("import_asset", {"source": "polyhaven", "asset_id": "ceramic_pot", "asset_type": "models", "resolution": "1k"}, "Test D: import_asset (ceramic_pot)")
            await call("execute_blender_code", {"code": "import bpy\nfor o in bpy.data.objects:\n  if 'pot' in o.name.lower() or 'ceramic' in o.name.lower(): o.location = (0.35, 0.0, 0.78)\nprint('PLACED_ASSET')"}, "Test D: place imported asset")

            # Test E: Camera, 3 area lights, World HDRI/sky, Cycles OptiX render
            code_render = f"""
import bpy, math
from mathutils import Vector

scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.device = 'GPU'
prefs = bpy.context.preferences.addons['cycles'].preferences
prefs.compute_device_type = 'OPTIX'
prefs.refresh_devices()
for d in prefs.devices:
    d.use = (d.type == 'OPTIX')
scene.cycles.samples = 32
scene.cycles.use_denoising = True
scene.render.resolution_x = 960
scene.render.resolution_y = 540

# World sky
world = scene.world or bpy.data.worlds.new('World')
scene.world = world
world.use_nodes = True
nt = world.node_tree
nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputWorld')
bg = nt.nodes.new('ShaderNodeBackground')
sky = nt.nodes.new('ShaderNodeTexSky')
sky.sky_type = 'MULTIPLE_SCATTERING'
nt.links.new(sky.outputs['Color'], bg.inputs['Color'])
nt.links.new(bg.outputs['Background'], out.inputs['Surface'])

# 3 Area lights
for name, loc, energy, size in [
    ('KeyLight', (2.5, -2.5, 3.2), 180.0, 2.0),
    ('FillLight', (-2.8, -2.0, 2.4), 80.0, 2.5),
    ('RimLight', (0.5, 4.2, 2.8), 140.0, 2.0),
]:
    bpy.ops.object.light_add(type='AREA', location=loc)
    l = bpy.context.active_object
    l.name = name
    l.data.energy = energy
    l.data.size = size
    d = Vector((0, 0, 0.8)) - l.location
    l.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

bpy.ops.object.camera_add(location=(3.4, -3.6, 2.1))
cam = bpy.context.active_object
cam.data.lens = 35.0
d = Vector((0, 0.2, 0.8)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
scene.camera = cam

scene.render.filepath = '{PREVIEW_INIT}'
bpy.ops.render.render(write_still=True)
scene.render.filepath = '{PREVIEW_FINAL}'
bpy.ops.render.render(write_still=True)
print('RENDER_OPTIX_OK')
"""
            await call("execute_blender_code", {"code": code_render}, "Test E: lighting + Cycles OptiX render")
            look_res, _ = await call("look", {}, "Test E/G: viewport look")
            if look_res:
                import base64
                for idx, c in enumerate(look_res.content):
                    if hasattr(c, "data") and c.data:
                        with open(os.path.join(ART_DIR, f"viewport_look_{idx}.png"), "wb") as f:
                            f.write(base64.b64decode(c.data))

            # Test F: Save .blend, export .glb, re-import into fresh scene & verify
            code_export = f"""
import bpy, os
bpy.ops.wm.save_as_mainfile(filepath='{BLEND_PATH}')
bpy.ops.export_scene.gltf(filepath='{GLB_PATH}', export_format='GLB', export_apply=True)
glb_sz = os.path.getsize('{GLB_PATH}')

bpy.ops.wm.read_homefile(use_empty=True)
bpy.ops.import_scene.gltf(filepath='{GLB_PATH}')
meshes = [o.name for o in bpy.data.objects if o.type == 'MESH']
mats = [m.name for m in bpy.data.materials]
print('EXPORT_REIMPORT_OK', glb_sz, 'meshes=', len(meshes), 'mats=', len(mats))
"""
            await call("execute_blender_code", {"code": code_export}, "Test F: save .blend, export .glb, re-import")

    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("BENCHMARK_A_COMPLETE", json.dumps({
        "blender_boot_s": metrics["blender_boot_s"],
        "mcp_connect_s": metrics.get("mcp_connect_s"),
        "tools_count": len(metrics["tools_discovered"]),
        "calls": len(metrics["calls"]),
        "failures": len(metrics["failures"]),
        "total_response_chars": sum(c["response_chars"] for c in metrics["calls"]),
    }))


if __name__ == "__main__":
    asyncio.run(run_benchmark())
