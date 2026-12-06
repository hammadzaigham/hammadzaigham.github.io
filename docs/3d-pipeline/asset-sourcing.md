# 3D Asset Library Research & Curated Shortlist

All third-party assets imported into Research Atlas 2.0 must have a verified license recorded in `ASSET_CREDITS.md` before final delivery. Prefer **CC0 (Public Domain)** or explicitly permissive **CC-BY 4.0** assets with clean attribution.

## Source Evaluation

| Source | Quality & Architectural Suitability | Formats | License Rules | API & Automation | Verdict |
| --- | --- | --- | --- | --- | --- |
| **Poly Haven** (`https://polyhaven.com/`) | Photogrammetry-grade HDRIs, PBR textures, and interior/exterior props; excellent for architectural visualization. | `.gltf`, `.blend`, `.hdr`, `.exr`, `.jpg`/`.png` | **100% CC0 1.0** (no attribution required, commercial use allowed). | Public REST API (`api.polyhaven.com`) + `mcp-for-blender` integration (requires `N`-panel consent). | **Primary source** for HDRIs, PBR textures, vegetation, and interior furniture. |
| **ambientCG** (`https://ambientcg.com/`) | High-resolution seamless PBR materials (asphalt, concrete, pavers, facade cladding, metals). | `.zip` PBR maps (`Color`, `Roughness`, `NormalGL`, `Displacement`) | **100% CC0 1.0** (no attribution required). | Public REST API (`ambientcg.com/api/v2/full_json`). | **Primary backup** for architectural & roadway PBR materials. |
| **Innerscene 3D Parts** (`https://www.innerscene.com/tools/library/3d-parts`) | Real-scale architectural & civil assets (3-storey buildings, curtain walls, sidewalks, RSU small-cell poles, EV chargers, bollards). | Direct `.glb` | **CC0 1.0** on library parts (verify part page terms). | Direct `/api/library/<id>/download` & `/preview`. | **Primary source** for modern urban/campus architecture & street infrastructure. |
| **Sketchfab** (`https://sketchfab.com/`) | Huge variety including realistic modern EVs, roadside equipment, and urban props; quality varies widely. | `.glb` / `.gltf` / `.fbx` | **Per-asset licenses** (`CC0`, `CC-BY`, `CC-BY-NC`, `Standard`). Must filter & verify each asset individually. | OAuth required for automated downloads; manual browser download or authenticated API. | **Selective source** for hero vehicles or specialized props when CC0/CC-BY is verified. |
| **BlenderKit** (`https://www.blenderkit.com/`) | High-quality architectural visualization models and materials directly inside Blender. | Native `.blend` | **Mixed free/paid & per-asset licenses** (Royalty Free vs. CC0). Never treat as blanket CC0. | Blender add-on + web search; paid tier assets excluded. | **Secondary source** for free CC0/RF architectural details after license check. |
| **Poly Pizza** (`https://poly.pizza/`) | Stylized / low-poly assets; generally **not** suitable for photorealistic architectural visualization. | `.glb` / `.gltf` | **Mixed CC0 and CC-BY** (many require attribution). | Public API + `mcp-for-blender` integration. | **Avoid** for photorealistic hero scenes; use only for distant low-poly placeholders if needed. |

## Curated Shortlist by Category

1. **Modern Vehicles**:
   - `CarConcept.glb` (Khronos `glTF-Sample-Assets`, **CC BY 4.0** — detailed automotive body, wheels, brake discs, glazing; re-tinted to satin slate EV or municipal pearl-white).
   - Sketchfab **CC0 / CC-BY** modern electric crossovers/sedans (e.g., search `electric car` filtered by `downloadable=true`, `licenses=cc0,by`).
2. **Architecture**:
   - Innerscene `three-storey-office-building` (`campus_building_3s.glb`, **CC0 1.0**)
   - Innerscene `curtain-wall-run-stick-system-4-bays-x-3-storeys` (`curtain_wall.glb`, **CC0 1.0**)
   - Innerscene `mixed-use-high-rise` (`highrise_building.glb`, **CC0 1.0**)
3. **Road Infrastructure**:
   - Innerscene `sidewalk-with-curb` (`sidewalk_curb.glb`, **CC0 1.0**)
   - Poly Haven `concrete_road_barrier` (**CC0 1.0**)
   - Custom embedded DWC road vault + storm-drain grates (`blender/` scripts).
4. **Vegetation**:
   - Poly Haven `tree_small_02`, `shrub_01`, `calathea_orbifolia_01`, `potted_plant_01`, `potted_plant_02` (**CC0 1.0**).
5. **Street Furniture**:
   - Innerscene `planter-bench-with-oak-slats-and-two-cube-planters` (`planter_bench.glb`, **CC0 1.0**)
   - Innerscene `bollard-stainless-steel-168-mm-non-lit` (`steel_bollard.glb`, **CC0 1.0**)
6. **Interior Furniture**:
   - Poly Haven `sofa_02`, `modern_arm_chair_01`, `dining_table`, `dining_chair_02`, `coffee_table_round_01`, `modern_wooden_cabinet`, `book_encyclopedia_set_01`, `fancy_picture_frame_01`, `ceramic_pot` (**CC0 1.0**).
7. **Road & Architectural Materials**:
   - Poly Haven `asphalt_04`, `brushed_concrete_03`, `concrete_pavers_02`, `brick_crosswalk`, `leafy_grass`, `wood_floor` (**CC0 1.0**).
   - Poly Haven HDRIs: `wide_street_01`, `modern_buildings_2`, `quadrangle_sunny`, `aristea_wreck_puresky` (**CC0 1.0**).
8. **Electrical & Roadside Infrastructure**:
   - Innerscene `small-cell-on-a-street-light-pole` (`small_cell_rsu.glb`, **CC0 1.0** — modern street luminaire + top antenna radome + RSU enclosure + ground cabinet).
   - Innerscene `ev-charger` (`ev_charger.glb`, **CC0 1.0**).
