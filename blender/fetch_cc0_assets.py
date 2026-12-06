"""Download CC0 HDRIs, PBR textures, and 3D models from Poly Haven API into blender/assets/."""
import json
import os
import urllib.request

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")
os.makedirs(ASSETS_DIR, exist_ok=True)
HEADERS = {"User-Agent": "ResearchAtlas/2.0 (https://hammadzaigham.github.io/)"}


def fetch_json(url):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read())


def download(url, dst):
    if os.path.exists(dst) and os.path.getsize(dst) > 0:
        return
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=30) as resp, open(dst, "wb") as f:
        f.write(resp.read())
    print("Downloaded", os.path.relpath(dst, ASSETS_DIR))


def fetch_hdri(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    info = files["hdri"]["1k"]["hdr"]
    download(info["url"], os.path.join(ASSETS_DIR, "hdris", f"{asset_id}_1k.hdr"))


def fetch_texture(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    for map_name in ("Diffuse", "Rough", "nor_gl"):
        if map_name in files:
            fmt = "jpg" if "jpg" in files[map_name]["1k"] else "png"
            url = files[map_name]["1k"][fmt]["url"]
            download(url, os.path.join(ASSETS_DIR, "textures", asset_id, f"{map_name}.{fmt}"))


def fetch_model_glb(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    gltf = files["gltf"]["1k"]["gltf"]
    base_dir = os.path.join(ASSETS_DIR, "models", asset_id)
    download(gltf["url"], os.path.join(base_dir, f"{asset_id}.gltf"))
    for rel, meta in gltf.get("include", {}).items():
        download(meta["url"], os.path.join(base_dir, rel))


if __name__ == "__main__":
    for h in ("aristea_wreck_puresky", "brown_photostudio_02"):
        fetch_hdri(h)
    for t in ("wood_floor", "asphalt_04", "brushed_concrete_03", "leafy_grass"):
        fetch_texture(t)
    for m in ("calathea_orbifolia_01",):
        fetch_model_glb(m)
    print("CC0_ASSETS_READY")
