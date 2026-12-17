"""Fetch CC0 assets from Poly Haven (polyhaven.com, all assets CC0) for story4 scenes.
Writes story4/assets/polyhaven/catalog.json (names, categories, tags for hdris/textures/models matching our themes) and
downloads every asset named in want.txt ("hdri <name>", "tex <name>", "model <name>") at the given resolution."""
import json, os, sys, urllib.request
OUT = 'story4/assets/polyhaven'; RES = os.environ.get('PH_RES', '2k')
UA = {'User-Agent': 'story4-asset-fetch/1.0'}
THEMES = ('factory', 'industrial', 'warehouse', 'workshop', 'garage', 'indoor', 'studio', 'wood', 'plywood', 'metal', 'steel',
          'concrete', 'floor', 'machine', 'tool', 'pencil', 'paint', 'brick', 'military', 'tank', 'city', 'street', 'urban', 'night', 'desert', 'tree', 'nature', 'plant', 'shrub', 'bush', 'ivy', 'grass', 'flower', 'fence', 'cart', 'bicycle', 'rural', 'farm', 'stone', 'rock')


def get(u): return json.loads(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read())


def save(u, p):
    os.makedirs(os.path.dirname(p), exist_ok=True)
    if os.path.exists(p): return
    open(p, 'wb').write(urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()); print('got', p, os.path.getsize(p))


cat = {}
for t in ('hdris', 'textures', 'models'):
    a = get(f'https://api.polyhaven.com/assets?t={t}')
    cat[t] = {k: dict(name=v.get('name'), cats=v.get('categories'), tags=v.get('tags'))
              for k, v in a.items() if any(w in (' '.join([k] + (v.get('categories') or []) + (v.get('tags') or []))).lower() for w in THEMES)}
    print(t, len(a), 'matching', len(cat[t]))
json.dump(cat, open(f'{OUT}/catalog.json', 'w'), indent=0, sort_keys=True)
want = [l.split() for l in open(f'{OUT}/want.txt') if l.strip() and not l.startswith('#')] if os.path.exists(f'{OUT}/want.txt') else []
for kind, name in want:
    try:
        f = get(f'https://api.polyhaven.com/files/{name}')
        if kind == 'hdri':
            save(f['hdri'][RES]['hdr']['url'], f'{OUT}/hdri/{name}_{RES}.hdr')
        elif kind == 'tex':
            for m in ('Diffuse', 'nor_gl', 'Rough', 'AO', 'arm', 'Displacement'):
                if m in f and RES in f[m]:
                    fmt = 'jpg' if 'jpg' in f[m][RES] else 'png'; save(f[m][RES][fmt]['url'], f'{OUT}/tex/{name}/{m}.{fmt}')
        elif kind == 'model':
            g = f['gltf'][RES]['gltf']; base = f'{OUT}/model/{name}'
            save(g['url'], f'{base}/{name}.gltf')
            for rel, inc in g.get('include', {}).items(): save(inc['url'], f'{base}/{rel}')
    except Exception as e:
        print('FAIL', kind, name, e)
