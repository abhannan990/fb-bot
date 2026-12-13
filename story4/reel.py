"""Render a story4 reel's shots with Blender.  blender -b -P story4/reel.py -- TIMELINE SCENE OUT W H SPP GPU|CPU [--only i,j] [--step N] [--part k/N] [--chunk k/N]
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
chunk = tuple(int(x) for x in opt['chunk'].split('/')) if 'chunk' in opt else None  # 'k/N': this worker renders one CONTIGUOUS block of frames,
gidx = 0                                                                                # so it builds only the 1-2 beats in its block (not every beat)
mod = importlib.import_module(f'story4.scenes.{SCENE}')
tl = json.load(open(TL)); beats = tl['beats'] if 'beats' in tl else tl
if isinstance(beats, dict): beats = beats['beats']
os.makedirs(OUT, exist_ok=True); log = {}
_frames = []                                  # global frame list (beat, k, weight); weight = optional per-beat 'cost' (render s/frame)
for i, b in enumerate(beats):
    if only is not None and i not in only: continue
    n = max(1, int(round((b.get('dur') or b.get('sec') or 2.0) * K.FPS)))
    _frames += [(i, k, float(b.get('cost', 1.0))) for k in range(0, n, step)]
mine = None
if chunk:                                     # split by cumulative cost so parts finish together
    tot = sum(f[2] for f in _frames); lo, hi = tot * chunk[0] / chunk[1], tot * (chunk[0] + 1) / chunk[1]; acc = 0.0; mine = set()
    for f in _frames:
        if lo <= acc < hi: mine.add((f[0], f[1]))
        acc += f[2]
    print('chunk', chunk, 'frames', len(mine), 'beats', sorted({m[0] for m in mine}), flush=True)
for i, b in enumerate(beats):
    if only is not None and i not in only: continue
    dur = b.get('dur') or b.get('sec') or 2.0
    if mine is not None and not any(m[0] == i for m in mine): continue      # nothing of this beat in my block: skip the (slow) build
    t0 = time.time(); sc = K.reset(); K.setup_render(sc, W, H, SPP, gpu=(DEV == 'GPU'))
    sc.render.use_persistent_data = os.environ.get('PERSIST', '1') == '1'   # keep BVH/textures between frames: same pixels, less sync time
    K.BEAT = b; K.TRACK.clear()                    # edited reels: shots sync to the beat's word times (b['wl']) and may track points
    mod.SHOTS[i](dur)
    if os.environ.get('DETAIL', '0') == '1':           # 12 Dec test: detailed free models + photo sky/ground
        from story4 import detail as _D; _D._cache.clear(); _D.apply()
    if os.environ.get('SMOOTH', '0') == '1':           # 12 Dec 'small boxes': rounded/smooth pass on every prop of every shot
        from story4.scenes import gunner as _G; _G.smooth_pass()
    if os.environ.get('MOTION', '0') == '1':           # 13 Dec 'increase quality of animation': soft smoke, fireballs, handheld cam
        from story4 import motion as _M; _M.apply()
    try:                                       # WITNESS: mouths move on every spoken line (previews/witness/<story>/mouth.json)
        from witness import face; face.drive(os.path.basename(os.path.dirname(os.path.abspath(TL))), float(b.get('start', 0.0)), dur)
    except Exception as e: print('lips skipped', e, flush=True)
    n = max(1, int(round(dur * K.FPS)))
    sc.frame_start, sc.frame_end = 1, n
    for k in range(0, n, step):
        gidx += 1
        if part and (gidx - 1) % part[1] != part[0]: continue
        if mine is not None and (i, k) not in mine: continue
        sc.frame_set(1 + k); sc.render.filepath = os.path.join(OUT, f'b{i:02d}_{k:04d}.jpg'); bpy.ops.render.render(write_still=True)
        K.draw_overlays(sc.render.filepath, k / K.FPS)
        if K.TRACK:                                # screen position of tracked points -> sidecar json for the compose step
            from bpy_extras.object_utils import world_to_camera_view
            pts = []
            for fn in K.TRACK:
                v = world_to_camera_view(sc, sc.camera, fn()); pts.append([round(v.x, 4), round(1 - v.y, 4), round(v.z, 2)])
            json.dump(pts, open(sc.render.filepath[:-4] + '.json', 'w'))
    log[i] = dict(dur=dur, frames=n, secs=round(time.time() - t0, 1)); print('shot', i, log[i], flush=True)
json.dump(log, open(os.path.join(OUT, 'render_log.json'), 'w'), indent=1)
