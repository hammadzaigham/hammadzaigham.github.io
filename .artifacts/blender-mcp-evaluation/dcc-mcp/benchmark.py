"""Complete Controlled MCP Benchmark for Candidate B: dcc-mcp-blender v0.2.30 (with DISABLE_ARBITRARY_SCRIPT=1)."""
import asyncio
import json
import os
import socket
import subprocess
import time
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

ART_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.abspath(os.path.join(ART_DIR, "..", "..", ".."))
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
BLEND_PATH = os.path.join(ART_DIR, "benchmark_scene.blend").replace("\\", "/")
GLB_PATH = os.path.join(ART_DIR, "benchmark_scene.glb").replace("\\", "/")
PREVIEW_FINAL = os.path.join(ART_DIR, "preview_final.png").replace("\\", "/")
VIEWPORT_PNG = os.path.join(ART_DIR, "viewport_capture.png").replace("\\", "/")
CERAMIC_POT_GLTF = os.path.join(REPO_ROOT, "blender", "assets", "models", "ceramic_pot", "ceramic_pot.gltf").replace("\\", "/")
REPORT_JSON = os.path.join(ART_DIR, "results.json")


async def run_benchmark():
    env = {**os.environ, "DCC_MCP_BLENDER_DISABLE_ARBITRARY_SCRIPT": "1"}
    log_f = open(os.path.join(ART_DIR, "blender_stdout.log"), "w", encoding="utf-8")
    proc = subprocess.Popen(
        [BLENDER_EXE, "--python-expr", "import addon_utils\ntry: addon_utils.disable('blender_mcp', default_set=False)\nexcept Exception: pass\n"],
        env=env,
        stdout=log_f,
        stderr=subprocess.STDOUT,
    )
    t0 = time.perf_counter()
    connected = False
    while time.perf_counter() - t0 < 25.0:
        try:
            with socket.create_connection(("127.0.0.1", 9765), timeout=0.5):
                connected = True
                break
        except OSError:
            await asyncio.sleep(0.3)
    blender_boot_s = round(time.perf_counter() - t0, 3)
    if not connected:
        proc.terminate()
        log_f.close()
        raise RuntimeError("DCC-MCP gateway failed to listen on 127.0.0.1:9765")

    metrics = {
        "candidate": "dcc-mcp-blender",
        "disable_arbitrary_script": True,
        "blender_boot_s": blender_boot_s,
        "initial_tools": [],
        "skills_loaded": [],
        "calls": [],
        "failures": [],
    }

    t_mcp0 = time.perf_counter()
    async with streamable_http_client("http://127.0.0.1:9765/mcp") as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            metrics["mcp_connect_s"] = round(time.perf_counter() - t_mcp0, 3)
            tools_res = await session.list_tools()
            metrics["initial_tools"] = [t.name for t in tools_res.tools]
            metrics["initial_schema_chars"] = len(json.dumps([t.model_dump() for t in tools_res.tools]))

            async def raw_call(name, args=None, label=None):
                tc0 = time.perf_counter()
                try:
                    res = await session.call_tool(name, args or {})
                    dt = round(time.perf_counter() - tc0, 3)
                    text = "\n".join(getattr(c, "text", f"[{type(c).__name__}]") for c in res.content)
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
                    return is_err, text
                except Exception as exc:
                    dt = round(time.perf_counter() - tc0, 3)
                    metrics["failures"].append({"label": label or name, "error": str(exc)})
                    metrics["calls"].append({"label": label or name, "tool": name, "elapsed_s": dt, "is_error": True, "response_chars": 0})
                    return True, str(exc)

            slug_prefix = "blender"

            async def dcc_call(tool_name, args=None, label=None):
                return await raw_call("call", {"tool_slug": f"{slug_prefix}.{tool_name}", "arguments": args or {}}, label or tool_name)

            # Wait for Blender DCC instance to register with the gateway & get instance slug prefix
            for _ in range(40):
                try:
                    r_sk = await session.call_tool("list_skills", {})
                    if not getattr(r_sk, "is_error", False) and r_sk.content[0].text.lstrip().startswith("{"):
                        sk_data = json.loads(r_sk.content[0].text)
                        if sk_data.get("skills"):
                            r_sr = await session.call_tool("search", {"query": "blender_scene__get_scene_info"})
                            hits = json.loads(r_sr.content[0].text).get("hits", [])
                            if hits:
                                slug_prefix = hits[0]["tool_slug"].rsplit(".", 1)[0]
                            break
                except Exception:
                    pass
                await asyncio.sleep(0.35)

            # Load required skills progressively
            for sk in ("blender-scene", "blender-collection", "blender-objects", "blender-mesh-ops", "blender-mesh", "blender-materials", "blender-lighting", "blender-camera", "blender-render", "blender-interchange", "blender-asset-source", "blender-scripting"):
                err, _ = await raw_call("load_skill", {"skill_name": sk}, f"load_skill:{sk}")
                if not err:
                    metrics["skills_loaded"].append(sk)

            # Security check: verify execute_python is blocked under DISABLE_ARBITRARY_SCRIPT=1
            err_ep, txt_ep = await dcc_call("blender_scripting__execute_python", {"code": "print('BYPASS')"}, "Security: execute_python blocked")
            metrics["execute_python_blocked"] = bool(err_ep or "BYPASS" not in txt_ep)

            # Test A: Scene inspection
            await dcc_call("blender_scene__get_session_info", {}, "Test A: get_session_info")
            await dcc_call("blender_scene__get_scene_info", {}, "Test A: get_scene_info")
            await dcc_call("blender_scene__list_objects", {}, "Test A: list_objects")

            # Test B: Modeling (delete default Cube instead of new_scene which deregisters DCC-MCP on Blender 5.3.0)
            await dcc_call("blender_objects__delete_object", {"object_name": "Cube"}, "Test B: delete default Cube")
            await dcc_call("blender_collection__create_collection", {"name": "BenchmarkEnv"}, "Test B: create_collection")

            primitives = [
                ("Env_Ground", "cube", [0, 0, -0.05], [10, 10, 0.1]),
                ("Env_Wall_Back", "cube", [0, 3.0, 1.5], [8.0, 0.2, 3.0]),
                ("WinCut", "cube", [0, 3.0, 1.6], [2.2, 0.6, 1.4]),
                ("Env_Wall_Left", "cube", [-4.0, 0.0, 1.5], [0.2, 6.2, 3.0]),
                ("Prop_Table_Top", "cube", [0, 0, 0.75], [1.8, 1.0, 0.06]),
                ("Prop_Table_Leg_FL", "cube", [-0.8, -0.4, 0.36], [0.06, 0.06, 0.72]),
                ("Prop_Table_Leg_FR", "cube", [0.8, -0.4, 0.36], [0.06, 0.06, 0.72]),
                ("Prop_Table_Leg_BL", "cube", [-0.8, 0.4, 0.36], [0.06, 0.06, 0.72]),
                ("Prop_Table_Leg_BR", "cube", [0.8, 0.4, 0.36], [0.06, 0.06, 0.72]),
                ("Prop_Sphere", "uv_sphere", [-0.3, 0.1, 0.92], [0.14, 0.14, 0.14]),
            ]
            for name, ptype, loc, scl in primitives:
                await dcc_call("blender_mesh_ops__create_primitive", {"primitive_type": ptype, "name": name, "location": loc, "scale": scl}, f"Test B: create {name}")

            await dcc_call("blender_mesh_ops__boolean_op", {"input_a": "Env_Wall_Back", "input_b": "WinCut", "operation": "DIFFERENCE", "apply": True}, "Test B: boolean window")
            await dcc_call("blender_objects__delete_object", {"object_name": "WinCut"}, "Test B: delete WinCut")
            await dcc_call("blender_mesh__add_modifier", {"object_name": "Prop_Table_Top", "modifier_type": "BEVEL", "name": "Bevel"}, "Test B: bevel modifier")
            await dcc_call("blender_objects__group_objects", {
                "object_names": ["Env_Ground", "Env_Wall_Back", "Env_Wall_Left", "Prop_Table_Top", "Prop_Table_Leg_FL", "Prop_Table_Leg_FR", "Prop_Table_Leg_BL", "Prop_Table_Leg_BR", "Prop_Sphere"],
                "collection_name": "BenchmarkEnv",
            }, "Test B: group into BenchmarkEnv")

            # Test C: Create 4 PBR materials & assign
            for mname, rgba, rough, metal in [
                ("Mat_Concrete_Floor", [0.42, 0.43, 0.44, 1.0], 0.75, 0.0),
                ("Mat_Plaster_Wall", [0.88, 0.86, 0.82, 1.0], 0.85, 0.0),
                ("Mat_Walnut_Table", [0.34, 0.20, 0.11, 1.0], 0.42, 0.0),
                ("Mat_Brushed_Steel", [0.72, 0.74, 0.76, 1.0], 0.25, 0.92),
            ]:
                await dcc_call("blender_materials__create_material", {"name": mname, "base_color": rgba, "roughness": rough, "metallic": metal}, f"Test C: create {mname}")

            for obj, mat in [
                ("Env_Ground", "Mat_Concrete_Floor"),
                ("Env_Wall_Back", "Mat_Plaster_Wall"),
                ("Env_Wall_Left", "Mat_Plaster_Wall"),
                ("Prop_Table_Top", "Mat_Walnut_Table"),
                ("Prop_Sphere", "Mat_Brushed_Steel"),
                ("Prop_Table_Leg_FL", "Mat_Brushed_Steel"),
                ("Prop_Table_Leg_FR", "Mat_Brushed_Steel"),
                ("Prop_Table_Leg_BL", "Mat_Brushed_Steel"),
                ("Prop_Table_Leg_BR", "Mat_Brushed_Steel"),
            ]:
                await dcc_call("blender_materials__assign_material", {"object_name": obj, "material_name": mat}, f"Test C: assign {mat}->{obj}")

            # Test D: Search assets & import local CC0 GLTF asset
            await dcc_call("blender_asset_source__search_assets", {"query": "ceramic", "asset_types": ["models"], "max_results": 5}, "Test D: search_assets")
            await dcc_call("blender_interchange__import_file", {"path": CERAMIC_POT_GLTF, "collection_name": "BenchmarkEnv"}, "Test D: import_file ceramic_pot.gltf")

            # Test E: Camera, 3 Area lights, World, Cycles render, Viewport capture
            for lname, loc, energy, size in [
                ("KeyLight", [2.5, -2.5, 3.2], 180.0, 2.0),
                ("FillLight", [-2.8, -2.0, 2.4], 80.0, 2.5),
                ("RimLight", [0.5, 4.2, 2.8], 140.0, 2.0),
            ]:
                await dcc_call("blender_lighting__create_light", {"light_type": "AREA", "name": lname, "location": loc, "energy": energy, "size": size}, f"Test E: light {lname}")

            await dcc_call("blender_lighting__set_world_background", {"color": [0.72, 0.78, 0.86], "strength": 1.0}, "Test E: set_world_background")
            await dcc_call("blender_camera__create_camera", {"name": "BenchCam", "location": [3.4, -3.6, 2.1], "lens": 35.0, "set_as_active": True}, "Test E: create_camera")
            await dcc_call("blender_objects__rotate_object", {"object_name": "BenchCam", "rotation": [1.18, 0.0, 0.75]}, "Test E: aim camera")
            await dcc_call("blender_render__set_render_settings", {"engine": "CYCLES", "resolution_x": 960, "resolution_y": 540, "samples": 32, "output_path": PREVIEW_FINAL}, "Test E: set_render_settings")
            await dcc_call("blender_render__render_scene", {"output_path": PREVIEW_FINAL, "write_still": True}, "Test E: render_scene")
            await dcc_call("blender_render__capture_viewport", {"filepath": VIEWPORT_PNG, "resolution_x": 800, "resolution_y": 450}, "Test E/G: capture_viewport")

            # Test F: Save .blend, export .glb, re-import into fresh collection & verify (test new_scene last as it resets instance on 5.3.0)
            await dcc_call("blender_scene__save_scene", {"filepath": BLEND_PATH}, "Test F: save_scene .blend")
            await dcc_call("blender_interchange__export_gltf", {"path": GLB_PATH}, "Test F: export_gltf .glb")
            await dcc_call("blender_collection__create_collection", {"name": "ReimportedGLB"}, "Test F: create ReimportedGLB collection")
            await dcc_call("blender_interchange__import_file", {"path": GLB_PATH, "collection_name": "ReimportedGLB"}, "Test F: re-import .glb")
            await dcc_call("blender_scene__list_objects", {}, "Test F: verify re-imported objects")
            await dcc_call("blender_materials__list_materials", {}, "Test F: verify re-imported materials")
            await dcc_call("blender_scene__new_scene", {}, "Test F: new_scene (5.3.0 stability check)")

    proc.terminate()
    try:
        proc.wait(timeout=5)
    except subprocess.TimeoutExpired:
        proc.kill()
    log_f.close()

    with open(REPORT_JSON, "w", encoding="utf-8") as f:
        json.dump(metrics, f, indent=2)
    print("BENCHMARK_B_COMPLETE", json.dumps({
        "blender_boot_s": metrics["blender_boot_s"],
        "mcp_connect_s": metrics["mcp_connect_s"],
        "initial_tools": len(metrics["initial_tools"]),
        "skills_loaded": len(metrics["skills_loaded"]),
        "execute_python_blocked": metrics["execute_python_blocked"],
        "calls": len(metrics["calls"]),
        "failures": len(metrics["failures"]),
        "total_response_chars": sum(c["response_chars"] for c in metrics["calls"]),
    }))


if __name__ == "__main__":
    asyncio.run(run_benchmark())
