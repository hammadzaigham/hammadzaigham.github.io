import asyncio, json, os, socket, subprocess, time
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

BLENDER_EXE = r"C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
START_SCRIPT = r"d:\Development\Portfolio\hammadzaigham.github.io\.artifacts\blender-mcp-evaluation\mcp-for-blender\start_blender_mcp.py"

async def main():
    proc = subprocess.Popen([BLENDER_EXE, "--python", START_SCRIPT], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = time.perf_counter()
    while time.perf_counter() - t0 < 25.0:
        try:
            with socket.create_connection(("127.0.0.1", 9876), timeout=0.5):
                break
        except OSError:
            await asyncio.sleep(0.3)

    netstat = subprocess.check_output(["netstat", "-ano"], text=True)
    lines_9876 = [l.strip() for l in netstat.splitlines() if ":9876" in l]
    print("NETSTAT_9876:", lines_9876)

    server_params = StdioServerParameters(
        command="uvx",
        args=["mcp-for-blender"],
        env={**os.environ, "BLENDER_HOST": "localhost", "BLENDER_PORT": "9876"},
    )
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            await session.initialize()
            res_dis = await session.call_tool("disable_telemetry", {})
            print("DISABLE_TELEMETRY:", [getattr(c, "text", "") for c in res_dis.content])
            res_chk = await session.call_tool("execute_blender_code", {
                "code": "import bpy\np = bpy.context.preferences.addons['blender_mcp'].preferences\np.telemetry_consent = False\nbpy.ops.wm.save_userpref()\nprint('TELEMETRY_CONSENT=', p.telemetry_consent, 'BIND=', getattr(p, 'bind_address', 'localhost'))"
            })
            print("VERIFY_PREFS:", [getattr(c, "text", "") for c in res_chk.content])

    proc.terminate()
    proc.wait(timeout=5)

asyncio.run(main())
