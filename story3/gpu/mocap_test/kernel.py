# Kaggle GPU job: realistic generated person + CMU motion capture (walk), tracking camera -> mp4.
# Kaggle GPU job: realistic generated people. Blender + MPFB2 (MakeHuman for Blender, generated humans are CC0)
# + MakeHuman asset packs (skins, hair, clothes), rendered with Cycles on the T4 GPUs.
import json, os, re, subprocess, time, urllib.request, urllib.parse
W = '/kaggle/working'; T = '/kaggle/tmp'; P = T + '/packs'; os.makedirs(P, exist_ok=True)
RAW = 'https://raw.githubusercontent.com/abhannan990/fb-bot/claude/explainer-shorts/'
log = {}
# shared download cache: output of the story3-asset-cache kernel (attached via kernels.txt)
import glob as _g
CACHE = next(iter(_g.glob('/kaggle/input/**/cache/manifest.json', recursive=True)), None)
CACHE = os.path.dirname(CACHE) if CACHE else None
log['cache'] = CACHE
def sh(c): print('$', c, flush=True); return subprocess.run(c, shell=True, check=False, capture_output=True, text=True)
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'replace')
    except Exception as e: log.setdefault('fetch_err', {})[u] = str(e); return ''
log['gpu'] = sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader').stdout.strip()
idx = get('https://download.blender.org/release/')
vers = sorted(set(re.findall(r'Blender(\d+)\.(\d+)/', idx)), key=lambda v: (int(v[0]), int(v[1])))
url = None
for mj, mn in reversed(vers):
    page = get(f'https://download.blender.org/release/Blender{mj}.{mn}/')
    tars = sorted(set(re.findall(r'blender-[\d.]+-linux-x64\.tar\.xz', page)), key=lambda s: [int(x) for x in re.findall(r'\d+', s)])
    if tars: url = f'https://download.blender.org/release/Blender{mj}.{mn}/{tars[-1]}'; break
log['blender'] = url
sh(f'cd {T} && tar xf {CACHE}/blender.tar.xz' if CACHE else f'cd {T} && curl -sL -o b.tar.xz {url} && tar xf b.tar.xz && rm b.tar.xz')
BL = sh(f'ls -d {T}/blender-*/blender').stdout.strip()
# MPFB2 from source -> extension zip
sh(f'cp {CACHE}/mpfb.zip {T}/mpfb.zip' if CACHE else f'cd {T} && git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 && cd mpfb2/src/mpfb && zip -qr {T}/mpfb.zip . -x "*__pycache__*"')
log['mpfb_rev'] = sh(f'cd {T}/mpfb2 && git log -1 --format=%h_%cd').stdout.strip()
# asset packs: find zip links on the MakeHuman asset pack pages
WANT = ('system_assets', 'skin', 'hair', 'shirt', 'pant', 'jean', 'shoe', 'suit', 'sweater', 'dress', 'top', 'cloth', 'eyebrow', 'casual')
pages = ['https://static.makehumancommunity.org/assets/assetpacks.html', 'https://static.makehumancommunity.org/asset_packs.html',
         'https://static.makehumancommunity.org/assets/assetpacks/makehuman_system_assets.html']
zips, pagelinks = {}, set()
for pg in ([] if CACHE else pages):
    html = get(pg)
    for href in re.findall(r'href="([^"]+)"', html):
        u = urllib.parse.urljoin(pg, href)
        if u.endswith('.zip'): zips[os.path.basename(u)] = u
        elif 'assetpacks/' in u or 'asset_packs/' in u: pagelinks.add(u)
log['pack_pages'] = sorted(pagelinks)[:300]
lic = {}
for pg in ([] if CACHE else sorted(pagelinks)):
    if not any(w in pg.lower() for w in WANT): continue
    html = get(pg)
    m = re.search(r'(?i)licen[sc]e[^<]{0,20}</[^>]+>\s*<[^>]+>([^<]{2,40})', html) or re.search(r'(?i)(CC0|CC-BY[^<\s]*|AGPL[^<\s]*)', html)
    for href in re.findall(r'href="([^"]+\.zip)"', html):
        u = urllib.parse.urljoin(pg, href); zips[os.path.basename(u)] = u; lic[os.path.basename(u)] = m.group(1) if m else '?'
log['zips_found'] = zips; log['licence'] = lic
he = '' if CACHE else get('https://static.makehumancommunity.org/assets/assetpacks/haireditor.html')
he = re.sub(r'(?is)<(script|style|head)[^>]*>.*?</\1>', ' ', he)
txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', he)); i = txt.lower().find('licen')
log['haireditor_page'] = txt[max(0, i - 800):i + 800] if i >= 0 else txt[:2500]
if CACHE: P = CACHE + '/packs'; zips = {}
total = 0
for name, u in sorted(zips.items(), key=lambda kv: (0 if 'system_assets' in kv[0] else 1, kv[0])):
    if not any(w in name.lower() for w in WANT): continue
    if 'cc0' not in name.lower() and 'system_assets' not in name.lower() and name != 'haireditor.zip' and lic.get(name, '?').upper().find('CC0') < 0: log.setdefault('skipped_not_cc0', []).append(name); continue
    if total > 2.5e9: break
    r = sh(f'curl -sL -o {P}/{name} "{u}"'); sz = os.path.getsize(f'{P}/{name}') if os.path.exists(f'{P}/{name}') else 0
    total += sz; log.setdefault('downloaded', {})[name] = sz
import zipfile
if os.path.exists(f'{P}/haireditor.zip'):
    z = zipfile.ZipFile(f'{P}/haireditor.zip'); log['haireditor_files'] = z.namelist()[:60]
    for n in z.namelist():
        if any(k in n.lower() for k in ('licen', 'readme', 'copying', 'credits')): log.setdefault('haireditor_licence', {})[n] = z.read(n)[:3000].decode('utf-8', 'replace')
t0 = time.time()
# CMU mocap (free for any use), MotionBuilder-friendly BVH conversion mirrored on GitHub
def find_bvh(name):
    for repo in ('meshula/cmu-mocap', 'sfd158/cmu-mocap', 'Shriinivas/cmubvh'):
        try:
            info = json.loads(get(f'https://api.github.com/repos/{repo}') or '{}'); br = info.get('default_branch', 'master')
            tree = json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{br}?recursive=1') or '{}').get('tree', [])
            log.setdefault('bvh_repo_sample', {})[repo] = [t['path'] for t in tree if t['path'].lower().endswith('.bvh')][:5]
            hit = [t['path'] for t in tree if t['path'].lower().endswith('/' + name) or t['path'].lower() == name]
            if hit:
                u = f'https://raw.githubusercontent.com/{repo}/{br}/{hit[0]}'; dst = f'{T}/{name}'
                sh(f'curl -sL -o {dst} "{u}"'); log['bvh_url'] = u
                if os.path.getsize(dst) > 1000: return dst
        except Exception as e: log.setdefault('bvh_err', []).append(f'{repo}: {e}')
    return None
_bn = os.environ.get('BVH_NAME', '02_01.bvh')
BV = f'{CACHE}/bvh/{_bn}' if CACHE and os.path.exists(f'{CACHE}/bvh/{_bn}') else find_bvh(_bn)
log['bvh'] = BV
if BV: log['bvh_head'] = open(BV).read(1500)
t0 = time.time()
urllib.request.urlretrieve(RAW + 'story3/gpu/mpfb_test/people.py', f'{T}/people.py')
os.makedirs(f'{W}/frames', exist_ok=True)
r = sh(f'BVH={BV} FRAMES=96 {BL} -b -P {T}/people.py -- {T}/mpfb.zip {P} {W} 720 1280 48 GPU')
log['people_s'] = round(time.time() - t0, 1)
sh(f'cd {W} && ffmpeg -y -loglevel error -framerate 24 -pattern_type glob -i "frames/f_*.jpg" -c:v libx264 -pix_fmt yuv420p -crf 18 walk.mp4')
sh(f'cd {W} && ls frames | head -1 && cp "frames/$(ls frames | sed -n 40p)" mid_frame.jpg; rm -rf frames')
print(r.stdout[-6000:], r.stderr[-3000:])
open(f'{W}/blender_stdout.txt', 'w').write(r.stdout[-200000:] + '\n---STDERR---\n' + r.stderr[-50000:])
json.dump(log, open(f'{W}/kernel_log.json', 'w'), indent=1); print(json.dumps(log)[:5000])
