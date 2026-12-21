#!/usr/bin/env python3
"""Fetch free CC0 assets from Poly Haven into reels3/ph/<type>/<name>/.
Usage: polyhaven_fetch.py tex NAME [RES]   -> diff/nor_gl/arm jpg (RES 1k|2k, default 2k)
       polyhaven_fetch.py model NAME [RES] -> gltf folder (1k textures by default)
Poly Haven assets are CC0 (no credit required); we still list them in reels3/ph/CREDITS.txt."""
import json, os, sys, urllib.request
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'reels3', 'ph')
UA = {'User-Agent': 'reel-asset-fetch/1.0'}
def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120) as r: return r.read()
def save(url, path):
    if os.path.exists(path) and os.path.getsize(path) > 0: return
    os.makedirs(os.path.dirname(path), exist_ok=True); data = get(url)
    with open(path, 'wb') as f: f.write(data)
    print(f'  {os.path.relpath(path, ROOT)} {len(data)//1024} KB')
def credit(kind, name):
    p = os.path.join(ROOT, 'CREDITS.txt'); line = f'{kind}/{name}: Poly Haven (polyhaven.com), CC0\n'
    old = open(p).read() if os.path.exists(p) else ''
    if line not in old: open(p, 'a').write(line)
def main():
    kind, name = sys.argv[1], sys.argv[2]
    files = json.loads(get(f'https://api.polyhaven.com/files/{name}'))
    if kind == 'tex':
        res = sys.argv[3] if len(sys.argv) > 3 else '2k'; d = os.path.join(ROOT, 'tex', name)
        for key, short in (('Diffuse', 'diff'), ('nor_gl', 'nor'), ('arm', 'arm')):
            if key in files and res in files[key]: save(files[key][res]['jpg']['url'], os.path.join(d, f'{short}.jpg'))
    elif kind == 'hdri':
        res = sys.argv[3] if len(sys.argv) > 3 else '2k'; d = os.path.join(ROOT, 'hdri')
        save(files['hdri'][res]['hdr']['url'], os.path.join(d, f'{name}_{res}.hdr'))
    elif kind == 'model':
        res = sys.argv[3] if len(sys.argv) > 3 else '1k'; d = os.path.join(ROOT, 'model', name); g = files['gltf'][res]['gltf']
        save(g['url'], os.path.join(d, os.path.basename(g['url'])))
        for rel, f in g.get('include', {}).items(): save(f['url'], os.path.join(d, rel))
    else: sys.exit('kind must be tex, hdri or model')
    credit(kind, name)
if __name__ == '__main__': main()
