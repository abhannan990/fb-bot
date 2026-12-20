"""Faces and uniforms for the WITNESS cast (MPFB people on the runners).

- insignia(arm, objs, rings): pilot sleeve rings (gold, on the jacket cuffs), wings badge, gold jacket buttons
- jaw_key(arm, objs): a 'jaw' shape key built from the mesh itself (hinge behind the teeth, lower lip + chin + lower teeth
  rotate down), so the mouth can open on every spoken line
- drive(story, beat_start, dur): keys every speaking character's jaw from previews/witness/<story>/mouth.json
- python3 -m witness.face mouth STORY   (outside Blender) writes mouth.json from voice.flac + timeline.json
"""
import json, math, os, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FPS = 24
WHO = {'captain': 'crew_captain', 'fo': 'crew_fo', 'engineer': 'crew_engineer', 'attendant': 'crew_attendant',
       'passenger': 'woman_young', 'passenger2': 'man_south_asian', 'man': 'man_heavy', 'woman': 'woman_young'}
RINGS = {'crew_captain': 4, 'crew_fo': 3, 'crew_engineer': 3, 'crew_attendant': 0,
         'crew_captain_tw': 4, 'crew_fo_tw': 3, 'crew_engineer_tw': 3}
base = lambda n: n[:-3] if n and n.endswith('_tw') else n      # story variants of the crew speak as the same role
JAW_GAIN, JAW_MAX = 0.6, 0.4   # r33: up to ~35% of the 20 deg key reads as natural speech; wider shows stretched inner lips
JAW_DEG = 20.0          # r21: 13 deg read as closed lips in the dim cockpit


# ------------------------------------------------------------------ outside Blender: mouth.json from the voice track
def mouth_json(story):
    import numpy as np
    d = os.path.join(ROOT, 'previews', 'witness', story)
    tl = json.load(open(os.path.join(d, 'timeline.json')))
    sr = 16000
    raw = subprocess.run(['ffmpeg', '-loglevel', 'error', '-i', os.path.join(d, 'voice.flac'), '-ac', '1', '-ar', str(sr),
                          '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    x = np.frombuffer(raw, dtype='<f4')
    hop = sr // FPS
    rms = np.array([np.sqrt(np.mean(x[i:i + 2 * hop] ** 2) + 1e-12) for i in range(0, len(x), hop)])
    g90 = np.percentile(rms[rms > 1e-3], 90) if (rms > 1e-3).any() else 1.0
    out = []
    for ln in tl['lines']:
        a, b = int(ln['start'] * FPS), int(math.ceil(ln['end'] * FPS)) + 1
        seg = rms[a:b]
        if len(seg) < 2: continue
        p90 = max(np.percentile(seg, 90), 1e-4)
        v = np.clip((seg / p90 - 0.12) / 0.78, 0, 1) ** 0.85
        v *= float(np.clip(p90 / g90, 0.65, 1.25))
        sm = np.copy(v)                                         # fast open, slower close (jaw has mass)
        for i in range(1, len(sm)): sm[i] = v[i] if v[i] > sm[i - 1] else sm[i - 1] * 0.55 + v[i] * 0.45
        out.append({'id': ln['id'], 'who': ln['who'], 'start': round(a / FPS, 4), 'open': [round(float(s), 3) for s in sm]})
    json.dump({'fps': FPS, 'lines': out}, open(os.path.join(d, 'mouth.json'), 'w'))
    print('mouth.json', story, len(out), 'lines')


# ------------------------------------------------------------------ inside Blender
def _bpy():
    import bpy
    from mathutils import Vector, Matrix
    return bpy, Vector, Matrix


def _rest_verts(o):
    """world positions of a mesh at load time (rest pose: armature deform is identity), shape-key mix included"""
    bpy, Vector, Matrix = _bpy()
    dg = bpy.context.evaluated_depsgraph_get(); ev = o.evaluated_get(dg); me = ev.to_mesh()
    try:
        if len(me.vertices) == len(o.data.vertices):
            return [o.matrix_world @ v.co for v in me.vertices]
        # evaluated mesh has a different vertex count (MASK / NODES modifiers): fall back to the DATA verts, but with the
        # character's shape keys mixed in (MPFB body/face targets). r19 found the plain basis co sits ~10 cm off the shaped face,
        # so the jaw key grabbed nose/eye verts and the blink key found only 4 lid verts.
        sk = o.data.shape_keys
        if sk and sk.use_relative and len(sk.key_blocks) > 1:
            n = len(o.data.vertices); base = sk.key_blocks[0]
            co = [Vector(base.data[i].co) for i in range(n)]
            for kb in sk.key_blocks[1:]:
                if kb.mute or kb.value == 0.0: continue
                ref = kb.relative_key
                for i in range(n): co[i] += (kb.data[i].co - ref.data[i].co) * kb.value
            return [o.matrix_world @ c for c in co]
        return [o.matrix_world @ v.co for v in o.data.vertices]
    finally:
        ev.to_mesh_clear()


def _frame(arm, objs):
    """forward / up / left of the character at rest, from the eyes relative to the head bone"""
    bpy, Vector, Matrix = _bpy()
    from story4 import mocap
    tb = mocap.find_bones(arm)
    hb = arm.data.bones[tb['head']]
    head = arm.matrix_world @ hb.head_local
    eyes = [o for o in objs if o.type == 'MESH' and ('high-poly' in o.name or 'eye' in o.name.lower()) and 'brow' not in o.name.lower() and 'lash' not in o.name.lower()]
    up = Vector((0, 0, 1))
    if eyes:
        vs = _rest_verts(eyes[0]); c = sum(vs, Vector()) / len(vs)
        f = c - head; f.z = 0
        fwd = f.normalized() if f.length > 1e-4 else Vector((0, -1, 0))
    else:
        fwd = Vector((0, -1, 0))
    return tb, head, fwd, up, up.cross(fwd).normalized()


def _gold():
    bpy, Vector, Matrix = _bpy()
    m = bpy.data.materials.get('uniform_gold')
    if m: return m
    m = bpy.data.materials.new('uniform_gold'); m.use_nodes = True
    p = m.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.86, 0.64, 0.27, 1); p.inputs['Metallic'].default_value = 1.0; p.inputs['Roughness'].default_value = 0.3
    return m


def _parent_bone(o, arm, bone):
    mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = bone; o.matrix_world = mw


def _basis(o, a, b, c):
    """rotation matrix whose local X, Y, Z are a, b, c"""
    bpy, Vector, Matrix = _bpy()
    return Matrix((a, b, c)).transposed().to_4x4()


def insignia(arm, objs, rings):
    bpy, Vector, Matrix = _bpy()
    import bmesh
    tb, head, fwd, up, left = _frame(arm, objs)
    suit = [o for o in objs if o.type == 'MESH' and 'suit' in o.name.lower()]
    if not suit:
        print('dbg insignia: no suit mesh', [o.name for o in objs]); return
    sv = [v for o in suit for v in _rest_verts(o)]
    gold = _gold(); made = []
    # sleeve rings near each cuff
    for side in ('l', 'r'):
        if rings <= 0 or f'{side}_fore' not in tb: continue
        bone = arm.data.bones[tb[f'{side}_fore']]
        h = arm.matrix_world @ bone.head_local; t = arm.matrix_world @ bone.tail_local
        ax = (t - h).normalized(); L = (t - h).length
        e1 = ax.cross(up if abs(ax.dot(up)) < 0.9 else fwd).normalized(); e2 = ax.cross(e1).normalized()
        for j in range(rings):
            c = t - ax * (0.06 + j * 0.017)
            near = [v - c for v in sv if abs((v - c).dot(ax)) < 0.012 and ((v - c) - ax * (v - c).dot(ax)).length < 0.11]
            if len(near) < 8: ra, rb = 0.055, 0.055
            else:
                pa = sorted(abs(v.dot(e1)) for v in near); pb = sorted(abs(v.dot(e2)) for v in near)
                ra = pa[int(len(pa) * 0.9)] + 0.0025; rb = pb[int(len(pb) * 0.9)] + 0.0025
            bpy.ops.mesh.primitive_cylinder_add(vertices=40, radius=1.0, depth=0.0085, end_fill_type='NOTHING', location=c)
            o = bpy.context.object; o.name = f'ring_{side}{j}'
            o.matrix_world = Matrix.Translation(c) @ _basis(o, e1, e2, ax) @ Matrix.Diagonal((ra, rb, 1.0, 1.0))
            o.data.materials.append(gold); bpy.ops.object.shade_smooth()
            _parent_bone(o, arm, bone.name); made.append(o)
    # wings badge on the left chest, gold buttons down the jacket front: ray-cast onto the suit
    from mathutils.bvhtree import BVHTree
    tris = []; verts = []
    for o in suit:
        vs = _rest_verts(o); base = len(verts); verts += vs
        tris += [[base + i for i in p.vertices] for p in o.data.polygons] if len(vs) == len(o.data.vertices) else []
    if not tris: return
    bvh = BVHTree.FromPolygons(verts, tris)
    neck = arm.matrix_world @ arm.data.bones[tb.get('neck', tb['head'])].head_local
    chest_bone = tb.get('spine2', tb.get('spine1', tb['head']))

    def hit(lat, dz):
        o = neck + left * lat + up * dz + fwd * 0.4
        r = bvh.ray_cast(o, -fwd, 0.8)
        return (r[0], r[1]) if r[0] is not None else (None, None)
    p, n = hit(0.085, -0.15)
    if p is not None:
        n = n if n.dot(fwd) > 0 else -n
        M = Matrix.Translation(p + n * 0.003) @ _basis(None, left, up, n)
        for sx in (-1, 1):                         # two swept wings + centre crest
            bpy.ops.mesh.primitive_uv_sphere_add(radius=1.0, segments=24, ring_count=12)
            w = bpy.context.object; w.name = 'wing'
            w.matrix_world = M @ Matrix.Translation((sx * 0.021, 0.002, 0)) @ Matrix.Rotation(sx * math.radians(8), 4, 'Z') @ Matrix.Diagonal((0.021, 0.0045, 0.0015, 1))
            w.data.materials.append(gold); bpy.ops.object.shade_smooth(); _parent_bone(w, arm, chest_bone); made.append(w)
        bpy.ops.mesh.primitive_cylinder_add(vertices=24, radius=0.0062, depth=0.002)
        cr = bpy.context.object; cr.name = 'wing_crest'; cr.matrix_world = M @ Matrix.Translation((0, 0.001, 0.0008))
        cr.data.materials.append(gold); _parent_bone(cr, arm, chest_bone); made.append(cr)
    if rings > 0:
        for dz in (-0.33, -0.43):
            for lat in (-0.06, 0.06):
                p, n = hit(lat, dz)
                if p is None: continue
                n = n if n.dot(fwd) > 0 else -n
                bpy.ops.mesh.primitive_cylinder_add(vertices=20, radius=0.0085, depth=0.003)
                b = bpy.context.object; b.name = 'button'
                b.matrix_world = Matrix.Translation(p + n * 0.0015) @ _basis(None, left, up, n)
                b.data.materials.append(gold); bpy.ops.object.shade_smooth(); _parent_bone(b, arm, chest_bone); made.append(b)
    print('dbg insignia', arm.name, 'rings', rings, 'parts', len(made), flush=True)


def _lower_parts(o, ws, mouth, up):
    """vertices of the mesh islands that sit below the mouth (lower teeth / gum): whole islands move, nothing stretches"""
    n = len(ws); par = list(range(n))
    def f(x):
        while par[x] != x: par[x] = par[par[x]]; x = par[x]
        return x
    for e in o.data.edges:
        a, b = f(e.vertices[0]), f(e.vertices[1])
        if a != b: par[a] = b
    isl = {}
    for i in range(n): isl.setdefault(f(i), []).append(i)
    cs = sorted((sum((ws[i] - mouth).dot(up) for i in vs) / len(vs), k) for k, vs in isl.items())
    low = set()
    if len(cs) > 1:                                   # two rows of teeth: 2-means on island heights (biggest gap picked a 2 mm step)
        a, b = cs[0][0], cs[-1][0]
        for _ in range(20):
            lo = [h for h, k in cs if abs(h - a) <= abs(h - b)]; hi = [h for h, k in cs if abs(h - a) > abs(h - b)]
            if not lo or not hi: break
            a, b = sum(lo) / len(lo), sum(hi) / len(hi)
        for h, k in cs:
            if abs(h - a) <= abs(h - b): low.update(isl[k])
        print('dbg teeth 2-means', round(a, 4), round(b, 4), 'islands low', sum(1 for h, k in cs if abs(h - a) <= abs(h - b)), flush=True)
    print('dbg teeth islands', o.name, len(isl), 'lower verts', len(low), 'of', n, flush=True)
    return low

def _lip_slit(o, ws, mouth, up, fwd, left):
    """height of the real lip slit below the teeth midline. r24 showed the upper lip hangs ~8 mm below the midline
    (overbite) - cutting at the midline split the UPPER lip, so the mouth stretched shut instead of opening.
    Flood the skin in front of the teeth from the upper-lip centre; the lowest point reached is the upper lip's edge."""
    front = lambda i: (ws[i] - mouth).dot(fwd)
    du = lambda i: (ws[i] - mouth).dot(up)
    lat = lambda i: abs((ws[i] - mouth).dot(left))
    R = {i for i in range(len(ws)) if lat(i) < 0.021 and -0.0125 < du(i) < 0.022 and front(i) > 0.002}   # stays above the chin
    seedc = [i for i in R if lat(i) < 0.006 and 0.006 < du(i) < 0.02]
    if not seedc: print('dbg lips slit: no seed', o.name, flush=True); return -0.008, set()
    nb = {i: [] for i in R}
    for e in o.data.edges:
        x, y = e.vertices
        if x in R and y in R: nb[x].append(y); nb[y].append(x)
    seed = max(seedc, key=front); seen = {seed}; todo = [seed]
    while todo:
        i = todo.pop()
        for j in nb[i]:
            if j not in seen: seen.add(j); todo.append(j)
    cen = sorted((du(i) for i in seen if lat(i) < 0.006), reverse=True)
    slit = cen[-1] if cen else 0.0                 # r27: the flood stops exactly at the upper lip's edge (lower lip is not connected)
    if not (-0.016 < slit < 0.009): slit = 0.0
    upper = {i for i in seen if du(i) >= slit - 0.0004}
    print('dbg lips slit', o.name, round(slit, 4), 'upper', len(upper), 'reached', len(seen), 'region', len(R), 'centre du', [round(x, 4) for x in cen[-6:]], flush=True)
    return slit, upper

def jaw_key(arm, objs):
    """'jaw' shape keys: lower lip, chin and lower teeth rotate down about a hinge behind the teeth"""
    bpy, Vector, Matrix = _bpy()
    tb, head, fwd, up, left = _frame(arm, objs)
    teeth = [o for o in objs if o.type == 'MESH' and 'teeth' in o.name.lower()]
    if not teeth:
        print('dbg jaw: no teeth mesh on', arm.name); return
    tv = _rest_verts(teeth[0])
    zs = sorted(v.dot(up) for v in tv); mz = (zs[0] + zs[-1]) / 2
    front = max(v.dot(fwd) for v in tv)
    cen = sum(tv, Vector()) / len(tv)
    mouth = cen + up * (mz - cen.dot(up)) + fwd * (front - cen.dot(fwd))
    hinge = mouth - fwd * 0.085 + up * 0.03
    ang = math.radians(JAW_DEG)
    R = Matrix.Rotation(ang, 3, left)
    if (R @ (fwd * 0.08)).dot(up) > 0: R = Matrix.Rotation(-ang, 3, left)

    def sm(x, a, b):
        t = min(1.0, max(0.0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
    keyed = 0
    hg = tb['head']
    for o in objs:
        if o.type != 'MESH' or len(o.data.vertices) < 50: continue
        nm = o.name.lower()
        is_teeth, is_tongue = 'teeth' in nm, 'tongue' in nm
        vg = o.vertex_groups.get(hg)
        if not (is_teeth or is_tongue or vg): continue
        if any(k in nm for k in ('eye', 'brow', 'lash', 'hair', 'high-poly')): continue
        ws = _rest_verts(o); inv = o.matrix_world.inverted_safe().to_3x3()
        body = bool(o.data.shape_keys) and not (is_teeth or is_tongue)
        low_teeth = _lower_parts(o, ws, mouth, up) if is_teeth else set()
        slit, upper = _lip_slit(o, ws, mouth, up, fwd, left) if body else (0.0, set())
        disp = {}
        for i, v in enumerate(ws):
            rel = v - mouth; du = rel.dot(up); lat = abs(rel.dot(left)); dep = (v - hinge).dot(fwd)
            if body:
                if i in upper: continue                                    # the upper lip never moves with the jaw
                if os.environ.get('FACE_INNER', '0') == '1' and du >= slit - 0.0003 and lat < 0.026 and rel.dot(fwd) > -0.03: continue   # r31: inner upper-lip skin was pulled into 'fangs'
                du -= (slit + 0.003) * (1 - sm(lat, 0.022, 0.034))        # lower lip's top edge (at the slit) gets full weight
            if is_teeth: w = 1.0 if i in low_teeth else 0.0           # r28: midline cut stretched the upper teeth into fangs
            elif is_tongue: w = 0.5 * sm(-du, -0.01, 0.01)
            else:
                if du > 0.004 or du < -0.11 or dep < -0.02 or lat > 0.085: continue
                band = 0.004 + 0.03 * sm(lat, 0.02, 0.036)          # lips split, cheeks stretch
                w = sm(-du, -0.0005, band) * (1 - sm(-du, 0.075, 0.11)) * sm(dep, -0.02, 0.02) * (1 - sm(lat, 0.06, 0.085))
                if vg:                       # lip / chin skin is weighted to jaw / lip bones, not the head: use the best face weight
                    fw = 0.0
                    for g in o.data.vertices[i].groups:
                        gn = o.vertex_groups[g.group].name.lower()
                        if g.group == vg.index or any(k in gn for k in ('jaw', 'lip', 'chin', 'mouth', 'tongue', 'oris')): fw = max(fw, g.weight)
                    w *= min(1.0, fw * 1.5)
            if w <= 0: continue
            nv = hinge + R @ (v - hinge)
            disp[i] = inv @ ((nv - v) * w)
        if not disp: continue
        try:                                  # debug (r19): where the keyed verts sit vs the mouth / eyes
            dg = bpy.context.evaluated_depsgraph_get(); evm = o.evaluated_get(dg).to_mesh(); nev = len(evm.vertices); o.evaluated_get(dg).to_mesh_clear()
            zz = sorted(ws[i].dot(up) for i in disp); ff = sorted((ws[i] - mouth).dot(fwd) for i in disp)
            eyes_ = [e for e in objs if e.type == 'MESH' and 'high-poly' in e.name]
            ez = (sum(_rest_verts(eyes_[0]), Vector()) / len(eyes_[0].data.vertices)).dot(up) if eyes_ else -1
            sk = [(kb.name, round(kb.value, 2)) for kb in o.data.shape_keys.key_blocks][:6] if o.data.shape_keys else []
            print('dbg jawsel', o.name, 'n', len(disp), 'eval/data', nev, len(o.data.vertices), 'z', round(zz[0], 3), round(zz[-1], 3),
                  'fwd', round(ff[0], 3), round(ff[-1], 3), 'mouth z', round(mouth.dot(up), 3), 'eyes z', round(ez, 3), 'keys', sk,
                  'mods', [m.type for m in o.modifiers], flush=True)
        except Exception as e: print('dbg jawsel err', e, flush=True)
        if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
        k = o.shape_key_add(name='jaw', from_mix=False); k.value = 0.0
        for i, d in disp.items(): k.data[i].co = k.data[i].co + d
        keyed += 1
    try: blink_key(arm, objs, fwd, up, left)
    except Exception as e: print('dbg blink failed', e, flush=True)
    arm['jaw_meshes'] = ','.join(o.name for o in objs if o.type == 'MESH' and o.data.shape_keys and 'jaw' in o.data.shape_keys.key_blocks)
    print('dbg jaw', arm.name, 'meshes', keyed, 'mouth', tuple(round(c, 3) for c in mouth), flush=True)


def blink_key(arm, objs, fwd, up, left):
    """'blink' shape key: upper eyelid skin rolls down over each eyeball (rotation about the eye centre)"""
    bpy, Vector, Matrix = _bpy()
    eyes = [o for o in objs if o.type == 'MESH' and 'high-poly' in o.name]
    if not eyes: return
    ev = _rest_verts(eyes[0])
    cx = sum(ev, Vector()) / len(ev)
    centres = []
    for sgn in (1, -1):
        side = [v for v in ev if (v - cx).dot(left) * sgn > 0]
        if side: centres.append(sum(side, Vector()) / len(side))
    if len(centres) < 2: return
    rad = max(0.010, min(0.016, sum(abs((v - centres[0]).dot(left)) for v in ev if (v - cx).dot(left) > 0) / max(1, len([v for v in ev if (v - cx).dot(left) > 0])) * 1.7))
    hg = arm.data.bones[__import__('story4.mocap', fromlist=['x']).find_bones(arm)['head']].name
    for o in objs:
        if o.type != 'MESH' or len(o.data.vertices) < 500: continue
        nm = o.name.lower()
        if any(k in nm for k in ('eye', 'brow', 'lash', 'hair', 'high-poly', 'teeth', 'tongue')) or not o.vertex_groups.get(hg): continue
        ws = _rest_verts(o); inv = o.matrix_world.inverted_safe().to_3x3(); disp = {}
        for i, v in enumerate(ws):
            for ec in centres:
                r = v - ec; d = r.length
                if d > rad * 2.1 or r.dot(fwd) < -0.002: continue
                h = r.dot(up)
                if h < 0.0005 or h > rad * 1.35: continue
                lat = abs(r.dot(left))
                w = (1.0 if d < rad * 1.45 else max(0.0, (rad * 2.1 - d) / (rad * 0.65))) * min(1.0, h / 0.0025) * (1.0 if lat < rad * 1.1 else max(0.0, 1 - (lat - rad * 1.1) / (rad * 0.6)))
                if w <= 0: continue
                ang = math.radians(-58) * w
                R = Matrix.Rotation(ang, 3, left)
                if (R @ (fwd * 0.01)).dot(up) > 0: R = Matrix.Rotation(-ang, 3, left)
                disp[i] = inv @ ((ec + R @ r) - v)
                break
        if not disp: continue
        if not o.data.shape_keys: o.shape_key_add(name='Basis', from_mix=False)
        k = o.shape_key_add(name='blink', from_mix=False); k.value = 0.0
        for i, d in disp.items(): k.data[i].co = k.data[i].co + d
        print('dbg blink', arm.name, o.name, len(disp), 'verts, eye r', round(rad, 4), flush=True)


def drive(story, beat_start, dur):
    """key the 'jaw' shape key of every speaking cast member in the scene for this beat"""
    bpy, Vector, Matrix = _bpy()
    p = os.path.join(ROOT, 'previews', 'witness', story, 'mouth.json')
    if not os.path.exists(p): return
    M = json.load(open(p)); fps = M.get('fps', FPS)
    arms = {}
    for a in bpy.data.objects:
        if a.type == 'ARMATURE' and a.get('cast') and a.get('jaw_meshes'): arms.setdefault(base(a['cast']), []).append(a)
    n = 0
    for ln in M['lines']:
        who = WHO.get(ln['who'])
        if who not in arms: continue
        t0 = ln['start'] - beat_start; t1 = t0 + len(ln['open']) / fps
        if t1 < 0 or t0 > dur: continue
        for a in arms[who]:
            for mn in a['jaw_meshes'].split(','):
                o = bpy.data.objects.get(mn)
                if not o or not o.data.shape_keys: continue
                kb = o.data.shape_keys.key_blocks['jaw']
                f_prev = None
                for j, v in enumerate([0.0] + ln['open'] + [0.0]):
                    f = 1 + int(round((t0 + (j - 1) / fps) * FPS))
                    if f < -2 or f > dur * FPS + 3 or f == f_prev: continue
                    kb.value = min(JAW_MAX, v * JAW_GAIN); kb.keyframe_insert('value', frame=f); f_prev = f
        n += 1
    if n: print('dbg lips', story, 'lines', n, flush=True)
    # everyone blinks every 2.5-5 s (closing 3 frames, opening 4)
    import random
    for a in [o for o in bpy.data.objects if o.type == 'ARMATURE' and o.get('jaw_meshes')]:
        rnd = random.Random(__import__("zlib").crc32(a.name.encode())); t = rnd.uniform(0.3, 2.0)   # stable across render parts (str hash is randomised per process)
        keys = []
        while t < dur:
            f = 1 + int(t * FPS); keys += [(f - 1, 0.0), (f + 1, 1.0), (f + 2, 1.0), (f + 5, 0.0)]; t += rnd.uniform(2.5, 5.0)
        for mn in a['jaw_meshes'].split(','):
            o = bpy.data.objects.get(mn)
            if not o or not o.data.shape_keys or 'blink' not in o.data.shape_keys.key_blocks: continue
            kb = o.data.shape_keys.key_blocks['blink']
            for f, v in keys: kb.value = v; kb.keyframe_insert('value', frame=max(1, f))


def headset(arm):
    """1980s pilot headset on the posed head (frame 1): band over the head, two ear cups, boom mic to the left of the
    mouth. Parented to the head bone. Uses the eyes/teeth of the MPFB cast; skipped if they are missing."""
    bpy, Vector, Matrix = _bpy()
    from story4 import mocap
    from story4 import kit as K
    tb = mocap.find_bones(arm)
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    objs = [o for o in bpy.data.objects if o.type == 'MESH' and o.parent == arm]
    eyes = [o for o in objs if 'high-poly' in o.name or ('eye' in o.name.lower() and 'brow' not in o.name.lower() and 'lash' not in o.name.lower())]
    if not eyes:
        print('dbg headset: no eyes on', arm.name); return
    dg = bpy.context.evaluated_depsgraph_get()

    def centre(o):
        ev = o.evaluated_get(dg); me = ev.to_mesh(); c = sum((ev.matrix_world @ v.co for v in me.vertices), Vector()) / max(1, len(me.vertices)); ev.to_mesh_clear(); return c
    ec = centre(eyes[0])
    pb = arm.pose.bones[tb['head']]; Mh = arm.matrix_world @ pb.matrix; hb = Mh.translation
    up = (Mh.to_3x3() @ Vector((0, 1, 0))).normalized()
    f = ec - hb; f = (f - up * f.dot(up)).normalized()
    left = up.cross(f).normalized()
    c = ec - f * 0.085 + up * 0.015                              # middle of the skull
    dark = K.mat('headset', (0.03, 0.03, 0.032), 0.0, 0.45); pad = K.mat('headset_pad', (0.015, 0.015, 0.016), 0.0, 0.8)
    parts = []
    band = [tuple(c + left * (0.092 * math.cos(t)) + up * (0.112 * math.sin(t))) for t in [math.pi * i / 24 for i in range(25)]]
    parts.append(K.poly_curve(band, 0.006, dark, name='hs_band'))
    for sx in (1, -1):
        e = c + left * (sx * 0.088) - up * 0.035
        cup = K.cyl(tuple(e), 0.036, 0.026, pad, name='hs_cup'); cup.rotation_euler = left.to_track_quat('Z', 'Y').to_euler(); parts.append(cup)
    mouth = ec - up * 0.085 + f * 0.035
    e0 = c + left * 0.1 - up * 0.04
    mid = e0 + f * 0.07 - up * 0.035 + left * 0.01
    tip = mouth + left * 0.028 + f * 0.012
    boom = [tuple(e0 * (1 - t) ** 2 + mid * 2 * t * (1 - t) + tip * t * t) for t in [i / 14 for i in range(15)]]
    parts.append(K.poly_curve(boom, 0.0032, dark, name='hs_boom'))
    mic = K.sphere(tuple(tip), 0.011, pad, name='hs_mic'); mic.scale = (1.0, 1.0, 1.4); parts.append(mic)
    for o in parts:
        if o is None: continue
        mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = tb['head']; o.matrix_world = mw
    print('dbg headset', arm.name, flush=True)


if __name__ == '__main__' and len(sys.argv) > 2 and sys.argv[1] == 'mouth':
    mouth_json(sys.argv[2])
