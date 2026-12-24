#!/bin/bash
# Poly Haven (CC0) jungle models for the koepcke reel -> reels3/koepcke/jungle (not committed: island_tree_02 is 40 MB)
cd "$(dirname "$0")/.."
for a in island_tree_02 fern_02 shrub_01 shrub_03 dead_tree_trunk root_cluster_01; do curl -s -m 30 https://api.polyhaven.com/files/$a | python3 -c "
import json,sys;g=json.load(sys.stdin)['gltf']['1k']['gltf'];print('$a.gltf',g['url'])
for r,i in g['include'].items(): print(r,i['url'])" | while read rel url; do d=jungle/$a; mkdir -p $d/$(dirname $rel); curl -s -m 60 -o $d/$rel "$url"; done; done
