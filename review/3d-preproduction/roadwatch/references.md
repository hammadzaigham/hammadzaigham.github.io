# Intelligent Mobility (RoadWatch) — Visual References & Asset Inventory

## 1. Environmental & Architectural Design
- **Environmental Setting**: Modern two-lane urban/campus arterial street framed by 3-storey architectural buildings, precast concrete sidewalks, curbs, storm drain grates, brick pedestrian crosswalk, oak planter benches, modern streetlights, and street trees.
- **Architectural Style**: Contemporary institutional/urban streetscape (consistent modern buildings and anodized streetlights — no Victorian lamps).
- **Primary Objects**: Municipal pearl-white inspection passenger car with a **windshield/roof monocular dashcam housing** (strictly matching RoadWatch's documented monocular dashcam + GPS pipeline — no undocumented LiDAR or radar), primary recessed **broken-asphalt pothole** with exposed aggregate sub-base, secondary **bitumen-sealed pavement cracks**, and weathered asphalt repair area.
- **Materials & Textures**: CC0 Poly Haven `asphalt_04`, `aerial_asphalt_01`, `concrete_pavers_02`, `brick_crosswalk`, `leafy_grass`, crushed aggregate, and tar crack sealant.
- **Lighting & Atmosphere**: Crisp afternoon urban daylight (`wide_street_01` HDRI + aligned directional Sun).
- **Camera Composition**:
  1. `Camera 1 (Establishing)`: Wide 16:9 street corridor view showing buildings, sidewalks, trees, inspection vehicle, and distressed lane ahead.
  2. `Camera 2 (Primary Subject)`: Three-quarter hero view of the inspection vehicle approaching the recessed pothole and cracks in the roadway.
  3. `Camera 3 (Technical Detail)`: Closer road-level inspection view framing the physical pothole distress alongside the separated RoadWatch CV detection reticle and roadway segmentation mask overlay.
- **Scientific / Engineering Details**: Aligned with `src/data/researchData.ts` (*RoadWatch*): YOLOv8s pothole/crack bounding proposals + INT8 SegFormer-B0 roadway segmentation mask + Accept/Review/Reject road-mask gating. Overlays are visually distinct from physical asphalt.

## 2. Photographic & Engineering References
1. **Asphalt Potholes** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Potholes_on_asphalt_road_20171023.jpg) (CC BY-SA 4.0, Santeri Viinamäki)
2. **Alligator Fatigue Cracking** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Asphalt_deterioration.jpg) (CC BY-SA 3.0, Bidgee)
3. **Longitudinal Pavement Cracks** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Cracked_asphalt.jpg) (CC BY-SA 3.0, Bidgee)
4. **Dashcam Roadway & Streetlight Perspective** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:NB_Childs_Street_Speed_hump_and_street_light,_Gray_dashcam.jpg) (CC BY 4.0, Michael Rivera)
5. **Semantic Road Segmentation Overlay Reference** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Image_segmentation.png) (CC BY-SA 4.0, B.Palac)
6. **Asphalt 04 PBR Surface** — [Poly Haven](https://polyhaven.com/a/asphalt_04) (CC0 1.0)

## 3. Curated 3D Assets & Licenses

| Asset | Source URL | License | Attribution | Format | Size / Polygons |
| --- | --- | --- | --- | --- | --- |
| `CarConcept.glb` (re-tinted pearl-white) | https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept | CC BY 4.0 | Darmstadt Graphics Group GmbH (Eric Chadwick) | `.glb` | 11.7 MB |
| `campus_building_3s.glb`, `curtain_wall.glb`, `highrise_building.glb` | https://www.innerscene.com/tools/library/3d-parts | CC0 1.0 | None required | `.glb` | ~12k–35k polys |
| `sidewalk_curb.glb`, `planter_bench.glb`, `small_cell_rsu.glb` | https://www.innerscene.com/tools/library/3d-parts | CC0 1.0 | None required | `.glb` | ~1k–8k polys |
| `tree_small_02`, `shrub_01` | https://polyhaven.com/a/tree_small_02 | CC0 1.0 | None required | `.gltf` | ~15k polys |
| `asphalt_04`, `concrete_pavers_02`, `brick_crosswalk`, `leafy_grass`, `wide_street_01` | https://polyhaven.com/ | CC0 1.0 | None required | 1k PBR / HDRI | ~1–2 MB each |
