# own-kit — Poly Haven Asset Manifest

This pack contains the complete asset set for the Ricks-Clips-style Blender 3D Shorts pipeline (Eiffel Tower / Paris plaza scene, 1080x1920, EEVEE): 7 HDRIs, 20 PBR texture sets, and 30 glTF 3D models, all downloaded as CC0 public-domain assets from Poly Haven (polyhaven.com). Downloaded 2026-12-11, total 279 files, 0.58 GB, stored under ~/workspace/ricks-clips-style/own-kit/assets/. Every requested slug existed at download time — zero substitutions were made (except the 4 heavy trees listed below).

## v8 world realism round (Dec 12, 2026)

- **No new external assets.** Skyline rebuilt per-building (plaster PBR yellow_plaster / white_plaster_rough_01 / worn_mossy_plasterwall / grey_plaster + exposed brick_wall_02 patches + stone_tiles base/quoins + metal_plate / clay_roof_tiles roofs, all existing Poly Haven CC0), deep window reveals/balconies, built full-green bush canopies (island_tree_01 leaves), value/saturation grade lift — all procedural in `blender/parts/e8_realism.py`.

## v7 warmth + skyline round (Dec 12, 2026)

- **No new external assets.** Warm textured skyline rebuild (plaster PBR: yellow_plaster / white_plaster_rough_01 / worn_mossy_plasterwall + metal_plate roofs, all existing Poly Haven CC0), dense green leaf-card shells (island_tree_01 leaves), warm bounce fill, compositor grade — all procedural in `blender/parts/e7_realism.py`.

## v6 world-first round (Dec 12, 2026)

- **No new external assets.** Paris skyline (3 rows, 22 blocks + dome/spire), zinc mansard roofs/dormers, balconies, deep window reveals, dentilled cornices, pilasters/quoins and extra plane trees are all procedural Blender geometry (`blender/parts/e6_realism.py`) using existing Poly Haven CC0 textures (stone_tiles, brick_wall_02, island_tree_01 leaves, bark_platanus). Horizon haze is a world-shader camera-ray gradient; kiara HDRI still lights the scene and supplies the sun disc.

## v2 realism upgrade (Dec 11, 2026)

- **Hero trees — FOUND high-poly** (Poly Haven CC0, glTF 2k, full poly kept, instanced):

  - `island_tree_02` — API polycount 1,762,064; **actual imported glTF tris 1,072,212** (Poly Haven glTF is a reduced export of the .blend mesh). 3 instances. .bin 40.69 MB.

  - `searsia_burchellii` — API polycount 1,427,042; **actual imported glTF tris 616,336**. 2 instances. .bin 33.27 MB.

  - `fir_sapling` — API polycount 433,021; **actual imported glTF tris 433,021** (exact). 2 instances. .bin 21.68 MB.

  - Hero-tree render total: 3x1,072,212 + 2x616,336 + 2x433,021 = **5,315,350 tris** (mesh data shared: 2,121,569 unique). Scene total 8,917,005 tris / 2,027 mesh objects.

- **Built plane trees** (Paris plane tree — no good free model exists; closest free models are coastal/conifer species): 3 BUILT in Blender — tapered bevelled trunk + 7 modelled branches with real `bark_platanus` PBR (the actual Paris plane-tree bark), canopy of 26 real leaf-sheet cards (`island_tree_01` leaves diffuse + alpha cutout + normal) + 7 leaf-textured puffs each. ~3.5k tris per tree.

- **Textures**: every PBR set now carries albedo + normal + roughness **+ AO + displacement** (mat_pbr multiplies AO into the albedo and bumps from displacement). New sets: `bark_platanus`, `bark_brown_01`, `rusty_metal_02`, `rust_coarse_01`, `brown_mud_leaves_01`, `dry_ground_01`, `worn_mossy_plasterwall`, plus `island_tree_01` leaf/branch maps (1k) for the built trees.

- **Tower iron**: procedural weathered rust — `rusty_painted_metal` x `rust_coarse_01` mixed by noise, vertical weather streaks, bare-metal edge wear from pointiness, real roughness + normal + displacement bump. UVs fixed on `g_tube`/`g_torus`/`g_cone`/`g_octa`/`g_ring` (they had no UV layer, so PBR sampled a single texel = flat colour).

- **Sky (verified by local Cycles test renders from the real cameras)**:

  - Day: `kloppenheim_06_puresky` (deep blue + real scattered clouds, clean at hrot=0).

  - Sunset: `kiara_8_sunset` — strongest low golden sun (elevation 7.7 deg, peak/mean luminance 4.6), deep blue upper sky. Sun lands in the hero frame at hrot=0 (verified). `the_sky_is_on_fire` REJECTED (pink/lavender clouds repeat the old flat look); `belfast_sunset_puresky` REJECTED (weak sun, peak/mean 1.5 = flat lavender-grey).

- **Lighting**: 100% physical — AgX view transform, real sun irradiance (W/m^2) + blackbody colour temperature per shot (6500K day / 4500K afternoon / 3200K golden hour), HDRI strength 1.0 as a real light source, sky-bounce fill only (6-12 W), point lamps on inverse-square falloff. Fake sun disc/halo and blob clouds REMOVED. Irradiance-volume GI bake is env-gated (`OWKKT_GI_BAKE=1`): it hard-crashes headless Blender without a GPU (no Vulkan/libEGL on the VM), so HDRI image-based lighting carries the bounce by default.

- **Sketchfab / Quixel**: not used — both need a registered account to download (Sketchfab OAuth, Epic account). Reported as unreachable without sign-in, per the rule; nothing was silently substituted.


## Format notes

- Models are glTF 2k sets (.gltf + .bin + texture JPGs), not .glb, because the Poly Haven /files API exposes no .glb; Blender imports .gltf natively and each set is fully self-contained.

- Textures are 2k JPG; normal maps are OpenGL convention (nor_gl). AO and Displacement maps are 2k JPG as well (picked by download_polyhaven.py).

- HDRIs are 2k .hdr Radiance files.

- Heavy geometry warning: pine_tree_01 .bin is 905 MB, fir_tree_01 .bin is 457 MB, jacaranda_tree .bin is 199 MB — downloaded but NOT used in the scene (skipped: too heavy).


## Downscale notice

- The repo's scripts/downscale_textures.py intentionally downscales JPGs IN PLACE for rendering: textures/ to max 1024 px and models/*/textures/ to max 512 px, to fit GPU memory.

- v2 exception (ultra-realistic textures bar): HERO shared textures stay 2K (`rusty_painted_metal`, `rust_coarse_01`, `bark_platanus`, `park_dirt`, `brown_mud_leaves_01`, `cobblestone_01`, `worn_mossy_plasterwall`) and hero-tree model textures stay 1024 px. A few 2K textures cost ~64 MB RAM each as float32 — affordable on the 16 GB runner.

- This manifest records the 2k ORIGINALS as downloaded; after that script runs, on-disk JPG dimensions will differ from this manifest — re-fetch any 2k original from its Source URL here.


## Summary

| Type | Files | Size |
|---|---|---|
| HDRIs | 7 | 34.55 MB |
| Textures | 98 | 215.39 MB |
| Models (files in glTF sets) | 174 | 348.95 MB |
| **Total** | **279** | **0.58 GB** |

## HDRIs (2k .hdr)

| Slug | Local path | Size | Source URL | License |
|---|---|---|---|---|
| autumn_field_puresky | assets/hdris/autumn_field_puresky_2k.hdr | 4.17 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/autumn_field_puresky_2k.hdr | CC0 |
| belfast_sunset_puresky | assets/hdris/belfast_sunset_puresky_2k.hdr | 4.35 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/belfast_sunset_puresky_2k.hdr | CC0 |
| citrus_orchard_puresky | assets/hdris/citrus_orchard_puresky_2k.hdr | 4.65 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/citrus_orchard_puresky_2k.hdr | CC0 |
| kiara_8_sunset | assets/hdris/kiara_8_sunset_2k.hdr | 5.97 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kiara_8_sunset_2k.hdr | CC0 |
| kloppenheim_06_puresky | assets/hdris/kloppenheim_06_puresky_2k.hdr | 4.23 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloppenheim_06_puresky_2k.hdr | CC0 |
| the_sky_is_on_fire | assets/hdris/the_sky_is_on_fire_2k.hdr | 5.72 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/the_sky_is_on_fire_2k.hdr | CC0 |
| venice_sunset | assets/hdris/venice_sunset_2k.hdr | 5.46 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/venice_sunset_2k.hdr | CC0 |

## Textures (2k JPG — albedo / nor_gl / roughness / ao / disp)

| Slug | Local path | Size | Source URL | License |
|---|---|---|---|---|
| bark_brown_01 | assets/textures/bark_brown_01_ao_2k.jpg | 1.99 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_brown_01/bark_brown_01_ao_2k.jpg | CC0 |
| bark_brown_01 | assets/textures/bark_brown_01_diff_2k.jpg | 2.54 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_brown_01/bark_brown_01_diff_2k.jpg | CC0 |
| bark_brown_01 | assets/textures/bark_brown_01_disp_2k.jpg | 0.54 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_brown_01/bark_brown_01_disp_2k.jpg | CC0 |
| bark_brown_01 | assets/textures/bark_brown_01_nor_gl_2k.jpg | 4.41 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_brown_01/bark_brown_01_nor_gl_2k.jpg | CC0 |
| bark_brown_01 | assets/textures/bark_brown_01_rough_2k.jpg | 0.77 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_brown_01/bark_brown_01_rough_2k.jpg | CC0 |
| bark_platanus | assets/textures/bark_platanus_ao_2k.jpg | 2.26 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_platanus/bark_platanus_ao_2k.jpg | CC0 |
| bark_platanus | assets/textures/bark_platanus_diff_2k.jpg | 3.31 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_platanus/bark_platanus_diff_2k.jpg | CC0 |
| bark_platanus | assets/textures/bark_platanus_disp_2k.jpg | 0.46 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_platanus/bark_platanus_disp_2k.jpg | CC0 |
| bark_platanus | assets/textures/bark_platanus_nor_gl_2k.jpg | 4.82 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_platanus/bark_platanus_nor_gl_2k.jpg | CC0 |
| bark_platanus | assets/textures/bark_platanus_rough_2k.jpg | 1.37 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/bark_platanus/bark_platanus_rough_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_ao_2k.jpg | 3.00 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_ao_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_diff_2k.jpg | 3.82 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_diff_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_disp_2k.jpg | 1.26 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_disp_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_nor_gl_2k.jpg | 4.32 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_nor_gl_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_rough_2k.jpg | 1.57 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_rough_2k.jpg | CC0 |
| brown_mud_leaves_01 | assets/textures/brown_mud_leaves_01_ao_2k.jpg | 3.64 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_mud_leaves_01/brown_mud_leaves_01_ao_2k.jpg | CC0 |
| brown_mud_leaves_01 | assets/textures/brown_mud_leaves_01_diff_2k.jpg | 4.33 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_mud_leaves_01/brown_mud_leaves_01_diff_2k.jpg | CC0 |
| brown_mud_leaves_01 | assets/textures/brown_mud_leaves_01_disp_2k.jpg | 1.71 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_mud_leaves_01/brown_mud_leaves_01_disp_2k.jpg | CC0 |
| brown_mud_leaves_01 | assets/textures/brown_mud_leaves_01_nor_gl_2k.jpg | 5.43 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_mud_leaves_01/brown_mud_leaves_01_nor_gl_2k.jpg | CC0 |
| brown_mud_leaves_01 | assets/textures/brown_mud_leaves_01_rough_2k.jpg | 2.31 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_mud_leaves_01/brown_mud_leaves_01_rough_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_ao_2k.jpg | 1.53 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_ao_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_diff_2k.jpg | 2.30 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_diff_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_disp_2k.jpg | 0.30 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_disp_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_nor_gl_2k.jpg | 2.31 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_nor_gl_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_rough_2k.jpg | 0.97 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_rough_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_ao_2k.jpg | 2.21 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_ao_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_diff_2k.jpg | 3.00 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_diff_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_disp_2k.jpg | 1.19 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_disp_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_nor_gl_2k.jpg | 3.88 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_nor_gl_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_rough_2k.jpg | 1.01 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_rough_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_diff_2k.jpg | 1.83 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_diff_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_disp_2k.jpg | 0.27 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_disp_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_nor_gl_2k.jpg | 1.72 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_nor_gl_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_rough_2k.jpg | 1.65 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_rough_2k.jpg | CC0 |
| dry_ground_01 | assets/textures/dry_ground_01_ao_2k.jpg | 1.92 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dry_ground_01/dry_ground_01_ao_2k.jpg | CC0 |
| dry_ground_01 | assets/textures/dry_ground_01_diff_2k.jpg | 2.42 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dry_ground_01/dry_ground_01_diff_2k.jpg | CC0 |
| dry_ground_01 | assets/textures/dry_ground_01_disp_2k.jpg | 0.45 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dry_ground_01/dry_ground_01_disp_2k.jpg | CC0 |
| dry_ground_01 | assets/textures/dry_ground_01_nor_gl_2k.jpg | 1.03 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dry_ground_01/dry_ground_01_nor_gl_2k.jpg | CC0 |
| dry_ground_01 | assets/textures/dry_ground_01_rough_2k.jpg | 1.39 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/dry_ground_01/dry_ground_01_rough_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_ao_2k.jpg | 3.88 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_ao_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_diff_2k.jpg | 3.61 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_diff_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_disp_2k.jpg | 2.54 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_disp_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_nor_gl_2k.jpg | 5.69 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_nor_gl_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_rough_2k.jpg | 1.45 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_rough_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_ao_2k.jpg | 1.15 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_ao_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_diff_2k.jpg | 3.07 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_diff_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_disp_2k.jpg | 0.67 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_disp_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_nor_gl_2k.jpg | 1.18 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_nor_gl_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_rough_2k.jpg | 2.61 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_rough_2k.jpg | CC0 |
| island_tree_01 | assets/textures/island_tree_01_branches_diff_1k.png | 5.05 MB | https://dl.polyhaven.org/file/ph-assets/Models/png/1k/island_tree_01/island_tree_01_branches_diff_1k.png | CC0 |
| island_tree_01 | assets/textures/island_tree_01_leaves_alpha_1k.png | 0.05 MB | https://dl.polyhaven.org/file/ph-assets/Models/png/1k/island_tree_01/island_tree_01_leaves_alpha_1k.png | CC0 |
| island_tree_01 | assets/textures/island_tree_01_leaves_diff_1k.jpg | 0.18 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/island_tree_01/island_tree_01_leaves_diff_1k.jpg | CC0 |
| island_tree_01 | assets/textures/island_tree_01_leaves_nor_gl_1k.jpg | 0.36 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/1k/island_tree_01/island_tree_01_leaves_nor_gl_1k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_ao_2k.jpg | 2.28 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_ao_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_diff_2k.jpg | 2.55 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_diff_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_disp_2k.jpg | 1.02 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_disp_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_nor_gl_2k.jpg | 2.40 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_nor_gl_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_rough_2k.jpg | 2.90 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_rough_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_ao_2k.jpg | 4.06 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_ao_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_diff_2k.jpg | 4.59 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_diff_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_disp_2k.jpg | 2.24 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_disp_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_nor_gl_2k.jpg | 4.91 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_nor_gl_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_rough_2k.jpg | 3.09 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_rough_2k.jpg | CC0 |
| rust_coarse_01 | assets/textures/rust_coarse_01_ao_2k.jpg | 2.69 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rust_coarse_01/rust_coarse_01_ao_2k.jpg | CC0 |
| rust_coarse_01 | assets/textures/rust_coarse_01_diff_2k.jpg | 3.36 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rust_coarse_01/rust_coarse_01_diff_2k.jpg | CC0 |
| rust_coarse_01 | assets/textures/rust_coarse_01_disp_2k.jpg | 1.41 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rust_coarse_01/rust_coarse_01_disp_2k.jpg | CC0 |
| rust_coarse_01 | assets/textures/rust_coarse_01_nor_gl_2k.jpg | 3.51 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rust_coarse_01/rust_coarse_01_nor_gl_2k.jpg | CC0 |
| rust_coarse_01 | assets/textures/rust_coarse_01_rough_2k.jpg | 2.71 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rust_coarse_01/rust_coarse_01_rough_2k.jpg | CC0 |
| rusty_metal_02 | assets/textures/rusty_metal_02_ao_2k.jpg | 2.01 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_ao_2k.jpg | CC0 |
| rusty_metal_02 | assets/textures/rusty_metal_02_diff_2k.jpg | 1.86 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_diff_2k.jpg | CC0 |
| rusty_metal_02 | assets/textures/rusty_metal_02_disp_2k.jpg | 0.67 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_disp_2k.jpg | CC0 |
| rusty_metal_02 | assets/textures/rusty_metal_02_nor_gl_2k.jpg | 1.25 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_nor_gl_2k.jpg | CC0 |
| rusty_metal_02 | assets/textures/rusty_metal_02_rough_2k.jpg | 0.39 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_metal_02/rusty_metal_02_rough_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_ao_2k.jpg | 1.38 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_ao_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_diff_2k.jpg | 1.84 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_diff_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_disp_2k.jpg | 0.62 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_disp_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_nor_gl_2k.jpg | 2.19 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_nor_gl_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_rough_2k.jpg | 1.28 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_rough_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_ao_2k.jpg | 2.64 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_ao_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_diff_2k.jpg | 3.35 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_diff_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_disp_2k.jpg | 1.45 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_disp_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_nor_gl_2k.jpg | 3.44 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_nor_gl_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_rough_2k.jpg | 3.02 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_rough_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_ao_2k.jpg | 1.16 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_ao_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_diff_2k.jpg | 2.64 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_diff_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_disp_2k.jpg | 1.01 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_disp_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_nor_gl_2k.jpg | 1.23 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_nor_gl_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_rough_2k.jpg | 2.45 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_rough_2k.jpg | CC0 |
| worn_mossy_plasterwall | assets/textures/worn_mossy_plasterwall_ao_2k.jpg | 1.93 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/worn_mossy_plasterwall/worn_mossy_plasterwall_ao_2k.jpg | CC0 |
| worn_mossy_plasterwall | assets/textures/worn_mossy_plasterwall_diff_2k.jpg | 3.80 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/worn_mossy_plasterwall/worn_mossy_plasterwall_diff_2k.jpg | CC0 |
| worn_mossy_plasterwall | assets/textures/worn_mossy_plasterwall_disp_2k.jpg | 1.55 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/worn_mossy_plasterwall/worn_mossy_plasterwall_disp_2k.jpg | CC0 |
| worn_mossy_plasterwall | assets/textures/worn_mossy_plasterwall_nor_gl_2k.jpg | 3.69 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/worn_mossy_plasterwall/worn_mossy_plasterwall_nor_gl_2k.jpg | CC0 |
| worn_mossy_plasterwall | assets/textures/worn_mossy_plasterwall_rough_2k.jpg | 2.48 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/worn_mossy_plasterwall/worn_mossy_plasterwall_rough_2k.jpg | CC0 |
| yellow_plaster | assets/textures/yellow_plaster_ao_2k.jpg | 1.08 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/yellow_plaster/yellow_plaster_ao_2k.jpg | CC0 |
| yellow_plaster | assets/textures/yellow_plaster_diff_2k.jpg | 1.36 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/yellow_plaster/yellow_plaster_diff_2k.jpg | CC0 |
| yellow_plaster | assets/textures/yellow_plaster_disp_2k.jpg | 0.47 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/yellow_plaster/yellow_plaster_disp_2k.jpg | CC0 |
| yellow_plaster | assets/textures/yellow_plaster_nor_gl_2k.jpg | 1.76 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/yellow_plaster/yellow_plaster_nor_gl_2k.jpg | CC0 |
| yellow_plaster | assets/textures/yellow_plaster_rough_2k.jpg | 0.90 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/yellow_plaster/yellow_plaster_rough_2k.jpg | CC0 |

## Models (glTF 2k sets — .gltf + .bin + textures)

| Slug | Local path | Size | Source URL | License |
|---|---|---|---|---|
| Barrel_01 | assets/models/Barrel_01/Barrel_01.bin | 0.08 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/Barrel_01/Barrel_01.bin | CC0 |
| Barrel_01 | assets/models/Barrel_01/Barrel_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/Barrel_01/Barrel_01_2k.gltf | CC0 |
| Barrel_01 | assets/models/Barrel_01/textures/Barrel_01_explosive_arm_2k.jpg | 0.78 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/Barrel_01/Barrel_01_explosive_arm_2k.jpg | CC0 |
| Barrel_01 | assets/models/Barrel_01/textures/Barrel_01_explosive_diff_2k.jpg | 0.58 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/Barrel_01/Barrel_01_explosive_diff_2k.jpg | CC0 |
| Barrel_01 | assets/models/Barrel_01/textures/Barrel_01_explosive_nor_gl_2k.jpg | 0.84 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/Barrel_01/Barrel_01_explosive_nor_gl_2k.jpg | CC0 |
| Barrel_02 | assets/models/Barrel_02/Barrel_02.bin | 0.07 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/Barrel_02/Barrel_02.bin | CC0 |
| Barrel_02 | assets/models/Barrel_02/Barrel_02_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/Barrel_02/Barrel_02_2k.gltf | CC0 |
| Barrel_02 | assets/models/Barrel_02/textures/Barrel_02_arm_2k.jpg | 0.48 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/Barrel_02/Barrel_02_arm_2k.jpg | CC0 |
| Barrel_02 | assets/models/Barrel_02/textures/Barrel_02_diff_2k.jpg | 0.23 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/Barrel_02/Barrel_02_diff_2k.jpg | CC0 |
| Barrel_02 | assets/models/Barrel_02/textures/Barrel_02_nor_gl_2k.jpg | 0.34 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/Barrel_02/Barrel_02_nor_gl_2k.jpg | CC0 |
| barrel_03 | assets/models/barrel_03/barrel_03.bin | 0.04 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/barrel_03/barrel_03.bin | CC0 |
| barrel_03 | assets/models/barrel_03/barrel_03_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/barrel_03/barrel_03_2k.gltf | CC0 |
| barrel_03 | assets/models/barrel_03/textures/barrel_03_arm_2k.jpg | 0.91 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/barrel_03/barrel_03_arm_2k.jpg | CC0 |
| barrel_03 | assets/models/barrel_03/textures/barrel_03_diff_2k.jpg | 0.55 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/barrel_03/barrel_03_diff_2k.jpg | CC0 |
| barrel_03 | assets/models/barrel_03/textures/barrel_03_nor_gl_2k.jpg | 0.47 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/barrel_03/barrel_03_nor_gl_2k.jpg | CC0 |
| boulder_01 | assets/models/boulder_01/boulder_01.bin | 2.80 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/boulder_01/boulder_01.bin | CC0 |
| boulder_01 | assets/models/boulder_01/boulder_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/boulder_01/boulder_01_2k.gltf | CC0 |
| boulder_01 | assets/models/boulder_01/textures/boulder_01_arm_2k.jpg | 2.17 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/boulder_01/boulder_01_arm_2k.jpg | CC0 |
| boulder_01 | assets/models/boulder_01/textures/boulder_01_diff_2k.jpg | 3.50 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/boulder_01/boulder_01_diff_2k.jpg | CC0 |
| boulder_01 | assets/models/boulder_01/textures/boulder_01_nor_gl_2k.jpg | 4.43 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/boulder_01/boulder_01_nor_gl_2k.jpg | CC0 |
| concrete_road_barrier | assets/models/concrete_road_barrier/concrete_road_barrier.bin | 1.31 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/concrete_road_barrier/concrete_road_barrier.bin | CC0 |
| concrete_road_barrier | assets/models/concrete_road_barrier/concrete_road_barrier_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/concrete_road_barrier/concrete_road_barrier_2k.gltf | CC0 |
| concrete_road_barrier | assets/models/concrete_road_barrier/textures/concrete_road_barrier_arm_2k.jpg | 2.40 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/concrete_road_barrier/concrete_road_barrier_arm_2k.jpg | CC0 |
| concrete_road_barrier | assets/models/concrete_road_barrier/textures/concrete_road_barrier_diff_2k.jpg | 3.04 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/concrete_road_barrier/concrete_road_barrier_diff_2k.jpg | CC0 |
| concrete_road_barrier | assets/models/concrete_road_barrier/textures/concrete_road_barrier_nor_gl_2k.jpg | 3.71 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/concrete_road_barrier/concrete_road_barrier_nor_gl_2k.jpg | CC0 |
| fir_sapling | assets/models/fir_sapling/fir_sapling.bin | 20.67 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/fir_sapling/fir_sapling.bin | CC0 |
| fir_sapling | assets/models/fir_sapling/fir_sapling_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/fir_sapling/fir_sapling_2k.gltf | CC0 |
| fir_sapling | assets/models/fir_sapling/textures/fir_sapling_branches_arm_2k.jpg | 2.67 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_sapling/fir_sapling_branches_arm_2k.jpg | CC0 |
| fir_sapling | assets/models/fir_sapling/textures/fir_sapling_branches_diff_2k.jpg | 2.71 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_sapling/fir_sapling_branches_diff_2k.jpg | CC0 |
| fir_sapling | assets/models/fir_sapling/textures/fir_sapling_branches_nor_gl_2k.jpg | 3.74 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_sapling/fir_sapling_branches_nor_gl_2k.jpg | CC0 |
| fir_sapling | assets/models/fir_sapling/textures/fir_sapling_twigs_arm_2k.jpg | 0.88 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_sapling/fir_sapling_twigs_arm_2k.jpg | CC0 |
| fir_sapling | assets/models/fir_sapling/textures/fir_sapling_twigs_diff_2k.jpg | 0.72 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_sapling/fir_sapling_twigs_diff_2k.jpg | CC0 |
| fir_sapling | assets/models/fir_sapling/textures/fir_sapling_twigs_nor_gl_2k.jpg | 1.57 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_sapling/fir_sapling_twigs_nor_gl_2k.jpg | CC0 |
| grass_medium_01 | assets/models/grass_medium_01/grass_medium_01.bin | 0.96 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/grass_medium_01/grass_medium_01.bin | CC0 |
| grass_medium_01 | assets/models/grass_medium_01/grass_medium_01_2k.gltf | 0.03 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/grass_medium_01/grass_medium_01_2k.gltf | CC0 |
| grass_medium_01 | assets/models/grass_medium_01/textures/grass_medium_01_arm_2k.jpg | 2.15 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/grass_medium_01/grass_medium_01_arm_2k.jpg | CC0 |
| grass_medium_01 | assets/models/grass_medium_01/textures/grass_medium_01_diff_2k.jpg | 1.11 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/grass_medium_01/grass_medium_01_diff_2k.jpg | CC0 |
| grass_medium_01 | assets/models/grass_medium_01/textures/grass_medium_01_nor_gl_2k.jpg | 3.37 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/grass_medium_01/grass_medium_01_nor_gl_2k.jpg | CC0 |
| hand_truck | assets/models/hand_truck/hand_truck.bin | 0.51 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/hand_truck/hand_truck.bin | CC0 |
| hand_truck | assets/models/hand_truck/hand_truck_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/hand_truck/hand_truck_2k.gltf | CC0 |
| hand_truck | assets/models/hand_truck/textures/hand_truck_arm_2k.jpg | 3.08 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/hand_truck/hand_truck_arm_2k.jpg | CC0 |
| hand_truck | assets/models/hand_truck/textures/hand_truck_diff_2k.jpg | 2.80 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/hand_truck/hand_truck_diff_2k.jpg | CC0 |
| hand_truck | assets/models/hand_truck/textures/hand_truck_nor_gl_2k.jpg | 4.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/hand_truck/hand_truck_nor_gl_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/island_tree_02.bin | 38.80 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/island_tree_02/island_tree_02.bin | CC0 |
| island_tree_02 | assets/models/island_tree_02/island_tree_02_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/island_tree_02/island_tree_02_2k.gltf | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_arm_2k.jpg | 2.24 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_arm_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_branches_arm_2k.jpg | 1.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_branches_arm_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_branches_diff_2k.jpg | 1.41 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_branches_diff_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_branches_nor_gl_2k.jpg | 2.32 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_branches_nor_gl_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_diff_2k.jpg | 2.56 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_diff_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_leaves_arm_2k.jpg | 1.57 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_leaves_arm_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_leaves_diff_2k.jpg | 0.63 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_leaves_diff_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_leaves_nor_gl_2k.jpg | 1.31 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_leaves_nor_gl_2k.jpg | CC0 |
| island_tree_02 | assets/models/island_tree_02/textures/island_tree_02_nor_gl_2k.jpg | 4.14 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/island_tree_02/island_tree_02_nor_gl_2k.jpg | CC0 |
| measuring_tape_01 | assets/models/measuring_tape_01/measuring_tape_01.bin | 0.09 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/measuring_tape_01/measuring_tape_01.bin | CC0 |
| measuring_tape_01 | assets/models/measuring_tape_01/measuring_tape_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/measuring_tape_01/measuring_tape_01_2k.gltf | CC0 |
| measuring_tape_01 | assets/models/measuring_tape_01/textures/measuring_tape_01_arm_2k.jpg | 0.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/measuring_tape_01/measuring_tape_01_arm_2k.jpg | CC0 |
| measuring_tape_01 | assets/models/measuring_tape_01/textures/measuring_tape_01_diff_2k.jpg | 0.25 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/measuring_tape_01/measuring_tape_01_diff_2k.jpg | CC0 |
| measuring_tape_01 | assets/models/measuring_tape_01/textures/measuring_tape_01_nor_gl_2k.jpg | 0.42 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/measuring_tape_01/measuring_tape_01_nor_gl_2k.jpg | CC0 |
| metal_toolbox | assets/models/metal_toolbox/metal_toolbox.bin | 0.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/metal_toolbox/metal_toolbox.bin | CC0 |
| metal_toolbox | assets/models/metal_toolbox/metal_toolbox_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/metal_toolbox/metal_toolbox_2k.gltf | CC0 |
| metal_toolbox | assets/models/metal_toolbox/textures/metal_toolbox_arm_2k.jpg | 4.17 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/metal_toolbox/metal_toolbox_arm_2k.jpg | CC0 |
| metal_toolbox | assets/models/metal_toolbox/textures/metal_toolbox_diff_2k.jpg | 2.75 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/metal_toolbox/metal_toolbox_diff_2k.jpg | CC0 |
| metal_toolbox | assets/models/metal_toolbox/textures/metal_toolbox_nor_gl_2k.jpg | 2.27 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/metal_toolbox/metal_toolbox_nor_gl_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/modular_urban_apartments_facade.bin | 7.79 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/modular_urban_apartments_facade/modular_urban_apartments_facade.bin | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/modular_urban_apartments_facade_2k.gltf | 0.26 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_2k.gltf | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_arm_2k.jpg | 2.62 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_objects_arm_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_diff_2k.jpg | 1.92 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_objects_diff_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_objects_nor_gl_2k.jpg | 1.97 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_objects_nor_gl_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_arm_2k.jpg | 2.24 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_plaster_arm_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_diff_2k.jpg | 2.13 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_plaster_diff_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_plaster_nor_gl_2k.jpg | 4.67 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_plaster_nor_gl_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_arm_2k.jpg | 2.44 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_trim_01_arm_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_diff_2k.jpg | 2.10 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_trim_01_diff_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_01_nor_gl_2k.jpg | 3.44 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_trim_01_nor_gl_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_arm_2k.jpg | 2.75 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_trim_02_arm_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_diff_2k.jpg | 1.90 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_trim_02_diff_2k.jpg | CC0 |
| modular_urban_apartments_facade | assets/models/modular_urban_apartments_facade/textures/modular_urban_apartments_facade_trim_02_nor_gl_2k.jpg | 3.27 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/modular_urban_apartments_facade/modular_urban_apartments_facade_trim_02_nor_gl_2k.jpg | CC0 |
| old_military_crate | assets/models/old_military_crate/old_military_crate.bin | 0.31 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/old_military_crate/old_military_crate.bin | CC0 |
| old_military_crate | assets/models/old_military_crate/old_military_crate_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/old_military_crate/old_military_crate_2k.gltf | CC0 |
| old_military_crate | assets/models/old_military_crate/textures/old_military_crate_arm_2k.jpg | 2.68 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/old_military_crate/old_military_crate_arm_2k.jpg | CC0 |
| old_military_crate | assets/models/old_military_crate/textures/old_military_crate_diff_2k.jpg | 2.83 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/old_military_crate/old_military_crate_diff_2k.jpg | CC0 |
| old_military_crate | assets/models/old_military_crate/textures/old_military_crate_nor_gl_2k.jpg | 3.04 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/old_military_crate/old_military_crate_nor_gl_2k.jpg | CC0 |
| old_tyre | assets/models/old_tyre/old_tyre.bin | 0.08 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/old_tyre/old_tyre.bin | CC0 |
| old_tyre | assets/models/old_tyre/old_tyre_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/old_tyre/old_tyre_2k.gltf | CC0 |
| old_tyre | assets/models/old_tyre/textures/old_tyre_arm_2k.jpg | 2.92 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/old_tyre/old_tyre_arm_2k.jpg | CC0 |
| old_tyre | assets/models/old_tyre/textures/old_tyre_diff_2k.jpg | 2.44 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/old_tyre/old_tyre_diff_2k.jpg | CC0 |
| old_tyre | assets/models/old_tyre/textures/old_tyre_nor_gl_2k.jpg | 2.83 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/old_tyre/old_tyre_nor_gl_2k.jpg | CC0 |
| painted_wooden_bench | assets/models/painted_wooden_bench/painted_wooden_bench.bin | 0.02 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/painted_wooden_bench/painted_wooden_bench.bin | CC0 |
| painted_wooden_bench | assets/models/painted_wooden_bench/painted_wooden_bench_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/painted_wooden_bench/painted_wooden_bench_2k.gltf | CC0 |
| painted_wooden_bench | assets/models/painted_wooden_bench/textures/painted_wooden_bench_arm_2k.jpg | 2.13 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/painted_wooden_bench/painted_wooden_bench_arm_2k.jpg | CC0 |
| painted_wooden_bench | assets/models/painted_wooden_bench/textures/painted_wooden_bench_diff_2k.jpg | 2.11 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/painted_wooden_bench/painted_wooden_bench_diff_2k.jpg | CC0 |
| painted_wooden_bench | assets/models/painted_wooden_bench/textures/painted_wooden_bench_nor_gl_2k.jpg | 3.36 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/painted_wooden_bench/painted_wooden_bench_nor_gl_2k.jpg | CC0 |
| planter_box_01 | assets/models/planter_box_01/planter_box_01.bin | 0.24 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/planter_box_01/planter_box_01.bin | CC0 |
| planter_box_01 | assets/models/planter_box_01/planter_box_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/planter_box_01/planter_box_01_2k.gltf | CC0 |
| planter_box_01 | assets/models/planter_box_01/textures/planter_box_01_arm_2k.jpg | 2.49 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/planter_box_01/planter_box_01_arm_2k.jpg | CC0 |
| planter_box_01 | assets/models/planter_box_01/textures/planter_box_01_diff_2k.jpg | 2.24 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/planter_box_01/planter_box_01_diff_2k.jpg | CC0 |
| planter_box_01 | assets/models/planter_box_01/textures/planter_box_01_nor_gl_2k.jpg | 2.64 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/planter_box_01/planter_box_01_nor_gl_2k.jpg | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/potted_plant_02.bin | 1.77 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/potted_plant_02/potted_plant_02.bin | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/potted_plant_02_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/potted_plant_02/potted_plant_02_2k.gltf | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/textures/potted_plant_02_leaves_diff_2k.jpg | 0.56 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/potted_plant_02/potted_plant_02_leaves_diff_2k.jpg | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/textures/potted_plant_02_leaves_nor_gl_2k.jpg | 0.46 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/potted_plant_02/potted_plant_02_leaves_nor_gl_2k.jpg | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/textures/potted_plant_02_leaves_rough_2k.jpg | 0.42 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/potted_plant_02/potted_plant_02_leaves_rough_2k.jpg | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/textures/potted_plant_02_pot_diff_2k.jpg | 0.57 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/potted_plant_02/potted_plant_02_pot_diff_2k.jpg | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/textures/potted_plant_02_pot_nor_gl_2k.jpg | 0.47 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/potted_plant_02/potted_plant_02_pot_nor_gl_2k.jpg | CC0 |
| potted_plant_02 | assets/models/potted_plant_02/textures/potted_plant_02_pot_rough_2k.jpg | 0.41 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/potted_plant_02/potted_plant_02_pot_rough_2k.jpg | CC0 |
| rock_07 | assets/models/rock_07/rock_07.bin | 0.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/rock_07/rock_07.bin | CC0 |
| rock_07 | assets/models/rock_07/rock_07_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/rock_07/rock_07_2k.gltf | CC0 |
| rock_07 | assets/models/rock_07/textures/rock_07_arm_2k.jpg | 0.79 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/rock_07/rock_07_arm_2k.jpg | CC0 |
| rock_07 | assets/models/rock_07/textures/rock_07_diff_2k.jpg | 2.12 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/rock_07/rock_07_diff_2k.jpg | CC0 |
| rock_07 | assets/models/rock_07/textures/rock_07_nor_gl_2k.jpg | 2.65 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/rock_07/rock_07_nor_gl_2k.jpg | CC0 |
| searsia_burchellii | assets/models/searsia_burchellii/searsia_burchellii.bin | 31.73 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/searsia_burchellii/searsia_burchellii.bin | CC0 |
| searsia_burchellii | assets/models/searsia_burchellii/searsia_burchellii_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/searsia_burchellii/searsia_burchellii_2k.gltf | CC0 |
| searsia_burchellii | assets/models/searsia_burchellii/textures/searsia_burchellii_arm_2k.jpg | 1.55 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/searsia_burchellii/searsia_burchellii_arm_2k.jpg | CC0 |
| searsia_burchellii | assets/models/searsia_burchellii/textures/searsia_burchellii_diff_2k.jpg | 1.49 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/searsia_burchellii/searsia_burchellii_diff_2k.jpg | CC0 |
| searsia_burchellii | assets/models/searsia_burchellii/textures/searsia_burchellii_nor_gl_2k.jpg | 1.80 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/searsia_burchellii/searsia_burchellii_nor_gl_2k.jpg | CC0 |
| shrub_01 | assets/models/shrub_01/shrub_01.bin | 5.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/shrub_01/shrub_01.bin | CC0 |
| shrub_01 | assets/models/shrub_01/shrub_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/shrub_01/shrub_01_2k.gltf | CC0 |
| shrub_01 | assets/models/shrub_01/textures/shrub_01_arm_2k.jpg | 1.17 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/shrub_01/shrub_01_arm_2k.jpg | CC0 |
| shrub_01 | assets/models/shrub_01/textures/shrub_01_diff_2k.jpg | 1.58 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/shrub_01/shrub_01_diff_2k.jpg | CC0 |
| shrub_01 | assets/models/shrub_01/textures/shrub_01_nor_gl_2k.jpg | 2.51 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/shrub_01/shrub_01_nor_gl_2k.jpg | CC0 |
| shrub_02 | assets/models/shrub_02/shrub_02.bin | 0.72 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/shrub_02/shrub_02.bin | CC0 |
| shrub_02 | assets/models/shrub_02/shrub_02_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/shrub_02/shrub_02_2k.gltf | CC0 |
| shrub_02 | assets/models/shrub_02/textures/shrub_02_arm_2k.jpg | 0.99 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/shrub_02/shrub_02_arm_2k.jpg | CC0 |
| shrub_02 | assets/models/shrub_02/textures/shrub_02_diff_2k.jpg | 1.26 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/shrub_02/shrub_02_diff_2k.jpg | CC0 |
| shrub_02 | assets/models/shrub_02/textures/shrub_02_nor_gl_2k.jpg | 1.59 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/shrub_02/shrub_02_nor_gl_2k.jpg | CC0 |
| street_lamp_01 | assets/models/street_lamp_01/street_lamp_01.bin | 0.71 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/street_lamp_01/street_lamp_01.bin | CC0 |
| street_lamp_01 | assets/models/street_lamp_01/street_lamp_01_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/street_lamp_01/street_lamp_01_2k.gltf | CC0 |
| street_lamp_01 | assets/models/street_lamp_01/textures/street_lamp_01_arm_2k.jpg | 2.22 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/street_lamp_01/street_lamp_01_arm_2k.jpg | CC0 |
| street_lamp_01 | assets/models/street_lamp_01/textures/street_lamp_01_diff_2k.jpg | 0.95 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/street_lamp_01/street_lamp_01_diff_2k.jpg | CC0 |
| street_lamp_01 | assets/models/street_lamp_01/textures/street_lamp_01_nor_gl_2k.jpg | 1.74 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/street_lamp_01/street_lamp_01_nor_gl_2k.jpg | CC0 |
| street_lamp_02 | assets/models/street_lamp_02/street_lamp_02.bin | 0.51 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/street_lamp_02/street_lamp_02.bin | CC0 |
| street_lamp_02 | assets/models/street_lamp_02/street_lamp_02_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/street_lamp_02/street_lamp_02_2k.gltf | CC0 |
| street_lamp_02 | assets/models/street_lamp_02/textures/street_lamp_02_arm_2k.jpg | 2.10 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/street_lamp_02/street_lamp_02_arm_2k.jpg | CC0 |
| street_lamp_02 | assets/models/street_lamp_02/textures/street_lamp_02_diff_2k.jpg | 0.92 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/street_lamp_02/street_lamp_02_diff_2k.jpg | CC0 |
| street_lamp_02 | assets/models/street_lamp_02/textures/street_lamp_02_nor_gl_2k.jpg | 1.36 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/street_lamp_02/street_lamp_02_nor_gl_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/textures/vintage_suitcase_01_arm_2k.jpg | 2.49 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/vintage_suitcase/vintage_suitcase_01_arm_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/textures/vintage_suitcase_01_diff_2k.jpg | 1.55 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/vintage_suitcase/vintage_suitcase_01_diff_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/textures/vintage_suitcase_01_nor_gl_2k.jpg | 3.17 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/vintage_suitcase/vintage_suitcase_01_nor_gl_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/textures/vintage_suitcase_02_arm_2k.jpg | 2.49 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/vintage_suitcase/vintage_suitcase_02_arm_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/textures/vintage_suitcase_02_diff_2k.jpg | 1.67 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/vintage_suitcase/vintage_suitcase_02_diff_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/textures/vintage_suitcase_02_nor_gl_2k.jpg | 3.18 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/vintage_suitcase/vintage_suitcase_02_nor_gl_2k.jpg | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/vintage_suitcase.bin | 0.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/vintage_suitcase/vintage_suitcase.bin | CC0 |
| vintage_suitcase | assets/models/vintage_suitcase/vintage_suitcase_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/vintage_suitcase/vintage_suitcase_2k.gltf | CC0 |
| wicker_basket_01 | assets/models/wicker_basket_01/textures/wicker_basket_01_arm_2k.jpg | 2.76 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wicker_basket_01/wicker_basket_01_arm_2k.jpg | CC0 |
| wicker_basket_01 | assets/models/wicker_basket_01/textures/wicker_basket_01_diff_2k.jpg | 2.49 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wicker_basket_01/wicker_basket_01_diff_2k.jpg | CC0 |
| wicker_basket_01 | assets/models/wicker_basket_01/textures/wicker_basket_01_nor_gl_2k.jpg | 2.13 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wicker_basket_01/wicker_basket_01_nor_gl_2k.jpg | CC0 |
| wicker_basket_01 | assets/models/wicker_basket_01/wicker_basket_01.bin | 0.60 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/wicker_basket_01/wicker_basket_01.bin | CC0 |
| wicker_basket_01 | assets/models/wicker_basket_01/wicker_basket_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/wicker_basket_01/wicker_basket_01_2k.gltf | CC0 |
| wine_barrel_01 | assets/models/wine_barrel_01/textures/wine_barrel_01_arm_2k.jpg | 0.55 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wine_barrel_01/wine_barrel_01_arm_2k.jpg | CC0 |
| wine_barrel_01 | assets/models/wine_barrel_01/textures/wine_barrel_01_diff_2k.jpg | 0.69 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wine_barrel_01/wine_barrel_01_diff_2k.jpg | CC0 |
| wine_barrel_01 | assets/models/wine_barrel_01/textures/wine_barrel_01_nor_gl_2k.jpg | 0.51 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wine_barrel_01/wine_barrel_01_nor_gl_2k.jpg | CC0 |
| wine_barrel_01 | assets/models/wine_barrel_01/wine_barrel_01.bin | 0.37 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/wine_barrel_01/wine_barrel_01.bin | CC0 |
| wine_barrel_01 | assets/models/wine_barrel_01/wine_barrel_01_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/wine_barrel_01/wine_barrel_01_2k.gltf | CC0 |
| wooden_bucket_01 | assets/models/wooden_bucket_01/textures/wooden_bucket_01_arm_2k.jpg | 2.63 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_bucket_01/wooden_bucket_01_arm_2k.jpg | CC0 |
| wooden_bucket_01 | assets/models/wooden_bucket_01/textures/wooden_bucket_01_diff_2k.jpg | 2.53 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_bucket_01/wooden_bucket_01_diff_2k.jpg | CC0 |
| wooden_bucket_01 | assets/models/wooden_bucket_01/textures/wooden_bucket_01_nor_gl_2k.jpg | 2.79 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_bucket_01/wooden_bucket_01_nor_gl_2k.jpg | CC0 |
| wooden_bucket_01 | assets/models/wooden_bucket_01/wooden_bucket_01.bin | 0.15 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/wooden_bucket_01/wooden_bucket_01.bin | CC0 |
| wooden_bucket_01 | assets/models/wooden_bucket_01/wooden_bucket_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/wooden_bucket_01/wooden_bucket_01_2k.gltf | CC0 |
| wooden_crate_01 | assets/models/wooden_crate_01/textures/wooden_crate_01_arm_2k.jpg | 2.68 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_crate_01/wooden_crate_01_arm_2k.jpg | CC0 |
| wooden_crate_01 | assets/models/wooden_crate_01/textures/wooden_crate_01_diff_2k.jpg | 2.60 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_crate_01/wooden_crate_01_diff_2k.jpg | CC0 |
| wooden_crate_01 | assets/models/wooden_crate_01/textures/wooden_crate_01_nor_gl_2k.jpg | 2.44 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_crate_01/wooden_crate_01_nor_gl_2k.jpg | CC0 |
| wooden_crate_01 | assets/models/wooden_crate_01/wooden_crate_01.bin | 0.18 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/wooden_crate_01/wooden_crate_01.bin | CC0 |
| wooden_crate_01 | assets/models/wooden_crate_01/wooden_crate_01_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/wooden_crate_01/wooden_crate_01_2k.gltf | CC0 |
| wooden_crate_02 | assets/models/wooden_crate_02/textures/wooden_crate_02_arm_2k.jpg | 2.85 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_crate_02/wooden_crate_02_arm_2k.jpg | CC0 |
| wooden_crate_02 | assets/models/wooden_crate_02/textures/wooden_crate_02_diff_2k.jpg | 2.61 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_crate_02/wooden_crate_02_diff_2k.jpg | CC0 |
| wooden_crate_02 | assets/models/wooden_crate_02/textures/wooden_crate_02_nor_gl_2k.jpg | 2.18 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_crate_02/wooden_crate_02_nor_gl_2k.jpg | CC0 |
| wooden_crate_02 | assets/models/wooden_crate_02/wooden_crate_02.bin | 0.14 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/wooden_crate_02/wooden_crate_02.bin | CC0 |
| wooden_crate_02 | assets/models/wooden_crate_02/wooden_crate_02_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/wooden_crate_02/wooden_crate_02_2k.gltf | CC0 |
| wooden_ladder | assets/models/wooden_ladder/textures/wooden_ladder_arm_2k.jpg | 2.95 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_ladder/wooden_ladder_arm_2k.jpg | CC0 |
| wooden_ladder | assets/models/wooden_ladder/textures/wooden_ladder_diff_2k.jpg | 2.78 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_ladder/wooden_ladder_diff_2k.jpg | CC0 |
| wooden_ladder | assets/models/wooden_ladder/textures/wooden_ladder_nor_gl_2k.jpg | 2.50 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/wooden_ladder/wooden_ladder_nor_gl_2k.jpg | CC0 |
| wooden_ladder | assets/models/wooden_ladder/wooden_ladder.bin | 0.27 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/4k/wooden_ladder/wooden_ladder.bin | CC0 |
| wooden_ladder | assets/models/wooden_ladder/wooden_ladder_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/wooden_ladder/wooden_ladder_2k.gltf | CC0 |

## Skipped heavy trees (on disk from the v1 download, NOT used in the scene)

These four were downloaded in v1 but are skipped by `download_polyhaven.py` (`SKIP_MODELS`) — photogrammetry trees whose .bin alone is 199-905 MB. They are NOT in the download log above and NOT counted in its totals; sizes below are on-disk .bin sizes. The v2 hero trees (`island_tree_02`, `searsia_burchellii`, `fir_sapling`) replace them.

| Slug | .bin on disk | API polycount | Why skipped |
|---|---|---|---|
| fir_tree_01 | 456.30 MB | ~7M | too heavy / wrong species for a Paris plaza |
| pine_tree_01 | 904.89 MB | ~7M | too heavy / wrong species for a Paris plaza |
| jacaranda_tree | 198.66 MB | ~7M | too heavy / wrong species for a Paris plaza |
| quiver_tree_01 | 4.21 MB | — | too heavy / wrong species for a Paris plaza |

## Substitutions

- fir_tree_01 -> procedural build_tree(): photogrammetry tree 7M polys / 170-640 MB; unusable
- pine_tree_01 -> procedural build_tree(): photogrammetry tree 7M polys / 170-640 MB; unusable
- jacaranda_tree -> procedural build_tree(): photogrammetry tree 7M polys / 170-640 MB; unusable
- quiver_tree_01 -> procedural build_tree(): photogrammetry tree 7M polys / 170-640 MB; unusable
- Format substitution: models delivered as glTF 2k sets instead of .glb (the Poly Haven /files API exposes no .glb; .gltf + .bin + textures is the equivalent self-contained set, importable in Blender).
- Bonus HDRI: both day alternatives existed, so `citrus_orchard_puresky` AND `autumn_field_puresky` were downloaded (7 HDRIs total).

## Failures

None — all 279 files downloaded and verified (size + MD5 vs the Poly Haven /files listing). No requested asset was unobtainable.

## v9 (Dec 12, 2026)
- No new assets. Pacing/camera/character/captions round: web/story.js 8 shots hard cuts, web/toon.js head 31.3% + panic/strain/deadpan faces, data/captions.ass spec anchor/size, blender/parts/e9_realism.py hero/cheer warmth. Cards re-exported: 146 (was 199).

## v11 (Dec 12, 2026)
- No new assets (279 files unchanged). Surface relief is procedural (blender/parts/e9zz_v11.py: noise blotch/grain + brick-course seams + grime streaks + bump + roughness variation injected into roof/wall materials, vertical standing-seam geometry, bevel edge wear) + colour balance (day cooling, hero warmth trim, sat nudge).

## v12 (Dec 12, 2026)
- No new assets (279 files unchanged). Geometry density/detail variety is procedural (blender/parts/e9zzz_v12.py: irregularised seams/skyline setbacks, 11 skyline gap-fillers + annexes, varied window lighting, shopfronts/awnings/blade signs/posters, cafe sets/bicycles/wheelbarrows/planters/laundry/bollards, cobble wear + scatter, stronger horizon haze + camera-ray sunset gradient, warmth trim).

## v13 (Dec 12, 2026)
- No new assets (279 files unchanged). Character/camera/pacing round: web/story.js 9 shots (payoff MCU split from cheer), stepped noodle-arm gesture arcs, expression swaps <=0.8s (17/19 presets), squash/stretch pops, kid walk-in, kinetic macro zooms, group framing inside MS edges; web/toon.js lean support; blender/parts/e_cards_cam_v13.py card emission +9.5% (face luminance) and HS sat +0.03/value +0.01. Cards re-exported: 652 (was 128), data/frames.json regenerated. Timeline audit: scripts/audit_v13.mjs.

## v14 (Dec 12, 2026)
- No new assets (279 files unchanged). 50K measured corrections round (REFERENCE-50K-SPEC.md, 58,072 frames): web/story.js 6 shots (ASL 1.75s), push-only camera (no lateral truck), widened establishing framing, group spread; blender/parts/e_cards_cam_v14.py per-segment warmth (day ~+0.06, sunset ~+0.20), saturation nudge, lifted slate/warm shadow floor; caption hold 0.28s. Cards re-exported: 848, data/frames.json regenerated.

## v15 (Dec 12, 2026)
- No new assets (279 files unchanged). Sunset grade trim + world detail round: blender/parts/e_cards_cam_v15.py (cheer/hero warmth+sat trimmed to 50K warm cluster, shadow-floor lift settled, v12 scatter de-toyed, plaza stains/cracks/damp/leaf drifts, foreground prop variety); web/story.js kid shifted left in heat MS (eng occlusion fix). Cards re-exported: 848, data/frames.json regenerated.
- v15.4 character rebuild (user verdict: character below 4): web/toon.js rickBody matched to Ricks Clips type from ref frames — wide bean head (224x168), coat body ~0.85 head width boxy shoulders/widening hem, thin limbs (7.2), small hands/feet, ink 6, smaller deadpan face cluster, shallower grin, muted costume colours; web/story.js card scale 1.27. Cards re-exported: 848.

## v16 (Dec 12, 2026)
- No new assets (279 files unchanged). Character costume-detail round: web/toon.js OUTFIT overrides for tee/vest/dress/hoodie (shirt placket + buttons, zipper teeth, chest pockets/flaps, tool belt + pouches, waist sash + bow, polka/pinstripe patterns, fold lines, stitch, hem trim/ribbing, belt + buckle + pocket arcs on pants) + shoe detail (sole, toe cap, lace ticks); web/story.js muted costume palette + shoe colours; blender/parts/e_cards_cam_v16.py card saturation calibration (HueSaturation 0.80 between card texture and emission, so rendered costume colour matches drawn muted values) + sunset warmth nudge (hero/cheer toward warm cluster +0.20). Cards re-exported: 848.

## v17 (Dec 13, 2026)
- No new assets (279 files unchanged). Grade-to-cluster + world/character polish round: blender/parts/e_cards_cam_v17.py (hook cooling toward bright-day warmth ~+0.06, hero/cheer warmth/saturation nudge toward warm cluster ~+0.20 without mustard, richer sunset sky gradient/cloud bands with sun-disc protection, scatter de-toy/muting, A-frame sign/newspaper bundles/watering can/terracotta pots/repair slabs at frame edges, card saturation 0.80 -> 0.83); web/toon.js slightly larger hands/shoes; web/story.js visible kid shoe colour + wider group separation. Cards re-exported: 848, data/frames.json regenerated.

## v18 (Dec 13, 2026)
- No new assets (279 files unchanged). World-ceiling push round: blender/parts/e_cards_cam_v18.py (deeper sunset zenith + warm horizon band + stronger cloud contrast with sun-disc protection, scatter bevel modifiers + rotation/scale jitter + wear tints + contact-shadow discs, facade window mullions/curtains/sills + grime streaks/wash + fascia sign boards + awning fold ribs, cheer warmth nudge toward warm cluster ~+0.20); web/story.js group spread widened (kid right, eng/tb out, heat kid further left) for face occlusion; data/frames.json actor x patched to match (cards unchanged, 848).

## v19 (Dec 13, 2026)
- No new assets (279 files unchanged). World-ceiling push 2 round: blender/parts/e_cards_cam_v19.py (deep blue sunset zenith + stronger cloud contrast with sun-disc protection and warm horizon held, foreground blocks stained/chipped/grounded with varied PBR tones, facade photoreal density cues — glass reflection variation, curtain/valance/blind variety, AC units with fan/grille/drip streaks, pipes/clamps/junction boxes/conduits, sagging wires, Juliet railings with balcony clutter, real fascia signage text CAFE/TABAC/PAPIER/MARCHE/VINS/BAR as FONT objects, cheer warmth/desaturation toward warm cluster). Fixes v18's stale-matrix_world window loop (matched 0 windows) by computing world positions from the parent chain. Cards unchanged (848).

## v20 (Dec 13, 2026)
- No new assets (279 files unchanged). Final-polish round: blender/parts/e_cards_cam_v20.py (procedural weathered-stone curb slabs/repair slabs/cobble patches/pebbles — object-space noise warm ramp + bump replacing the navy-collapsing PBR tint, chipped edges, crack lines, contact-shadow grounding; character card contact shadows; facade detail in hero/cheer sightlines — hanging CAFE/HOTEL sign boards above the tree line, larger AC units beside upper windows, flower boxes under clear upper windows; cheer-only desaturation toward warm-cluster sat 0.470 with warmth held); web/toon.js bigger outlined shoes + larger hands with finger ticks, 4 new expressions (proud/wow/determined/dizzy), costume micro-patterns (tee diamond check, vest mesh weave, dress flower centres, hoodie chevron stitch); web/story.js expression beat swaps. Cards re-exported: 848, data/frames.json regenerated (315 frames).

## v21 (Dec 13, 2026)
- No new assets (279 files unchanged). Polish round: blender/parts/e_cards_cam_v21.py (richer warm sun-glow falloff in sunset sky gradient/cloud ramp with sun-disc protection, HOTEL hanging sign shifted into hero/heat sightline, card contact shadows strengthened, +0.025 grade saturation outside cheer toward corpus sat 0.457 — cheer cluster-exact untouched); web/toon.js new arm poses (shrug/present/fist/clasp with hand reads), 2 new expressions (glee/unimpressed), hand-inked outline weight/variation up, costume accents (tee suspenders + brass clips, dress neck scarf); web/story.js gesture/expression beat swaps. Cards re-exported: 848, data/frames.json regenerated (315 frames).

## v22 (Dec 13, 2026)
- No new assets (279 files unchanged). Polish round: blender/parts/e_cards_cam_v22.py (facade sightline density — shutter pairs/slats, wall lanterns, hanging planters, poster/menu boards, offset drainpipes; foliage realism — 741 broken canopy-edge leaf cards in shade/mid/sunlit tones; plaza surface variation — soft wear tonal patches, expansion joints, drain grates, edge leaf litter, paved only NO grass; grade untouched); web/toon.js leg stance geometry (stand/wide/point/step/cross/brace/jump/toe) + per-character silhouette shape (body width/height/flare/shoulder, head proportions); web/story.js stance/head-tilt variety per beat + deadpan-leaning expression audit. Cards re-exported: 856, data/frames.json regenerated (315 frames).

## v23 (Dec 13, 2026)
- No new assets (279 files unchanged). Polish round: blender/parts/e_cards_cam_v23.py (foliage cores — 740 smaller interior leaf cards in deep-shade/shade/mid/warm-lit tones, tone by height/depth over the bright uniform shells; facade sightlines — bigger wall lanterns + poster boards raised into hero/cheer/hook band clear of CAFE/HOTEL, hanging flower baskets, foreground A-frame menu boards; grade untouched); web/toon.js blink half-lid frame + eye-direction pupil offsets + lookY, 4 micro expressions (sideeye/pleased/meh/curious) + 3 mouth variants, hand finger ticks on remaining poses, costume fold crease highlights; web/story.js glance/lookY variety per beat + micro-expression swaps. Cards re-exported: 862, data/frames.json regenerated (315 frames).

## v24 (Dec 13, 2026) — PUSH TO 9.9
- No new assets (279 files unchanged). Character transform toward reference close-ups: web/story.js wider/flatter bean heads (124-129 x 76-78); web/toon.js ref-bold ink 6.6->8.4, smaller/lower face cluster (0.94->0.87), stronger body form shading (side+bottom gradients), plain dark feet, hat fit for wider head. blender/parts/e_cards_cam_v24.py: per-shot character-card light tint (sunset hero/cheer warm, day neutral-cool — cards sit in scene light), foreground branch framing silhouettes, midground haze veils, distant birds. Cards re-exported: 862, data/frames.json regenerated (315 frames).

## v25 (Dec 13, 2026) — PUSH TO 9.9 round 2
- No new assets (279 files unchanged). blender/parts/e_cards_cam_v25.py: tower iron weathered brown-grey (desat/tint, darker braces/arch, metallic down), leaf materials deepened/desaturated (deep cores cut further), fg branch lollipops removed, card sun-side rim light per shot + stronger contact shadows, grade sat compensation toward corpus 0.457, pigeons + festoon string lights + extra cafe parasol. blender/parts/f_drive.py syncs RIMIMG node per frame. Cards unchanged (862).

## v26 (Dec 13, 2026) — PUSH TO 9.9 round 3
- No new assets (279 unchanged). blender/parts/e_cards_cam_v26.py: grade sat lift toward corpus 0.457, heat warmth settle +0.250->~+0.20, cheer warmth to cluster +0.197, left canopy leaf cards deepened (darker clones), facade string courses/rain streaks/chimney pots, plaza cracks/puddles/paper bits, card costume saturation 0.83->0.88. Captions: hold 0.28->0.22s (mean ~0.44s vs measured median 0.43s), outline 8 + shadow 2. Camera fov variety (hook/heat 44, aerial 52, cheer 40; push-in held), frames.json patched to match. Cards unchanged (862).

## v27 (Dec 13, 2026) — PUSH TO 9.9 round 4
- No new assets (279 unchanged), cards unchanged (862). Pacing: web/story.js camAt internal reframe punch-ins (hook f25, aerial f78, heat f135, hero f225; beat <=2.5s), frames.json fov patched (108 frames); captions holds >0.70s trimmed (mean 0.45->0.43s = measured median). blender/parts/e_cards_cam_v27.py: foliage deepened (1481 cards, diagram tree), grade sat +0.015 non-cheer to corpus 0.457, heat warmth +0.221->~+0.20, wide warmed, rim up (hero 1.06/cheer 1.12), sightline planters/benches.

## v28 (Dec 13, 2026) — PUSH TO 9.9 round 5
- No new assets (279 unchanged), cards unchanged (862). blender/parts/e_cards_cam_v28.py: asset-tree foliage deepened (274 slots, 6 materials, HueSat sat x0.72/val x0.66 + deep-green multiply; trunk/bark untouched), facade cues (window reveal shadows, varied glass tints, sill grime, stone variation patches, corner quoins), lighting (sun angle day 0.08/sunset 0.28 softer shadows, cool slate fill, glare mix -0.94->-0.92), grade sat +0.008 non-cheer toward corpus 0.457.

## v29 (Dec 13, 2026) — PUSH TO 9.9 round 6
- No new assets (279 unchanged), cards unchanged (862). blender/parts/e_cards_cam_v29.py: grade sat +0.055 non-cheer/+0.020 cheer to corpus 0.457, heat warmth +0.152->~+0.19, wide +0.006->~+0.03 (hook/hero/cheer warmth held); facade lit windows + mullion crosses, chimney smoke wisps, plaza sheen; day rim up, contact shadows grounded. Camera fov hook/heat 44->45, cheer 42->43 (uncrop group edges; story.js + frames.json 170 patched). Captions outline 8->9, shadow 2->3.

## v30 (Dec 13, 2026) — PUSH TO 9.9 round 7
- No new assets (279 unchanged), cards unchanged (862). blender/parts/e_cards_cam_v30.py: hero warmth +0.214->~+0.20 cool CB, batch sat 0.461->0.457 trim; sightline density (42 awning valances, 6 cafe tables, crates/barrels foreground), festoon/lit-window glow up, sunset rim up. Pacing punch-ins diagram f180 + cheer f285 (story.js + frames.json 29 patched).

## v31 (Dec 13, 2026) — PUSH TO 9.9 round 8
- No new assets (279 unchanged), cards unchanged (862). Captions pixel-audited (y74.01%, h3.91% incl outline, 1.40 words) + gapless presence (99.3% corpus; mean dur 0.522 = corpus mean 0.53). blender/parts/e_cards_cam_v31.py: rim micro up all shots, sightline pigeons/planters, festoon glow micro. Grade EXACT untouched.

## v32 (Dec 13, 2026) — PUSH TO 9.9 round 9
- No new assets (279 unchanged), cards unchanged (862). blender/parts/e_cards_cam_v32.py: rim final nudge, sightline lamps/bollards/bunting, festoon glow final. Grade + captions EXACT untouched.

## v33 (Dec 13, 2026) — PUSH TO 9.9 round 10
- No new assets (279 unchanged), cards unchanged (862). Camera/pacing: story.js MS look recentered to 50K head centroid (x0.50/y0.42), cheer fov 43->45, punch beats earlier; frames.json patched (230). blender/parts/e_cards_cam_v33.py: rim micro. Grade + captions EXACT untouched.

## v34 (Dec 13, 2026) — PUSH TO 9.9 round 11
- No new assets (279 unchanged), cards unchanged (862). blender/parts/e_cards_cam_v34.py: hook-only warm CB (warmth +0.037->~+0.06), sat trim non-cheer (0.459->0.457), rim micro. Pacing: 2nd punch beat heat f150/hero f240 (story.js + frames.json 58 patched). Captions timing EXACT untouched. v34.1 Tiny Hourglass supplement: puffy clouds, bg crowd, costume hem bands + form shading (cards re-exported 862). v34.2 proof fixes: cloud warm self-light, sat compensation.

## v35 (Dec 13, 2026) — PUSH TO 9.9 round 12
- No new assets (279 unchanged), cards re-exported (862). Tiny Hourglass deeper costume construction in web/toon.js: collar trim band, shoulder epaulettes, side-seam trim, diagonal satchel strap + buckle (tee/hoodie), stronger cylinder form shading. blender/parts/e_cards_cam_v35.py: crowd repositioned to mid-ground rows behind cast (v35.1, proof1 edge placement hidden), grade sat 0.465->0.457 trim, wide/hero warmth settle. Captions shadow 3->4 micro, timing EXACT untouched.

## v36 (Dec 13, 2026) — PUSH TO 9.9 round 13
- No new assets (279 unchanged), cards re-exported (862). Tiny Hourglass costume micro-push in web/toon.js layer36: waist belt + brass buckle detail, pocket flaps, sleeve cuff bands, placket buttons. blender/parts/e_cards_cam_v36.py: crowd left-flank rows (11) into plaza sightlines + de-pawn hem bands/caps on all crowd, wide warmth +0.042->~+0.03 cool CB, batch sat trim to corpus 0.457. Captions visual polish only (spacing 1->2, soft alpha shadow 4->5; pixel-verified y74.06%/h3.91%, timing/words/position EXACT untouched).

## v37 (Dec 13, 2026) — PUSH TO 9.9 round 14
- No new assets (279 unchanged), cards unchanged (862). Lighting/camera/pacing micro-push: web/story.js 2nd punch beat in every shot (hook f38, aerial f92, diagram f188, cheer f296; frames.json fov patched 47), blender/parts/e_cards_cam_v37.py rim x1.02 + festoon glow x1.06 + plaza lamp row (4, sightline edges). Grade EXACT untouched, captions timing EXACT untouched.

## v38 (Dec 13, 2026) — PUSH TO 9.9 round 15
- No new assets (279 unchanged), cards unchanged (862). Atmosphere/world micro: blender/parts/e_cards_cam_v38.py 90 emissive dust motes in sun sightlines, edge planters (4) + crates (3) framing sightlines, rim x1.01. Grade EXACT untouched, captions timing EXACT untouched.

## v39 (Dec 13, 2026) — PUSH TO 9.9 round 16
- No new assets (279 unchanged), cards unchanged (862). Micro: blender/parts/e_cards_cam_v39.py rim x1.01, 140 warm leaf-litter discs on plaza edges, 6 window flower boxes in facade sightlines. Grade EXACT untouched, captions timing EXACT untouched.

## v40 (Dec 13, 2026) — PUSH TO 9.9 round 17
- No new assets (279 unchanged), cards unchanged (862). Micro: blender/parts/e_cards_cam_v40.py festoon bulb strings (54 warm emissive bulbs, bg sightlines), cafe awning scallop trim (25), pigeons (9, plaza edges), lamp hanging baskets (4). Grade EXACT untouched, captions timing EXACT untouched.

## v41 (Dec 13, 2026) — PUSH TO 9.9 round 18
- No new assets (279 unchanged), cards unchanged (862). Camera/captions/pacing micro: 3rd punch beat/shot (story.js PUNCH3 + frames.json fov -0.6 smooth 6f f44/98/165/206/306), caption outline 9->10 + shadow alpha &H73->&H66 (timing/words/position EXACT), hex aperture blades (e_cards_cam_v41.py). Grade EXACT untouched.
