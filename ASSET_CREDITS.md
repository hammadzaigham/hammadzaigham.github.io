# Asset Credits & 3D Scene Inventory

All 3D research environments combine original Blender 5.3.0 custom modeling and procedural materials with verified **CC0 (Public Domain)** assets from Poly Haven. No third-party stock models with restrictive licenses or paid assets are used.

## Original Scene Compositions

| Asset | Source / Script | Creator | License | Attribution & Modifications |
| --- | --- | --- | --- | --- |
| Embodied AI Indoor Scene (`scene-embodied-ai.webp`, `scene-embodied-ai.webm`, `embodied-ai.glb`, `embodied_ai.blend`) | `blender/scene_embodied_ai.py`, `blender/materials.py` | Hammad Ahmed / Research Atlas 2.0 | Project Original (CC0-compatible) | Custom room architecture, sofa, dining table, chairs, ceramic & terracotta bowls, and navigation path. Inspired by Chaudhary et al. (2026) Figure 4; conceptual indoor room, not Matterport3D data. |
| Intelligent Mobility Roadway Scene (`scene-intelligent-mobility.webp`, `scene-intelligent-mobility.webm`, `intelligent_mobility.blend`) | `blender/scene_intelligent_mobility.py`, `blender/materials.py` | Hammad Ahmed / Research Atlas 2.0 | Project Original | Custom subdivision-smoothed vehicle, pothole depression, localization frame, guardrail, and roadside camera mast. |
| Trusted Systems EV Charging Scene (`scene-trusted-systems.webp`, `scene-trusted-systems.webm`, `trusted_systems.blend`) | `blender/scene_trusted_systems.py`, `blender/materials.py` | Hammad Ahmed / Research Atlas 2.0 | Project Original | Custom EV, embedded dynamic wireless charging pad with copper coil geometry, roadside unit mast, backend cabinet, and pre-authorization arcs. |

## Third-Party CC0 Assets (Poly Haven)

| Asset | Source URL | Creator | License | Redistribution / Usage |
| --- | --- | --- | --- | --- |
| `brown_photostudio_02` (1k HDRI) | https://polyhaven.com/a/brown_photostudio_02 | Poly Haven (Sergej Majboroda) | CC0 1.0 | Used for indoor environmental lighting in `embodied_ai.blend` (not redistributed standalone). |
| `aristea_wreck_puresky` (1k HDRI) | https://polyhaven.com/a/aristea_wreck_puresky | Poly Haven (Jarod Guest, Sergej Majboroda) | CC0 1.0 | Used for outdoor sky lighting and reflections in `intelligent_mobility.blend` and `trusted_systems.blend`. |
| `wood_floor` (1k PBR maps) | https://polyhaven.com/a/wood_floor | Poly Haven (Rob Tuytel) | CC0 1.0 | Hardwood plank diffuse, roughness, and normal maps in `embodied_ai.blend` and `embodied-ai.glb`. |
| `asphalt_04` (1k PBR maps) | https://polyhaven.com/a/asphalt_04 | Poly Haven (Rob Tuytel) | CC0 1.0 | Roadway asphalt diffuse, roughness, and normal maps in roadway scenes. |
| `brushed_concrete_03` (1k PBR maps) | https://polyhaven.com/a/brushed_concrete_03 | Poly Haven (Dario Barresi) | CC0 1.0 | Curb and sidewalk diffuse, roughness, and normal maps in roadway scenes. |
| `leafy_grass` (1k PBR maps) | https://polyhaven.com/a/leafy_grass | Poly Haven (Rob Tuytel) | CC0 1.0 | Roadside verge diffuse, roughness, and normal maps in roadway scenes. |
| `calathea_orbifolia_01` (1k glTF model) | https://polyhaven.com/a/calathea_orbifolia_01 | Poly Haven (James Raycock, Rico Cilliers) | CC0 1.0 | Potted indoor plant placed in the dining corner of `embodied_ai.blend` and embedded in `embodied-ai.glb` (CC0 allows redistribution). |

For published paper figures, PreySense screenshots, and RoadWatch interface captures, see [RESEARCH_ASSETS.md](RESEARCH_ASSETS.md).
