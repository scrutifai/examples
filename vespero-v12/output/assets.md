# Vespero V12 commercial v2: outside assets and licences

Rule: only the team's own work or CC0 assets. Every outside asset below is from Poly Haven, licence CC0 1.0 (https://polyhaven.com/license).
The list was checked against the images packed in vespero_film_v2.blend (52 images, all packed, 0 linked libraries, 0 fonts).

Own work (made by script, no outside data): the car (Vespero V12, design, name and Vespero Copper paint unchanged from v1), its rig and driving animation, the 13 cameras, the road mesh and its procedural layers (patches, sealed cracks, wheel tracks, chipped paint, edge crumble), kerbs, gutters, drain grates, steel channels, W-beam guardrail, posts, signs (no text, no brands), walls, summit viewpoint (platform, railing, bench, blank panorama board), gallery geometry and its stains, terrain refinement, displacement, erosion, scatter and camera culling, far-mountain heightfield, aerial perspective, all shaders, the end card lettering (stroke drawing, no font), the grade and lens effects in post, and the sound (numpy synthesis, no recordings).

## Textures and HDRI

| # | Asset | Type in the film | Author(s) | URL | Used for |
|---|---|---|---|---|---|
| 1 | Drackenstein Quarry (Pure Sky) | HDRI, 3k copy of the 4k | Andreas Mischok, Jarod Guest | https://polyhaven.com/a/drackenstein_quarry_puresky | Sky, sky light, reflections |
| 2 | Asphalt 02 | 4k colour + roughness, 2k normal + height | Rob Tuytel | https://polyhaven.com/a/asphalt_02 | Road surface |
| 3 | Asphalt Track | 2k colour, normal, roughness | Dimitrios Savva | https://polyhaven.com/a/asphalt_track | Road repair patches |
| 4 | Gravel Floor 02 | 2k colour, normal, roughness, height | Jenelle van Heerden, Dimitrios Savva | https://polyhaven.com/a/gravel_floor_02 | Gravel shoulders, lay-by edges |
| 5 | Concrete Layers | 2k colour, normal | Amal Kumar | https://polyhaven.com/a/concrete_layers | Avalanche gallery concrete |
| 6 | Concrete Wall 006 | 2k colour, normal, roughness | Dario Barresi, Charlotte Baglioni | https://polyhaven.com/a/concrete_wall_006 | Concrete gutter, viewpoint platform |
| 7 | Concrete Wall 008 | 1k colour, normal, roughness (kept from v1) | Charlotte Baglioni, Dario Barresi | https://polyhaven.com/a/concrete_wall_008 | Bollards |
| 8 | Rock Wall 08 | 1k colour, normal (kept from v1) | Amal Kumar | https://polyhaven.com/a/rock_wall_08 | Stone retaining wall and parapet at the hairpin |
| 9 | Cliff Side | 4k colour, 2k 8-bit height (4k height for mesh displacement at build time only) | James Ray Cock, Jenelle van Heerden, Dario Barresi | https://polyhaven.com/a/cliff_side | Rock cuts, steep rock |
| 10 | Rock Face 03 | 4k colour | Dario Barresi, Rico Cilliers | https://polyhaven.com/a/rock_face_03 | Second rock scan |
| 11 | Gray Rocks | 2k colour | Dimitrios Savva | https://polyhaven.com/a/gray_rocks | Scree |
| 12 | Dry Ground Rocks | 2k colour | Rob Tuytel | https://polyhaven.com/a/dry_ground_rocks | Bare soil patches |
| 13 | Aerial Grass Rock | 2k colour copy | Rob Tuytel | https://polyhaven.com/a/aerial_grass_rock | Alpine turf at mid and far distance |
| 14 | Rocky Terrain 02 | 2k colour copy, 2k 8-bit height | Amal Kumar | https://polyhaven.com/a/rocky_terrain_02 | Far terrain, far mountains |
| 15 | Aerial Rocks 04 | 2k colour, 2k 8-bit height | Rob Tuytel | https://polyhaven.com/a/aerial_rocks_04 | Far mountain rock |

## Models (meshes with their 1k colour/alpha maps only)

| # | Asset | Author(s) | URL | Used for |
|---|---|---|---|---|
| 16 | Grass Medium 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/grass_medium_01 | Grass clumps |
| 17 | Grass Medium 02 | Rico Cilliers | https://polyhaven.com/a/grass_medium_02 | Grass clumps |
| 18 | Celandine 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/celandine_01 | Yellow alpine flowers |
| 19 | Dandelion 01 | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/dandelion_01 | Dandelion rosettes |
| 20 | Rock 07 | Jenelle van Heerden | https://polyhaven.com/a/rock_07 | Small stones |
| 21 | Rock 09 | Jenelle van Heerden | https://polyhaven.com/a/rock_09 | Stones |
| 22 | Stone 01 | Dario Barresi, Rico Cilliers | https://polyhaven.com/a/stone_01 | Stones |
| 23 | Namaqualand Stones 01 | Greg Zaal, Jenelle van Heerden | https://polyhaven.com/a/namaqualand_stones_01 | Stone clusters |
| 24 | Boulder 01 | Rico Cilliers | https://polyhaven.com/a/boulder_01 | Boulders |
| 25 | Shrub 01 | Rico Cilliers | https://polyhaven.com/a/shrub_01 | Dwarf shrubs |
| 26 | Fir Sapling Medium | Rob Tuytel, Rico Cilliers | https://polyhaven.com/a/fir_sapling_medium | Conifers |

## Removed since v1
Kloppenheim 06 HDRI, Asphalt 04, Aerial Rocks 02, Rocky Gravel, Rock Moss Set 01, Namaqualand Boulder 04 and the v1 grass instances are no longer in the film (replaced by the assets above). Rock Face 03, Aerial Grass Rock and Grass Medium 01 are still used, in new shaders.

## Notes
- No car maker's name, logo or car, and no real brand anywhere: signs and the viewpoint board carry no text.
- Reference photos used only for comparison during review (not in the film, not delivered): Wikimedia Commons photos of the Grossglockner High Alpine Road, Nufenen Pass and Stelvio Pass.
- Sound: reused from v1, own synthesis (audio/make_engine.py, make_fx.py, shared/mix_audio.py), no recordings or libraries.
