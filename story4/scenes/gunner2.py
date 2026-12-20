"""Military Tech Explained: the tank gunner reel, RE-EDITED (12 Dec, after the person rated the edit 0/10).
Same accepted low-poly look (gunner.py), but one clear idea per shot and every shot synced to its voice line:
the scope whips to the sky ON "sky", the nose lifts ON "up", the tank passes the camera ON "fifty".
Word times come from the beat (K.wl(word) = seconds into the beat). Text, captions, scope mask, flashes and target
brackets are added in story4/compose.py, so these shots only make pictures. Edit plan: story3/reels/first3.json 'gunner2'."""
import bpy, math
from mathutils import Vector
from story4 import kit as K
from story4.scenes import stab as S
from story4.scenes import gunner as G
from story4.scenes.sub import multi_cam
from story4.scenes.bumps import X0

E = Vector((S.TARGET.x, S.TARGET.y, S.h(S.TARGET.x, S.TARGET.y)))
EC = E + Vector((0, 0, 1.4))                  # centre of the enemy tank (what the gunner aims at)
N = lambda dur: int(round(dur * K.FPS))


def track_enemy(): K.TRACK.append(lambda: EC)


def keycam(c, fn, dur, lens=None):
    for f in range(N(dur) + 1):
        t = f / K.FPS; loc, tgt, *r = fn(t); K.look_at(c, Vector(loc), Vector(tgt), r[0] if r else 0.0)
        if lens: c.data.lens = lens(t) if callable(lens) else lens; c.data.keyframe_insert('lens', frame=1 + f)
        for dp in ('location', 'rotation_euler'): c.keyframe_insert(dp, frame=1 + f)
    return c


def smooth(a, b, t0, t1, t):
    return a + (b - a) * K.ease((t - t0) / max(1e-6, t1 - t0))


# ------------------------------------------------------------------ the gunner's sight (scope mask drawn in compose)
def scope(dur, el, yaw=lambda t: 0.0, lens=115):
    """looking through the sight at the enemy: el(t)/yaw(t) = how far the sight is thrown off (radians)"""
    G.world(); G.ground(); G.enemy(); G.stylize(); track_enemy()
    eye0 = E + Vector((40.0, -24.0, 4.5)); d0 = (EC - eye0).normalized()
    c = G.cam(lens); c.data.clip_start = 0.5
    def fn(t):
        e, y = el(t), yaw(t)
        d = Vector((d0.x * math.cos(y) - d0.y * math.sin(y), d0.x * math.sin(y) + d0.y * math.cos(y), d0.z))
        d = Vector((d.x * math.cos(e), d.y * math.cos(e), d.z + math.sin(e))).normalized()
        return eye0, eye0 + d * 100, 0.03 * math.sin(t * 3.1)
    keycam(c, fn, dur)
    bpy.context.scene.render.motion_blur_shutter = 0.12
    return c


WILD = lambda t: 0.075 * math.sin(t * 5.3) + 0.04 * math.sin(t * 11.0 + 1.0)
WYAW = lambda t: 0.035 * math.sin(t * 4.1 + 0.5) + 0.015 * math.sin(t * 9.7)


# 0 "Hit that tank."  - the enemy jumps around inside the sight
def s0(dur): scope(dur, WILD, WYAW)


# 1 "Two kilometres away."  - high behind our tank: far away on the ridge, the bracketed enemy
def s1(dur):
    x0 = 0.0; drive, gun, _ = G.base(dur, x0); G.stylize(); T = G.TT(x0); track_enemy()
    K.TRACK.append(lambda: T(bpy.context.scene.frame_current / K.FPS) + Vector((0, 0, 1.4)))   # [enemy, us]: compose draws the 2 KM line
    c = G.cam(30)                                                          # right behind our tank: it in front, the enemy far away beyond
    keycam(c, lambda t: (T(t) + Vector((13.0 - 2.0 * t, 1.2, 3.4)), EC + Vector((0, 0, -9.0))), dur)


# 2 "From a tank bouncing over rocks at fifty kilometres an hour."  - it roars past a low camera ON "fifty"
def s2(dur):
    tp = K.BEAT.get('pass') or dur * 0.6; xc = -60.0; x0 = xc + S.V * tp
    drive, gun, _ = G.base(dur, x0); G.stylize(); T = G.TT(x0)
    cp = Vector((xc, -5.8, S.h(xc, -5.8) + 0.45)); c = G.cam(16)
    keycam(c, lambda t: (cp + Vector((0, 0, 0.04 * math.sin(t * 31) * max(0, 1 - abs(t - tp) / 0.7))), T(t) + Vector((-0.5, 0, 1.3))), dur)


# 3 "Every bump throws the gunner around."  - inside (x-ray), on the gunner; jolts on "bump" and "around"
def s3(dur):
    x0 = -120.0; drive, gun, _ = G.base(dur, x0); G.battle_light(drive); G.xray_hull(drive)
    G.crew_all(drive, dur, sweat=True, shake=2.0); G.stylize()
    A_ = lambda u, t: (S.hullpt(t, x0, (-0.4 - 0.35 * u, -2.9 + 0.5 * u, 1.95)), S.hullpt(t, x0, (-0.8, -0.42, 1.7)))
    multi_cam([(0, dur, A_, 22, 0.03)], dur, jolts=[(K.wl('bump', 0.5), 0.09), (K.wl('around', 1.4), 0.08)])


# 4 "His sight shows sky, then dirt."  - the sight whips UP to the sky on "sky", DOWN into the dirt on "dirt"
def s4(dur):
    ts, td = K.wl('sky', 0.9), K.wl('dirt', 1.6)
    def el(t):
        e = 0.01 * math.sin(t * 9)
        if t < ts - 0.12: return e
        if t < td - 0.12: return smooth(0.0, 0.38, ts - 0.12, ts + 0.05, t) + e
        return smooth(0.38, -0.33, td - 0.12, td + 0.06, t) + e
    scope(dur, el, lambda t: 0.02 * math.sin(t * 6))


# 5 "And that tank is aiming at him too."  - its turret swings round to us, then push in to the barrel
def s5(dur):
    G.world(); G.ground(); tt = K.wl('too', dur * 0.75)
    G.enemy(turn=(0.15, tt, 75, 0), dur=dur); G.stylize()
    A_ = lambda u, t: (E + Vector((-13 + 3 * u, -8 + 2 * u, 1.3)), E + Vector((0, 0, 1.6)))
    B_ = lambda u, t: (E + Vector((11.0 - 4.0 * u, 0.35, 1.9)), E + Vector((0, 0, 1.75)))
    cut = K.wl('aiming', dur * 0.45)
    multi_cam([(0, cut, A_, 26, 0.008), (cut, dur, B_, 30, 0.004)], dur, jolts=[(tt, 0.05)])


# 6 "Whoever hits first, lives."  - the gunner's face, red battle light, slow push in
def s6(dur):
    x0 = -160.0; drive, gun, _ = G.base(dur, x0); G.battle_light(drive); G.xray_hull(drive)
    G.crew_all(drive, dur, sweat=True, shake=0.7); G.stylize()
    A_ = lambda u, t: (S.hullpt(t, x0, (-2.0 + 0.35 * u, -1.15 + 0.2 * u, 2.0)), S.hullpt(t, x0, (-0.88, -0.42, 1.9)))   # in front: his face
    multi_cam([(0, dur, A_, 30, 0.012)], dur)


# 7 "So how can he hit anything?"  - the sight again, wilder
def s7(dur): scope(dur, lambda t: WILD(t * 1.25) * 1.3, lambda t: WYAW(t * 1.2) * 1.4)


# 8 "The answer is hidden in the turret."  - fly in through the see-through turret toward the glow
def s8(dur):
    x0 = -200.0; drive, gun, _ = G.base(dur, x0, ghost=True); G.stylize(); T = G.TT(x0)
    def A_(u, t):
        a = math.radians(-60 + 50 * u); r = 7.0 - 5.2 * u; c = T(t)
        return (c.x - 0.25 + r * math.sin(a), -r * math.cos(a), c.z + 3.6 - 1.6 * u), (c.x - 0.25, 0, c.z + 1.78)
    multi_cam([(0, dur, A_, 26, 0.01)], dur)


def gyro_close(dur, x0, a0=-30, a1=10):
    drive, gun, _ = G.base(dur, x0, ghost=True); G.stylize()
    def A_(u, t):
        a = math.radians(a0 + (a1 - a0) * u); c = S.hullpt(t, x0, (-0.25, 0, 1.78)); r = 1.5 - 0.25 * u
        return (c.x + r * math.sin(a), c.y - r * math.cos(a), c.z + 0.25), c
    multi_cam([(0, dur, A_, 30, 0.004)], dur)
    return drive


# 9 "A gyroscope."  - close on it, spinning
def s9(dur): gyro_close(dur, -230.0)


def level_line(dur):
    """yellow axis through the gyro, held level in the world while the hull pitches"""
    gy = bpy.data.objects.get('gyro')
    if not gy: return
    ax = K.cyl((0, 0, 0), 0.014, 1.6, K.mat('axis', (1, 0.85, 0.1), 0, 0.3, emit=(1, 0.8, 0.1), es=8), rot=(0, math.radians(90), 0), name='gyro_axis')
    for f in range(N(dur) + 1):
        bpy.context.scene.frame_set(1 + f); ax.location = gy.matrix_world.translation; ax.keyframe_insert('location', frame=1 + f)


def side_cam(dur, x0, dist=4.4, h=1.85, lens=30):
    T = G.TT(x0)
    multi_cam([(0, dur, lambda u, t: ((T(t).x - 0.3, -dist, T(t).z + h), (T(t).x - 0.3, 0, T(t).z + 1.7)), lens, 0.0)], dur)


# 10 "It spins so fast, it always stays level."  - hull rocks, the gyro's axis stays level
def s10(dur):
    x0 = -260.0; drive, gun, _ = G.base(dur, x0, ghost=True); level_line(dur); G.stylize(); side_cam(dur, x0)


# 11 "So it feels every bump."  - a red ring flashes round the gyro at every bump (the beeps sit on the same times)
def s11(dur):
    from story4.scenes import bumps
    x0 = X0['gunner2'][11]; drive, gun, _ = G.base(dur, x0, ghost=True); level_line(dur)
    gy = bpy.data.objects.get('gyro')
    if gy:
        rm = K.mat('pulse', (1, 0.1, 0.05), 0, 0.3, emit=(1.0, 0.08, 0.03), es=30)
        bpy.ops.mesh.primitive_torus_add(major_radius=0.55, minor_radius=0.06); ring = bpy.context.object; ring.name = 'pulse'
        ring.data.materials.append(rm); ring.parent = gy; ring.rotation_euler = (math.radians(90), 0, 0)
        ring.scale = (0.001,) * 3; ring.keyframe_insert('scale', frame=1)
        for tb in bumps.times('gunner2', 11, dur):
            f = 1 + int(tb * K.FPS)
            for df, s in ((-1, 0.001), (0, 1.0), (3, 1.35), (6, 0.001)):
                ring.scale = (s,) * 3; ring.keyframe_insert('scale', frame=max(1, f + df))
    G.stylize(); side_cam(dur, x0, dist=3.2)


def arrows(drive, gun, up_fn):
    """red arrow on the hull nose, yellow on the gun: up_fn(t) -> (hull_dir, gun_dir) each +1 up, -1 down, 0 hidden"""
    hm = G.flat('arw_hull', (0.9, 0.05, 0.03), 0.3, emit=(0.9, 0.04, 0.02), es=1.2); gm = G.flat('arw_gun', (1.0, 0.75, 0.0), 0.3, emit=(1.0, 0.7, 0.0), es=1.2)
    ah = K.cone((0, 0, 0), 0.7, 0.0, 1.3, hm, v=4, name='arw_hull'); ah.parent = drive; ah.location = (-2.3, -1.6, 2.6)
    ag = K.cone((0, 0, 0), 0.55, 0.0, 1.1, gm, v=4, name='arw_gun'); ag.parent = gun; ag.location = (-2.0, -0.3, -0.75)
    for o in (ah, ag): o['no_ink'] = 1
    for f in range(0, 10 ** 6):
        t = f / K.FPS
        if t > K.BEAT.get('dur', 3.0) + 0.1: break
        hd, gd = up_fn(t)
        for o, d in ((ah, hd), (ag, gd)):
            o.scale = (1, 1, 1) if d else (0.001,) * 3; o.rotation_euler = (0, 0, 0) if d >= 0 else (math.pi, 0, 0)
            o.keyframe_insert('scale', frame=1 + f); o.keyframe_insert('rotation_euler', frame=1 + f)
    for o in (ah, ag):
        for fc in K.fcurves(o):
            for kp in fc.keyframe_points: kp.interpolation = 'CONSTANT'


# 12 "Then motors push the gun the other way."  - arrows: hull one way, gun the other, flipping with every bump
def s12(dur):
    x0 = -300.0; drive, gun, _ = G.base(dur, x0, ghost=True)
    def up(t):
        u = (S.pose(t + 0.02, x0)[1] - S.pose(t - 0.02, x0)[1]) > 0
        return (1, -1) if u else (-1, 1)
    arrows(drive, gun, up); G.stylize(); side_cam(dur, x0, dist=13.0, h=1.8, lens=30)


def scripted(dur, x0, sign):
    """13/14: the hull pitch is SCRIPTED to the words: nose moves on 'nose ...', the gun's counter-move shows on 'gun'"""
    drive, gun, _ = G.base(dur, x0, ghost=True)
    tn, tg = K.wl('nose', 0.0), K.wl('gun', 0.8)
    p0 = -0.02 * sign; p1 = 0.15 * sign; el = S.gun_elev(0, x0)
    for f in range(N(dur) + 1):
        t = f / K.FPS; p = smooth(p0, p1, tn + 0.05, tn + 0.55, t)
        drive.rotation_euler = (0, p, 0); drive.keyframe_insert('rotation_euler', frame=1 + f)
        gun.rotation_euler = (0, el - p, 0); gun.keyframe_insert('rotation_euler', frame=1 + f)
    arrows(drive, gun, lambda t: (sign if t >= tn else 0, -sign if t >= tg else 0))
    G.stylize(); side_cam(dur, x0, dist=13.0, h=1.6, lens=30)


# 13 "Nose up, gun down."
def s13(dur): scripted(dur, -330.0, +1)


# 14 "Nose down, gun up."
def s14(dur): scripted(dur, -350.0, -1)


# 15 "The tank bucks like a wild horse, but the gun stays locked."  - laser from the barrel stays on the enemy
def s15(dur):
    x0 = -280.0; drive, gun, muzzle = G.base(dur, x0); G.crew_all(drive, dur)
    lm = K.mat('laser', (1.0, 0.1, 0.05), 0.0, 0.3, emit=(1.0, 0.08, 0.03), es=25.0)
    las = K.cyl((0, 0, 0), 0.03, 1.0, lm, rot=(0, math.radians(90), 0), name='laser')
    tl = K.wl('but', dur * 0.5)
    for f in range(N(dur) + 1):
        t = f / K.FPS; bpy.context.scene.frame_set(1 + f); m = muzzle(); d = S.TARGET - m
        las.location = m + d / 2; las.scale = (1, 1, d.length if t >= tl - 0.1 else 0.001)
        las.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
        for dp in ('location', 'scale', 'rotation_euler'): las.keyframe_insert(dp, frame=1 + f)
    G.stylize(); T = G.TT(x0)
    A_ = lambda u, t: ((T(t).x + 2.0 - 2 * u, -8.0, T(t).z + 1.2), (T(t).x - 1.0, 0, T(t).z + 1.4))
    B_ = lambda u, t: ((T(t).x - 5.0 - 1.5 * u, -9.5, T(t).z + 2.2), (T(t).x - 4.0, 0, T(t).z + 1.6))
    multi_cam([(0, tl, A_, 22, 0.05), (tl, dur, B_, 26, 0.0)], dur)


# 16 "Now the enemy sits perfectly still."  - the sight is steady: dead centre
def s16(dur): scope(dur, lambda t: 0.004 * math.sin(t * 7), lambda t: 0.003 * math.sin(t * 5))


# 17 radio "Gunner! Fire!"  - commander shouts, gunner tenses
def s17(dur):
    x0 = -380.0; drive, gun, _ = G.base(dur, x0); G.battle_light(drive); G.xray_hull(drive)
    r = (K.BEAT.get('radio') or [[None, None, 0.15]])[0][2]
    G.crew_all(drive, dur, talk_cmd=[(r, r + 0.8)], sweat=True, shake=0.8); G.stylize()
    A_ = lambda u, t: (S.hullpt(t, x0, (-2.1 + 0.3 * u, -1.5, 2.25)), S.hullpt(t, x0, (-0.5, -0.05, 2.0)))       # in front: both faces
    multi_cam([(0, dur, A_, 22, 0.012)], dur)


# 18 radio "On the way!" then the blast (slow motion: the camera holds, flash + shake in compose)
def s18(dur):
    x0 = -400.0; tf = float(K.BEAT.get('fire', 0.75))
    drive, gun, muzzle = G.base(dur, x0, fire_at=tf); G.battle_light(drive)
    p = S.flash(muzzle, tf); S.shell_and_hit(p, tf, tf + 3.0)
    for o in bpy.data.objects:
        if o.name.startswith('smoke'):
            for sl in o.material_slots:
                n = sl.material.node_tree.nodes.get('Principled Volume') if sl.material else None
                if n: n.inputs['Density'].default_value = 0.3
    G.stylize(); T = G.TT(x0)
    A_ = lambda u, t: ((T(t).x - 11.0 + 1.0 * u, -6.5, T(t).z + 1.5), (T(t).x - 3.2, 0, T(t).z + 1.7))
    multi_cam([(0, dur, A_, 24, 0.01)], dur, jolts=[(tf, 0.3)])


def burn_and_blast(dur, th):
    S.shell_and_hit(Vector((S.TARGET.x + 80, S.TARGET.y, S.TARGET.z + 0.5)), max(0.0, th - 0.3), th + 0.1)
    G.burn(th, dur)
    bm = bpy.data.materials.get('blast')                       # orange fireball, not a white sun
    if bm:
        for n in bm.node_tree.nodes:
            for k_, v_ in (('Emission Strength', 3.0), ('Emission Color', (1.0, 0.35, 0.05, 1)), ('Base Color', (1.0, 0.35, 0.05, 1))):
                if k_ in n.inputs:
                    try: n.inputs[k_].default_value = v_
                    except Exception: pass
    b = bpy.data.objects.get('blast')
    if b:
        for fc in K.fcurves(b):
            for kp in fc.keyframe_points: kp.co[1] *= 0.6; kp.handle_left[1] *= 0.6; kp.handle_right[1] *= 0.6
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.name.startswith('blastL'):
            for fc in K.fcurves(o.data):
                for kp in fc.keyframe_points: kp.co[1] *= 0.08; kp.handle_left[1] *= 0.08; kp.handle_right[1] *= 0.08


# 19 "Direct hit."  - the shell lands on the enemy tank
def s19(dur):
    th = float(K.BEAT.get('hitat', 0.3))
    G.world(); G.ground(); G.enemy(); burn_and_blast(dur, th); G.stylize()
    A_ = lambda u, t: (E + Vector((22 - 4 * u, -12 + 2.5 * u, 3.0 + 0.5 * u)), E + Vector((0, 0, 1.8)))
    multi_cam([(0, dur, A_, 38, 0.02)], dur, jolts=[(th + 0.05, 0.25)])


# 20 "Tanks have fought like this since World War Two. Today, almost every tank has one."  - drone rises, we roll on
def s20(dur):
    x0 = -430.0; G.world(); G.ground(); G.enemy(); S.tank_rig(dur, x0=x0); G.burn(-3.0, dur); G.stylize()
    T = G.TT(x0)
    B_ = lambda u, t: ((T(t).x + 12 + 10 * u, 9 + 8 * u, T(t).z + 3 + 16 * u), (T(t).x - 8 - 10 * u, 0, T(t).z + 1))
    multi_cam([(0, dur, B_, 26, 0.01)], dur)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12, s13, s14, s15, s16, s17, s18, s19, s20]
