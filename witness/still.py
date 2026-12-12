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
    M.SHOTS[shot](dur)
    try:                                      # mouths: story = $WITNESS_STORY or the scene name; beat start from its shots.json
        import json
        from witness import face
        story = os.environ.get('WITNESS_STORY', scene); sj = os.path.join(face.ROOT, 'witness', story, 'shots.json')
        if os.path.exists(sj):
            bb = [b for b in json.load(open(sj))['beats'] if b.get('shot') == shot]
            if bb: face.drive(story, float(bb[0].get('start', 0.0)), dur)
    except Exception as e: print('dbg lips skipped', e, flush=True)
    flags = p[6:]
    if 'eevee' in flags: K.eevee(sc)
    for kname in ('jaw', 'blink'):            # test flags: jaw1 / blink1 force the shape key fully on
        if kname + '1' in flags:
            for o in bpy.data.objects:
                if o.type == 'MESH' and o.data.shape_keys and kname in o.data.shape_keys.key_blocks:
                    kb = o.data.shape_keys.key_blocks[kname]
                    try: kb.keyframe_delete('value')                       # drop only this key's animation
                    except Exception: pass
                    from story4 import kit as KK
                    if True:
                        for fc in KK.fcurves(o.data.shape_keys):
                            if fc.data_path == f'key_blocks["{kname}"].value':
                                try: fc.keyframe_points.clear()
                                except Exception: pass
                    kb.value = 1.0
    sc.frame_set(fr); tb = time.time()
    if 'dbg' in flags:        # debug: flat bright light from the camera to see where things are
        cam = sc.camera; d = bpy.data.lights.new('dbg', 'SUN'); d.energy = 4.0; o = bpy.data.objects.new('dbg', d)
        sc.collection.objects.link(o); o.matrix_world = cam.matrix_world.copy()
    try: rss = int(open('/proc/self/status').read().split('VmRSS:')[1].split()[0]) // 1024
    except Exception: rss = -1
    print('still', shot, 'built in', round(tb - t, 1), 's, RSS', rss, 'MB', flush=True)
    sc.render.filepath = os.path.join(out, f's{shot:02d}_f{fr:04d}{"".join("_" + x for x in flags)}.jpg'); bpy.ops.render.render(write_still=True)
    print('still', shot, fr, round(time.time() - t, 1), 's (render', round(time.time() - tb, 1), 's)', flush=True)
