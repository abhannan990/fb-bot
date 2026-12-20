# Kaggle GPU job: download Blender, fetch the host model + textures from the public repo, render film-quality
# test frames with Cycles on the GPU (OptiX/CUDA), save PNGs + timings to /kaggle/working.
import json, os, re, subprocess, time, urllib.request
W = '/kaggle/working'; T = '/kaggle/tmp'; os.makedirs(T, exist_ok=True)
RAW = 'https://raw.githubusercontent.com/abhannan990/fb-bot/claude/explainer-shorts/'
log = {}
def sh(c): print('$', c, flush=True); return subprocess.run(c, shell=True, check=False, capture_output=True, text=True)
print(sh('nvidia-smi').stdout)
log['gpu'] = sh('nvidia-smi --query-gpu=name,memory.total --format=csv,noheader').stdout.strip()
# newest Blender release
idx = urllib.request.urlopen('https://download.blender.org/release/').read().decode()
vers = sorted(set(re.findall(r'Blender(\d+)\.(\d+)/', idx)), key=lambda v: (int(v[0]), int(v[1])))
url = None
for mj, mn in reversed(vers):
    page = urllib.request.urlopen(f'https://download.blender.org/release/Blender{mj}.{mn}/').read().decode()
    tars = sorted(set(re.findall(r'blender-[\d.]+-linux-x64\.tar\.xz', page)), key=lambda s: [int(x) for x in re.findall(r'\d+', s)])
    if tars: url = f'https://download.blender.org/release/Blender{mj}.{mn}/{tars[-1]}'; break
log['blender'] = url; t0 = time.time()
sh(f'cd {T} && curl -sL -o b.tar.xz {url} && tar xf b.tar.xz && rm b.tar.xz')
BL = sh(f'ls -d {T}/blender-*/blender').stdout.strip(); log['blender_dl_s'] = round(time.time() - t0)
for f in ['story3/assets/sketchfab/man_game.glb', 'story3/assets/host/skin_head.jpg', 'story3/assets/host/skin_body.jpg', 'story3/assets/host/skin_arm.jpg',
          'story3/assets/host/skin_leg.jpg', 'story3/assets/host/eye_L.png', 'story3/assets/host/eye_R.png', 'story3/gpu/blender_test/scene.py']:
    urllib.request.urlretrieve(RAW + f, f'{T}/{os.path.basename(f)}')
for name, args in [('gpu_close', 'close 1080 1350 256'), ('gpu_full', 'full 1080 1920 128'), ('gpu_fast', 'close 720 900 48')]:
    t0 = time.time(); r = sh(f'{BL} -b -P {T}/scene.py -- {T} {W}/{name}.png {args} GPU')
    log[name + '_s'] = round(time.time() - t0, 1); print(r.stdout[-3000:], r.stderr[-2000:])
t0 = time.time(); r = sh(f'{BL} -b -P {T}/scene.py -- {T} {W}/cpu_fast.png close 720 900 48 CPU'); log['cpu_fast_s'] = round(time.time() - t0, 1)
print(r.stdout[-1500:])
json.dump(log, open(f'{W}/timings.json', 'w'), indent=1); print(log)
