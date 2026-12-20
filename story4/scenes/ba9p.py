"""WITNESS BA9 pilot v2 (1 min, characters only, no narrator): cold open in the cockpit panic.
Reuses the ba9t sets; timeline witness/ba9p/shots.json, voices witness/ba9p/script.json."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import ba9t as B
from witness import crew

# engine flame-outs relative to the start of p_engines (voice: four at 2.2 s, two 9.6, one 12.0, three 13.75; shot starts 8.6)
P_ENG_START = 8.6
DIE = {4: 2.2 - P_ENG_START, 2: 9.6 - P_ENG_START, 1: 12.0 - P_ENG_START, 3: 13.75 - P_ENG_START}


def _cockpit_set(dur, fire_keys, engines='glow'):
    B.night(moon_dir=(0.3, 1.0, 0.25), moon=0.3); B.cloud_sea(dur=dur); r = B.plane(windows=2.0); B.engines(r, engines, dur)
    B.cockpit_light()
    B.windscreen_fire(dur, fire_keys)
    B.ash((0, -6.0, 2.9), (0, 1, -0.02), n=220, dur=dur, spread=(14, 6), depth=160, speed=240, size=0.03, stop=2.3)
    return r


# ------------------------------------------------------------------ panic tools (cuts inside a shot, jolts, warnings)
def cut_cam(segs, dur, jolts=()):
    """segs: [(t0, t1, loc0, loc1, tgt0, tgt1, lens, shake)] -> one camera that CUTS between angles inside the beat
    (constant keys at each cut so motion blur never smears across it). jolts: [(t, size)] turbulence kicks that decay."""
    c = B.cam(segs[0][6]); n = int(round(dur * K.FPS)); rnd = random.Random(5); ph = [rnd.random() * 9 for _ in range(6)]
    cuts = set()
    for f in range(n + 1):
        t = f / K.FPS
        sg = next((g for g in segs if g[0] <= t < g[1]), segs[-1])
        u = K.ease((t - sg[0]) / max(sg[1] - sg[0], 1e-6))
        loc = Vector(sg[2]).lerp(Vector(sg[3]), u); tgt = Vector(sg[4]).lerp(Vector(sg[5]), u)
        amp = sg[7] + sum(a * math.exp(-(t - tj) / 0.35) for tj, a in jolts if t >= tj)
        loc += Vector((math.sin(t * 13.1 + ph[0]), math.sin(t * 11.3 + ph[1]), math.sin(t * 15.7 + ph[2]))) * amp
        tgt += Vector((math.sin(t * 9.3 + ph[3]), math.sin(t * 10.9 + ph[4]), math.sin(t * 12.1 + ph[5]))) * amp * 0.6
        K.look_at(c, loc, tgt); c.data.lens = sg[6]
        for dp in ('location', 'rotation_euler'): c.keyframe_insert(dp, frame=1 + f)
        c.data.keyframe_insert('lens', frame=1 + f)
        nxt = next((g for g in segs if g[0] <= t + 1 / K.FPS < g[1]), segs[-1])
        if nxt is not sg: cuts.add(1 + f)
    for idb in (c, c.data):
        for fc in K.fcurves(idb):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) in cuts: kp.interpolation = 'CONSTANT'
    return c


def master_warning(t_on, dur, loc=(0, -5.55, 3.05), engineer=True):
    """red MASTER WARNING lamps flashing from t_on (0.25 s on / 0.25 s off) + a red wash on the faces"""
    lamps = [K.point('mw_glare', loc, 0, (1.0, 0.05, 0.02), r=0.08)]
    if engineer: lamps.append(K.point('mw_eng', (1.35, -7.0, 3.1), 0, (1.0, 0.05, 0.02), r=0.1))
    lm = K.mat('mw_lens', (0.2, 0.0, 0.0), 0.0, 0.3, emit=(1.0, 0.04, 0.02), es=0.0)
    for x in (-0.45, 0.45):
        bpy.ops.mesh.primitive_cube_add(size=1, location=(loc[0] + x, loc[1] + 0.02, loc[2] - 0.05)); o = bpy.context.object
        o.scale = (0.05, 0.015, 0.022); o.data.materials.append(lm)
    em = lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
    for f in range(1, int(dur * K.FPS) + 2):
        t = (f - 1) / K.FPS; on = t >= t_on and int((t - t_on) / 0.25) % 2 == 0
        for i, L in enumerate(lamps): L.data.energy = (5 if i == 0 else 4) * on; L.data.keyframe_insert('energy', frame=f)
        em.default_value = 25.0 * on; em.keyframe_insert('default_value', frame=f)
    for idb in [L.data for L in lamps] + [lm.node_tree]:
        for fc in K.fcurves(idb):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'


def panic_crew(dur, cap=(), fo=(), eng=(), cap_arms='yoke', fo_arms='throttle', eng_arms='panel'):
    n = int(dur * K.FPS) + 2
    crew.seated(B.CAPTAIN, B.SEAT_C, math.pi / 2, n, arms=cap_arms, seed=1, acts=list(cap), idle=1.4)
    fo_arm, _ = crew.seated(B.FO, B.SEAT_F, math.pi / 2, n, arms=fo_arms, seed=2, acts=list(fo), idle=1.4)
    if fo_arm.get('cast'):
        from witness import face; face.headset(fo_arm)          # the FO talks on the radio: headset + boom mic
    crew.seated(B.ENGINEER, B.SEAT_E, 0.15, n, arms=eng_arms, seed=3, acts=list(eng), idle=1.4)


def p_open(dur):     # v1 (calm, slow 2 s start) kept as p_open_v1
    _cockpit_set(dur, [(0, 0), (0.5, 0), (0.62, 0.5), (0.85, 0.15), (1.2, 0.8), (dur, 1.0)])
    B.cockpit_cam(dur); B.cockpit_crew(dur)


p_open_v1 = p_open

# panic cold open (ba9x timing: "Engine failure! Number four!" at 0.5 s, "Shut it down. Fire drill." ~3.5 s, beat 6.9 s)
CAP_HEAD, FO_HEAD, ENG_HEAD = (-0.6, -6.12, 3.22), (0.6, -6.12, 3.22), (0.82, -7.02, 3.22)


def p_panic_open(dur):
    _cockpit_set(dur, [(0, 0.3), (0.12, 0.9), (0.3, 0.4), (0.5, 1.0), (dur, 1.0)])
    B.cockpit_cam(0.1); bpy.data.objects.remove(bpy.context.scene.camera)       # only the cockpit prep (glass cut, gauges)
    master_warning(0.5, dur)
    K.point('eng_fill', (0.35, -6.55, 3.35), 6, (1.0, 0.78, 0.55), r=0.25)       # the engineer's face when he spins round
    panic_crew(dur,
        cap=[(0, {'lean': 0, 'yaw': 0, 'pitch': 0, 'shake': 0.3}), (0.15, {'lean': -0.14, 'pitch': -14}),
             (0.75, {'yaw': 0}), (0.95, {'yaw': -65, 'pitch': -4, 'lean': -0.05}), (2.6, {'yaw': -62}),
             (2.95, {'yaw': 0, 'lean': 0.28, 'pitch': 8, 'shake': 0.8}), (3.3, {'arms': 'throttle'}), (dur, {'lean': 0.3})],
        fo=[(0, {'lean': 0, 'yaw': 0, 'pitch': 0, 'shake': 0.3}), (0.15, {'lean': -0.12, 'pitch': -16}),
            (0.9, {'yaw': 0}), (1.15, {'yaw': -55, 'pitch': -2}), (2.4, {'yaw': -50}),
            (2.75, {'yaw': 0, 'lean': 0.32, 'pitch': -18, 'shake': 0.9}), (4.0, {'arms': 'panel'}), (dur, {'lean': 0.36})],
        eng=[(0, {'lean': 0.1, 'yaw': 0, 'body': 0.5, 'shake': 0.5}), (0.3, {'yaw': 0}),
             (0.55, {'yaw': 92, 'body': 0.7, 'lean': 0.3, 'pitch': -6, 'shake': 1.2}), (2.3, {'yaw': 86}), (4.3, {'yaw': 86}),
             (4.8, {'yaw': 0, 'lean': 0.32, 'pitch': 12}), (dur, {'yaw': -6})])
    cut_cam([(0.0, 0.45, (0.05, -7.0, 3.48), (0.02, -6.75, 3.44), (0, -4.4, 2.6), (0, -4.4, 2.6), 20, 0.004),
             (0.45, 2.05, (0.95, -6.25, 3.26), (0.96, -6.32, 3.25), (0.9, -6.98, 3.18), (0.9, -6.98, 3.18), 30, 0.006),
             (2.05, 3.3, (0.0, -5.38, 3.28), (0.0, -5.44, 3.26), (0.0, -6.1, 3.0), (0.0, -6.1, 3.0), 13, 0.006),
             (3.3, dur, (-0.2, -5.5, 3.12), (-0.25, -5.58, 3.1), (-0.59, -5.97, 3.07), (-0.59, -5.97, 3.08), 30, 0.005)],
            dur, jolts=[(0.12, 0.03), (0.5, 0.02), (3.3, 0.015)])


def p_engines(dur):  # 8.6 behind the jet: engines two, one, three flame out (four is already dark)
    B.night(moon_dir=(-0.4, -0.8, 0.35), moon=0.35); B.cloud_sea(dur=dur); r = B.plane(windows=3.0); B.bob(r, dur, amp=0.1)
    B.engines(r, 'glow', dur, die=DIE)
    # three angles so each flame-out gets its own picture: behind the jet (two dies), under the left wing on number one,
    # over the right wing on number three (B.ENG: intake centres in jet space; the jet sits at the origin, bobbing gently)
    E1, E3 = Vector(B.ENG[1]), Vector(B.ENG[3])
    cut_cam([(0.0, 2.2, (0.0, -96, 13), (0.0, -92, 12.4), (0.0, -30, -3.2), (0.0, -30, -3.2), 28, 0.003),
             (2.2, 4.25, tuple(E1 + Vector((-9.0, -16.0, -2.4))), tuple(E1 + Vector((-8.2, -14.5, -2.2))), tuple(E1 + Vector((0, -2.0, 0))), tuple(E1 + Vector((0, -2.0, 0))), 35, 0.004),
             (4.25, dur, tuple(E3 + Vector((-7.5, -22.0, -3.6))), tuple(E3 + Vector((-7.0, -20.5, -3.4))), tuple(E3 + Vector((1.0, -1.0, 0))), tuple(E3 + Vector((1.0, -1.0, 0))), 30, 0.004)], dur)


def p_gauges(dur):   # 15.0 the engineer's panel: every needle falls, every FAIL lamp lights
    B.s7(dur)


def p_mayday(dur):   # the first officer on the radio: "Mayday, mayday, mayday..." (hand on the mic, hunched, shaking)
    _cockpit_set(dur, [(0, 1.0), (dur, 0.85)], engines='dead')
    B.cockpit_cam(0.1); bpy.data.objects.remove(bpy.context.scene.camera)
    master_warning(0.0, dur)
    panic_crew(dur,
        cap=[(0, {'lean': 0.25, 'yaw': 0, 'pitch': 6, 'shake': 0.7}), (2.6, {'yaw': -30}), (3.6, {'yaw': -30}), (4.0, {'yaw': 0}), (dur, {'lean': 0.3})],
        fo=[(0, {'lean': 0.3, 'yaw': 0, 'pitch': 4, 'shake': 0.8, 'arms': 'throttle'}), (1.5, {'pitch': 10}), (3.0, {'pitch': 0, 'lean': 0.36}),
            (5.0, {'yaw': 10}), (dur, {'yaw': 0})],
        eng=[(0, {'lean': 0.3, 'yaw': 0, 'pitch': 12, 'body': 0.5, 'shake': 0.8}), (dur, {'yaw': 10})])
    cut_cam([(0.0, 3.6, (-0.15, -7.0, 3.42), (-0.12, -6.85, 3.42), (0.75, -5.3, 3.0), (0.75, -5.3, 3.0), 20, 0.004),
             (3.6, dur, (0.27, -5.5, 3.16), (0.3, -5.58, 3.15), (0.6, -5.97, 3.12), (0.6, -5.97, 3.12), 27, 0.005)], dur, jolts=[(1.2, 0.012), (4.6, 0.015)])


def p_wide(dur):     # 24.6 tiny dark jet high over the clouds; Jakarta: "you have lost number four engine?"
    B.night(moon_dir=(0.2, 1.0, 0.18)); B.cloud_sea(dur=dur); r = B.plane(windows=2.0); B.bob(r, dur); B.engines(r, 'dead', dur)
    c = B.cam(50)
    K.path_cam(c, lambda u: ((-330 + 40 * u, -260 + 30 * u, 90 - 10 * u), (0, -30 + 10 * u, -20)), dur)


def p_negative(dur): # "Negative! All four engines!" shouted into the mic, close on the first officer
    _cockpit_set(dur, [(0, 0.9), (dur, 0.8)], engines='dead')
    B.cockpit_cam(0.1); bpy.data.objects.remove(bpy.context.scene.camera)
    master_warning(0.0, dur)
    panic_crew(dur,
        cap=[(0, {'lean': 0.3, 'yaw': 0, 'shake': 0.8}), (dur, {'lean': 0.3})],
        fo=[(0, {'lean': 0.25, 'yaw': 0, 'pitch': 0, 'shake': 1.0, 'arms': 'throttle'}), (0.1, {'lean': 0.42, 'pitch': 12}), (0.6, {'pitch': -4}),
            (1.0, {'pitch': 10}), (1.6, {'lean': 0.4, 'pitch': 0}), (dur, {'lean': 0.3, 'yaw': -15})],
        eng=[(0, {'lean': 0.3, 'yaw': 0, 'body': 0.5, 'shake': 0.8})])
    cut_cam([(0.0, dur, (0.27, -5.5, 3.16), (0.3, -5.58, 3.15), (0.6, -5.97, 3.12), (0.6, -5.97, 3.12), 27, 0.006)], dur, jolts=[(0.1, 0.02)])


def _seat_person(name, seat, face, dur, acts, head_to=None, arms='lap', seed=40):
    """one seated cast member; head_to moves the whole person so the head lands exactly there (seat heights differ)"""
    a, objs = crew.seated(name, seat, face, int(dur * K.FPS) + 2, arms=arms, seed=seed, idle=1.0, acts=acts)
    if head_to is not None:
        bpy.context.scene.frame_set(1); bpy.context.view_layer.update(); d = Vector(head_to) - crew.head_pos(a)
        for o in [o for o in objs if o.parent is None or o.parent not in objs]: o.location += d
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    return a, crew.head_pos(a)


def p_quiet(dur):    # cabin: a passenger asks "Why is it so quiet?" (her face), the attendant: "Please. Stay in your seat." (her face)
    B.night(moon=0.2); B.plane(windows=0.0)
    B.cabin(haze=0.11, lights=0.75, real_seats=[], sphere_from=99)
    row = B.ROWS[8]
    pre = ('head', 'hair', 'hairlong', 'ear', 'shoulders')     # sphere silhouettes show blank faces from the front: clear the near rows
    for o in [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in pre and o.parent is None and row - 7 < o.location.y < row + 6.5]:
        bpy.data.objects.remove(o)
    # passenger (window side of the left aisle), looking up and around, frightened
    _, ph = _seat_person(B.PAX[1], (-0.45, row + 0.1, -0.7), math.pi / 2, dur,
                         [(0, {'lean': 0.1, 'yaw': -15, 'pitch': -6, 'shake': 0.3}), (0.6, {'yaw': 20, 'pitch': -10}), (2.0, {'yaw': -30, 'pitch': 0}), (dur, {'yaw': -40})],
                         head_to=(-0.45, row + 0.24, -0.1))
    _seat_person(B.PAX[2], (-0.95, row + 0.1, -0.7), math.pi / 2, dur, [(0, {'lean': 0.2, 'pitch': 15, 'shake': 0.3})], head_to=(-0.95, row + 0.24, -0.1), seed=41)
    # the attendant on her jump seat at the front of the section, facing the passengers (aft), strapped in
    jy = B.ROWS[11] + 1.6
    _, ah = _seat_person(B.ATTENDANT, (-1.4, jy, -0.7), -math.pi / 2, dur,
                         [(0, {'lean': 0.1, 'yaw': 10, 'pitch': 4, 'shake': 0.2}), (2.6, {'yaw': -8, 'pitch': 0, 'lean': 0.25}), (dur, {'lean': 0.28})],
                         head_to=(-1.4, jy - 0.05, -0.02), seed=7)
    K.point('att_fill', (-1.0, jy - 1.0, 0.45), 6, (1.0, 0.85, 0.65), r=0.3)
    K.point('pax_fill', (-0.2, row + 1.2, 0.4), 5, (1.0, 0.85, 0.65), r=0.3)
    cut = 2.75
    cut_cam([(0.0, cut, (ph.x - 0.08, ph.y + 1.05, ph.z + 0.1), (ph.x - 0.06, ph.y + 0.98, ph.z + 0.09), tuple(ph + Vector((0, 0.05, -0.02))), tuple(ph + Vector((0, 0.05, -0.02))), 32, 0.002),
             (cut, dur, (ah.x + 0.25, ah.y - 1.25, ah.z + 0.02), (ah.x + 0.22, ah.y - 1.12, ah.z + 0.02), tuple(ah + Vector((0, -0.06, -0.03))), tuple(ah + Vector((0, -0.06, -0.03))), 35, 0.002)], dur)
    print('dbg quiet pax head', tuple(round(v, 2) for v in ph), 'attendant head', tuple(round(v, 2) for v in ah), flush=True)


SHOTS = [p_panic_open, p_engines, p_gauges, p_mayday, p_wide, p_negative, p_quiet, B.s_pa, B.s8, B.s10]
