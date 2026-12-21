#!/bin/sh
# Re-download the Poly Haven (CC0) assets used by the reel engines. Needs hosts api.polyhaven.com + dl.polyhaven.org.
cd "$(dirname "$0")/../.." || exit 1
for t in concrete_layers chipped_concrete coast_sand_01 damp_beach_sand coast_sand_rocks_02 green_metal_rust metal_plate forest_ground_04 leaves_forest_ground rock_ground burned_ground_01 brown_mud_rocks_01 dry_ground_rocks; do python3 tools/polyhaven_fetch.py tex $t 2k; done
for h in belfast_sunset_puresky industrial_sunset_puresky; do python3 tools/polyhaven_fetch.py hdri $h 4k; done
for h in kloofendal_overcast_puresky kloofendal_misty_morning_puresky; do python3 tools/polyhaven_fetch.py hdri $h 4k; done
for h in kloofendal_48d_partly_cloudy_puresky kloofendal_28d_misty_puresky evening_road_01_puresky; do python3 tools/polyhaven_fetch.py hdri $h 2k; done
for m in tree_small_02 island_tree_02 namaqualand_boulder_02 namaqualand_boulder_04 rock_07 rock_09 dead_tree_trunk dead_tree_trunk_02 tree_stump_01 tree_stump_02 old_military_crate wooden_military_crate metal_jerrycan_green bark_debris_01; do python3 tools/polyhaven_fetch.py model $m 1k; done
# Rich or Broke reel 1 (reels3/read, 21 Dec): indoor HDRIs projected as rooms + furniture
for h in decor_shop old_room lythwood_room cabin auto_service pretville_street; do python3 tools/polyhaven_fetch.py hdri $h 2k; done
for t in old_wood_floor wood_table_worn concrete_floor_worn_001 asphalt_02; do python3 tools/polyhaven_fetch.py tex $t 2k; done
for m in plastic_broom dining_table painted_wooden_chair_01 Rockingchair_01 hanging_industrial_lamp metal_trash_can; do python3 tools/polyhaven_fetch.py model $m 1k; done
# FROZEN no-narration Military sample (reels3/frost, 21 Dec): night snow world
for t in snow_02 snow_03; do python3 tools/polyhaven_fetch.py tex $t 2k; done
for h in qwantani_moonrise_puresky snow_field_2_puresky; do python3 tools/polyhaven_fetch.py hdri $h 2k; done
for m in fir_tree_01 wooden_bucket_01 wooden_crate_01 metal_jerrycan; do python3 tools/polyhaven_fetch.py model $m 1k; done
