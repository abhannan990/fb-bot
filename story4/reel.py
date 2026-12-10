"""Render a story4 reel's shots with Blender.  blender -b -P story4/reel.py -- TIMELINE SCENE OUT W H SPP GPU|CPU [--only i,j] [--step N] [--part k/N]
TIMELINE: story timeline json (beats with start/dur) or a story json (beats with sec). Frames: OUT/bXX_KKKK.jpg at kit.FPS."""
import bpy, sys, os, json, time, importlib
A = sys.argv[sys.argv.index('--') + 1:]
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, ROOT)
from story4 import kit as K
TL, SCENE, OUT, W, H, SPP, DEV = A[0], A[1], A[2], int(A[3]), int(A[4]), int(A[5]), A[6]
opt = {A[i][2:]: A[i + 1] for i in range(7, len(A) - 1, 2) if A[i].startswith('--')}
only = [int(x) for x in opt['only'].split(',')] if 'only' in opt else None
step = int(opt.get('step', 1))
part = tuple(int(x) for x in opt['part'].split('/')) if 'part' in opt else None   # 'k/N': this worker renders every N-th frame
gidx = 0
mod = importlib.import_module(f'story4.scenes.{SCENE}')
tl = json.load(open(TL)); beats = tl['beats'] if 'beats' in tl else tl
if isinstance(beats, dict): beats = beats['beats']
os.makedirs(OUT, exist_ok=True); log = {}
for i, b in enumerate(beats):
    if only is not None and i not in only: continue
    dur = b.get('dur') or b.get('sec') or 2.0
    t0 = time.time(); sc = K.reset(); K.setup_render(sc, W, H, SPP, gpu=(DEV == 'GPU'))
    mod.SHOTS[i](dur)
    n = max(1, int(round(dur * K.FPS)))
    sc.frame_start, sc.frame_end = 1, n
    for k in range(0, n, step):
        gidx += 1
        if part and (gidx - 1) % part[1] != part[0]: continue
        sc.frame_set(1 + k); sc.render.filepath = os.path.join(OUT, f'b{i:02d}_{k:04d}.jpg'); bpy.ops.render.render(write_still=True)
        K.draw_overlays(sc.render.filepath, k / K.FPS)
    log[i] = dict(dur=dur, frames=n, secs=round(time.time() - t0, 1)); print('shot', i, log[i], flush=True)
json.dump(log, open(os.path.join(OUT, 'render_log.json'), 'w'), indent=1)
