---
name: research-atlas-art-direction
description: Art direction, technical credibility, camera composition, and quality-gate standards for Research Atlas 2.0 3D environments in Blender 5.3.0 and Three.js.
---

# Research Atlas 3D Art Direction

## Objective

Create sophisticated, visually compelling, technically credible research environments for **Hammad Ahmed's Research Atlas 2.0** portfolio.

The visual standard must resemble:
- High-end automotive advertising.
- Professional architectural visualization.
- Unreal Engine cinematic environments.
- Professional technical product visualization.

Avoid:
- Toy-like vehicles.
- Primitive geometry pretending to be finished assets.
- Empty planes and featureless horizons.
- Floating objects.
- Inconsistent architectural styles (e.g., Victorian streetlamps next to modern EV chargers).
- Arbitrary decorative props.
- Excessive neon lines or glowing tubes that obscure the environment.
- Unnecessary sci-fi effects.
- Low-quality procedural materials or stretched UVs.

## Environment-First Construction

Always build the surrounding environment before detailing individual research objects.

Every scene must have:
- **Foreground**, **middle ground**, and **background** depth.
- Coherent architectural context (campus/urban buildings, sidewalks, curbs, drainage, landscaping, or complete interior architecture with exterior view).
- Grounded objects (verify `min_z` and exact contact).
- Natural environmental lighting (HDRI + matching directional sun/area lights).
- A deliberate camera composition.

Never consider a road with a car and a pole to be a finished roadway environment.

## Reference-First Workflow

Before modeling or editing a scene:
1. Collect real-world photographic or architectural visualization references.
2. Identify appropriate architectural and environmental styles (choose ONE coherent setting).
3. Establish real-world metric scale (`1 Blender unit = 1 meter`).
4. Identify the primary research objects and technical mechanisms.
5. Source existing high-quality CC0 / CC-BY assets before modeling from scratch.
6. Establish camera compositions before final lookdev.

Never invent the physical appearance of scientific equipment when credible real-world references exist.

## Asset-First Workflow

Search existing verified asset libraries (`docs/3d-pipeline/asset-sourcing.md`: Poly Haven, ambientCG, Innerscene, Sketchfab CC0/CC-BY) before constructing complex objects manually.

Reserve custom Blender modeling for:
- Project-specific equipment (e.g., embedded DWC copper coil assembly + ferrite core cutaway, RoadWatch dashcam pod, pothole crater geometry).
- Components not available elsewhere.
- Architectural integration between sourced assets.
- Technical details essential to the research story.

Record every imported asset's source URL, creator, license, and modifications in `ASSET_CREDITS.md`.

## Materials

Use proper PBR materials (`Principled BSDF`) with real texture maps where possible:
- Base Color, Metallic, Roughness, Normal (`nor_gl`), Ambient Occlusion, and Displacement when justified.
- Apply object scale (`bpy.ops.object.transform_apply(scale=True)`) before using `Object` texture coordinates so roads, plazas, and walls never stretch.
- Avoid uniform flat gray materials and overly glossy plastic surfaces.

## Lighting

Use a coherent lighting setup:
- Real-world HDRI environment (`ShaderNodeTexEnvironment`).
- Key Sun or directional light aligned with the HDRI sun angle.
- Soft interior/fill area lights where appropriate.
- Contact shadows, atmospheric depth, calibrated exposure, and `AgX` / `Filmic` color management.

Do not compensate for weak geometry or empty backgrounds by adding excessive emission or neon effects.

## Technical Credibility

Research visualizations must accurately represent the underlying engineering:
- **DWC-FastAuth**: Clearly separate (1) Vehicle-to-RSU communication (restrained segmented path), (2) Authentication & authorization status (compact RSU/cabinet status indicator), and (3) Wireless power transfer (localized inductive field beneath the EV chassis over a flush road-embedded coil vault). Never place bare copper rectangles on top of asphalt.
- **RoadWatch**: Show realistic asphalt distresses (recessed broken-asphalt crater with exposed aggregate, bitumen-sealed cracks) with restrained CV detection reticles and a roof-mounted inspection sensor pod.
- **DyGRAV**: Show a complete furnished interior with distinct spatial landmarks (couch, coffee table, kitchen counter bowl, dining table, ceramic bowl, floor-to-ceiling window with exterior context) that match the Figure 4 grounding story without inventing unsupported algorithmic behavior.

## Camera Design

Produce three deliberate camera views for major environments:
1. **Wide environmental establishing shot** (full architectural and street context).
2. **Three-quarter hero view** (subject vehicle/room + infrastructure in full context).
3. **Technical close-up or cutaway** (embedded coil layers, sensor hardware, or target landmark).

Choose the strongest hero composition for the main web card and retain secondary views for project pages when helpful.

## Review Checkpoints

Before declaring any scene complete:
- **A. Reference board** and proposed environment design.
- **B. Environmental blockout** with verified scale and grounding.
- **C. Camera composition previews** across all 3 views.
- **D. Final Cycles render** (RTX GPU OptiX).
- **E. Exported GLB review** (verify geometry, materials, and size).
- **F. Actual Three.js browser review** (desktop & mobile, light & dark themes).

Never report completion solely because a render command succeeded.

## Quality Gate

Ask before finishing:
- Does this look like a real environment?
- Are the objects believable and grounded?
- Is there coherent architectural context?
- Are the materials convincing without stretching?
- Are shadows and reflections plausible?
- Does the camera tell a clear story?
- Does the environment communicate the research accurately?
- Does the live Three.js website version retain the visual quality?

If any answer is no, the scene is not finished.
