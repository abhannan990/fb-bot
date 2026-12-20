"""Military reel 13 Dec: "Why did tank crews cover their tanks in sandbags?"  (edited reel: story3/reels/first3.json 'sandbags')
Facts (thearmorylife.com 'Up-Armoring the M4 Sherman'; AHEC Coolidge report): late 1944 Panzerfaust/Panzerschreck share of US tank
losses 4% (Sep) -> 14.5% (Nov); Panzerfaust 60 ~200 mm penetration; Sherman hull side 38 mm; crews welded spare track links,
then up to ~170 sandbags (~3 t with frame); units said bags saved at least eight tanks; Patton opposed them (engines/transmissions).
Reuses the wet-stowage tank, crew and fx; new: hedgerow lane, enemy soldier with a Panzerfaust, burlap sandbags, track-link armour."""
import bpy, math, os, random
from mathutils import Vector, Matrix
from story4 import kit as K
from story4.scenes import stab as S
from story4.scenes import gunner as G
from story4.scenes.sub import multi_cam
from story4.scenes.gunner2 import keycam
from story4.scenes import wet as Wt

F = lambda t: 1 + int(round(t * K.FPS))
L3 = Wt.L3
MOT = lambda: os.environ.get('MOTION', '0') == '1'


# ------------------------------------------------------------------ props
def burlap():
    m = bpy.data.materials.get('burlap')
    if m: return m
    m = K.mat('burlap', (0.55, 0.45, 0.3), 0.0, 0.95); nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 40.0; wv.bands_direction = 'DIAGONAL'
    L.new(tc.outputs['Object'], wv.inputs['Vector'])
    nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 6.0; L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (0.36, 0.28, 0.17, 1); mx.inputs['B'].default_value = (0.62, 0.52, 0.36, 1)
    L.new(nz.outputs['Fac'], mx.inputs['Factor']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.35; L.new(wv.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m['weathered'] = 1
    return m


def bag_mesh():
    me = bpy.data.meshes.get('sandbag')
    if me: return me
    import bmesh
    me = bpy.data.meshes.new('sandbag'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.44, 0.24, 0.13), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:] + bm.verts[:], offset=0.05, segments=3, affect='EDGES')
    for v in bm.verts:                                         # a bag is fat in the middle, pinched at the tied ends
        f = 1.0 - 0.35 * (abs(v.co.x) / 0.22) ** 2
        v.co.y *= 0.8 + 0.25 * f; v.co.z *= 0.75 + 0.4 * f
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me


def bag(parent, loc, rot=(0, 0, 0), seed=0):
    rnd = random.Random(seed); o = bpy.data.objects.new('sandbag', bag_mesh()); bpy.context.scene.collection.objects.link(o)
    if not o.data.materials: o.data.materials.append(burlap())
    o.parent = parent; o.location = loc; o.rotation_euler = (rot[0] + rnd.uniform(-0.08, 0.08), rot[1] + rnd.uniform(-0.06, 0.06), rot[2] + rnd.uniform(-0.12, 0.12))
    o.scale = (rnd.uniform(0.92, 1.08), rnd.uniform(0.9, 1.1), rnd.uniform(0.9, 1.1)); o['no_ink'] = 1
    return o


def glacis_of(drive):
    return next((o for o in drive.children_recursive if o.name.startswith('glacis') and not o.name.startswith('glaciskit')), None)


def links(drive, t0=None, t1=None):
    """15 spare track links welded across the front plate (3 rows); with t0/t1 they appear one by one, welding sparks each"""
    g = glacis_of(drive)
    for o in [o for o in drive.children_recursive if o.name.startswith('glaciskit')]: o.hide_render = True
    dark = bpy.data.materials.get('track') or K.mat('track', (0.05, 0.05, 0.05), 0.6, 0.5)
    out = []
    for r, zz in enumerate((-0.32, -0.05, 0.22)):
        for c in range(5):
            b = K.box((0, 0, 0), (0.05, 0.3, 0.16), dark, bevel=0.012, name='tlink'); b.parent = g; b.location = (-0.045, -0.64 + 0.32 * c, zz)
            for k in range(2):
                p = K.box((0, 0, 0), (0.03, 0.05, 0.17), dark, name='tlink'); p.parent = b; p.location = (-0.02, -0.07 + 0.14 * k, 0)
            out.append(b)
    if t0 is not None:
        sc = bpy.context.scene
        for i, b in enumerate(out):
            ti = t0 + (t1 - t0) * i / (len(out) - 1)
            b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=max(1, F(ti) - 1)); b.scale = (1.15,) * 3; b.keyframe_insert('scale', frame=F(ti) + 1)
            b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=F(ti) + 3)
            sc.frame_set(F(ti)); wp = b.matrix_world.translation.copy()
            K.sparks(wp, (-1, 0, 0.6), ti, n=14, speed=2.2, spread=0.8, life=0.35, seed=i, size=0.012)
        sc.frame_set(1)
    return out


def bags(drive, t0=None, t1=None, seed=3):
    """sandbags: two layers over the front plate, a wall along both fenders, a row on the turret cheeks.
    With t0/t1 they slap on one by one (fly in from outside, squash on landing)."""
    g = glacis_of(drive); rnd = random.Random(seed); out = []
    for layer, x in enumerate((-0.15, -0.29)):                     # front plate (glacis-local: -x = out, z = up the slope)
        for zz in (-0.4, -0.18, 0.04, 0.26, 0.46):
            for yy in (-0.66, -0.22, 0.22, 0.66):
                out.append(bag(g, (x, yy + (0.11 if layer else 0), zz), (0, math.radians(90), math.radians(90)), seed=len(out)))
    for side in (-1, 1):                                           # fender walls
        for layer, z in enumerate((1.12, 1.27, 1.42)):
            for k in range(6):
                out.append(bag(drive, (-1.55 + 0.47 * k + (0.2 if layer % 2 else 0), side * 1.12, z), (0, 0, 0), seed=len(out)))
    for side in (-1, 1):                                           # turret cheeks
        for k in range(3):
            out.append(bag(drive, (-1.25 + 0.3 * k, side * 0.72, 1.62 + 0.13 * (k % 2)), (0, 0, math.radians(60 * side)), seed=len(out)))
    if t0 is not None:
        order = sorted(range(len(out)), key=lambda i: rnd.random())
        for k, i in enumerate(order):
            o = out[i]; ti = t0 + (t1 - t0) * k / (len(out) - 1); end = o.location.copy(); sc0 = o.scale.copy()
            up = Vector((-0.9, 0, 0.3)) if o.parent is g else Vector((0, 0, 1.6))
            o.location = end + up; o.scale = (0.001,) * 3; o.keyframe_insert('location', frame=max(1, F(ti) - 3)); o.keyframe_insert('scale', frame=max(1, F(ti) - 3))
            o.scale = sc0; o.keyframe_insert('scale', frame=max(1, F(ti) - 2))
            o.location = end; o.keyframe_insert('location', frame=F(ti))
            o.scale = (sc0.x * 1.12, sc0.y * 1.12, sc0.z * 0.7); o.keyframe_insert('scale', frame=F(ti) + 1)
            o.scale = sc0; o.keyframe_insert('scale', frame=F(ti) + 3)
    return out


def hedge_mat():
    m = bpy.data.materials.get('hedge')
    if m: return m
    m = K.mat('hedge', (0.12, 0.2, 0.06), 0.0, 0.85); nt = m.node_tree; N = nt.nodes; L = nt.links; b = N['Principled BSDF']
    tc = N.new('ShaderNodeTexCoord'); nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.0; nz.inputs['Detail'].default_value = 8
    L.new(tc.outputs['Object'], nz.inputs['Vector'])
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (0.05, 0.1, 0.03, 1); mx.inputs['B'].default_value = (0.25, 0.36, 0.1, 1)
    L.new(nz.outputs['Fac'], mx.inputs['Factor']); L.new(mx.outputs['Result'], b.inputs['Base Color'])
    nz2 = N.new('ShaderNodeTexNoise'); nz2.inputs['Scale'].default_value = 25.0; L.new(tc.outputs['Object'], nz2.inputs['Vector'])
    bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; L.new(nz2.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs['Normal'], b.inputs['Normal'])
    m['weathered'] = 1
    return m


def hedges(x0, x1, ys=(-6.0, 6.0), seed=2, gap=None):
    """bocage: lumpy green walls along both sides of the lane (+ a few trees)"""
    rnd = random.Random(seed); hm = hedge_mat(); tx = bpy.data.textures.get('leafy') or bpy.data.textures.new('leafy', 'CLOUDS'); tx.noise_scale = 0.5
    for y in ys:
        x = x0
        while x < x1:
            r = rnd.uniform(1.0, 1.6); z = S.h(x, y)
            if gap is not None and y < 0 and abs(x - gap) < 1.8: x += r * 1.5; continue     # a gap in the hedge where he kneels
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=r, location=(x, y + rnd.uniform(-0.4, 0.4), z + r * 0.6))
            o = bpy.context.object; o.name = 'hedge'; o.data.materials.append(hm); o.scale = (1.3, 1.0, 1.0); o['no_ink'] = 1
            for p in o.data.polygons: p.use_smooth = True
            md = o.modifiers.new('d', 'DISPLACE'); md.texture = tx; md.strength = 0.5 * r; md.texture_coords = 'OBJECT'
            if rnd.random() < 0.18:                                # a tree poking out of the hedge
                tr = K.cyl((x, y, z + 2.5), 0.18, 4.0, G.flat('bark', (0.2, 0.13, 0.08), 0.9), v=10, name='trunk')
                bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=2.2, location=(x, y, z + 5.2)); c = bpy.context.object; c.name = 'hedge'
                c.data.materials.append(hm); md = c.modifiers.new('d', 'DISPLACE'); md.texture = tx; md.strength = 0.9; md.texture_coords = 'OBJECT'
                for p in c.data.polygons: p.use_smooth = True
            x += r * 1.5


def soldier(loc, face, dur, seed=11):
    """German infantryman hiding in the hedge with a Panzerfaust on his shoulder (field-grey, coal-scuttle helmet)"""
    root = K.empty(loc, name='soldier')
    piv, head = G.person(root, (0, 0, 0), face=face, dur=dur, shake=0.15, arms='sight', seed=seed)
    fg = G.flat('fieldgrey', (0.25, 0.27, 0.24), 0.8); hg = G.flat('helmgrey', (0.2, 0.22, 0.2), 0.6)
    for o in piv.children_recursive:
        for sl in getattr(o, 'material_slots', []):
            n = sl.material.name.split('.')[0] if sl.material else ''
            if n in ('suit', 'pocket', 'belt'): sl.material = fg
            elif n == 'helmet': sl.material = hg
    pf = K.empty((0, 0, 0), name='pfpiv'); pf.parent = piv; pf.location = (-0.05, 0.16, 0.66)
    tm = G.flat('pftube', (0.25, 0.28, 0.16), 0.7); wm = G.flat('pfhead', (0.16, 0.18, 0.12), 0.6)
    t = K.cyl((0, 0, 0), 0.03, 1.0, tm, rot=(0, math.radians(90), 0), v=12, name='pftube'); t.parent = pf; t.location = (0.05, 0, 0)
    w = K.sphere((0, 0, 0), 0.075, wm, name='pfhead'); w.parent = pf; w.location = (-0.5, 0, 0); w.scale = (1.5, 1, 1)
    sight = K.box((0, 0, 0), (0.02, 0.06, 0.07), tm, name='pftube'); sight.parent = pf; sight.location = (-0.2, 0, 0.06)
    return root, piv, head, pf, w


def warhead():
    wm = bpy.data.materials.get('pfhead') or G.flat('pfhead', (0.16, 0.18, 0.12), 0.6)
    w = K.sphere((0, 0, 0), 0.075, wm, name='pfhead2'); w.scale = (1.5, 1, 1); w.rotation_mode = 'QUATERNION'
    tail = K.cyl((0, 0, 0), 0.02, 0.45, wm, rot=(0, math.radians(90), 0), v=8, name='pfhead2'); tail.parent = w; tail.location = (0.22 / 1.5, 0, 0)
    return w


def fly(w, p0, p1, t0, t1, trail=True, seed=4):
    """warhead flies p0 -> p1 (world), slight arc, smoke trail puffs"""
    d = (p1 - p0).normalized(); w.rotation_quaternion = Vector((-1, 0, 0)).rotation_difference(d)
    w.hide_render = True; w.keyframe_insert('hide_render', frame=max(1, F(t0) - 1)); w.hide_render = False; w.keyframe_insert('hide_render', frame=F(t0))
    w.hide_render = True; w.keyframe_insert('hide_render', frame=F(t1) + 1)
    rnd = random.Random(seed); sm = G.flat('puffgrey', (0.62, 0.6, 0.56), 1.0)
    n = max(2, F(t1) - F(t0))
    for k in range(n + 1):
        u = k / n; p = p0.lerp(p1, u) + Vector((0, 0, 0.6 * math.sin(math.pi * u)))
        w.location = p; w.keyframe_insert('location', frame=F(t0) + k)
        if trail and k % 1 == 0:
            s = K.sphere(p, 0.18, sm, name='puff'); s['no_ink'] = 1; ts = t0 + (t1 - t0) * u
            for t, sc in ((ts - 0.02, 0.001), (ts + 0.03, 0.5), (ts + 1.5, 1.6 + rnd.random())):
                s.scale = (sc,) * 3; s.location = p + Vector((0, 0, 0.5 * (t - ts))); s.keyframe_insert('scale', frame=max(1, F(t))); s.keyframe_insert('location', frame=max(1, F(t)))


def backblast(pf, t, seed=5):
    """flash + grey dust cloud out of the back of the tube when he fires"""
    sc = bpy.context.scene; sc.frame_set(F(t)); m = pf.matrix_world; back = m @ Vector((0.6, 0, 0)); bd = (m.to_3x3() @ Vector((1, 0, 0))).normalized()
    fl = K.sphere(back, 0.35, K.glow('bbflash', (1.0, 0.55, 0.15), 6.0), name='flash'); fl['no_ink'] = 1
    for fr, s in ((F(t) - 1, 0.001), (F(t), 1.0), (F(t) + 2, 1.4), (F(t) + 4, 0.001)): fl.scale = (s,) * 3; fl.keyframe_insert('scale', frame=fr)
    rnd = random.Random(seed); dm = G.flat('dustbb', (0.6, 0.55, 0.45), 1.0)
    for j in range(9):
        p = back + bd * (0.3 + 0.35 * j) + Vector((rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), rnd.uniform(0, .3)))
        s = K.sphere(p, 0.35, dm, name='dust'); s['no_ink'] = 1
        for tt, scl, a in ((t - 0.02, 0.001, 0), (t + 0.06, 0.7, 0.1), (t + 1.6, 1.9 + 0.1 * j, 1.0)):
            s.scale = (scl,) * 3; s.location = p + bd * a + Vector((0, 0, 0.6 * a)); s.keyframe_insert('scale', frame=max(1, F(tt))); s.keyframe_insert('location', frame=max(1, F(tt)))
    sc.frame_set(1)


def jet(parent, p_local, t, depth=1.2, col=(1.0, 0.75, 0.35)):
    """shaped-charge jet: a white-hot spike punching inward (tank-local), then gone"""
    m = K.glow('jet', col, 30.0)
    j = K.cyl((0, 0, 0), 0.03, 1.0, m, rot=(math.radians(90), 0, 0), v=10, name='jetspike'); j.parent = parent; j['no_ink'] = 1
    for fr, L in ((F(t) - 1, 0.001), (F(t), depth * 0.6), (F(t) + 2, depth), (F(t) + 5, 0.001)):
        w_ = 1.0 if L > 0.01 else 0.001; j.scale = (w_, w_, L); j.location = Vector(p_local) + Vector((0, L / 2, 0)); j.keyframe_insert('scale', frame=fr); j.keyframe_insert('location', frame=fr)


def sand_burst(pos, t, n=12, seed=6, big=1.0):
    rnd = random.Random(seed); dm = G.flat('sandpuff', (0.66, 0.56, 0.4), 1.0)
    for j in range(n):
        v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1.6, -0.2), rnd.uniform(0.2, 1.4)))
        s = K.sphere(pos, 0.3 * big, dm, name='dust'); s['no_ink'] = 1
        for tt, sc, a in ((t - 0.02, 0.001, 0), (t + 0.05, 0.6 * big, 0.15), (t + 1.4, 1.6 * big, 1.0)):
            s.scale = (sc,) * 3; s.location = pos + v * a * 1.4 * big; s.keyframe_insert('scale', frame=max(1, F(tt))); s.keyframe_insert('location', frame=max(1, F(tt)))


def rig(dur, x0, stopped=False, sandbags=False, tlinks=False, crew=False, xray=False):
    if stopped: os.environ['STAB_DUST'] = '0'
    drive, gun, mz = G.base(dur, x0); os.environ['STAB_DUST'] = '1'
    if stopped: Wt.freeze(drive, gun, x0)
    if xray: G.xray_hull(drive)
    cr = G.crew_all(drive, dur) if crew else None
    if tlinks: links(drive)
    if sandbags: bags(drive)
    return drive, gun, cr


def hide_enemy():
    for o in bpy.data.objects:
        if o.name.startswith('enemy'):
            o.hide_render = True
            for c in o.children_recursive: c.hide_render = True


# ------------------------------------------------------------------ shots
# 0 "Why did tank crews cover their tanks in sandbags?"  - sandbagged Sherman, a crewman slaps one more bag on
def s0(dur):
    x0 = -40.0; drive, gun, _ = rig(dur, x0, stopped=True, sandbags=True, tlinks=True); hide_enemy(); G.stylize()
    W = Wt.P(x0, True)
    piv, head = G.person(drive, (0.6, 0.55, 1.42), face=math.radians(160), dur=dur, shake=0.4, arms='sight', seed=4)
    b = bag(piv, (-0.45, 0.0, 0.62), seed=99)
    piv.keyframe_insert('rotation_euler', frame=1); piv.rotation_euler = (0, 0, math.radians(200)); piv.keyframe_insert('rotation_euler', frame=F(dur * 0.55))
    b.keyframe_insert('location', frame=F(dur * 0.45)); b.location = (-0.75, 0.0, 0.3); b.keyframe_insert('location', frame=F(dur * 0.6))
    A_ = lambda u, t: (W(t, (-6.5 + 1.6 * u, -4.8 + 1.4 * u, 2.6 - 0.3 * u)), W(t, (-0.6, 0.0, 1.2)))
    multi_cam([(0, dur, A_, 28, 0.008)], dur)


# 1 "In late 1944, a new danger hid in every hedge."  - Sherman rolls down a hedge-lined lane, a helmet in the hedge (bracketed)
SOLDIER = Vector((-48.0, -4.6, 0.0))


def s1(dur):
    x0 = -20.0; drive, gun, _ = G.base(dur, x0); hide_enemy(); hedges(-80, 10, gap=SOLDIER.x); T = G.TT(x0)
    sp = Vector((SOLDIER.x, SOLDIER.y, S.h(SOLDIER.x, SOLDIER.y) + 0.35)); soldier(sp, math.radians(-90), dur); G.stylize()
    K.TRACK.append(lambda: sp + Vector((0, 0, 1.0)))
    keycam(G.cam(30), lambda t: (T(t) + Vector((8.0 - 1.2 * t, 2.6, 3.0)), T(t).lerp(sp, min(0.85, 0.25 + 0.25 * t))), dur)


# 2 "One soldier. One tube. One shot."  - close on him in the hedge: he lifts the tube, aims (motion on each word)
def s2(dur):
    G.world(); G.ground(); hedges(-60, -36, gap=SOLDIER.x); sp = Vector((SOLDIER.x, SOLDIER.y, S.h(SOLDIER.x, SOLDIER.y) + 0.35))
    root, piv, head, pf, w = soldier(sp, math.radians(-90), dur); G.stylize()
    ts = [K.wl('soldier', 0.3), K.wl('tube', 0.9), K.wl('shot', 1.5)]
    pf.rotation_euler = (0, math.radians(35), 0); pf.keyframe_insert('rotation_euler', frame=1); pf.keyframe_insert('rotation_euler', frame=F(ts[1] - 0.2))
    pf.rotation_euler = (0, math.radians(-4), 0); pf.keyframe_insert('rotation_euler', frame=F(ts[1] + 0.25))
    head.keyframe_insert('rotation_euler', frame=F(ts[2] - 0.3)); head.rotation_euler.y += 0.25; head.keyframe_insert('rotation_euler', frame=F(ts[2]))
    c = sp + Vector((0, 0, 0.9))
    segs = [(0, ts[1] - 0.1, lambda u, t: (c + Vector((-2.6 + 0.4 * u, 2.8 - 0.3 * u, 0.5)), c), 35, 0.006),
            (ts[1] - 0.1, ts[2] - 0.1, lambda u, t: (c + Vector((1.6 - 0.2 * u, 1.2, 0.35)), c + Vector((-0.4, 0, 0.1))), 45, 0.008),
            (ts[2] - 0.1, dur, lambda u, t: (c + Vector((-0.5 + 0.2 * u, 2.4 - 0.5 * u, 0.12)), c + Vector((-0.1, 0, 0.05))), 32, 0.01)]
    multi_cam(segs, dur)


# 3 "It could punch through 200 millimetres of steel."  - he fires: backblast, warhead streaks toward the tank (camera chases)
def s3(dur):
    x0 = -46.0; drive, gun, _ = G.base(dur, x0); hide_enemy(); hedges(-70, -30, gap=SOLDIER.x)
    sp = Vector((SOLDIER.x, SOLDIER.y, S.h(SOLDIER.x, SOLDIER.y) + 0.35)); root, piv, head, pf, w0 = soldier(sp, math.radians(-90), dur); G.stylize()
    tf = 0.25; th = min(dur - 0.4, 1.2); sc = bpy.context.scene; sc.frame_set(F(tf)); p0 = w0.matrix_world.translation.copy()
    p1 = Wt.P(x0)(th, (-0.6, -0.95, 1.0)); w0.hide_render = False; w0.keyframe_insert('hide_render', frame=F(tf)); w0.hide_render = True; w0.keyframe_insert('hide_render', frame=F(tf) + 1)
    backblast(pf, tf); w = warhead(); fly(w, p0, p1, tf, th)
    Wt.impact(lambda t: Wt.P(x0)(t, (-0.6, -0.95, 1.0)), th, inward=(0, 1, 0.2))
    if MOT():
        from story4 import motion as M; M.rock(drive, 'rotation_euler', 0, th, 0.05)
    sc.frame_set(1)
    A_ = lambda u, t: (p0.lerp(p1, min(1.0, u * 1.1)) + Vector((2.0, 2.2 + 0.6 * u, 1.4)), p0.lerp(p1, min(1.0, u * 1.25 + 0.15)))
    multi_cam([(0, dur, A_, 30, 0.012)], dur, jolts=[(th, 0.25)])


# 4 "A Sherman's side was only 38."  - the hull side close: thin plate (cut-away slab shows its thickness)
def s4(dur):
    x0 = -60.0; drive, gun, _ = rig(dur, x0, stopped=True); hide_enemy(); hedges(-80, -40, ys=(6.0,))
    plate = G.flat('plate', (0.45, 0.47, 0.42), 0.4)
    slab = K.box((0, 0, 0), (0.6, 0.038 * 3, 0.5), plate, bevel=0.005, name='slab'); slab.parent = drive; slab.location = (-0.6, -1.6, 1.1)
    edge = K.box((0, 0, 0), (0.62, 0.006, 0.52), K.glow('slabedge', (1.0, 0.3, 0.1), 4.0), name='slabedge'); edge.parent = slab; edge.location = (0, 0, 0); edge.scale = (1.0, 22.0, 1.0); wf = edge.modifiers.new('wf', 'WIREFRAME'); wf.thickness = 0.012
    tw = K.wl('38', dur * 0.6)
    slab.scale = (0.001,) * 3; slab.keyframe_insert('scale', frame=max(1, F(tw - 0.4))); slab.scale = (1, 1, 1); slab.keyframe_insert('scale', frame=F(tw))
    G.stylize(); W = Wt.P(x0, True)
    A_ = lambda u, t: (W(t, (-0.1 - 0.6 * u, -4.2 + 0.7 * u, 1.5)), W(t, (-0.6, -1.0, 1.0)))
    multi_cam([(0, dur, A_, 32, 0.006)], dur)


# 5 "A jet of hot metal sprays inside."  - x-ray: the warhead hits the side, a white-hot jet stabs in past the crew
HIT_SIDE = Vector((-0.6, -0.93, 1.05))


def s5(dur):
    x0 = -80.0; drive, gun, cr = rig(dur, x0, crew=True, xray=True); hide_enemy(); th = K.wl('jet', 0.3) + 0.15
    W = Wt.P(x0); Wt.impact(lambda t: W(t, tuple(HIT_SIDE)), th); jet(drive, HIT_SIDE, th, depth=1.5)
    K.sparks(W(th, tuple(HIT_SIDE + Vector((0, 0.3, 0)))), (0, 1, 0.1), th, n=60, speed=4.0, spread=0.5, life=0.5, size=0.02)
    if MOT():
        from story4 import motion as M
        M.rock(drive, 'rotation_euler', 0, th, 0.06)
        for k, o in enumerate(cr[:3]): M.rock(o, 'rotation_euler', 0, th + 0.03 * k, 0.25, freq=1.6, damp=2.6)
        M.spall(drive, HIT_SIDE + Vector((0, 0.1, 0)), th, inward=(0, 1, 0.25), n=18)
    G.stylize()
    Wt.side_x(dur, x0, False, [(0, dur, L3((-1.6, -3.6, 3.0), (-1.3, -3.2, 2.8)), L3((-0.8, -0.2, 1.2), (-0.8, -0.2, 1.2)), 24, 0.012)])


# 6 "Tank losses to these weapons more than tripled in two months."  - the tank column: more and more burn
def s6(dur):
    t0 = K.wl('tripled', 0.8) - 0.2; Wt.fleet(dur, [6, 1, 9, 3], t0, min(dur - 0.3, t0 + 1.3))


# 7 "So crews got creative."  - stopped tank, crew climbs out onto the hull with tools
def s7(dur):
    x0 = -100.0; drive, gun, _ = rig(dur, x0, stopped=True); hide_enemy(); G.stylize(); W = Wt.P(x0, True)
    for k in range(2):
        piv, head = G.person(drive, (-0.1, 0.35, 1.2), face=math.radians(180), dur=dur, shake=0.3, seed=7 + k)
        a = 0.1 + 0.45 * k; b = a + 0.5; c = b + 0.4
        for t, loc in ((0, (-0.1, 0.35, 1.0)), (a, (-0.1, 0.35, 1.0)), (b, (-0.1, 0.35, 2.0)), (c, (-1.4 - 0.4 * k, 0.4 - 0.8 * k, 1.85))):
            piv.location = loc; piv.keyframe_insert('location', frame=F(t))
    A_ = lambda u, t: (W(t, (-5.5 + 0.8 * u, 3.5 - 0.6 * u, 3.4)), W(t, (-0.6, 0.0, 1.6)))
    multi_cam([(0, dur, A_, 28, 0.008)], dur)


# 8 "First, spare track links, welded to the front."  - links appear across the front plate, welding sparks each
def s8(dur):
    x0 = -120.0; drive, gun, _ = rig(dur, x0, stopped=True); hide_enemy()
    t0 = K.wl('spare', 0.3); links(drive, t0, min(dur - 0.25, t0 + 1.6)); G.stylize(); W = Wt.P(x0, True)
    piv, head = G.person(drive, (-2.0, 0.85, 1.25), face=math.radians(-120), dur=dur, shake=0.5, arms='sight', seed=12)
    A_ = lambda u, t: (W(t, (-5.6 + 0.6 * u, -2.2 + 1.2 * u, 1.9)), W(t, (-2.4, 0.0, 1.05)))
    multi_cam([(0, dur, A_, 30, 0.008)], dur)


# 9 "Then sandbags. Up to 170 of them."  - bags slap on everywhere, fast
def s9(dur):
    x0 = -140.0; drive, gun, _ = rig(dur, x0, stopped=True, tlinks=True); hide_enemy()
    t0 = max(0.1, K.wl('sandbags', 0.3) - 0.1); bags(drive, t0, dur - 0.3); G.stylize(); W = Wt.P(x0, True)
    A_ = lambda u, t: (W(t, (-6.2 + 1.0 * u, -4.0 + 0.5 * u, 3.2 + 0.6 * u)), W(t, (-0.6, 0.0, 1.2)))
    multi_cam([(0, dur, A_, 26, 0.008)], dur)


# 10 "The warhead now explodes in the sand, not on the steel."  - x-ray slow-mo: hits the bags, sand bursts, jet stops short
HIT_BAG = Vector((-0.6, -1.25, 1.3))


def s10(dur):
    x0 = -160.0; drive, gun, cr = rig(dur, x0, stopped=True, sandbags=True, tlinks=True, crew=True, xray=True); hide_enemy()
    th = K.wl('explodes', 0.6) + 0.1; W = Wt.P(x0, True)
    w = warhead(); fly(w, W(0, tuple(HIT_BAG + Vector((0, -6.0, 0.4)))), W(0, tuple(HIT_BAG)), th - 0.5, th, trail=False)
    Wt.impact(lambda t: W(t, tuple(HIT_BAG)), th, inward=(0, -1, 0.4)); sand_burst(W(0, tuple(HIT_BAG)), th, n=10, big=0.6)
    jet(drive, HIT_BAG, th, depth=0.28, col=(1.0, 0.5, 0.15))
    if MOT():
        from story4 import motion as M; M.rock(drive, 'rotation_euler', 0, th, 0.03)
    G.stylize()
    Wt.side_x(dur, x0, True, [(0, dur, L3((-0.2, -4.6, 2.4), (-0.4, -4.0, 2.2)), L3((-0.6, -0.9, 1.2), (-0.6, -0.9, 1.2)), 26, 0.006)])
    bpy.context.scene.render.motion_blur_shutter = 0.08


# 11 "Same hedge. Same shot."  - wide: he fires again, sand bursts off the bags, the tank keeps rolling
def s11(dur):
    x0 = -44.0; drive, gun, _ = G.base(dur, x0); bags(drive); links(drive); hide_enemy(); hedges(-70, -30, gap=SOLDIER.x, ys=(-6.0,))
    sp = Vector((SOLDIER.x, SOLDIER.y, S.h(SOLDIER.x, SOLDIER.y) + 0.35)); root, piv, head, pf, w0 = soldier(sp, math.radians(-90), dur); G.stylize()
    tf = K.wl('shot', dur * 0.55) - 0.1; th = tf + 0.35; sc = bpy.context.scene; sc.frame_set(F(tf)); p0 = w0.matrix_world.translation.copy()
    hp = (-0.6, -1.25, 1.3); p1 = Wt.P(x0)(th, hp); sc.frame_set(1)
    w0.keyframe_insert('hide_render', frame=F(tf)); w0.hide_render = True; w0.keyframe_insert('hide_render', frame=F(tf) + 1)
    backblast(pf, tf); w = warhead(); fly(w, p0, p1, tf, th); sand_burst(p1, th, n=16, big=1.2)
    Wt.impact(lambda t: Wt.P(x0)(t, hp), th, inward=(0, -1, 0.4))
    T = G.TT(x0)
    keycam(G.cam(26), lambda t: (Vector((SOLDIER.x + 6.0, 5.5, 3.2)), T(t).lerp(sp, 0.45) + Vector((0, 0, 0.9))), dur)


# 12 "It didn't always work, but one unit said the bags saved at least eight tanks."  - sandbagged tanks roll past, one by one
def s12(dur):
    G.world(); G.ground(); hide_enemy(); base_x = -60.0
    for k in range(5):
        x0 = base_x + 14.0 * k
        before = set(bpy.data.objects); d, g_, _ = S.tank_rig(dur, x0=x0, stab=False)
        bags(d, seed=k); links(d)
    G.stylize()
    T = lambda t: Vector((S.tank_x(t, base_x + 28), 0, S.pose(t, base_x + 28)[0]))
    keycam(G.cam(30), lambda t: (Vector((base_x - 4 - 2.0 * t, -8.0, 2.6)), Vector((base_x + 10 - 4 * t, 0.0, 1.3))), dur)


# 13 "But all that sand weighed about three tons."  - low side view: the hull sinks on its springs, wheels squash
def s13(dur):
    x0 = -180.0; drive, gun, _ = rig(dur, x0, stopped=True, tlinks=True); hide_enemy()
    bs = bags(drive); tw = K.wl('three', dur * 0.5)
    for o in bs: o.hide_render = False
    drive.keyframe_insert('location', frame=F(tw - 0.15))
    z0 = drive.location.z; drive.location.z = z0 - 0.12; drive.keyframe_insert('location', frame=F(tw + 0.25))
    if MOT():
        from story4 import motion as M; M.rock(drive, 'location', 2, tw + 0.25, 0.03, freq=2.0, damp=3.5)
    G.stylize(); W = Wt.P(x0, True)
    A_ = lambda u, t: (W(t, (0.2 - 0.6 * u, -5.5 + 0.4 * u, 0.5)), W(t, (-0.2, 0.0, 0.7)))
    multi_cam([(0, dur, A_, 26, 0.005)], dur)


# 14 "General Patton hated it. It wore out engines."  - engine deck smoking, a crewman looks back at it
def s14(dur):
    x0 = -200.0; drive, gun, _ = rig(dur, x0, stopped=True, sandbags=True, tlinks=True); hide_enemy()
    W = Wt.P(x0, True); te = K.wl('engines', dur * 0.6)
    sm = G.flat('enginesmoke', (0.3, 0.3, 0.3), 1.0)
    for j in range(14):
        tt = 0.1 + j * 0.16; p = W(0, (1.6 + 0.25 * (j % 4), 0.3 * ((j % 3) - 1), 1.45))
        s = K.sphere(p, 0.3, sm, name='smk'); s['no_ink'] = 1
        for t, sc_, dz in ((tt, 0.001, 0), (tt + 0.05, 0.4, 0), (tt + 2.0, 1.3, 2.6)):
            s.scale = (sc_,) * 3; s.location = p + Vector((0.6 * dz, 0, dz)); s.keyframe_insert('scale', frame=F(t)); s.keyframe_insert('location', frame=F(t))
    piv, head = G.person(drive, (-0.1, 0.35, 1.55), face=0.0, dur=dur, shake=0.3, seed=21)
    head.keyframe_insert('rotation_euler', frame=F(max(0.1, te - 0.6))); head.rotation_euler.z += 0.8; head.keyframe_insert('rotation_euler', frame=F(te - 0.2))
    G.stylize()
    A_ = lambda u, t: (W(t, (5.5 - 0.6 * u, -3.8 + 0.4 * u, 3.4)), W(t, (1.0, 0.0, 1.6)))
    multi_cam([(0, dur, A_, 28, 0.008)], dur)


# 15 "Still, many crews kept piling it on. Sand was better than nothing."  - drone rises over the sandbagged tank rolling on
def s15(dur):
    x0 = -220.0; drive, gun, _ = G.base(dur, x0); bags(drive); links(drive); hide_enemy(); hedges(-260, -200, ys=(7.0,)); G.stylize(); T = G.TT(x0)
    B_ = lambda u, t: ((T(t).x - 6 - 4 * u, -6 - 6 * u, T(t).z + 2.5 + 9 * u), (T(t).x - 0.5, 0, T(t).z + 1.0))
    multi_cam([(0, dur, B_, 26, 0.008)], dur)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15]
