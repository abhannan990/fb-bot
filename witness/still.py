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
    os.environ['FACE_INNER'] = '1' if 'inner1' in p[6:] else '0'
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
    if 'nohair' in flags:                     # speed probe: how much of a face shot's render time is strand hair?
        for o in bpy.data.objects:
            if o.type in ('CURVES', 'CURVE') or 'hair' in o.name.lower() or 'brow' in o.name.lower() or 'lash' in o.name.lower():
                o.hide_render = True
        print('dbg nohair', sum(1 for o in bpy.data.objects if o.hide_render), flush=True)
    if 'nopersist' in flags: sc.render.use_persistent_data = False
    camtries = [f for f in flags if f.startswith('cam:')]     # cam:x,y,z:lx,ly,lz:lens:clip -> one extra render per try (same build)
    for o in bpy.data.objects:                # speed probe: list the heaviest objects (strand/vert counts)
        if 'objstat' in flags and o.type in ('MESH', 'CURVES') and o.visible_get():
            n = len(o.data.vertices) if o.type == 'MESH' else len(o.data.points)
            if n > 20000: print('dbg obj', o.type, o.name, n, [m.type for m in getattr(o, 'modifiers', [])], flush=True)
    for kname in ('jaw', 'blink'):            # test flags: jaw1 / blink1 force the shape key fully on
        part = [f for f in flags if f.startswith(kname + '0') and f[len(kname):].isdigit()]     # e.g. jaw06 -> 0.6
        if kname + '1' in flags or part:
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
                    kb.value = float('0.' + part[0][len(kname) + 1:]) if part else 1.0
    sc.frame_set(fr); tb = time.time()
    if 'jawdbg' in flags:     # r23: does the jaw shape key move the evaluated face, and is there a jaw bone to use instead?
        import numpy as np
        for a in [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.get('jaw_meshes')]:
            print('dbg bones', a.name, [b.name for b in a.data.bones if any(k in b.name.lower() for k in ('jaw', 'lip', 'mouth', 'chin', 'tongue', 'oris'))][:20], flush=True)
            for mn in a['jaw_meshes'].split(','):
                o = bpy.data.objects.get(mn)
                if not o: continue
                kb = o.data.shape_keys.key_blocks['jaw']; v0 = kb.value; res = []
                for val in (0.0, 1.0):
                    kb.value = val; dg = bpy.context.evaluated_depsgraph_get(); dg.update(); ev = o.evaluated_get(dg); me = ev.to_mesh()
                    res.append(np.array([tuple(o.matrix_world @ v.co) for v in me.vertices])); ev.to_mesh_clear()
                kb.value = v0
                n = min(len(res[0]), len(res[1])); d = np.linalg.norm(res[1][:n] - res[0][:n], axis=1); i = int(d.argmax())
                vg = [o.vertex_groups[g.group].name for g in o.data.vertices[min(i, len(o.data.vertices) - 1)].groups][:5]
                print('dbg jawmove', mn, 'eval n', len(res[0]), 'max', round(float(d.max()), 4), 'n>2mm', int((d > 0.002).sum()), 'at', tuple(round(float(x), 3) for x in res[0][i]), 'groups', vg, flush=True)
            from story4 import mocap; hb = a.pose.bones.get('head') or a.pose.bones[mocap.find_bones(a)['head']]
            print('dbg headpos', a.name, tuple(round(x, 3) for x in (a.matrix_world @ hb.head)), flush=True)
    if 'dbg' in flags:        # debug: flat bright light from the camera to see where things are
        cam = sc.camera; d = bpy.data.lights.new('dbg', 'SUN'); d.energy = 4.0; o = bpy.data.objects.new('dbg', d)
        sc.collection.objects.link(o); o.matrix_world = cam.matrix_world.copy()
    try: rss = int(open('/proc/self/status').read().split('VmRSS:')[1].split()[0]) // 1024
    except Exception: rss = -1
    print('still', shot, 'built in', round(tb - t, 1), 's, RSS', rss, 'MB', flush=True)
    if camtries:
        from mathutils import Vector as _V
        for a in [o for o in bpy.data.objects if o.type == 'ARMATURE']:
            try:
                from witness import crew as _cr; print('dbg head', a.name, tuple(round(v, 3) for v in _cr.head_pos(a)), flush=True)
            except Exception as e: print('dbg head?', a.name, e, flush=True)
        c = sc.camera; c.animation_data_clear(); c.data.animation_data_clear()
        for i, ct in enumerate(camtries):
            _, loc, look, lens, clip = ct.split(':')
            loc = _V(tuple(map(float, loc.split(',')))); look = _V(tuple(map(float, look.split(','))))
            c.location = loc; c.rotation_mode = 'XYZ'; c.rotation_euler = (look - loc).to_track_quat('-Z', 'Y').to_euler()
            c.data.lens = float(lens); c.data.clip_start = float(clip); tb = time.time()
            sc.render.filepath = os.path.join(out, f's{shot:02d}_f{fr:04d}_cam{i}.jpg'); bpy.ops.render.render(write_still=True)
            print('still', shot, fr, 'cam', i, ct, 'render', round(time.time() - tb, 1), 's', flush=True)
    else:
        sc.render.filepath = os.path.join(out, f's{shot:02d}_f{fr:04d}{"".join("_" + x for x in flags)}.jpg'); bpy.ops.render.render(write_still=True)
        print('still', shot, fr, round(time.time() - t, 1), 's (render', round(time.time() - tb, 1), 's)', flush=True)
