# Kaggle job: download everything the 3D jobs need ONCE and keep it as this kernel's output.
# Other jobs attach it (story3/gpu/<job>/kernels.txt -> kernel_sources) and read /kaggle/input/story3-asset-cache/cache/.
import json, os, re, subprocess, urllib.request, urllib.parse
W = '/kaggle/working'; C = W + '/cache'; os.makedirs(C + '/packs', exist_ok=True); os.makedirs(C + '/bvh', exist_ok=True)
log = {}
def sh(c): print('$', c, flush=True); return subprocess.run(c, shell=True, check=False, capture_output=True, text=True)
def get(u):
    try: return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0'}), timeout=60).read().decode('utf-8', 'replace')
    except Exception as e: log.setdefault('fetch_err', {})[u] = str(e); return ''
idx = get('https://download.blender.org/release/')
vers = sorted(set(re.findall(r'Blender(\d+)\.(\d+)/', idx)), key=lambda v: (int(v[0]), int(v[1])))
for mj, mn in reversed(vers):
    page = get(f'https://download.blender.org/release/Blender{mj}.{mn}/')
    tars = sorted(set(re.findall(r'blender-[\d.]+-linux-x64\.tar\.xz', page)), key=lambda s: [int(x) for x in re.findall(r'\d+', s)])
    if tars: url = f'https://download.blender.org/release/Blender{mj}.{mn}/{tars[-1]}'; break
log['blender'] = url; sh(f'curl -sL -o {C}/blender.tar.xz {url}')
sh(f'cd /tmp && git clone -q --depth 1 https://github.com/makehumancommunity/mpfb2 && cd mpfb2/src/mpfb && zip -qr {C}/mpfb.zip . -x "*__pycache__*"')
log['mpfb_rev'] = sh('cd /tmp/mpfb2 && git log -1 --format=%h_%cd').stdout.strip()
WANT = ('system_assets', 'skin', 'hair', 'shirt', 'pant', 'jean', 'shoe', 'suit', 'sweater', 'dress', 'top', 'cloth', 'eyebrow', 'casual')
pg = 'https://static.makehumancommunity.org/assets/assetpacks.html'; zips = {}
for href in re.findall(r'href="([^"]+)"', get(pg)):
    u = urllib.parse.urljoin(pg, href)
    if ('assetpacks/' in u) and any(w in u.lower() for w in WANT):
        for z in re.findall(r'href="([^"]+\.zip)"', get(u)): zz = urllib.parse.urljoin(u, z); zips[os.path.basename(zz)] = zz
for name, u in sorted(zips.items()):
    if 'cc0' in name.lower() or name == 'haireditor.zip':
        sh(f'curl -sL -o {C}/packs/{name} "{u}"'); log.setdefault('packs', {})[name] = os.path.getsize(f'{C}/packs/{name}')
# CMU mocap clips (free for any use): walks, runs, jumps, gestures
CLIPS = ['02_01', '02_02', '07_01', '08_01', '09_01', '09_02', '13_29', '16_11', '35_01', '49_02', '91_01', '143_32']
for repo in ('meshula/cmu-mocap', 'sfd158/cmu-mocap', 'Shriinivas/cmubvh'):
    info = json.loads(get(f'https://api.github.com/repos/{repo}') or '{}'); br = info.get('default_branch')
    if not br: continue
    tree = json.loads(get(f'https://api.github.com/repos/{repo}/git/trees/{br}?recursive=1') or '{}').get('tree', [])
    bvhs = {os.path.basename(t['path']).lower(): t['path'] for t in tree if t['path'].lower().endswith('.bvh')}
    log.setdefault('bvh_repos', {})[repo] = len(bvhs)
    for c in CLIPS:
        if c + '.bvh' in bvhs and not os.path.exists(f'{C}/bvh/{c}.bvh'):
            sh(f'curl -sL -o {C}/bvh/{c}.bvh "https://raw.githubusercontent.com/{repo}/{br}/{bvhs[c + ".bvh"]}"')
    if len(os.listdir(f'{C}/bvh')) >= len(CLIPS) // 2: log['bvh_repo'] = repo; break
log['bvh'] = sorted(os.listdir(f'{C}/bvh'))
log['total_mb'] = round(sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(C) for f in fs) / 1e6)
json.dump(log, open(f'{C}/manifest.json', 'w'), indent=1); json.dump(log, open(f'{W}/kernel_log.json', 'w'), indent=1); print(json.dumps(log)[:4000])
