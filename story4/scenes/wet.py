"""Military Tech Explained: Why Did Tank Crews Keep Their Shells in Water?  (WW2 Sherman 'wet stowage', edited reel)
Same accepted low-poly look and edit system as gunner2 (story3/reels/first3.json 'wet'). Story: 1944, about a hundred
shells stacked high round the crew -> one hit and the shells catch fire (60-80 % of penetrated early Shermans burned,
Tank Museum) -> engineers move the shells to the floor inside liquid-filled racks -> same hit, the water pours over the
shells -> about 15 % burned -> the crew climbs out alive.  Every shot is synced to its words via K.wl / wtimes."""
import bpy, math, os, random, re
from mathutils import Vector
from story4 import kit as K
from story4.scenes import stab as S
from story4.scenes import gunner as G
from story4.scenes.sub import multi_cam
from story4.scenes.gunner2 import keycam, smooth, track_enemy, E, EC, N

F = lambda t: 1 + int(round(t * K.FPS))
DRY = [(0.35 + 0.25 * i, sd * 0.62, z) for sd in (-1, 1) for i in range(7) for z in (1.0, 1.12, 1.24)]       # 42 shells, high on the walls
WET = [(0.3 + 0.22 * i, y, 0.72) for i in range(7) for y in (-0.4, -0.24, -0.08, 0.08, 0.24, 0.4)]           # 42 slots in the floor box
HIT_DRY = Vector((1.0, -0.93, 1.12)); HIT_WET = Vector((1.0, -0.93, 0.8))


def wtimes(word):
    """every start time (s into the beat) of a word, e.g. both 'next' in 'Then the next. Then the next.'"""
    st = K.BEAT.get('start', 0.0); k = re.sub(r"[^a-z0-9']", '', word.lower())
    return [round(s - st, 3) for w, s, e in K.BEAT.get('words', []) if re.sub(r"[^a-z0-9']", '', w.lower()) == k]


# ------------------------------------------------------------------ props
def shell(parent, loc, along_y=0, m=None, name='shell'):
    """one round: brass case + grey nose. along_y: +1/-1 lying across the hull (nose inward), 0 standing up"""
    piv = K.empty(loc, name='shellpiv'); piv.parent = parent
    m = m or G.flat('brass', (0.85, 0.6, 0.18), 0.4); nose = bpy.data.materials.get('shellnose') or G.flat('shellnose', (0.3, 0.32, 0.3), 0.5)
    b = K.cyl((0, 0, -0.04), 0.045, 0.42, m, v=20, name='shell'); b.parent = piv; b['no_ink'] = 1
    n = K.cone((0, 0, 0.25), 0.045, 0.0, 0.17, nose, v=20, name='shell'); n.parent = piv; n['no_ink'] = 1
    piv.rotation_euler = (math.radians(90) * along_y, 0, 0) if along_y else (0, 0, 0)
    return piv


def racks(drive, mode='dry', own=False):
    """mode dry: 42 shells high on both walls; wet: shells standing in the floor box, water up; none: just the shells list.
    own=True: every shell gets its own material (so it can glow on its own). returns (pivots, mats, water)"""
    piv, mats = [], []
    for i in range(42):
        m = K.mat(f'brass{i}', (0.85, 0.6, 0.18), 0.0, 0.4, emit=(1.0, 0.25, 0.03), es=0.0) if own else None
        if mode in ('wet', 'wetlow'): p = shell(drive, WET[i], 0, m)
        else: p = shell(drive, DRY[i], 1 if DRY[i][1] < 0 else -1, m)
        piv.append(p); mats.append(m)
    steel = G.flat('rackframe', (0.18, 0.19, 0.17), 0.6)
    for sd in ((-1, 1) if mode not in ('wet', 'wetlow') else ()):       # shelves under the wall racks
        for z in (0.95, 1.07, 1.19):
            b = K.box((1.1, sd * 0.62, z), (1.85, 0.6, 0.015), steel, name='shelf'); b.parent = drive; b['no_ink'] = 1
    water = None
    if mode in ('wet', 'wetlow'):
        water = water_box(drive)
        if mode == 'wetlow': water.scale = (1, 1, 0.001)
    return piv, mats, water


def water_mat():
    m = bpy.data.materials.get('water')
    if m: return m
    m = bpy.data.materials.new('water'); m.use_nodes = True; nt = m.node_tree; out = nt.nodes['Material Output']; nt.nodes.remove(nt.nodes['Principled BSDF'])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.2, 0.55, 1.0, 1)
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.02, 0.3, 1.0, 1); em.inputs['Strength'].default_value = 2.5
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.6
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lw.outputs['Facing'], mx.inputs[0])
    nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m


def water_box(drive):
    """the liquid-filled rack on the floor: glowing blue box, grows from its bottom (origin at the floor)"""
    piv = K.empty((0.96, 0.0, 0.5), name='waterpiv'); piv.parent = drive
    w = K.box((0, 0, 0.24), (1.65, 1.0, 0.48), water_mat(), name='water'); w.parent = piv; w['no_ink'] = 1
    rim = G.flat('jacket', (0.2, 0.24, 0.22), 0.5)
    for dx, dy, sx, sy in ((0, 0.51, 1.67, 0.03), (0, -0.51, 1.67, 0.03), (0.835, 0, 0.03, 1.05), (-0.835, 0, 0.03, 1.05)):
        r = K.box((dx, dy, 0.49), (sx, sy, 0.03), rim, name='jacket'); r.parent = piv; r['no_ink'] = 1
    return piv


def bubbles(drive, dur, t0=0.0, n=22, seed=4):
    """little bubbles rising inside the water (motion in still shots)"""
    rnd = random.Random(seed); m = K.glow('bub', (0.75, 0.95, 1.0), 3.0)
    for j in range(n):
        x, y = rnd.uniform(0.2, 1.7), rnd.uniform(-0.45, 0.45); b = K.sphere((x, y, 0.52), rnd.uniform(0.012, 0.025), m, name='bubble'); b.parent = drive
        b['no_ink'] = 1; tb = t0 + rnd.uniform(0, 1.2)
        while tb < dur:
            b.location = (x, y, 0.52); b.keyframe_insert('location', frame=F(tb))
            b.location = (x + rnd.uniform(-0.03, 0.03), y, 0.96); b.keyframe_insert('location', frame=F(tb + 1.1))
            tb += 1.15
        for fc in K.fcurves(b):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


def freeze(drive, gun, x0):
    """a tank that has stopped (hit): no driving, gun level"""
    drive.animation_data_clear(); gun.animation_data_clear(); z, p = S.pose(0, x0)
    drive.location = (S.tank_x(0, x0), 0, z); drive.rotation_euler = (0, p, 0); gun.location = S.GUN_PIVOT


def tank(dur, x0, stopped=False, xray=True, crew=True, light=True, mode='dry', own=False, sweat=False, talk=()):
    if stopped: os.environ['STAB_DUST'] = '0'
    drive, gun, mz = G.base(dur, x0); os.environ['STAB_DUST'] = '1'
    if stopped: freeze(drive, gun, x0)
    if light: G.battle_light(drive)
    if xray: G.xray_hull(drive)
    cr = G.crew_all(drive, dur, sweat=sweat, talk_gun=talk) if crew else None
    R = racks(drive, mode, own)
    return drive, gun, R, cr


def P(x0, stopped=False):
    """tank-space point -> world at time t"""
    return (lambda t, p: S.hullpt(0.0, x0, p)) if stopped else (lambda t, p: S.hullpt(t, x0, p))


def fire_mat(): return bpy.data.materials.get('fire2') or G.flat('fire2', (1, 0.3, 0.05), 0.5, emit=(1.0, 0.22, 0.02), es=1.6)


def flames(parent, locs, times, dur, size=0.16, seed=6):
    """small flame cones flickering at tank-space points, each starting at its time"""
    rnd = random.Random(seed); fm = fire_mat()
    for p, t0 in zip(locs, times):
        c = K.cone(Vector(p) + Vector((0, 0, 0.06)), size, 0.0, size * 2.6, fm, v=5, name='fire'); c.parent = parent; c['no_ink'] = 1
        c.scale = (0.001,) * 3; c.keyframe_insert('scale', frame=max(1, F(t0) - 1))
        t = t0
        while t < dur + 0.1:
            v = 0.6 + 0.6 * rnd.random() * min(1.0, (t - t0) / 0.6 + 0.3); c.scale = (v, v, v * (1.1 + 0.7 * rnd.random()))
            c.keyframe_insert('scale', frame=F(t)); t += 0.09


def flicker_light(parent, loc, t0, dur, e=60.0, col=(1.0, 0.45, 0.1), grow=1.0, seed=2):
    rnd = random.Random(seed); L = bpy.data.lights.new('firelight', 'POINT'); L.color = col; L.shadow_soft_size = 0.2
    o = bpy.data.objects.new('firelight', L); bpy.context.scene.collection.objects.link(o); o.parent = parent; o.location = loc
    L.energy = 0; L.keyframe_insert('energy', frame=max(1, F(t0) - 1)); t = t0
    while t < dur + 0.1:
        L.energy = e * (0.6 + 0.4 * rnd.random()) * min(1.0, 0.3 + (t - t0) * grow); L.keyframe_insert('energy', frame=F(t)); t += 0.07
    return o


def burn_at(pos, t0, dur, n=6, every=0.2, seed=4, big=1.0):
    """low-poly fire + rising black smoke on a hit tank at pos (world)"""
    rnd = random.Random(seed); fm = fire_mat(); sm = bpy.data.materials.get('smk') or G.flat('smk', (0.05, 0.05, 0.05), 1.0)
    for j in range(n):
        c = K.cone(pos + Vector((rnd.uniform(-1.3, 1.3), rnd.uniform(-0.7, 0.7), 0)), 0.5 * big, 0.0, 1.6 * big, fm, v=5, name='fire'); c['no_ink'] = 1
        c.scale = (0.001,) * 3; c.keyframe_insert('scale', frame=max(1, F(t0)))
        t = t0 + 0.08
        while t < dur + 0.1:
            v = 0.7 + 0.5 * rnd.random(); c.scale = (v, v, v * (1.2 + 0.6 * rnd.random())); c.keyframe_insert('scale', frame=F(t)); t += 0.12
    t = t0 + 0.15
    while t < dur:
        p = K.sphere(pos, 0.8 * big, sm, name='smk'); x, y = rnd.uniform(-1, 1), rnd.uniform(-1, 1)
        for age, sc in ((0, 0.001), (0.05, 0.6), (2.5, 2.6)):
            p.scale = (sc * big,) * 3; p.location = pos + Vector((x + age * 1.4, y, 0.5 + age * 3.0) ) * 1.0
            p.keyframe_insert('scale', frame=F(t + age)); p.keyframe_insert('location', frame=F(t + age))
        if t > 0: p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(t) - 1))
        t += every


def tracer_in(pt_fn, th, t_fly=0.18):
    """enemy round streaking in from the left side (-y) and stopping at the hit point pt_fn(t) (world) at th"""
    tm = bpy.data.materials.get('tracer') or K.mat('tracer', (1.0, 0.8, 0.4), 0.0, 0.3, emit=(1.0, 0.7, 0.3), es=40.0)
    s = K.cyl((0, 0, 0), 0.07, 2.2, tm, rot=(math.radians(90), 0, 0), name='tracer'); s['no_ink'] = 1
    for f in range(F(th - t_fly) - 1, F(th) + 2):
        t = (f - 1) / K.FPS; p = pt_fn(t); u = max(0.0, (th - t) / t_fly)
        s.location = p + Vector((0, -1.1 - 40.0 * u, 0.6 * u)); s.scale = (1, 1, 1) if F(th - t_fly) <= f <= F(th) else (0.001,) * 3
        s.keyframe_insert('location', frame=max(1, f)); s.keyframe_insert('scale', frame=max(1, f))
    for fc in K.fcurves(s):
        for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT' if fc.data_path == 'scale' else 'LINEAR'


def impact(pt_fn, th, inward=(0, 1, 0.2)):
    p = pt_fn(th); K.sparks(p, inward, th, n=45, speed=3.5, spread=0.6, life=0.5, size=0.02)
    fl = K.sphere(p, 0.22, K.glow('hitflash', (1.0, 0.55, 0.15), 12.0), name='flash'); fl['no_ink'] = 1
    for fr, s in ((F(th) - 1, 0.001), (F(th), 1.0), (F(th) + 2, 1.3), (F(th) + 4, 0.001)): fl.scale = (s,) * 3; fl.keyframe_insert('scale', frame=fr)
    L = bpy.data.lights.new('hitL', 'POINT'); L.color = (1.0, 0.6, 0.25); o = bpy.data.objects.new('hitL', L); bpy.context.scene.collection.objects.link(o)
    o.location = p + Vector((0, -0.6, 0.3))
    for fr, e in ((F(th) - 1, 0), (F(th), 300), (F(th) + 4, 80), (F(th) + 10, 0)): L.energy = e; L.keyframe_insert('energy', frame=fr)


def glow_seq(mats, groups, times, es=6.0):
    """shells light up red-hot, group by group, each at its time"""
    for g, t0 in zip(groups, times):
        for i in g:
            K.pulse_emit(mats[i], [(0, 0.0), (max(0.0, t0 - 0.05), 0.0), (t0 + 0.15, es), (t0 + 0.4, es * 0.7), (t0 + 0.6, es)])


def near(pt, idx, k):
    """the k shells (of idx) closest to tank-space pt"""
    return sorted(idx, key=lambda i: (Vector(DRY[i]) - Vector(pt)).length)[:k]


def side_x(dur, x0, stopped, segs):
    """x-ray cameras: segs [(t0, t1, from(u), to(u), lens, shake)] in tank space"""
    W = P(x0, stopped)
    if os.environ.get('WET_TOP'): segs = [(0, dur, L3((1.0, -1.5, 4.5), (1.0, -1.5, 4.5)), L3((1.0, 0, 0.7), (1.0, 0, 0.7)), 22, 0)]
    multi_cam([(a, b, (lambda fa, ta: lambda u, t: (W(t, fa(u)), W(t, ta(u))))(fa, ta), ln, sh) for a, b, fa, ta, ln, sh in segs], dur)


L3 = lambda a, b: (lambda u: tuple(a[i] + (b[i] - a[i]) * u for i in range(3)))


# ------------------------------------------------------------------ shots
# 0 "Why did tank crews keep their shells in water?"  - x-ray tank, crew + glowing water rack: the striking first frame
def s0(dur):
    x0 = -60.0; drive, gun, R, _ = tank(dur, x0, mode='wet'); bubbles(drive, dur); G.stylize()
    side_x(dur, x0, False, [(0, dur, L3((2.9, -3.0, 3.6), (2.0, -2.4, 3.1)), L3((0.8, 0, 0.75), (0.7, 0, 0.8)), 22, 0.01)])


# 1 "In 1944, they had a terrifying problem."  - behind our tank, the enemy far ahead (bracketed)
def s1(dur):
    x0 = -20.0; drive, gun, _ = G.base(dur, x0); G.stylize(); T = G.TT(x0); track_enemy()
    keycam(G.cam(30), lambda t: (T(t) + Vector((12.0 - 2.0 * t, -2.2, 3.2)), EC + Vector((0, 0, -9.0))), dur)


# 2 "About a hundred shells were stacked all around them."  - x-ray: the wall racks fill up, shell by shell
def s2(dur):
    x0 = -90.0; drive, gun, (piv, mats, _), _ = tank(dur, x0); G.stylize()
    t0 = max(0.1, K.wl('hundred', 0.6) - 0.35); t1 = min(dur - 0.3, t0 + 1.4); order = sorted(range(42), key=lambda i: (DRY[i][2], DRY[i][0]))
    for k, i in enumerate(order):
        p = piv[i]; ti = t0 + (t1 - t0) * k / 41; p.scale = (0.001,) * 3; p.keyframe_insert('scale', frame=max(1, F(ti) - 1))
        p.scale = (1.25,) * 3; p.keyframe_insert('scale', frame=F(ti) + 1); p.scale = (1,) * 3; p.keyframe_insert('scale', frame=F(ti) + 3)
    side_x(dur, x0, False, [(0, dur, L3((1.6, -3.2, 3.4), (1.2, -2.6, 3.0)), L3((0.8, 0, 1.0), (0.9, 0, 1.05)), 24, 0.012)])


def enemy_flash(tur, tf):
    """muzzle flash + flat grey smoke at the enemy's barrel tip (no volumes: fast)"""
    bpy.context.scene.frame_set(F(tf)); p = tur.matrix_world @ (Vector((-4.45, 0, 1.70)) - Vector((-0.35, 0, 1.68)))
    d = (tur.matrix_world.to_3x3() @ Vector((-1, 0, 0))).normalized()
    fb = K.sphere(p + d * 0.5, 0.32, K.glow('mflash', (1.0, 0.4, 0.05), 3.0), name='flash'); fb.rotation_mode = 'QUATERNION'; fb.rotation_quaternion = Vector((1, 0, 0)).rotation_difference(d); fb['no_ink'] = 1
    for fr, s in ((F(tf) - 1, 0.001), (F(tf), 1.0), (F(tf) + 2, 1.3), (F(tf) + 4, 0.001)): fb.scale = (s * 1.8, s, s); fb.keyframe_insert('scale', frame=fr)
    L = bpy.data.lights.new('flashL', 'POINT'); o = bpy.data.objects.new('flashL', L); bpy.context.scene.collection.objects.link(o); o.location = p + d
    for fr, e in ((F(tf) - 1, 0), (F(tf), 2e4), (F(tf) + 3, 3e3), (F(tf) + 6, 0)): L.energy = e; L.keyframe_insert('energy', frame=fr)
    sm = G.flat('gunsmoke', (0.32, 0.3, 0.28), 1.0); rnd = random.Random(3)      # 12 Dec: small dark faceted puffs (big pale spheres read as a white ball)
    for j in range(7):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=0.45, location=p + d * (0.6 + 0.5 * j)); s = bpy.context.object; s.name = 'smoke'
        s.data.materials.append(sm); s['no_ink'] = 1; v = Vector((rnd.uniform(-0.6, 0.6), rnd.uniform(-0.6, 0.6), rnd.uniform(0.4, 1.0)))
        for fr, sc, a in ((F(tf) - 1, 0.001, 0), (F(tf) + 1, 0.45, 0.05), (F(tf) + 40, 0.75 + 0.08 * j, 1.8)):
            s.scale = (sc,) * 3; s.location = p + d * (0.6 + 0.6 * j) + v * a * 1.5; s.keyframe_insert('scale', frame=fr); s.keyframe_insert('location', frame=fr)
    return p


# 3 "Then an enemy tank fires."  - its turret swings to us, then the blast ON "fires"
def s3(dur):
    G.world(); G.ground(); tf = K.wl('fires', dur * 0.6)
    root, tur = G.enemy(turn=(0.0, max(0.3, tf - 0.25), 45, 0), dur=dur); enemy_flash(tur, tf); G.stylize()
    if os.environ.get('MOTION', '0') == '1':          # 13 Dec: recoil: the whole enemy tank rocks back, barrel kicks
        from story4 import motion as M
        M.rock(root, 'rotation_euler', 1, tf, -0.06, freq=1.8, damp=2.8); M.rock(tur, 'location', 0, tf, 0.08, freq=2.5, damp=5.0)
    A_ = lambda u, t: (E + Vector((12 - 2 * u, -5.0 + 1.2 * u, 3.2 - 0.4 * u)), E + Vector((-1.0, 3.5, 1.2)))
    multi_cam([(0, dur, A_, 26, 0.008)], dur, jolts=[(tf, 0.35)])


def hit_shot(dur, x0, mode, hp, th, crew=True):
    drive, gun, R, cr = tank(dur, x0, mode=mode, crew=crew, own=(mode == 'dry'))
    W = P(x0); pt = lambda t: W(t, tuple(hp))
    tracer_in(pt, th); impact(pt, th)
    if os.environ.get('MOTION', '0') == '1':          # 13 Dec: the hit has weight: hull rocks, crew flinch, spall flies inward
        from story4 import motion as M
        M.rock(drive, 'rotation_euler', 0, th, 0.07, freq=2.2, damp=3.0)
        if cr:
            for k, o in enumerate(cr[:3]): M.rock(o, 'rotation_euler', 0, th + 0.03 * k, 0.22, freq=1.6, damp=2.6)
            M.rock(cr[3], 'rotation_euler', 1, th, -0.35, freq=1.4, damp=2.4)
        M.spall(drive, Vector(hp), th, inward=(0, 1, 0.25))
    return drive, R


# 4 "The round punches straight through the side."  - x-ray, the tracer streaks in and hits the shell rack ON "punches"
def s4(dur):
    x0 = -130.0; th = K.wl('punches', 0.5) + 0.1; hit_shot(dur, x0, 'dry', HIT_DRY, th); G.stylize()
    side_x(dur, x0, False, [(0, dur, L3((-2.6, -3.4, 3.2), (-2.2, -3.0, 3.0)), L3((0.9, -0.3, 1.1), (0.9, -0.3, 1.1)), 22, 0.01)])


# 5 "One shell catches fire.  Then the next.  Then the next."  - close on the wall rack: the glow spreads ON each word
def s5(dur):
    x0 = -150.0; drive, gun, (piv, mats, _), _ = tank(dur, x0, stopped=True, own=True, crew=False); G.stylize()
    left = [i for i in range(42) if DRY[i][1] < 0]
    t = [K.wl('fire', 0.8)] + wtimes('next')[:2]
    while len(t) < 3: t.append(t[-1] + 0.6)
    g1 = near(HIT_DRY, left, 1); g2 = [i for i in near(HIT_DRY, left, 6) if i not in g1]; g3 = [i for i in near(HIT_DRY, left, 15) if i not in g1 + g2]
    glow_seq(mats, [g1, g2, g3], t[:3]); flames(drive, [DRY[i] for i in g1 + g2 + g3], [t[0]] + [t[1]] * len(g2) + [t[2]] * len(g3), dur)
    flicker_light(drive, (1.0, -0.3, 1.3), t[0], dur, e=40, grow=0.8)
    side_x(dur, x0, True, [(0, dur, L3((1.05, -2.3, 1.55), (1.0, -1.9, 1.45)), L3((1.0, -0.6, 1.12), (1.0, -0.6, 1.12)), 26, 0.006)])
    bpy.context.scene.render.motion_blur_shutter = 0.1


# 6 "The crew had seconds to get out."  - the gunner's face lit by the fire behind him
def s6(dur):
    x0 = -170.0; drive, gun, (piv, mats, _), _ = tank(dur, x0, stopped=True, own=True, sweat=True); G.stylize()
    left = [i for i in range(42) if DRY[i][1] < 0]; hot = near(HIT_DRY, left, 15)
    glow_seq(mats, [hot], [0.0]); flames(drive, [DRY[i] for i in hot], [0.0] * len(hot), dur)
    flicker_light(drive, (-0.3, -0.5, 1.7), 0.0, dur, e=160, grow=3.0)
    side_x(dur, x0, True, [(0, dur, L3((-2.0, -1.2, 2.0), (-1.7, -1.05, 1.98)), L3((-0.88, -0.42, 1.9), (-0.85, -0.42, 1.9)), 30, 0.02)])


# 7 "Up to eight in every ten burned."  - ten tanks hit, eight catch fire one after another
LINE = [(-40.0 + 9.0 * (k % 5), -7.0 + 14.0 * (k // 5)) for k in range(10)]


def static_tank(x, y, col=None):
    before = set(bpy.data.objects); S.A.tank(t_glow=999.0); parts = [o for o in bpy.data.objects if o not in before]
    z = S.h(x, y); root = K.empty((x, y, z), rot=(0, 0, math.radians(15)), name='tankroot')
    for o in parts:
        if o.name.startswith('gedge'): o.hide_render = True
        if o.parent is None: o.parent = root
    return root


def fleet(dur, burn_ids, t0, t1, n=10):
    G.world(); G.ground()
    for k in range(n): static_tank(*LINE[k])
    for j, k in enumerate(burn_ids):
        x, y = LINE[k]; tb = t0 + (t1 - t0) * j / max(1, len(burn_ids) - 1)
        burn_at(Vector((x, y, S.h(x, y) + 1.9)), tb, dur, n=3, every=0.4, seed=k, big=0.8)
        fl = K.sphere(Vector((x, y, S.h(x, y) + 2.0)), 1.6, K.glow('pop', (1.0, 0.35, 0.05), 5.0), name='blast'); fl['no_ink'] = 1
        for fr, s in ((F(tb) - 1, 0.001), (F(tb), 1.0), (F(tb) + 3, 0.001)): fl.scale = (s,) * 3; fl.keyframe_insert('scale', frame=max(1, fr))
    G.stylize()
    c = Vector((-22.0, 0.0, S.h(-22, 0)))
    A_ = lambda u, t: (c + Vector((30 - 6 * u, -38 + 8 * u, 22 - 4 * u)), c + Vector((0, 0, 1.5)))
    multi_cam([(0, dur, A_, 30, 0.01)], dur)


def s7(dur):
    t0 = K.wl('eight', 0.6) - 0.2
    fleet(dur, [0, 7, 2, 9, 4, 5, 1, 8], t0, min(dur - 0.3, t0 + 1.4))


# 8 "So engineers tried something strange."  - fly in through the see-through hull to the wall racks
def s8(dur):
    x0 = -190.0; drive, gun, R, _ = tank(dur, x0, stopped=True, light=False); G.stylize()
    side_x(dur, x0, True, [(0, dur, L3((4.5, -5.5, 4.0), (1.5, -1.9, 2.6)), L3((1.0, 0, 1.1), (1.0, 0, 1.05)), 24, 0.004)])


# 9 "They moved the shells down to the floor."  - every shell slides down and stands up in the floor rack ON "down"
def s9(dur):
    x0 = -210.0; drive, gun, (piv, mats, _), _ = tank(dur, x0, stopped=True, light=False); G.stylize()
    td = K.wl('down', 0.9) - 0.15
    for i, p in enumerate(piv):
        a = td + 0.02 * (i % 21); b = a + 0.45; r0 = p.rotation_euler.x
        for t, loc, rx in ((a, DRY[i], r0), (b, WET[i], 0.0)):
            p.location = loc; p.rotation_euler = (rx, 0, 0); p.keyframe_insert('location', frame=F(t)); p.keyframe_insert('rotation_euler', frame=F(t))
    side_x(dur, x0, True, [(0, dur, L3((1.0, -3.0, 3.4), (1.0, -2.6, 3.2)), L3((1.0, 0, 0.9), (1.0, 0, 0.85)), 24, 0.004)])


# 10 "And put every shell in a box of water."  - the water rises round them ON "water", then bubbles
def s10(dur):
    x0 = -230.0; drive, gun, (piv, mats, wat), _ = tank(dur, x0, stopped=True, light=False, mode='wetlow'); tw = K.wl('water', 1.0)
    wat.scale = (1, 1, 0.001); wat.keyframe_insert('scale', frame=max(1, F(tw - 0.2))); wat.scale = (1, 1, 1); wat.keyframe_insert('scale', frame=F(tw + 0.35))
    bubbles(drive, dur, t0=tw + 0.3); G.stylize()
    side_x(dur, x0, True, [(0, dur, L3((1.9, -2.4, 3.0), (1.4, -2.0, 2.8)), L3((0.95, 0, 0.72), (0.95, 0, 0.72)), 26, 0.004)])


# 11 "Same tank. Same hit."  - the same shot as before: the tracer hits the floor rack ON "hit"
def s11(dur):
    x0 = -250.0; th = K.wl('hit', dur * 0.7) + 0.05; drive, R = hit_shot(dur, x0, 'wet', HIT_WET, th); bubbles(drive, dur); G.stylize()
    side_x(dur, x0, False, [(0, dur, L3((-2.6, -3.4, 3.4), (-2.2, -3.0, 3.2)), L3((0.9, -0.2, 0.8), (0.9, -0.2, 0.8)), 22, 0.01)])


def spray(parent, pt, t0, n=60, seed=5):
    """water bursting out of the holed rack over the shells: blue drops + white steam puffs"""
    rnd = random.Random(seed); dm = K.glow('drop', (0.05, 0.4, 1.0), 1.5); st = G.flat('steam', (0.92, 0.94, 0.96), 1.0); st.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = 0.35   # see-through puffs, not ping-pong balls
    for j in range(n):
        d = K.sphere(pt, rnd.uniform(0.02, 0.045), dm, name='drop'); d.parent = parent; d['no_ink'] = 1
        v = Vector((rnd.uniform(-1.2, 1.2), rnd.uniform(0.6, 2.4), rnd.uniform(0.8, 2.6))); ts = t0 + rnd.uniform(0, 0.8)
        d.scale = (0.001,) * 3; d.keyframe_insert('scale', frame=max(1, F(ts) - 1)); d.scale = (1,) * 3
        for k in range(6):
            a = k * 0.09; d.location = Vector(pt) + v * a + Vector((0, 0, -4.9 * a * a)); d.keyframe_insert('location', frame=F(ts + a)); d.keyframe_insert('scale', frame=F(ts + a))
        d.scale = (0.001,) * 3; d.keyframe_insert('scale', frame=F(ts + 0.5))
    for j in range(10):
        s = K.sphere(Vector(pt) + Vector((rnd.uniform(-0.4, 0.4), 0.4, 0.3)), 0.12, st, name='steam'); s.parent = parent; s['no_ink'] = 1
        ts = t0 + 0.2 + j * 0.12
        for t, sc, dz in ((ts - 0.04, 0.001, 0), (ts, 0.35, 0), (ts + 1.4, 0.9, 1.0)):
            s.scale = (sc,) * 3; s.location = Vector(pt) + Vector(((j % 3 - 1) * 0.3, 0.45, 0.3 + dz)); s.keyframe_insert('scale', frame=max(1, F(t))); s.keyframe_insert('location', frame=max(1, F(t)))


# 12 "This time, the water pours over the shells."  - close on the floor rack: spray + steam, the red glow dies
def s12(dur):
    x0 = -270.0; drive, gun, (piv, mats, wat), _ = tank(dur, x0, stopped=True, light=False, mode='wet', own=True, crew=False)
    tp = K.wl('pours', 0.6); hot = sorted(range(42), key=lambda i: (Vector(WET[i]) - Vector((1.0, -0.4, 0.72))).length)[:3]
    for i in hot: K.pulse_emit(mats[i], [(0, 4.0), (max(0.05, tp - 0.1), 4.0), (tp + 0.6, 0.0)])
    spray(drive, (1.0, -0.6, 0.95), max(0.0, tp - 0.35)); bubbles(drive, dur, seed=7, n=30); G.stylize()
    side_x(dur, x0, True, [(0, dur, L3((1.3, -2.2, 2.6), (1.15, -1.9, 2.4)), L3((1.0, -0.2, 0.75), (1.0, -0.2, 0.75)), 26, 0.006)])


# 13 "Burned tanks dropped to about one in seven."  - seven tanks hit: only one burns
def s13(dur):
    t0 = K.wl('one', 1.0) - 0.1; fleet(dur, [3], t0, t0, n=7)


# 14 "Enough time for the crew to climb out alive."  - hatch flies open, two men climb out and jump down
def s14(dur):
    x0 = -300.0; os.environ['STAB_DUST'] = '0'; drive, gun, _ = G.base(dur, x0); os.environ['STAB_DUST'] = '1'; freeze(drive, gun, x0)
    hat = next((o for o in drive.children if o.name.startswith('hatch')), None)
    ta = K.wl('alive', dur * 0.6); t0 = max(0.15, ta - 1.3)
    if hat:
        hat.keyframe_insert('location', frame=1); hat.keyframe_insert('rotation_euler', frame=1)
        hat.location = Vector(hat.location) + Vector((0, 0.55, 0.25)); hat.rotation_euler = (math.radians(-100), 0, 0)
        hat.keyframe_insert('location', frame=F(t0)); hat.keyframe_insert('rotation_euler', frame=F(t0))
    for k, (dl, side) in enumerate(((0.0, 1), (0.55, 1))):
        piv, head = G.person(drive, (-0.1, 0.35, 1.2), face=math.radians(90), dur=dur, shake=0.3, seed=3 + k)
        a = t0 + 0.1 + dl; b = a + 0.6; c = b + 0.45; d = c + 0.35
        dz = 0.9 if os.environ.get('DETAIL', '0') == '1' else 0.0          # detailed Sherman is taller than our hull
        for t, loc in ((0, (-0.1, 0.35, 1.2 + dz)), (a, (-0.1, 0.35, 1.2 + dz)), (b, (-0.1, 0.35, 2.05 + dz)), (c, (-0.1 + 0.3 * k, 1.5 + dz * 0.3, 1.6 + dz * 0.7)), (d, (-0.1 + 0.3 * k, 2.4, 0.2 - S.pose(0, x0)[0] + S.h(S.tank_x(0, x0), 2.4)))):
            piv.location = loc; piv.keyframe_insert('location', frame=F(t))
    for j in range(5):                                                       # light grey smoke from the engine deck: hit, but no fire
        sm = G.flat('wisp', (0.55, 0.55, 0.55), 1.0); W = P(x0, True)
        for tt in [i * 0.8 + j * 0.16 for i in range(int(dur / 0.8) + 1)]:
            s = K.sphere(W(0, (2.0, 0.0, 1.5)), 0.3, sm, name='smk'); s['no_ink'] = 1
            for t, sc, dz in ((tt, 0.001, 0), (tt + 0.05, 0.35, 0), (tt + 2.0, 1.0, 3.0)):
                s.scale = (sc,) * 3; s.location = W(0, (2.0 + 0.3 * j, 0.2 * (j - 2), 1.5 + dz)); s.keyframe_insert('scale', frame=F(t)); s.keyframe_insert('location', frame=F(t))
    G.stylize()
    side_x(dur, x0, True, [(0, dur, L3((-4.5, 6.5, 3.0), (-3.8, 5.6, 2.8)), L3((0.0, 0.8, 1.6), (0.0, 1.0, 1.5)), 26, 0.01)])


# 15 "A box of water saved them from their own shells."  - drone rises as the x-ray tank rolls on, blue rack glowing
def s15(dur):
    x0 = -330.0; drive, gun, R, _ = tank(dur, x0, mode='wet', light=False); bubbles(drive, dur); G.stylize(); T = G.TT(x0)
    B_ = lambda u, t: ((T(t).x + 5 + 8 * u, -6 - 8 * u, T(t).z + 3 + 10 * u), (T(t).x + 0.5, 0, T(t).z + 0.8))
    multi_cam([(0, dur, B_, 26 - 4, 0.008)], dur)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15]
