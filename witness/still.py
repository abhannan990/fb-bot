"""Render single frames of a WITNESS scene: python -m witness.still SCENE LIST.txt OUTDIR
LIST lines: shot dur frame W H SPP  (frame counted from 1 inside the shot)."""
import sys, os, time, importlib
import bpy
from story4 import kit as K

scene, lst, out = sys.argv[1:4]
os.makedirs(out, exist_ok=True)
M = importlib.import_module(f'story4.scenes.{scene}')
for line in open(lst):
    p = line.split()
    if len(p) < 6 or line.startswith('#'): continue
    shot, dur, fr, w, h, spp = int(p[0]), float(p[1]), int(p[2]), int(p[3]), int(p[4]), int(p[5])
    t = time.time(); sc = K.reset(); K.setup_render(sc, w, h, spp, gpu=False)
    M.SHOTS[shot](dur); sc.frame_set(fr); tb = time.time()
    if len(p) > 6 and p[6] == 'dbg':        # debug: flat bright light from the camera to see where things are
        cam = sc.camera; d = bpy.data.lights.new('dbg', 'SUN'); d.energy = 4.0; o = bpy.data.objects.new('dbg', d)
        sc.collection.objects.link(o); o.matrix_world = cam.matrix_world.copy()
    try: rss = int(open('/proc/self/status').read().split('VmRSS:')[1].split()[0]) // 1024
    except Exception: rss = -1
    print('still', shot, 'built in', round(tb - t, 1), 's, RSS', rss, 'MB', flush=True)
    sc.render.filepath = os.path.join(out, f's{shot:02d}_f{fr:04d}{"_dbg" if len(p) > 6 else ""}.jpg'); bpy.ops.render.render(write_still=True)
    print('still', shot, fr, round(time.time() - t, 1), 's (render', round(time.time() - tb, 1), 's)', flush=True)
