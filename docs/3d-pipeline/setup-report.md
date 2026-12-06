# Research Atlas 2.0 — Blender Production Toolchain Setup Report

## 1. Environment Audit Summary

Full details in [environment-audit.md](environment-audit.md):
- **Repository / Branch**: `D:\Development\Portfolio\hammadzaigham.github.io` on `research-atlas-2` (HEAD `0b270bc0df7df78c251ea31e0e181f5893b61c4d`)
- **Blender**: `5.3.0` (`hash 02f0899d78e3`, `C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`, not on `PATH`)
- **Embedded Python**: `3.13.13`
- **GPU / Cycles**: `NVIDIA GeForce RTX 5070 Ti Laptop GPU` (`OPTIX` and `CUDA` enabled)
- **Tooling**: `uv 0.13.13`, `uvx`, Node.js `v26.14.0`, npm `11.21.3`
- **Global MCP**: `C:\Users\hamma\.gemini\config\mcp_config.json` (untouched)

## 2. Installed Blender Skills (Project-Scoped)

Installed **19 project-scoped skills** from `@el4cteo/blender-skills` (`v1.4.2`, MIT) into `.agents/skills/`:
- `blender-core`, `blender-scene-setup`, `blender-hardsurface-modeling`, `blender-sculpting`, `blender-retopology-uv`, `blender-pbr-materials`, `blender-texturing`, `blender-texture-baking`, `blender-geometry-nodes`, `blender-game-optimization`, `blender-export-pipelines`, `blender-rendering`, `blender-lighting-lookdev`, `blender-environment-kits`, `blender-time-of-day`, `blender-weather-fx`, `blender-pipeline-automation`, `blender-asset-qa`, `blender-workflow-recipes`.
- Verified each directory contains a valid `SKILL.md`.
- Note on Windows compatibility: `blender.exe` is not on `PATH`, so headless CLI scripts invoke `"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"`.

## 3. Custom Art-Direction Skill

Created `.agents/skills/research-atlas-art-direction/SKILL.md` codifying environment-first construction, reference-first and asset-first workflows, PBR material & lighting standards, technical credibility rules (DWC-FastAuth, RoadWatch, DyGRAV), 3-camera composition design, Checkpoints A–F, and the quality gate.

## 4. MCP Benchmark Results & Selection

Full comparison in [mcp-comparison.md](mcp-comparison.md):
- **Candidate A (`mcp-for-blender` v2.5.0)**: `5.784s` Blender boot, `1.067s` MCP connect, `12` tools (`27,251` schema chars), `9` calls (`2,860` response chars), `4.773s` Cycles OptiX `960x540` render, `1.327s` live `look` Cycles screenshot, `0.217s` `.blend` + `.glb` export/re-import. Artifacts in `.artifacts/blender-mcp-evaluation/mcp-for-blender/` (`preview_final.png`, `viewport_look_0.png`, `benchmark_scene.blend`, `benchmark_scene.glb`, `results.json`).
- **Candidate B (`dcc-mcp-blender` v0.2.30)**: `11.495s–12.32s` Blender boot, `0.073s–0.100s` Streamable HTTP connect (`http://127.0.0.1:9765/mcp`), `4` gateway tools (`7,100` initial schema chars), `63` calls (`261,782` response chars, `24` failures). `DCC_MCP_BLENDER_DISABLE_ARBITRARY_SCRIPT=1` successfully blocked `execute_python`, **however** `blender_scene__new_scene` caused the Blender 5.3.0 instance to exit/deregister (`instance-offline`), `boolean_op` returned HTTP 400, and 40+ typed tools advertised empty `inputSchema` (`props=[]`). Artifacts in `.artifacts/blender-mcp-evaluation/dcc-mcp/` (`preview_final.png`, `viewport_capture.png`, `benchmark_scene.blend`, `benchmark_scene.glb`, `results.json`).

**Selected Primary MCP**: **`mcp-for-blender` (`v2.5.0`)**. The overlapping `dcc_mcp_blender` extension was removed from Blender 5.3.0.

## 5. Configuration & Startup Instructions

Project MCP config written to `.agents/mcp_config.json`:
```json
{
  "mcpServers": {
    "blender-mcp": {
      "command": "uvx",
      "args": ["mcp-for-blender"],
      "env": {
        "BLENDER_HOST": "localhost",
        "BLENDER_PORT": "9876"
      }
    }
  }
}
```

**Startup**:
1. Open Blender 5.3.0 (`C:\Program Files\Blender Foundation\Blender 5.3\blender.exe`) in GUI mode (required for `bpy.app.timers`).
2. Press `N` in the 3D Viewport -> **MCP for Blender** panel -> click **Start MCP Server** (binds `localhost:9876`).
3. Reload/open the workspace in Antigravity so `.agents/mcp_config.json` connects to `blender-mcp`.
4. For reproducible batch builds and CI rendering, run `blender.exe --background --python blender/<script>.py`.

## 6. Asset Library Findings

Documented in [asset-sourcing.md](asset-sourcing.md):
- **Primary**: **Poly Haven** (100% CC0 HDRIs, PBR textures, interior/exterior props) + **ambientCG** (100% CC0 PBR materials) + **Innerscene 3D Parts Library** (CC0 real-scale buildings, sidewalks, small-cell RSU pole, EV charger, bollards).
- **Selective**: **Sketchfab** & **BlenderKit** (per-asset license verification required; never assume blanket CC0).
- **Avoid for photoreal hero**: **Poly Pizza** (stylized low-poly, mixed CC0/CC-BY).

## 7. Security Considerations & Remaining Limitations

- `mcp-for-blender` executes arbitrary Python over an unauthenticated `localhost:9876` socket: keep bound strictly to `localhost`, never enable remote connections, save `.blend` files before destructive ops, and call `disable_telemetry` if Supabase telemetry is undesired.
- `mcp-for-blender` cannot run in `--background` headless mode; headless builds continue using `blender.exe --background --python ...`.
- No existing Research Atlas production scene scripts, GLBs, renders, or website routes were modified during this toolchain setup assignment.
