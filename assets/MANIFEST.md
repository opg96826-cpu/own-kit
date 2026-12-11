# own-kit — Poly Haven Asset Manifest

This pack contains the complete asset set for the Ricks-Clips-style Blender 3D Shorts pipeline (Eiffel Tower / Paris plaza scene, 1080x1920, EEVEE): 4 HDRIs, 12 PBR texture sets (albedo + OpenGL normal + roughness each), and 30 glTF 3D models, all downloaded as CC0 public-domain assets from Poly Haven (polyhaven.com). Downloaded 2026-12-11, total 232 files, 1.95 GB, stored under ~/workspace/ricks-clips-style/own-kit/assets/. Every requested slug existed at download time — zero substitutions were made.

## Format notes

- Models are glTF 2k sets (.gltf + .bin + texture JPGs), not .glb, because the Poly Haven /files API exposes no .glb; Blender imports .gltf natively and each set is fully self-contained.
- Textures are 2k JPG; normal maps are OpenGL convention (nor_gl).
- HDRIs are 2k .hdr Radiance files.
- Heavy geometry warning: pine_tree_01 .bin is 905 MB, fir_tree_01 .bin is 457 MB, jacaranda_tree .bin is 199 MB — consider decimating or instancing these once, not per shot.

## Downscale notice

- The repo's scripts/downscale_textures.py intentionally downscales JPGs IN PLACE for rendering: textures/ to max 1024 px and models/*/textures/ to max 512 px, to fit VM/Kaggle GPU memory.
- This manifest records the 2k ORIGINALS as downloaded; after that script runs, on-disk JPG dimensions will differ from this manifest — re-fetch any 2k original from its Source URL here.

## Verification

- Every

## Summary

| Type | Files | Size |
|---|---|---|
| HDRIs | 4 | 17.4 MB |
| Textures | 36 | 91.9 MB |
| Models (files in glTF sets) | 192 | 1883.8 MB |
| **Total** | 232 | **1.95 GB** |

## HDRIs (2k .hdr)

| Slug | Local path | Size | Source URL | License |
|---|---|---|---|---|
| autumn_field_puresky | assets/hdris/autumn_field_puresky_2k.hdr | 4.17 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/autumn_field_puresky_2k.hdr | CC0 |
| belfast_sunset_puresky | assets/hdris/belfast_sunset_puresky_2k.hdr | 4.35 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/belfast_sunset_puresky_2k.hdr | CC0 |
| citrus_orchard_puresky | assets/hdris/citrus_orchard_puresky_2k.hdr | 4.65 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/citrus_orchard_puresky_2k.hdr | CC0 |
| kloppenheim_06_puresky | assets/hdris/kloppenheim_06_puresky_2k.hdr | 4.23 MB | https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/kloppenheim_06_puresky_2k.hdr | CC0 |

## Textures (2k JPG — albedo / nor_gl / roughness)

| Slug | Local path | Size | Source URL | License |
|---|---|---|---|---|
| brick_wall_02 | assets/textures/brick_wall_02_diff_2k.jpg | 3.82 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_diff_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_nor_gl_2k.jpg | 4.32 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_nor_gl_2k.jpg | CC0 |
| brick_wall_02 | assets/textures/brick_wall_02_rough_2k.jpg | 1.57 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brick_wall_02/brick_wall_02_rough_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_diff_2k.jpg | 2.30 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_diff_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_nor_gl_2k.jpg | 2.31 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_nor_gl_2k.jpg | CC0 |
| brown_planks_03 | assets/textures/brown_planks_03_rough_2k.jpg | 0.97 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/brown_planks_03/brown_planks_03_rough_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_diff_2k.jpg | 3.00 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_diff_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_nor_gl_2k.jpg | 3.88 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_nor_gl_2k.jpg | CC0 |
| clay_roof_tiles | assets/textures/clay_roof_tiles_rough_2k.jpg | 1.01 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/clay_roof_tiles/clay_roof_tiles_rough_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_diff_2k.jpg | 1.83 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_diff_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_nor_gl_2k.jpg | 1.72 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_nor_gl_2k.jpg | CC0 |
| cobblestone_01 | assets/textures/cobblestone_01_rough_2k.jpg | 1.65 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/cobblestone_01/cobblestone_01_rough_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_diff_2k.jpg | 3.61 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_diff_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_nor_gl_2k.jpg | 5.69 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_nor_gl_2k.jpg | CC0 |
| grass_ground | assets/textures/grass_ground_rough_2k.jpg | 1.45 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grass_ground/grass_ground_rough_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_diff_2k.jpg | 3.07 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_diff_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_nor_gl_2k.jpg | 1.18 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_nor_gl_2k.jpg | CC0 |
| grey_plaster | assets/textures/grey_plaster_rough_2k.jpg | 2.61 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/grey_plaster/grey_plaster_rough_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_diff_2k.jpg | 2.55 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_diff_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_nor_gl_2k.jpg | 2.40 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_nor_gl_2k.jpg | CC0 |
| metal_plate | assets/textures/metal_plate_rough_2k.jpg | 2.90 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/metal_plate/metal_plate_rough_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_diff_2k.jpg | 4.59 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_diff_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_nor_gl_2k.jpg | 4.91 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_nor_gl_2k.jpg | CC0 |
| park_dirt | assets/textures/park_dirt_rough_2k.jpg | 3.09 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/park_dirt/park_dirt_rough_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_diff_2k.jpg | 1.84 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_diff_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_nor_gl_2k.jpg | 2.19 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_nor_gl_2k.jpg | CC0 |
| rusty_painted_metal | assets/textures/rusty_painted_metal_rough_2k.jpg | 1.28 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/rusty_painted_metal/rusty_painted_metal_rough_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_diff_2k.jpg | 3.35 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_diff_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_nor_gl_2k.jpg | 3.44 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_nor_gl_2k.jpg | CC0 |
| stone_tiles | assets/textures/stone_tiles_rough_2k.jpg | 3.02 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/stone_tiles/stone_tiles_rough_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_diff_2k.jpg | 2.64 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_diff_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_nor_gl_2k.jpg | 1.23 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_nor_gl_2k.jpg | CC0 |
| white_plaster_rough_01 | assets/textures/white_plaster_rough_01_rough_2k.jpg | 2.45 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/white_plaster_rough_01/white_plaster_rough_01_rough_2k.jpg | CC0 |
| yellow_plaster | assets/textures/yellow_plaster_diff_2k.jpg | 1.36 MB | https://dl.polyhaven.org/file/ph-assets/Textures/jpg/2k/yellow_plaster/yellow_plaster_diff_2k.jpg | CC0 |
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
| fir_tree_01 | assets/models/fir_tree_01/fir_tree_01.bin | 456.30 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/fir_tree_01/fir_tree_01.bin | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/fir_tree_01_2k.gltf | 0.03 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/fir_tree_01/fir_tree_01_2k.gltf | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_bark_arm_2k.jpg | 2.65 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_bark_arm_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_bark_diff_2k.jpg | 2.71 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_bark_diff_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_bark_nor_gl_2k.jpg | 3.74 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_bark_nor_gl_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_trunk_a_arm_2k.jpg | 2.84 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_a_arm_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_trunk_a_diff_2k.jpg | 2.89 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_a_diff_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_trunk_a_nor_gl_2k.jpg | 3.47 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_a_nor_gl_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_trunk_b_arm_2k.jpg | 2.59 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_b_arm_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_trunk_b_diff_2k.jpg | 2.43 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_b_diff_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_trunk_b_nor_gl_2k.jpg | 3.12 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_trunk_b_nor_gl_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_twig_arm_2k.jpg | 1.21 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_twig_arm_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_twig_diff_2k.jpg | 1.09 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_twig_diff_2k.jpg | CC0 |
| fir_tree_01 | assets/models/fir_tree_01/textures/fir_tree_01_twig_nor_gl_2k.jpg | 1.54 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/fir_tree_01/fir_tree_01_twig_nor_gl_2k.jpg | CC0 |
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
| jacaranda_tree | assets/models/jacaranda_tree/jacaranda_tree.bin | 198.66 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/jacaranda_tree/jacaranda_tree.bin | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/jacaranda_tree_2k.gltf | 0.01 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/jacaranda_tree/jacaranda_tree_2k.gltf | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_branches_arm_2k.jpg | 1.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_branches_arm_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_branches_diff_2k.jpg | 1.41 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_branches_diff_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_branches_nor_gl_2k.jpg | 2.32 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_branches_nor_gl_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_leaves_arm_2k.jpg | 1.13 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_leaves_arm_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_leaves_diff_2k.jpg | 1.53 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_leaves_diff_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_leaves_nor_gl_2k.jpg | 2.06 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_leaves_nor_gl_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_trunk_arm_2k.jpg | 3.28 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_trunk_arm_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_trunk_diff_2k.jpg | 3.24 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_trunk_diff_2k.jpg | CC0 |
| jacaranda_tree | assets/models/jacaranda_tree/textures/jacaranda_tree_trunk_nor_gl_2k.jpg | 3.86 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/jacaranda_tree/jacaranda_tree_trunk_nor_gl_2k.jpg | CC0 |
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
| pine_tree_01 | assets/models/pine_tree_01/pine_tree_01.bin | 904.89 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/pine_tree_01/pine_tree_01.bin | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/pine_tree_01_2k.gltf | 0.03 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/pine_tree_01/pine_tree_01_2k.gltf | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_bark_arm_2k.jpg | 2.81 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_bark_arm_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_bark_diff_2k.jpg | 2.58 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_bark_diff_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_bark_nor_gl_2k.jpg | 3.22 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_bark_nor_gl_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_trunk_a_arm_2k.jpg | 2.84 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_trunk_a_arm_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_trunk_a_diff_2k.jpg | 2.89 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_trunk_a_diff_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_trunk_a_nor_gl_2k.jpg | 3.47 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_trunk_a_nor_gl_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_trunk_b_arm_2k.jpg | 2.59 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_trunk_b_arm_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_trunk_b_diff_2k.jpg | 2.43 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_trunk_b_diff_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_trunk_b_nor_gl_2k.jpg | 3.12 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_trunk_b_nor_gl_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_twig_arm_2k.jpg | 1.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_twig_arm_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_twig_diff_2k.jpg | 1.55 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_twig_diff_2k.jpg | CC0 |
| pine_tree_01 | assets/models/pine_tree_01/textures/pine_tree_01_twig_nor_gl_2k.jpg | 2.79 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/pine_tree_01/pine_tree_01_twig_nor_gl_2k.jpg | CC0 |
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
| quiver_tree_01 | assets/models/quiver_tree_01/quiver_tree_01.bin | 4.21 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/quiver_tree_01/quiver_tree_01.bin | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/quiver_tree_01_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/quiver_tree_01/quiver_tree_01_2k.gltf | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/textures/quiver_tree_01_leaf_arm_2k.jpg | 2.53 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/quiver_tree_01/quiver_tree_01_leaf_arm_2k.jpg | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/textures/quiver_tree_01_leaf_diff_2k.jpg | 2.17 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/quiver_tree_01/quiver_tree_01_leaf_diff_2k.jpg | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/textures/quiver_tree_01_leaf_nor_gl_2k.jpg | 3.39 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/quiver_tree_01/quiver_tree_01_leaf_nor_gl_2k.jpg | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/textures/quiver_tree_01_trunk_arm_2k.jpg | 1.78 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/quiver_tree_01/quiver_tree_01_trunk_arm_2k.jpg | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/textures/quiver_tree_01_trunk_diff_2k.jpg | 2.61 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/quiver_tree_01/quiver_tree_01_trunk_diff_2k.jpg | CC0 |
| quiver_tree_01 | assets/models/quiver_tree_01/textures/quiver_tree_01_trunk_nor_gl_2k.jpg | 3.86 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/quiver_tree_01/quiver_tree_01_trunk_nor_gl_2k.jpg | CC0 |
| rock_07 | assets/models/rock_07/rock_07.bin | 0.45 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/8k/rock_07/rock_07.bin | CC0 |
| rock_07 | assets/models/rock_07/rock_07_2k.gltf | 0.00 MB | https://dl.polyhaven.org/file/ph-assets/Models/gltf/2k/rock_07/rock_07_2k.gltf | CC0 |
| rock_07 | assets/models/rock_07/textures/rock_07_arm_2k.jpg | 0.79 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/rock_07/rock_07_arm_2k.jpg | CC0 |
| rock_07 | assets/models/rock_07/textures/rock_07_diff_2k.jpg | 2.12 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/rock_07/rock_07_diff_2k.jpg | CC0 |
| rock_07 | assets/models/rock_07/textures/rock_07_nor_gl_2k.jpg | 2.65 MB | https://dl.polyhaven.org/file/ph-assets/Models/jpg/2k/rock_07/rock_07_nor_gl_2k.jpg | CC0 |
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

## Substitutions

- Slug substitutions: none — every requested slug existed on Poly Haven.
- Format substitution: models delivered as glTF 2k sets instead of .glb (the Poly Haven /files API exposes no .glb; .gltf + .bin + textures is the equivalent self-contained set, importable in Blender).
- Bonus HDRI: both day alternatives existed, so `citrus_orchard_puresky` AND `autumn_field_puresky` were downloaded (4 HDRIs total instead of 3).

## Failures

None — all 232 files downloaded and verified (size + MD5 vs the Poly Haven /files listing). No requested asset was unobtainable.
