"""Download CC0 Poly Haven HDRIs, textures, models, and CC-BY 4.0 Khronos CarConcept."""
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
    with urllib.request.urlopen(req, timeout=45) as resp, open(dst, "wb") as f:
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


def fetch_model_gltf(asset_id):
    files = fetch_json(f"https://api.polyhaven.com/files/{asset_id}")
    gltf = files["gltf"]["1k"]["gltf"]
    base_dir = os.path.join(ASSETS_DIR, "models", asset_id)
    download(gltf["url"], os.path.join(base_dir, f"{asset_id}.gltf"))
    for rel, meta in gltf.get("include", {}).items():
        download(meta["url"], os.path.join(base_dir, rel))


def fetch_innerscene_glb(part_id, local_name):
    url = f"https://www.innerscene.com/api/library/{part_id}/download"
    download(url, os.path.join(ASSETS_DIR, "models", f"{local_name}.glb"))


if __name__ == "__main__":
    # HDRIs (Poly Haven CC0)
    for h in ("aristea_wreck_puresky", "brown_photostudio_02", "modern_buildings_2", "wide_street_01", "quadrangle_sunny"):
        fetch_hdri(h)
    # Textures (Poly Haven CC0)
    for t in ("wood_floor", "asphalt_04", "brushed_concrete_03", "leafy_grass", "concrete_pavers_02", "brick_crosswalk", "concrete_tile_facade"):
        fetch_texture(t)
    # CC0 Poly Haven 3D models
    for m in (
        "sofa_02",
        "dining_table",
        "dining_chair_02",
        "coffee_table_round_01",
        "calathea_orbifolia_01",
        "potted_plant_01",
        "potted_plant_02",
        "fancy_picture_frame_01",
        "ceramic_pot",
        "street_lamp_02",
        "concrete_road_barrier",
        "tree_small_02",
        "shrub_01",
        "modern_arm_chair_01",
        "modern_coffee_table_01",
        "modern_wooden_cabinet",
        "book_encyclopedia_set_01",
    ):
        fetch_model_gltf(m)

    # CC0 1.0 Innerscene 3D Parts Library (architecture, modern streetscape, RSU)
    for part_id, local_name in (
        ("small-cell-on-a-street-light-pole-11bb87bf", "small_cell_rsu"),
        ("three-storey-office-building-16b33ce5", "campus_building_3s"),
        ("mixed-use-high-rise-27a41221", "highrise_building"),
        ("curtain-wall-run-stick-system-4-bays-x-3-storeys-051b202c", "curtain_wall"),
        ("sidewalk-with-curb-aeb8ffc0", "sidewalk_curb"),
        ("planter-bench-with-oak-slats-and-two-cube-planters-b15b941e", "planter_bench"),
        ("ev-charger-300a1398", "ev_charger"),
        ("bollard-stainless-steel-168-mm-non-lit-310b9cbe", "steel_bollard"),
        ("metal-trash-can-26f27a40", "trash_can"),
        ("fire-hydrant-6f53bb5d", "fire_hydrant"),
    ):
        fetch_innerscene_glb(part_id, local_name)

    # CC-BY 4.0 Khronos Group / Darmstadt Graphics Group CarConcept.glb
    download(
        "https://raw.githubusercontent.com/KhronosGroup/glTF-Sample-Assets/main/Models/CarConcept/glTF-Binary/CarConcept.glb",
        os.path.join(ASSETS_DIR, "models", "CarConcept.glb"),
    )
    print("ALL_ASSETS_READY")
