import asyncio, json, os, socket, subprocess, time
from mcp import ClientSession
from mcp.client.streamable_http import streamable_http_client

ART_DIR = os.path.dirname(os.path.abspath(__file__))
BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"

async def main():
    env = {**os.environ, "DCC_MCP_BLENDER_DISABLE_ARBITRARY_SCRIPT": "1"}
    log_f = open(os.path.join(ART_DIR, "blender_stdout.log"), "w", encoding="utf-8")
    proc = subprocess.Popen([BLENDER_EXE, "--python-expr", "import addon_utils\ntry: addon_utils.disable('blender_mcp', default_set=False)\nexcept Exception: pass\n"], env=env, stdout=log_f, stderr=subprocess.STDOUT)
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < 25.0:
        try:
            with socket.create_connection(("127.0.0.1", 9765), timeout=0.5):
                break
        except OSError:
            await asyncio.sleep(0.3)

    lines = []
    async with streamable_http_client("http://127.0.0.1:9765/mcp") as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            for sk in ("blender-scene", "blender-collection", "blender-objects", "blender-mesh-ops", "blender-mesh", "blender-materials", "blender-lighting", "blender-camera", "blender-render", "blender-interchange", "blender-asset-source"):
                r = await session.call_tool("load_skill", {"skill_name": sk})
                d = json.loads(r.content[0].text)
                for t in d.get("tools", []):
                    props = list((t.get("inputSchema") or {}).get("properties", {}).keys())
                    req = (t.get("inputSchema") or {}).get("required", [])
                    lines.append(f"{t['name']} | req={req} | props={props}")
    with open(os.path.join(ART_DIR, "schemas_summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    print("WROTE_SCHEMAS", len(lines))
    proc.terminate()
    proc.wait(timeout=5)
    log_f.close()

asyncio.run(main())
