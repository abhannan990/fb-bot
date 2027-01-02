"""free CC0 models, materials and skies from Poly Haven. python3 get_roma.py ROOT"""
import json, sys, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; UA = {'User-Agent': 'Mozilla/5.0 (asset fetch script)'}
M = 'wicker_basket_01 wicker_basket_02 ceramic_vase_01 ceramic_vase_02 ceramic_vase_03 ceramic_vase_04 antique_ceramic_vase_01 wooden_crate_01 wine_barrel_01 marble_bust_01 horse_statue_01 potted_plant_02 planter_pot_clay island_tree_01 tree_small_02 shrub_02 brass_goblets brass_pot_01 brass_pot_02 brass_vase_01 brass_vase_03 wooden_bowl_01 food_apple_01 food_pomegranate_01 food_pears_asian_01 jug_01 wooden_stool_01 ladder_sectioned_01 wooden_ladder classic_laptop painted_wooden_nightstand throw_pillows_01 desk_lamp_arm_01 carved_wooden_plate wooden_bucket_01 WoodenTable_01'.split()
T = 'cobblestone_large_01 plastered_wall_04 worn_plaster_wall painted_plaster_wall clay_roof_tiles_02 red_brick_03 marble_01 marble_tiles old_mosaic_floor brown_planks_03 wood_table_001 wood_table_worn rough_linen sandstone_blocks_04 wood_floor_deck'.split()
H = 'kloofendal_48d_partly_cloudy_puresky qwantani_dusk_2_puresky qwantani_night_puresky'.split()
def rd(u):
    for t in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: x = e
    raise x
def get(j):
    u, f = j
    if not os.path.exists(f): b = rd(u); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b)
def plan(a):
    k, n = a; p = f'{O}/ph/'
    try: d = json.loads(rd('https://api.polyhaven.com/files/' + n))
    except Exception as e: print('missing', n); return []
    if k == 'h': return [(d['hdri']['2k']['hdr']['url'], p + n + '.hdr')]
    if k == 't': return [(d[m]['2k']['jpg']['url'], f'{p}{n}/{s}.jpg') for m, s in (('Diffuse', 'd'), ('Rough', 'r'), ('nor_gl', 'n')) if m in d]
    g = d['gltf']['1k']['gltf']; return [(g['url'], f'{p}{n}/{n}.gltf')] + [(v['url'], f'{p}{n}/{q}') for q, v in g['include'].items()]
with ThreadPoolExecutor(12) as ex: J = sum(ex.map(plan, [('m', x) for x in M] + [('t', x) for x in T] + [('h', x) for x in H]), []); list(ex.map(get, J))
print(len(J), 'files')
