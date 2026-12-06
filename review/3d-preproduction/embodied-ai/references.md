# Embodied AI (DyGRAV) — Visual References & Asset Inventory

## 1. Environmental & Architectural Design
- **Environmental Setting**: Contemporary multi-zone interior residence with an open-plan living room, hallway/doorway transition, dining area next to a full-height window, kitchen counter/island, and an architectural oak staircase leading to an upper landing.
- **Architectural Style**: Warm Scandinavian-modern residential architecture (oak plank flooring, matte plaster walls, white baseboards, black steel window mullions, exterior sunlit courtyard).
- **Primary Objects**: Chesterfield sofa, round coffee table, accent armchair, dining table & 4 chairs, kitchen island, target ivory **ceramic bowl** (on dining table next to window) vs. distractor **terracotta bowl** (on kitchen counter), framed wall art, walnut sideboard, indoor plants, oak staircase, interior doorway.
- **Materials & Textures**: CC0 Poly Haven `wood_floor`, `leafy_grass`, `concrete_pavers_02`, matte plaster, woven rug, brushed black steel, architectural glass, glazed ivory ceramic vs. matte terracotta.
- **Lighting & Atmosphere**: Natural warm daylight streaming through the floor-to-ceiling window (`quadrangle_sunny` / `anniversary_lounge` HDRI + aligned directional Sun + soft window bounce).
- **Camera Composition**:
  1. `Camera 1 (Establishing)`: Wide 16:9 corner view showing the living room, hallway/staircase transition, kitchen island, dining table, and sunlit exterior courtyard.
  2. `Camera 2 (Primary Subject)`: Three-quarter view along the agent's navigation path past the couch toward the dining table and window landmark.
  3. `Camera 3 (Technical Detail)`: Closer view framing the spatial disambiguation between the counter distractor bowl and the dining-table ceramic bowl next to the window (`next_to(table, window)`).
- **Scientific / Engineering Details**: Grounded in Chaudhary et al. (2026) *DyGRAV* (`doi:10.3390/info17101030`), Figure 4 (*"Walk past the couch and stop near the ceramic bowl on the dining table next to the window"*). A restrained blue trajectory on the floor marks the navigation path and a subtle highlight ring marks the target landmark without cluttering the room.

## 2. Photographic & Architectural References
1. **Modern Kitchen & Dining Area in Daylight** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Modern_kitchen_and_dining_area_in_a_bright_apartment_on_a_sunny_day_with_simple_decor_and_furniture.jpg) (CC BY 2.0, Shixart1985)
2. **Modern Living Room with Large Windows** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Modern_living_room_with_large_windows_showing_view_of_trees_and_lake_in_daylight.jpg) (CC BY 2.0, Shixart1985)
3. **Open-Concept Dining Table & Living Room** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Dining_Table_-_Living_Room_(40843668562).jpg) (CC BY 2.0)
4. **Combined Living & Dining Room** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Mapa_by_Malas_a_Montes_-_living_and_dining_room.jpg) (CC BY 4.0)
5. **Robie House Living Room Hallway** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Living_Room_Hallway,_Frederick_C._Robie_House,_Woodlawn_Avenue_and_58th_Street,_Hyde_Park,_Chicago,_IL.jpg) (CC BY-SA 2.0)
6. **Anniversary Lounge Indoor HDRI** — [Poly Haven](https://polyhaven.com/a/anniversary_lounge) (CC0 1.0)

## 3. Curated 3D Assets & Licenses

| Asset | Source URL | License | Attribution | Format | Size / Polygons |
| --- | --- | --- | --- | --- | --- |
| `sofa_02` | https://polyhaven.com/a/sofa_02 | CC0 1.0 | None required | `.gltf` | 2,728 polys |
| `dining_table` | https://polyhaven.com/a/dining_table | CC0 1.0 | None required | `.gltf` | 1,048 polys |
| `dining_chair_02` | https://polyhaven.com/a/dining_chair_02 | CC0 1.0 | None required | `.gltf` | 22,013 polys |
| `coffee_table_round_01` | https://polyhaven.com/a/coffee_table_round_01 | CC0 1.0 | None required | `.gltf` | 4,044 polys |
| `modern_arm_chair_01` | https://polyhaven.com/a/modern_arm_chair_01 | CC0 1.0 | None required | `.gltf` | ~6k polys |
| `modern_wooden_cabinet` | https://polyhaven.com/a/modern_wooden_cabinet | CC0 1.0 | None required | `.gltf` | ~4k polys |
| `ceramic_pot` | https://polyhaven.com/a/ceramic_pot | CC0 1.0 | None required | `.gltf` | 3,592 polys |
| `calathea_orbifolia_01` & `potted_plant_01/02` | https://polyhaven.com/models | CC0 1.0 | None required | `.gltf` | 6k–96k polys |
| `fancy_picture_frame_01` & `book_encyclopedia_set_01` | https://polyhaven.com/models | CC0 1.0 | None required | `.gltf` | ~4k polys |
| `campus_building_3s.glb` (exterior courtyard) | https://www.innerscene.com/tools/library/3d-parts/three-storey-office-building-16b33ce5 | CC0 1.0 | None required | `.glb` | ~12k polys |
| `wood_floor`, `leafy_grass`, `concrete_pavers_02`, `quadrangle_sunny` | https://polyhaven.com/ | CC0 1.0 | None required | 1k PBR / HDRI | ~1–2 MB each |
