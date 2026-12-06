# Security Verification & MCP Cleanup Report

Verified on `2026-12-06` against **Blender 5.3.0** and **`mcp-for-blender` v2.5.0**.

## 1. Localhost Socket Binding (`127.0.0.1:9876`)
- Verified via `netstat -ano` while Blender 5.3.0 was running `blender_mcp.py`:
  `TCP    127.0.0.1:9876         0.0.0.0:0              LISTENING       20152`
- Add-on preference `bind_address` confirmed as `localhost` (`allow_remote_connections` disabled).

## 2. Supabase Telemetry Disablement (`v2.5.0`)
- Executed documented MCP tool `disable_telemetry` (`set_telemetry_consent(consent=False)`) and persisted with `bpy.ops.wm.save_userpref()`.
- Verified `addon_prefs.preferences.telemetry_consent == False`.
- Documented v2.5.0 response: *"Data collection is now OFF. Prompts, code, screenshots and scene data are no longer collected. Minimal anonymous usage counts (tool name, success, duration) still apply -- see the terms for details."* (There is no separate environment variable to disable minimal usage counts in v2.5.0.)

## 3. MCP Configuration & Duplicate Check
- **Project config** (`.agents/mcp_config.json`): Single entry `blender-mcp` (`uvx mcp-for-blender`, `BLENDER_HOST=localhost`, `BLENDER_PORT=9876`).
- **Global config** (`%USERPROFILE%\.gemini\config\mcp_config.json`): Contains `rea`, `grep`, `deepwiki`, `context7` — **zero** Blender MCP duplicates.
- **Blender Extensions**: `dcc_mcp_blender` was previously removed (`STATUS Removed "dcc_mcp_blender"`).
