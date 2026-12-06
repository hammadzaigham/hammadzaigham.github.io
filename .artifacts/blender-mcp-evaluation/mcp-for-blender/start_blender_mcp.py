import addon_utils
import bpy

addon_utils.enable("blender_mcp", default_set=True, persistent=True)

def _auto_start():
    try:
        bpy.ops.blendermcp.start_server()
        print("BLENDERMCP_STARTED_OK", flush=True)
    except Exception as e:
        print("BLENDERMCP_START_ERR", e, flush=True)
    return None

bpy.app.timers.register(_auto_start, first_interval=0.5)
