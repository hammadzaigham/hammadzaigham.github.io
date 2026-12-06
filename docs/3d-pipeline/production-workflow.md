# Research Atlas 2.0 — 3D Production Workflow

## End-to-End Pipeline

```text
Research & References
  -> Asset Discovery & Licensing (ASSET_CREDITS.md)
  -> Environmental Blockout (1m = 1 Blender unit, foreground/midground/background)
  -> Camera Composition Review (Establishing, Three-Quarter Hero, Technical Cutaway)
  -> Detailed Modeling & PBR Materials (apply scale before Object coordinates)
  -> Lighting & Cycles OptiX Rendering (HDRI + aligned Sun/Area lights)
  -> Visual Quality Approval (Checkpoints A–F)
  -> Native .blend Preservation (non-destructive modifiers/collections)
  -> GLB Optimization & Export (Draco compression, 512px–1024px JPEG/WebP textures)
  -> Three.js Integration (matched camera presets + RoomEnvironment + DRACOLoader)
  -> Browser Visual Validation (Playwright desktop/mobile, light/dark, zero console errors)
```

## Conventions & Organization

- **Units & Scale**: Metric, `1.0 Blender unit = 1.0 meter`. Always verify `min_z` grounding and `transform_apply(scale=True)` on architectural boxes before PBR mapping.
- **Naming Conventions**:
  - Environment shells: `Env_Ground`, `Env_RoadSurface`, `Env_Sidewalk_*`, `Env_Building_*`
  - Research props & equipment: `Prop_*`, `RSU_*`, `EV_*`, `Pad_*`, `Pothole_*`
  - Technical overlays (non-physical): `Overlay_*` (e.g., `Overlay_V2XDash_*`, `Overlay_HazardFrame_*`)
- **Blender Collections**:
  - `01_Environment` (terrain, road, sidewalks, buildings, vegetation)
  - `02_Infrastructure` (RSU, EV charger, bollards, road hardware)
  - `03_Hero_Subjects` (vehicles, interior target landmarks)
  - `04_Technical_Overlays` (restrained comms/field/detection indicators)
  - `05_Lighting_Cameras` (sun, area lights, establishing/hero/cutaway cameras)
- **Material Naming**: `Mat_<Category>_<Surface>` (e.g., `Mat_Road_AsphaltCC0`, `Mat_Pad_InductionCopper`, `Mat_Overlay_V2XComm`).
- **Asset & Texture Storage**:
  - `blender/assets/hdris/` — CC0 1k HDRIs (gitignored)
  - `blender/assets/textures/<id>/` — CC0 PBR `Diffuse`, `Rough`, `nor_gl` maps (gitignored)
  - `blender/assets/models/` — CC0 / CC-BY `.gltf` + `.glb` source assets (gitignored)
  - `blender/fetch_cc0_assets.py` — reproducible asset downloader
- **Native `.blend` & Backup Strategy**:
  - Save editable `.blend` files (`blender/embodied_ai.blend`, `blender/intelligent_mobility.blend`, `blender/trusted_systems.blend`) **before** applying destructive GLB export decimation (`WebDecimate`) or dropping distant skyline props.
  - Never run `bpy.ops.wm.read_factory_settings()` during live `mcp-for-blender` sessions; use `bpy.ops.wm.read_homefile(use_empty=True)`.
- **Render Output Conventions**:
  - Previews & finals: `blender/renders/<scene>.png` (16:9 `1280x720` or `1280x800`, Cycles OptiX, 96 samples + denoiser)
  - Web stills: `public/research/<scene>.webp` via `blender/convert_assets.py`
- **GLB Export Settings**:
  - Format: `GLB` (`export_apply=True`, `export_lights=False`, `export_cameras=True`)
  - Textures: `JPEG` quality `68–75`, max dimension `512px–1024px` (all images, including packed GLB textures)
  - Geometry: `DECIMATE` modifier only on dense photogrammetry props (`> 12k–20k` polys) at export time, plus Draco compression (`level=6`), verified by `public/draco/` in Three.js.
- **Asset Attribution & Validation**:
  - Update `ASSET_CREDITS.md` for every third-party model, texture, or HDRI.
  - Validate with `npm.cmd run check`, `npm.cmd test`, `npm.cmd run build`, `npm.cmd run test:build`, and Playwright visual inspection.
