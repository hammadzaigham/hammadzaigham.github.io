# Phase 2 Preproduction & Environmental Blockouts

All three blockouts were constructed in **Blender 5.3.0** via **`mcp-for-blender` v2.5.0** (`127.0.0.1:9876`, `telemetry_consent=False`) using **Cycles OptiX** on the **RTX 5070 Ti** (`1280x720`, 48 samples, `AgX`).

No production GLBs, Three.js scenes, website routes, or `blender/scene_*.py` scripts were modified.

---

## 1. Art Direction & Scene Architecture

Each environment uses a consistent, real-world-scale (`1m = 1 Blender unit`) architectural setting with foreground, middle ground, and background depth, organized into nine collections:
`Environment`, `Architecture`, `Ground`, `Primary Objects`, `Infrastructure`, `Vegetation`, `Lighting`, `Cameras`, `Technical Overlays`.

### A. Embodied AI / DyGRAV (`blender/production/embodied_ai/scene.blend`)
- **Research Grounding**: *DyGRAV* (`doi:10.3390/info17101030`), Figure 4 (*"Walk past the couch and stop near the ceramic bowl on the dining table next to the window"*).
- **Scene Design**: Multi-zone residential interior with an entrance hallway (`interior_door.glb`), oak-and-steel staircase (`0.18m` rise / `0.28m` tread), living room (`sofa_02`, `coffee_table_round_01`, `modern_arm_chair_01`), kitchen counter distractor (`Obj_CounterBowl_Distractor`), and dining room target (`Obj_CeramicBowl_Target` next to the 3-bay black steel window overlooking a sunlit courtyard with `campus_building_3s.glb` and trees).
- **Selected Hero Composition**: `Cam2_Primary` (agent-perspective three-quarter view along the floor navigation trajectory past the couch toward the dining table and window).
- **Remaining Requirements for Phase 3**: Add lathe ceramic bowl geometry with glaze variation, wall sconces/ceiling downlights, hallway rug/trim details, and final 96+ sample Cycles lighting + Draco GLB export.

### B. Intelligent Mobility / RoadWatch (`blender/production/intelligent_mobility/scene.blend`)
- **Research Grounding**: *RoadWatch* (`src/data/researchData.ts`) — monocular windshield dashcam video + GPS coordinates, **YOLOv8s** pothole/crack bounding proposals, and **INT8 SegFormer-B0** roadway segmentation mask. No undocumented LiDAR, radar, or roadside camera masts.
- **Scene Design**: Modern two-lane urban/campus arterial street (`campus_building_3s.glb`, `curtain_wall.glb`, `highrise_building.glb`, `sidewalk_curb.glb`, `planter_bench.glb`, `small_cell_rsu.glb` streetlights, storm drains, `brick_crosswalk`, street trees). Municipal pearl-white passenger car with windshield-mounted monocular dashcam (`Obj_WindshieldDashcam`), recessed broken-asphalt pothole (`Obj_PotholeCrater` + `Obj_PotholeAggregate`), and bitumen-sealed pavement cracks (`Obj_RoadCrack_*`). Visually separated 14% translucent `Overlay_SegFormerRoadMask` and `Overlay_YOLOReticle_*`.
- **Selected Hero Composition**: `Cam2_Primary` (three-quarter hero view showing the inspection vehicle, recessed pothole, pavement cracks, separated segmentation mask & YOLO reticle, and urban streetscape).
- **Remaining Requirements for Phase 3**: Add speed-limit signage (`speed_limit_signs.glb`), weathered asphalt patch texture variation, and final 96+ sample Cycles lighting + Draco GLB export.

### C. Trusted Systems / DWC-FastAuth (`blender/production/trusted_systems/scene.blend`)
- **Research Grounding**: *DWC-FastAuth* (`src/data/researchData.ts`) — V2X pre-authorization before pad contact, bounded pad-key credentials, and inductive wireless power transfer.
- **Scene Design**: Modern campus EV charging corridor with satin metallic slate EV (`Obj_ElectricVehicle`) + roof V2X fin (`Obj_V2XRoofFin`), modern RSU mast (`small_cell_rsu.glb`), curbside EV power cabinet (`ev_charger.glb`) + stainless bollards (`steel_bollard.glb`), and flush road-embedded DWC vault (`Infra_PadVaultSlab`, `Infra_FerriteBar_*`, `Infra_Coil*`, `Infra_FeederConduit`, `Infra_PadCutawayGlass`). Three visually distinct overlays: (1) segmented blue `Overlay_V2XDash_*` comms, (2) compact emerald `Overlay_AuthStatusLED`, and (3) localized amber `Overlay_InductiveField_*` beneath the EV chassis.
- **Selected Hero Composition**: `Cam2_Primary` (three-quarter hero view framing the EV over the embedded pad, RSU pole, power cabinet, bollards, and campus buildings).
- **Remaining Requirements for Phase 3**: Add detailed underground concrete/asphalt cutaway cross-section bevels, subtle curbside electrical signage, and final 96+ sample Cycles lighting + Draco GLB export.

---

## 2. Reference Boards & Camera Previews
- [embodied-ai/references.md](file:///d:/Development/Portfolio/hammadzaigham.github.io/review/3d-preproduction/embodied-ai/references.md) & `reference-board.png` (`cam1-establishing.png`, `cam2-primary.png`, `cam3-detail.png`)
- [roadwatch/references.md](file:///d:/Development/Portfolio/hammadzaigham.github.io/review/3d-preproduction/roadwatch/references.md) & `reference-board.png` (`cam1-establishing.png`, `cam2-primary.png`, `cam3-detail.png`)
- [trusted-systems/references.md](file:///d:/Development/Portfolio/hammadzaigham.github.io/review/3d-preproduction/trusted-systems/references.md) & `reference-board.png` (`cam1-establishing.png`, `cam2-primary.png`, `cam3-detail.png`)

---

## 3. Blender / MCP Workflow & Known Limitations
- **Workflow**: Built via `mcp-for-blender` (`localhost:9876`, `telemetry_consent=False`) using context-safe `bpy.data`/`bmesh` helpers (avoiding `bpy.ops.wm.read_factory_settings()` and `bpy.context.active_object` inside timer callbacks).
- **Known Limitations**:
  - `mcp-for-blender` requires GUI Blender (`bpy.app.timers` does not tick in `--background`).
  - `interior_door.glb` imported cleanly (`1.15m × 0.25m × 2.29m`); `staircase.glb` from Innerscene failed glTF UTF-8 validation (`Bad glTF`), so the staircase blockout uses architectural `0.18m/0.28m` oak-and-steel geometry.
  - OneDrive `Documents/PhD/PhD Applications` was not present on this machine; technical grounding was verified directly from `src/data/researchData.ts` and `src/data/researchEvidence.ts`.
