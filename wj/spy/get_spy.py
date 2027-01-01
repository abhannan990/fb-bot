"""free CC0 room models and materials from Poly Haven. python3 get_spy.py ROOT"""
import json, sys, os, urllib.request
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; UA = {'User-Agent': 'Mozilla/5.0 (asset fetch script)'}
M = 'metal_office_desk classic_laptop desk_lamp_arm_01 dining_chair_02 wooden_bookshelf_worn alarm_clock_01 football boombox standing_picture_frame_01 binder_notebook book_encyclopedia_set_01 dining_table electric_stove painted_wooden_cabinet tea_set_01 wall_clock hanging_picture_frame_01 modern_ceiling_lamp_01 potted_plant_04 vintage_electric_kettle wooden_bowl_01 food_apple_01 ClassicNightstand_01 throw_pillows_01 street_lamp_01 croissant SchoolDesk_01 SchoolChair_01 standing_chalkboard_01 covered_car painted_wooden_bench cardboard_box_01 vintage_suitcase hanging_industrial_lamp vintage_radio_transceiver wooden_crate_01 clipboard pull_chain_light_socket old_military_crate wooden_ladder caged_hanging_light modular_chainlink_fence rollershutter_door drawer_cabinet vintage_flashlight binoculars modular_urban_apartments_facade street_lamp_02 metal_trash_can utility_box_01 fire_hydrant painted_wooden_nightstand wicker_basket_01 wall_clock fancy_picture_frame_01 pine_tree_01 rubber_boots modern_wooden_cabinet painted_wooden_chair_01 Rockingchair_01 trashbag'.split()
T = 'wood_floor_deck painted_plaster_wall brown_planks_03 fabric_pattern_05 denim_fabric kitchen_wood concrete_floor_worn_001 wood_table_001 red_brick_03 asphalt_02 fabric_leather_01 floral_jacquard'.split()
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
    if k == 't': return [(d[m]['2k']['jpg']['url'], f'{p}{n}/{s}.jpg') for m, s in (('Diffuse', 'd'), ('Rough', 'r'), ('nor_gl', 'n')) if m in d]
    g = d['gltf']['1k']['gltf']; return [(g['url'], f'{p}{n}/{n}.gltf')] + [(v['url'], f'{p}{n}/{q}') for q, v in g['include'].items()]
with ThreadPoolExecutor(8) as ex:
    J = sum(ex.map(plan, [('m', x) for x in M] + [('t', x) for x in T]), []); J += [('https://dl.polyhaven.org/file/ph-assets/HDRIs/hdr/2k/rooitou_park_2k.hdr', f'{O}/ph/rooitou_park.hdr')]; list(ex.map(get, J))
print(len(J), 'files')
