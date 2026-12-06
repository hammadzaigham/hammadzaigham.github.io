# Trusted Systems (DWC-FastAuth) — Visual References & Asset Inventory

## 1. Environmental & Architectural Design
- **Environmental Setting**: Coherent modern university/urban EV charging corridor with 3-storey architectural buildings, glass curtain walls, precast concrete sidewalks, curbs, storm drains, brick crosswalk, oak planter benches, and street trees.
- **Architectural Style**: Contemporary clean institutional campus architecture with modern dark-anodized utility poles and brushed stainless bollards.
- **Primary Objects**: Satin metallic slate-silver electric vehicle with low-profile roof V2X antenna fin, **flush road-embedded DWC charging vault** (precast concrete slab, ferrite flux bars, multi-turn copper Litz-wire coils, armored feeder conduit, translucent polymer-epoxy inspection cutaway), **modern small-cell/V2X RSU pole** with antenna radome & mid-pole electronics enclosure, and **curbside EV power distribution cabinet** protected by stainless bollards.
- **Materials & Textures**: CC0 Poly Haven `asphalt_04`, `concrete_pavers_02`, `brushed_concrete_03`, `brick_crosswalk`, `leafy_grass`, machined aluminum frame, induction copper, ferrite core, and translucent epoxy glass.
- **Lighting & Atmosphere**: Clear afternoon urban sunlight (`wide_street_01` HDRI + aligned directional Sun).
- **Camera Composition**:
  1. `Camera 1 (Establishing)`: Wide 16:9 corridor view framing the 3-storey campus buildings, full RSU mast height, EV power cabinet, crosswalk, EV, and embedded charging lane.
  2. `Camera 2 (Primary Subject)`: Three-quarter hero view of the EV approaching/aligned over the embedded DWC pad alongside the RSU pole and power cabinet.
  3. `Camera 3 (Technical Detail)`: Close-up cutaway revealing the subsurface copper coil windings, ferrite bars, concrete/asphalt layering, feeder conduit, and localized inductive field under the EV chassis.
- **Scientific / Engineering Details**: Clearly separates **(1) V2X Pre-Authorization Communication** (restrained segmented blue dashes between EV roof fin and RSU enclosure), **(2) Authorization Status** (compact emerald indicator on RSU/cabinet), and **(3) Wireless Power Transfer** (localized amber inductive rings confined beneath the EV chassis).

## 2. Photographic & Technical References
1. **Electreon Embedded Roadway Induction Coils** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Electreon_installation_Tel_Aviv_2020.jpg) (CC BY-SA 4.0)
2. **ORNL 270 kW Polyphase Wireless EV Coil** — [Oak Ridge National Laboratory](https://www.ornl.gov/news/polyphase-wireless-power-transfer-system-achieves-270-kilowatt-charge-sets-another-world) (ORNL Press Photo)
3. **Urban V2X RSU Hardware on Mast** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:RSU_Ulm_Karlstra%C3%9Fe_Syrlinstra%C3%9Fe_3.jpg) (CC BY-SA 4.0)
4. **Small-Cell Pole Antenna Array** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Small_Cell_by_Samsung.jpg) (CC BY-SA 4.0)
5. **Modern EV Charging Corridor Hub** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Electrify_America_DC_fast_charging_station_hub.jpg) (CC BY-SA 4.0)
6. **Outdoor Electrical Distribution Cabinet** — [Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Electrical_cabinet_in_Kiviranta,_Tornio_20230526_001.jpg) (CC0 Public Domain)

## 3. Curated 3D Assets & Licenses

| Asset | Source URL | License | Attribution | Format | Size / Polygons |
| --- | --- | --- | --- | --- | --- |
| `CarConcept.glb` (satin metallic slate EV) | https://github.com/KhronosGroup/glTF-Sample-Assets/tree/main/Models/CarConcept | CC BY 4.0 | Darmstadt Graphics Group GmbH (Eric Chadwick) | `.glb` | 11.7 MB |
| `small_cell_rsu.glb` | https://www.innerscene.com/tools/library/3d-parts/small-cell-on-a-street-light-pole-11bb87bf | CC0 1.0 | None required | `.glb` | ~3k polys |
| `ev_charger.glb`, `steel_bollard.glb` | https://www.innerscene.com/tools/library/3d-parts | CC0 1.0 | None required | `.glb` | ~2k polys |
| `campus_building_3s.glb`, `curtain_wall.glb`, `highrise_building.glb` | https://www.innerscene.com/tools/library/3d-parts | CC0 1.0 | None required | `.glb` | ~12k–35k polys |
| `sidewalk_curb.glb`, `planter_bench.glb` | https://www.innerscene.com/tools/library/3d-parts | CC0 1.0 | None required | `.glb` | ~1k–4k polys |
| `tree_small_02`, `shrub_01` | https://polyhaven.com/a/tree_small_02 | CC0 1.0 | None required | `.gltf` | ~15k polys |
| `asphalt_04`, `brushed_concrete_03`, `concrete_pavers_02`, `brick_crosswalk`, `wide_street_01` | https://polyhaven.com/ | CC0 1.0 | None required | 1k PBR / HDRI | ~1–2 MB each |
