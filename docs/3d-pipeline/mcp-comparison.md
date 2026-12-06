# Blender MCP Candidate Comparison & Selection

Evaluated sequentially on **Windows 11**, **Blender 5.3.0** (`hash 02f0899d78e3`), and **NVIDIA GeForce RTX 5070 Ti (OptiX)** using fresh Blender instances and the same controlled benchmark task (scene inspection, architectural wall with window boolean, table + props, PBR materials, external CC0 asset, 3 area lights + world, Cycles OptiX `960x540` 32-sample render, viewport screenshot, `.blend` + `.glb` export and re-import).

Benchmark artifacts and screenshots are stored under:
- `.artifacts/blender-mcp-evaluation/mcp-for-blender/`
- `.artifacts/blender-mcp-evaluation/dcc-mcp/`

## Side-by-Side Comparison

| Criterion | Candidate A: `mcp-for-blender` (`v2.5.0`) | Candidate B: `dcc-mcp-blender` (`v0.2.30`) |
| --- | --- | --- |
| **Antigravity compatibility** | **Verified** (stdio MCP via `uvx mcp-for-blender`, `1.067s` init, `12` tools, `27,251` schema chars) | **Verified** (Streamable HTTP `http://127.0.0.1:9765/mcp`, `0.073s–0.100s` init, `4` gateway tools, `7,100` initial schema chars) |
| **Blender 5.3.0 compatibility** | **Pass** in GUI mode (`bpy.app.timers`); blocks `read_factory_settings` safely and suggests `read_homefile(use_empty=True)`. Cannot run in `--background` mode. | **Partial / Buggy**: `blender_scene__new_scene` caused the Blender 5.3.0 instance to exit/deregister (`instance-offline`); `blender_mesh_ops__boolean_op` returned HTTP 400. |
| **Scene inspection** | **Pass** (`get_scene_info`: `0.080s`, `284` chars structured summary) | **Pass** (`get_session_info`, `get_scene_info`, `list_objects`: `1,228` chars) |
| **Modeling** | **Pass** (`0.068s`, clean bevels, boolean window, transforms applied, `BenchmarkEnv` collection) | **Partial** (`create_primitive` & `add_modifier` worked for boxes; `uv_sphere` and `boolean_op` returned HTTP 400; `delete_object` & `rotate_object` lacked schema properties) |
| **Materials** | **Pass** (`0.037s`, 4 Principled BSDF materials assigned and preserved in GLB) | **Failed** (`create_material` & `set_world_background` advertise empty `props=[]` schemas, causing keyword argument errors) |
| **External asset search** | **Gated by UI consent** (`search_assets` reports Poly Haven is switched off until user ticks it in Blender `N`-panel) | **Partial** (`search_assets` returned `"Unsupported asset type(s)"` for `"models"`; local `import_file` worked for `.gltf`/`.glb`) |
| **Viewport feedback** | **Pass** (`look`: `1.327s`, returns `542,964`-byte Cycles 16-sample PNG directly as `ImageContent`) | **Pass** (`capture_viewport` saved `800x450` OpenGL viewport PNG to disk) |
| **Cycles rendering** | **Pass** (`4.773s` for `960x540` 32-sample OptiX render; clean `preview_final.png`) | **Partial** (`render_scene` ran, but camera aim failed due to `rotate_object` empty schema, producing an un-aimed grey frame) |
| **GLB export** | **Pass** (`0.217s` for `.blend` save + `.glb` export + `read_homefile` re-import verification) | **Pass** (`save_scene` + `export_gltf` + `import_file` succeeded) |
| **Reliability** | **High** (`1/9` failure from test arg mismatch; `0` crashes, `0` disconnects) | **Low on 5.3.0** (`24/63` failures; requires 3–6s polling after port `9765` opens; `new_scene` kills instance; 40+ tools have empty `inputSchema`) |
| **Security** | **Moderate/High Risk**: Executes arbitrary Python (`execute_blender_code`) over unauthenticated, unencrypted `localhost:9876` TCP socket; defaults to `localhost` and refuses non-loopback unless user enables Remote Connections. Sends telemetry to Supabase unless `disable_telemetry` is called. | **Stronger Sandbox**: `DCC_MCP_BLENDER_DISABLE_ARBITRARY_SCRIPT=1` genuinely blocks `execute_python` (`"execute_python is disabled by configuration"`), and gateway binds `127.0.0.1:9765`. |
| **Token efficiency** | **High** (`9` calls, `2,860` total response chars) | **Low** (`63` calls, `261,782` total response chars due to `200k+` chars returned by `load_skill` across 12 skills and repeated retries) |
| **Setup complexity** | **Low** (`uvx mcp-for-blender install-addon`, enable in Blender, bind `localhost:9876`) | **Medium** (22.5 MB Windows Extension ZIP, gateway + ephemeral backend port, instance registration wait, `tool_slug` prefixing) |

## Selected Primary MCP Server

**Selected**: **Candidate A — `mcp-for-blender` (`v2.5.0`)**, configured in `.agents/mcp_config.json` (`BLENDER_HOST=localhost`, `BLENDER_PORT=9876`).

**Rationale**:
1. On **Blender 5.3.0 + Windows 11**, `mcp-for-blender` completed the entire benchmark (modeling, boolean window, PBR materials, OptiX Cycles render, live `look` screenshot, `.blend` + `.glb` export/re-import) in **9 calls and 2,860 response chars** with zero crashes.
2. `dcc-mcp-blender` v0.2.30 (whose CI matrix tops out at Blender 5.2.1) exhibited **critical Blender 5.3.0 instability** (`new_scene` deregisters the live instance), `HTTP 400` failures on `boolean_op`, empty `inputSchema` definitions on 40+ typed tools, and **~90× higher response character overhead** (`261,782` vs `2,860` chars).
3. The overlapping `dcc_mcp_blender` extension was removed from Blender 5.3.0 so only one MCP integration is active.

## Security & Operational Guardrails for `mcp-for-blender`

- Bind exclusively to `localhost:9876` (never enable "Allow Remote Connections").
- Call `disable_telemetry` at session start if telemetry is undesired.
- Save `.blend` files before destructive operations; never pass untrusted external code to `execute_blender_code`.
- Use `bpy.ops.wm.read_homefile(use_empty=True)` instead of `read_factory_settings()` during live MCP sessions.
- Keep deterministic production builds in version-controlled scripts under `blender/` executed via headless `blender.exe --background --python ...` (since `mcp-for-blender` requires GUI mode for interactive lookdev).
