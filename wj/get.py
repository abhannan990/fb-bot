"""Fetch the free models once: Objaverse glb (CC BY, names in CREDITS.txt) + Poly Haven (CC0). python3 get.py ROOT"""
import json, sys, os, gzip, urllib.request
from concurrent.futures import ThreadPoolExecutor
O = sys.argv[1]; UA = {'User-Agent': 'Mozilla/5.0 (asset fetch script)'}; HF = 'https://huggingface.co/datasets/allenai/objaverse/resolve/main/'
GLB = dict(l.split('=') for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'models.txt')).read().split())
PH = 'h:kloofendal_48d_partly_cloudy_puresky h:rooitou_park h:kloppenheim_06_puresky h:kloofendal_overcast_puresky t:asphalt_02 t:concrete_floor_02 t:concrete_pavement t:forest_ground_04 t:bark_brown_02 m:calathea_orbifolia_01 m:anthurium_botany_01 m:pachira_aquatica_01 m:shrub_02 m:street_lamp_01'.split()
def rd(u):
    for t in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
        except Exception as e: x = e
    raise x
def get(j):
    u, f = j
    if not os.path.exists(f): b = rd(u); os.makedirs(os.path.dirname(f), exist_ok=True); open(f, 'wb').write(b)
def plan(a):
    k, n = a.split(':'); d = json.loads(rd('https://api.polyhaven.com/files/' + n)); p = f'{O}/ph/'
    if k == 'h': return [(d['hdri']['2k']['hdr']['url'], p + n + '.hdr')]
    if k == 't': return [(d[m]['2k']['jpg']['url'], f'{p}{n}/{s}.jpg') for m, s in (('Diffuse', 'd'), ('Rough', 'r'), ('nor_gl', 'n')) if m in d]
    g = d['gltf']['1k']['gltf']; return [(g['url'], f'{p}{n}/{n}.gltf')] + [(v['url'], f'{p}{n}/{q}') for q, v in g['include'].items()]
J = [(HF + p, f'{O}/glb/{n}.glb') for n, p in GLB.items()]
for a in PH: J += plan(a)
with ThreadPoolExecutor(6) as ex: list(ex.map(get, J))
print(len(J), 'files')
