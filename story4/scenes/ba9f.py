"""WITNESS BA9 full film (~5 min, characters only). Beats 0-9 = the panic minute (ba9p), then acts 2-5:
restart attempts, the broken oxygen mask, the dive, the relight at 13,500 ft, the blue fire coming back, the blind
landing at Jakarta. Timeline witness/ba9f/shots.json (made by witness/ba9f/make.py with the script)."""
import bpy, math, os, random, tempfile
from mathutils import Vector, Matrix
from story4 import kit as K
from story4.scenes import ba9t as B
from story4.scenes import ba9p as P
from witness import crew

TMP = tempfile.gettempdir()
CAP_FACE, FO_FACE, ENG_FACE = (-0.59, -5.97, 3.07), (0.59, -5.97, 3.07), (0.9, -6.98, 3.06)


# ------------------------------------------------------------------ cockpit shot helpers
def _cockpit(dur, fire=0.0, engines='dead', live=None, warning=None, fire_keys=None):
    B.night(moon_dir=(0.3, 1.0, 0.25), moon=0.3); B.cloud_sea(dur=dur); r = B.plane(windows=2.0)
    B.engines(r, engines, dur, live=live); B.cockpit_light()
    if fire or fire_keys: B.windscreen_fire(dur, fire_keys or [(0, fire), (dur, fire)])
    B.cockpit_cam(0.1); bpy.data.objects.remove(bpy.context.scene.camera)
    if warning is not None: P.master_warning(warning, dur)
    K.point('eng_fill', (0.35, -6.55, 3.35), 5, (1.0, 0.78, 0.55), r=0.25)
    return r


def cam_captain(dur, push=0.08, jolts=()):
    P.cut_cam([(0, dur, (-0.2, -5.5, 3.12), (-0.2 - 0.6 * push, -5.5 - push, 3.1), CAP_FACE, CAP_FACE, 30, 0.004)], dur, jolts=jolts)


def cam_fo(dur, push=0.08, jolts=(), lens=27):
    P.cut_cam([(0, dur, (0.27, -5.5, 3.16), (0.27 + 0.4 * push, -5.5 - push, 3.15), (0.6, -5.97, 3.12), (0.6, -5.97, 3.12), lens, 0.004)], dur, jolts=jolts)


def cam_engineer(dur, push=0.06, jolts=()):
    P.cut_cam([(0, dur, (0.95, -6.25, 3.26), (0.96, -6.25 - push, 3.25), (0.9, -6.98, 3.18), (0.9, -6.98, 3.18), 30, 0.004)], dur, jolts=jolts)


ENG_HEAD = (0.85, -6.99, 3.15)


def seg_eng(t0, t1, push=0.04):     # the engineer's FACE when he turns to the captain (yaw < 0 = towards the front); cam ahead of him
    tg = (ENG_HEAD[0] - 0.07, ENG_HEAD[1] + 0.03, ENG_HEAD[2])       # r39: 3/4 front from ahead-right (yaw ~+90 turns him to the front)
    return (t0, t1, (1.05, -6.5, 3.27), (1.05 - 0.4 * push, -6.5 - push, 3.26), tg, tg, 26, 0.003)


def seg_cap(t0, t1, push=0.08):
    return (t0, t1, (-0.2, -5.5, 3.12), (-0.2 - 0.6 * push, -5.5 - push, 3.1), CAP_FACE, CAP_FACE, 30, 0.004)


def cam_two(dur, jolts=()):
    P.cut_cam([(0, dur, (0.0, -5.38, 3.28), (0.0, -5.45, 3.26), (0, -6.1, 3.0), (0, -6.1, 3.0), 13, 0.005)], dur, jolts=jolts)


def cam_behind(dur, jolts=(), look=(0, -4.4, 2.6)):
    P.cut_cam([(0, dur, (0.05, -7.0, 3.48), (0.0, -6.8, 3.44), look, look, 20, 0.003)], dur, jolts=jolts)


def crew3(dur, cap=(), fo=(), eng=(), cap_arms='yoke', fo_arms='throttle', eng_arms='panel'):
    P.panic_crew(dur, cap=cap, fo=fo, eng=eng, cap_arms=cap_arms, fo_arms=fo_arms, eng_arms=eng_arms)


TENSE = {'lean': 0.28, 'yaw': 0, 'pitch': 6, 'shake': 0.6}


def k(t, **kw): return (t, kw)


# ------------------------------------------------------------------ engineer's gauges (start attempts, relight)
def gauges(dur, curves, lamps_off=None, title='N2 %'):
    """curves: {engine: fn(t) -> 0..1 needle}; lamps_off: {engine: t} the FAIL lamp goes dark (engine running again)"""
    K.studio(world=(0.004, 0.004, 0.005))
    K.box((0, 0.03, 0.0), (1.4, 0.04, 0.8), K.mat('panel', (0.035, 0.037, 0.04), 0.2, 0.55), bevel=0.004)
    metal = K.brushed('bezel', col=(0.18, 0.18, 0.19), rough=0.35)
    needle_m = K.mat('needle', (0.95, 0.95, 0.9), emit=(1.0, 0.95, 0.85), es=0.6)
    lamps_off = lamps_off or {}
    for kx, n in enumerate((1, 2, 3, 4)):
        x = -0.36 + kx * 0.24
        for row, (lab, z, mx, st) in enumerate(((title, 0.1, 100, 10), ('EGT', -0.16, 1000, 100))):
            fp = os.path.join(TMP, f'ba9f_g{row}{n}.png'); B.gauge_face(fp, lab, n, maxv=mx, step=st)
            B.tex_plane((x, -0.017, z), (0.2, 0.2), fp, emit=0.5, name=f'g{row}{n}')
            K.cyl((x, 0.0, z), 0.106, 0.03, metal, rot=(math.radians(90), 0, 0), name='bezel')
            piv = K.empty((x, -0.024, z), name='needlepiv')
            nd = K.box((0, 0, 0.035), (0.007, 0.003, 0.085), needle_m, name='needle'); nd.parent = piv
            fn = curves.get(n, lambda t: 0.05)
            for f in range(0, int(dur * K.FPS) + 1, 2):
                t = f / K.FPS; v = fn(max(0.0, t - 0.15 * row)) * (0.9 if row else 1.0) + 0.004 * math.sin(t * 7 + n + row)
                piv.rotation_euler = (0, math.radians(-135 + 270 * v), 0); piv.keyframe_insert('rotation_euler', frame=1 + f)
        lp = os.path.join(TMP, f'ba9f_l{n}.png'); B.lamp_face(lp, f'ENG {n} FAIL')
        _, pb = B.tex_plane((x, -0.012, 0.25), (0.16, 0.06), lp, emit=2.5, name=f'lamp{n}', rough=0.6)
        if n in lamps_off:
            for t, v in ((0, 2.5), (lamps_off[n], 2.5), (lamps_off[n] + 0.08, 0.0)):
                pb.inputs['Emission Strength'].default_value = v; pb.inputs['Emission Strength'].keyframe_insert('default_value', frame=1 + int(t * K.FPS))
    K.area('flood', (-0.9, -1.2, 0.9), 0.6, 0.4, (1.0, 0.8, 0.55), tgt=(0, 0, 0))
    return K


def spool(t0, peak, t1, after=0.04):
    """N2 needle: rises from t0 toward peak, sags back from t1 (failed start) -> fn(t)"""
    def f(t):
        if t < t0: return after
        if t < t1: return after + (peak - after) * (1 - math.exp(-(t - t0) * 1.4))
        v1 = after + (peak - after) * (1 - math.exp(-(t1 - t0) * 1.4)); return after + (v1 - after) * math.exp(-(t - t1) * 1.1)
    return f


def runup(t0, top=0.92, after=0.04):
    return lambda t: after if t < t0 else after + (top - after) * (1 - math.exp(-(t - t0) * 0.9))


# ------------------------------------------------------------------ act 2: falling
def f_start_try(dur):        # "Fuel on. Ignition on. Starting number four..."  (needle creeps up, sags)
    gauges(dur, {4: spool(1.2, 0.34, 4.0), 1: lambda t: 0.04, 2: lambda t: 0.05, 3: lambda t: 0.04})
    c = B.cam(46)
    K.path_cam(c, lambda u: ((0.3 - 0.06 * u, -1.25 + 0.25 * u, 0.12), (0.36, 0.0, 0.1)), dur, shake=0.0015)


def f_no_light(dur):         # engineer: "Nothing. No light."  captain: "Again."
    _cockpit(dur, fire=0.7, warning=0.0)
    crew3(dur, cap=[k(0, **TENSE), k(2.6, yaw=-40), k(3.8, yaw=-40), k(4.3, yaw=0)],
          fo=[k(0, lean=0.3, pitch=8, shake=0.6)],
          eng=[k(0, lean=0.34, yaw=0, pitch=14, body=0.5, shake=0.8), k(0.4, yaw=85, body=0.6, pitch=4), k(3.0, yaw=80, pitch=2), k(3.6, yaw=0, pitch=16)])
    K.point('eng_face', (1.02, -6.55, 3.3), 4, (1.0, 0.8, 0.6), r=0.2)
    c = P.cut_cam([seg_eng(0, 3.2), seg_cap(3.2, dur)], dur, jolts=[(0.6, 0.006)]); c.data.clip_start = 0.1


def altimeter_face(path):
    from PIL import Image, ImageDraw, ImageFont
    S = 512; im = Image.new('RGB', (S, S), (6, 6, 7)); d = ImageDraw.Draw(im); c = S / 2
    d.ellipse((8, 8, S - 8, S - 8), fill=(14, 14, 15), outline=(60, 60, 62), width=6)
    fs = ImageFont.truetype(K.FONT, 60)
    for i in range(50):
        a = math.radians(360 * i / 50); big = i % 5 == 0
        r0, r1 = (c - 30, c - 80) if big else (c - 30, c - 55)
        d.line((c + r0 * math.sin(a), c - r0 * math.cos(a), c + r1 * math.sin(a), c - r1 * math.cos(a)), fill=(235, 235, 228), width=8 if big else 3)
        if big: d.text((c + (c - 125) * math.sin(a), c - (c - 125) * math.cos(a)), str(i // 5), font=fs, fill=(235, 235, 228), anchor='mm')
    d.text((c, c + 70), 'ALT', font=ImageFont.truetype(K.FONT, 40), fill=(200, 200, 190), anchor='mm')
    d.rectangle((c - 34, c - 120, c + 34, c - 86), fill=(0, 0, 0))
    im.save(path)


def f_altimeter(dur, ft0=26800, rate=-2200):   # the altimeter unwinding; card 26,000 FT
    K.studio(world=(0.004, 0.004, 0.005))
    K.box((0, 0.03, 0.0), (0.8, 0.04, 0.8), K.mat('panel', (0.035, 0.037, 0.04), 0.2, 0.55), bevel=0.004)
    fp = os.path.join(TMP, 'ba9f_alt.png'); altimeter_face(fp)
    B.tex_plane((0, -0.017, 0), (0.3, 0.3), fp, emit=0.5, name='alt')
    K.cyl((0, 0.012, 0), 0.16, 0.03, K.brushed('bezel', col=(0.18, 0.18, 0.19), rough=0.35), rot=(math.radians(90), 0, 0))
    wm = K.mat('needle', (0.95, 0.95, 0.9), emit=(1.0, 0.95, 0.85), es=0.6)
    p100 = K.empty((0, -0.026, 0)); K.box((0, 0, 0.055), (0.008, 0.003, 0.13), wm).parent = p100
    p1k = K.empty((0, -0.024, 0)); K.box((0, 0, 0.035), (0.016, 0.003, 0.08), wm).parent = p1k
    for f in range(0, int(dur * K.FPS) + 1):
        t = f / K.FPS; ft = ft0 + rate * t * 2.4          # sped up x2.4 so the needle visibly unwinds
        p100.rotation_euler = (0, math.radians(360 * (ft % 1000) / 1000), 0); p100.keyframe_insert('rotation_euler', frame=1 + f)
        p1k.rotation_euler = (0, math.radians(360 * (ft % 10000) / 10000), 0); p1k.keyframe_insert('rotation_euler', frame=1 + f)
    K.area('flood', (-0.6, -0.9, 0.6), 0.5, 0.35, (1.0, 0.8, 0.55), tgt=(0, 0, 0))
    K.point('red', (0.25, -0.3, 0.3), 0.6, (1.0, 0.05, 0.02), r=0.05)
    c = B.cam(55)
    K.path_cam(c, lambda u: ((0.05 - 0.04 * u, -0.95 + 0.2 * u, 0.02), (0.0, 0.0, 0.0)), dur, shake=0.002)


def f_radio(dur):            # FO on the radio: "Jakarta, Speedbird Nine, descending through two-six-zero."
    _cockpit(dur, fire=0.6, warning=0.0)
    crew3(dur, cap=[k(0, **TENSE)], fo=[k(0, lean=0.3, pitch=4, shake=0.5, arms='throttle'), k(3.0, pitch=10)],
          eng=[k(0, lean=0.3, pitch=12, body=0.5, shake=0.6)])
    cam_fo(dur, push=0.1, lens=30)


def f_glide_side(dur):       # outside: the dark jet sliding down the moonlit sky (Jakarta: "...say again...")
    B.night(moon_dir=(-0.3, 0.9, 0.22), moon=0.45); B.cloud_sea(dur=dur, speed=90); r = B.plane(windows=1.5)
    B.bob(r, dur, amp=0.15, pitch=-3.0); B.engines(r, 'dead', dur)
    c = B.cam(40)
    K.path_cam(c, lambda u: ((-60 + 18 * u, 10 - 40 * u, 4 - 8 * u), (0, -26, -2 - 3 * u)), dur)


def _pax(seat_list, acts_list=None, face=math.pi / 2, seed=40, arms='lap', names=None):
    """near passengers with faces (cast members), seated; acts per person"""
    from story4 import mocap
    out = []
    for i, (x, y) in enumerate(seat_list):
        nm = (names or B.PAX)[i % len(names or B.PAX)]
        a, objs = crew.seated(nm, (x, y + 0.1, -0.7), face, 400, arms=arms, seed=seed + i, idle=1.0,
                              acts=(acts_list[i] if acts_list else None))
        bpy.context.scene.frame_set(1); bpy.context.view_layer.update(); hd = crew.head_pos(a)
        tgt = Vector((x, y + 0.24, -0.1)); d = tgt - hd
        for o in [o for o in objs if o.parent is None or o.parent not in objs]: o.location += d
        out.append(a)
    return out


def f_note(dur):             # cabin, masks hanging, haze: "I'm writing to my kids. Just in case."  (faces, from the front)
    B.night(moon=0.2); B.plane(windows=0.0)
    B.cabin(haze=0.1, lights=0.7, real_seats=[], sphere_from=99)
    B.masks(dur, t_drop=-5.0, rows=B.ROWS[6:12])
    near = [(-0.95, B.ROWS[8]), (-0.45, B.ROWS[8])]
    _thin_silhouettes(B.ROWS[8])
    _pax(near, [[k(0, lean=0.25, pitch=22, shake=0.3)], [k(0, lean=0.05, yaw=-25, pitch=4, shake=0.2), k(3.5, yaw=-35)]])
    hy = B.ROWS[8] + 0.24
    K.point('pax_fill', (-0.3, hy + 1.1, 0.4), 6, (1.0, 0.85, 0.65), r=0.3)
    c = B.cam(35)
    K.path_cam(c, lambda u: ((-0.55 + 0.08 * u, hy + 1.15 - 0.3 * u, 0.02), (-0.72, hy, -0.12)), dur, shake=0.003)
    _debug_cam(c)


def f_mask(dur):             # FO's oxygen mask is broken: "My mask... it's not working. I can't get any air!"
    _cockpit(dur, fire=0.5, warning=0.0)
    crew3(dur, cap=[k(0, **TENSE), k(3.4, yaw=-45), k(dur, yaw=-45)],
          fo=[k(0, lean=0.2, pitch=0, shake=1.0, arms='pa'), k(0.8, lean=0.36, pitch=14, shake=1.4), k(2.0, yaw=-20, pitch=-6), k(3.0, yaw=10, pitch=10)],
          eng=[k(0, lean=0.3, pitch=12, body=0.5, shake=0.6)])
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    arm = min(arms, key=lambda a: (crew.head_pos(a) - Vector(FO_FACE)).length)   # the FO = head nearest the right seat
    print('dbg o2 mask on', arm.name, tuple(round(v, 2) for v in crew.head_pos(arm)))
    oxygen_mask(arm)
    cam_fo(dur, push=0.1, jolts=[(0.8, 0.008)])


def oxygen_mask(arm):
    """crew quick-don mask over nose and mouth (black rubber cup, hose, thin straps), parented to the head bone so it
    follows every head move. Placed at frame 1 where the FO faces the nose (+Y)."""
    from story4 import mocap
    tb = mocap.find_bones(arm)
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    hd = crew.head_pos(arm)
    rub = K.mat('mask_rubber', (0.025, 0.025, 0.027), 0.0, 0.5)
    strap = K.mat('mask_strap', (0.08, 0.08, 0.085), 0.0, 0.6)
    mouth = hd + Vector((0.0, 0.1, -0.035))
    cup = K.cone(tuple(mouth + Vector((0, 0.025, 0))), 0.042, 0.026, 0.055, rub, rot=(-math.pi / 2, 0, 0), name='o2cup')
    valve = K.cyl(tuple(mouth + Vector((0, 0.058, -0.004))), 0.014, 0.02, rub, rot=(-math.pi / 2, 0, 0), name='o2valve')
    hose = K.line(tuple(mouth + Vector((0, 0.06, -0.015))), tuple(mouth + Vector((0.12, 0.05, -0.38))), 0.011, rub, name='o2hose')
    parts = [cup, valve, hose]
    for sx in (-1, 1):
        parts.append(K.line(tuple(mouth + Vector((0.035 * sx, 0.02, 0.0))), tuple(hd + Vector((0.075 * sx, -0.02, 0.03))), 0.004, strap, name='o2strap'))
    for o in parts:
        mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = tb['head']; o.matrix_world = mw


def f_dive(dur):             # outside: nose down, diving for thicker air (chase camera rides with the jet, the clouds rush up)
    B.night(moon_dir=(0.5, -0.7, 0.25), moon=0.4); B.cloud_sea(z=-420, dur=dur, speed=150); r = B.plane(windows=2.0)
    B.engines(r, 'dead', dur)
    c = B.cam(30); c.parent = r; K.look_at(c, (30, 46, 14), (0, -22, -5))
    for f in range(0, int(dur * K.FPS) + 1, 2):
        t = f / K.FPS; u = K.ease(t / dur)
        r.rotation_euler = (math.radians(-5 - 11 * u), math.radians(4 * math.sin(t * 0.6)), 0)
        r.location = (0, 0, -22 * t - 14 * t * u); r.keyframe_insert('rotation_euler', frame=1 + f); r.keyframe_insert('location', frame=1 + f)


def f_mountains(dur):        # captain, close: "If nothing starts by twelve thousand, we turn south. Out to sea."
    _cockpit(dur, fire=0.5, warning=0.0)
    crew3(dur, cap=[k(0, lean=0.22, yaw=0, pitch=2, shake=0.4), k(2.0, yaw=-12), k(5.5, yaw=0, pitch=8)],
          fo=[k(0, lean=0.25, yaw=0, pitch=4, shake=0.4)], eng=[k(0, lean=0.3, pitch=12, body=0.5, shake=0.6)])
    cam_captain(dur, push=0.12)


def f_ditch(dur):            # engineer: "Ditching? At night? In this swell?"  captain: "I know, Barry."
    _cockpit(dur, fire=0.5, warning=0.0)
    crew3(dur, cap=[k(0, **TENSE), k(3.6, yaw=-50), k(dur, yaw=-50)],
          fo=[k(0, lean=0.25, pitch=6, shake=0.4)],
          eng=[k(0, lean=0.3, yaw=0, pitch=10, body=0.5, shake=0.8), k(0.4, yaw=100, body=0.7, pitch=-2), k(dur, yaw=98)])
    K.point('eng_face', (1.02, -6.55, 3.3), 4, (1.0, 0.8, 0.6), r=0.2)
    c = P.cut_cam([seg_eng(0, 4.0), seg_cap(4.0, dur, push=0.1)], dur); c.data.clip_start = 0.1


def f_cabin_wide(dur):       # attendant (off): "Life jackets on. Don't inflate them inside the aircraft."
    B.night(moon=0.2); B.plane(windows=0.0)
    B.cabin(haze=0.11, lights=0.75, real_seats=[], sphere_from=99)
    jy = B.ROWS[11] + 1.6
    _, ah = P._seat_person(B.ATTENDANT, (-1.4, jy, -0.7), -math.pi / 2, dur,
                           [(0, {'lean': 0.2, 'yaw': -6, 'pitch': 2, 'shake': 0.3}), (2.4, {'yaw': 14, 'lean': 0.3}), (4.6, {'yaw': -10}), (dur, {'yaw': -12})],
                           head_to=(-1.4, jy - 0.05, -0.02), seed=7)
    K.point('att_fill', (-1.0, jy - 1.0, 0.45), 6, (1.0, 0.85, 0.65), r=0.3)
    tg = tuple(ah + Vector((0, -0.06, -0.03)))
    P.cut_cam([(0, dur, (ah.x + 0.3, ah.y - 1.4, ah.z + 0.03), (ah.x + 0.2, ah.y - 1.0, ah.z + 0.02), tg, tg, 32, 0.002)], dur)


def f_glide_moon(dur):       # outside: the silent jet against the moon, still falling (card)
    B.s10(dur)


# ------------------------------------------------------------------ act 3: relight
def f_start_again(dur):      # engineer close: "Starting number four... come on... come on..."
    _cockpit(dur, fire=0.4, warning=0.0)
    crew3(dur, cap=[k(0, lean=0.3, yaw=-30, pitch=4, shake=0.5)], fo=[k(0, lean=0.3, yaw=-25, pitch=4, shake=0.5)],
          eng=[k(0, lean=0.4, yaw=0, pitch=18, body=0.5, shake=1.0), k(dur, lean=0.45, pitch=20)])
    # reaction shots while the engineer (off screen) tries the start: captain's face, then the FO's
    cut = min(3.6, dur * 0.5)
    P.cut_cam([(0, cut, (-0.2, -5.5, 3.12), (-0.24, -5.56, 3.11), CAP_FACE, CAP_FACE, 30, 0.003),
               (cut, dur, (0.27, -5.5, 3.16), (0.3, -5.56, 3.15), (0.6, -5.97, 3.12), (0.6, -5.97, 3.12), 27, 0.003)], dur)


RELIGHT = {4: 1.6}


def f_relight(dur):          # outside, number four coughs and lights; card 13,500 FT
    B.night(moon_dir=(0.6, -0.6, 0.3), moon=0.35); B.cloud_sea(z=-260, dur=dur); r = B.plane(windows=2.5); B.bob(r, dur, amp=0.1)
    B.engines(r, 'dead', dur, live=RELIGHT)
    c = B.cam(34)
    K.path_cam(c, lambda u: ((34.0 - 2.0 * u, -48.0 + 2.0 * u, -1.2), (21.0, -36.0, -2.6)), dur, shake=0.006)


def f_yes(dur):              # front two-shot: "Yes!"  (they lean back, fists)
    _cockpit(dur, fire=0.25, live={4: -5})
    crew3(dur, cap=[k(0, lean=0.3, yaw=0, pitch=6, shake=0.3), k(0.3, lean=-0.1, pitch=-12, shake=0.0), k(dur, lean=-0.05)],
          fo=[k(0, lean=0.3, yaw=0, pitch=6, shake=0.3), k(0.4, lean=-0.08, yaw=-30, pitch=-8, shake=0.0)],
          eng=[k(0, lean=0.3, pitch=10, body=0.5), k(0.5, yaw=40, lean=0.1)])
    cam_two(dur)


def f_gauges_up(dur):        # needles climb: "Three's lit!  One!  Two! All four engines!"
    gauges(dur, {4: lambda t: 0.9, 3: runup(1.0), 1: runup(3.4), 2: runup(5.2)}, lamps_off={4: -1, 3: 1.4, 1: 3.8, 2: 5.6})
    c = B.cam(40)
    K.path_cam(c, lambda u: ((0.14 - 0.2 * u, -1.55 + 0.35 * u, 0.1 - 0.03 * u), (0.0, 0.0, 0.04)), dur, shake=0.001)


def f_climb(dur):            # outside: all four alive, the jet climbs past
    B.night(moon_dir=(-0.4, -0.8, 0.35), moon=0.4); B.cloud_sea(z=-240, dur=dur); r = B.plane(windows=3.0)
    B.engines(r, 'dead', dur, live={1: -5, 2: -5, 3: -5, 4: -5})
    B.bob(r, dur, amp=0.1, pitch=6.0)
    c = B.cam(28)
    K.path_cam(c, lambda u: ((-75 + 20 * u, 50 - 110 * u, -22 + 10 * u), (0, -25, 0)), dur)


def f_cheer(dur):            # cabin: passengers cheering (faces, from the front)
    B.night(moon=0.2); B.plane(windows=0.0)
    B.cabin(haze=0.07, lights=0.9, real_seats=[], sphere_from=99); B.masks(dur, t_drop=-5.0, rows=B.ROWS[6:12])
    seats = [(-0.95, B.ROWS[8]), (-0.45, B.ROWS[8]), (0.05, B.ROWS[8])]
    # no arm changes: the runner cast's arms tear when they switch pose (stretched sticks); relief is in heads and bodies
    acts = [[k(0, lean=0.2, pitch=12, shake=0.3), k(0.5, lean=0.0, pitch=-12, shake=0.0), k(1.6, yaw=25, pitch=-4), k(dur, yaw=30)],
            [k(0, lean=0.25, pitch=14, shake=0.3), k(0.7, lean=0.02, pitch=-16, shake=0.0), k(2.2, yaw=-20), k(dur, yaw=-25, pitch=-8)],
            [k(0, lean=0.2, pitch=10, shake=0.2), k(1.0, lean=0.0, pitch=-14), k(dur, pitch=-10, yaw=10)]]
    # man_south_asian's mesh blows up (1e12 m bbox) when his arms switch pose on the runner cast -> not in this shot
    _pax(seats, acts, names=['woman_young', 'man_african', 'woman_asian'])
    _thin_silhouettes(B.ROWS[8])
    hy = B.ROWS[8] + 0.24
    c = B.cam(30)
    # high and further forward so raised arms never reach the lens (runner cast arms are longer than the local stand-in)
    K.path_cam(c, lambda u: ((-0.42 + 0.08 * u, hy + 1.75 - 0.12 * u, 0.62), (-0.45, hy - 0.2, -0.15)), dur, shake=0.002)
    _debug_cam(c)


def _thin_silhouettes(y_row, aft=7.0, fwd=2.5):
    """front-facing cabin shots: the sphere silhouettes (made to be seen from behind) show blank faces, so clear them
    from the rows near the camera; the far ones stay, soft in the haze"""
    pre = ('head', 'hair', 'hairlong', 'ear', 'shoulders')
    gone = [o for o in bpy.data.objects if o.type == 'MESH' and o.name.split('.')[0] in pre and o.parent is None
            and y_row - aft < o.location.y < y_row + fwd and abs(o.location.z) < 1.0]
    for o in gone: bpy.data.objects.remove(o)
    print('dbg thinned silhouettes', len(gone))


def _debug_cam(c):
    # runner diagnosis: which meshes enclose the camera (a black frame means the lens is inside something)
    bpy.context.scene.frame_set(int(K.FPS * 2)); bpy.context.view_layer.update()
    p = c.matrix_world.translation
    for o in bpy.data.objects:
        if o.type != 'MESH' or o.hide_render: continue
        bb = [o.matrix_world @ Vector(v) for v in o.bound_box]
        lo = Vector([min(v[i] for v in bb) for i in range(3)]); hi = Vector([max(v[i] for v in bb) for i in range(3)])
        if all(lo[i] <= p[i] <= hi[i] for i in range(3)):
            print('dbg cam inside bbox of', o.name, tuple(round(v, 2) for v in lo), tuple(round(v, 2) for v in hi))
    print('dbg cam', tuple(round(v, 2) for v in p))


def f_pa_again(dur):         # captain PA, calm: "Ladies and gentlemen, we've managed to get the engines going again."
    B.s_pa(dur)


# ------------------------------------------------------------------ act 4: it comes back
def f_climbing(dur):         # FO: "Climbing through fifteen thousand."  (calm, from behind)
    _cockpit(dur, live={1: -5, 2: -5, 3: -5, 4: -5})
    crew3(dur, cap=[k(0, lean=0.1, pitch=0, shake=0.0)], fo=[k(0, lean=0.1, pitch=0, shake=0.0)], eng=[k(0, lean=0.2, pitch=10, body=0.5)])
    cam_behind(dur)


def f_its_back(dur):         # the glass sparkles blue again: "Look. It's back."
    _cockpit(dur, live={1: -5, 2: -5, 3: -5, 4: -5}, fire_keys=[(0, 0), (1.0, 0), (1.15, 0.6), (1.4, 0.2), (1.8, 0.9), (dur, 1.0)])
    crew3(dur, cap=[k(0, lean=0.1), k(1.3, lean=-0.1, pitch=-10, shake=0.4), k(2.4, yaw=8)],
          fo=[k(0, lean=0.1), k(1.4, lean=-0.08, pitch=-12, shake=0.4)], eng=[k(0, lean=0.2, pitch=10, body=0.5)])
    cam_behind(dur, jolts=[(1.15, 0.01)])


def f_surge(dur):            # outside: number two coughs fire and surges
    B.night(moon_dir=(0.6, -0.6, 0.3), moon=0.35); B.cloud_sea(z=-300, dur=dur); r = B.plane(windows=2.5); B.bob(r, dur, amp=0.12)
    B.engines(r, 'normal', dur, die={2: 1.2})
    c = B.cam(30)
    K.path_cam(c, lambda u: ((-15.0 + 1.0 * u, -50.0 + 2.0 * u, 2.5), (-11.9, -27.0, -3.0)), dur, shake=0.008)


def f_shut_down(dur):        # captain: "Shut it down. We go back down and we stay down."
    _cockpit(dur, fire=0.6, warning=0.0, live={1: -5, 3: -5, 4: -5})
    crew3(dur, cap=[k(0, lean=0.3, yaw=0, pitch=4, shake=0.6), k(0.5, arms='throttle')], fo=[k(0, lean=0.3, pitch=6, shake=0.5)],
          eng=[k(0, lean=0.3, pitch=10, body=0.5, shake=0.6)])
    cam_captain(dur, push=0.1, jolts=[(0.2, 0.006)])


def f_three(dur):            # outside wide: three engines, descending below the ash (card)
    B.night(moon_dir=(0.0, -1.0, 0.16), moon=0.4); B.cloud_sea(dur=dur, speed=110); r = B.plane(windows=2.0)
    B.engines(r, 'dead', dur, live={1: -5, 3: -5, 4: -5}); B.bob(r, dur, amp=0.12, pitch=-2.0)
    c = B.cam(45)
    K.path_cam(c, lambda u: ((70 - 20 * u, 300 - 30 * u, 25 - 6 * u), (0, -30, -8 - 8 * u)), dur)


# ------------------------------------------------------------------ act 5: blind landing
RUNWAY_Y0 = 3200.0       # runway threshold ahead of the nose at the start of the approach shots


def ground_lights(dur, y0, z0, speed=70.0, sink=3.6, seed=3):
    """Jakarta at night ahead and below: runway edge lights, approach light bars, scattered city lights; all move toward
    the jet (it is fixed at the origin) and rise as it sinks"""
    rnd = random.Random(seed); root = K.empty((0, 0, 0), name='ground')
    wm = K.mat('rwy', (1, 1, 1), emit=(1.0, 0.85, 0.6), es=400); gm = K.mat('appr', (1, 1, 1), emit=(1.0, 0.95, 0.85), es=600)
    cm = [K.mat(f'city{i}', (1, 1, 1), emit=c, es=120) for i, c in enumerate(((1.0, 0.7, 0.35), (1.0, 0.85, 0.6), (0.8, 0.9, 1.0)))]
    def dot(x, y, m, s=0.35):
        o = K.sphere((x, y, 0), s, m, name='lamp'); o.parent = root; o.visible_shadow = False
    for i in range(70):                    # runway edges (3 km)
        y = y0 + i * 45
        dot(-23, y, wm); dot(23, y, wm)
    for i in range(1, 30):                 # approach lights + crossbars
        y = y0 - i * 30; dot(0, y, gm, 0.5)
        if i % 5 == 0:
            for x in range(-15, 16, 5): dot(x, y, gm, 0.4)
    for i in range(900):                   # city
        x = rnd.uniform(-6000, 6000); y = y0 + rnd.uniform(-3500, 9000)
        if abs(x) < 300 and y0 - 1000 < y < y0 + 3500: continue
        dot(x, y, rnd.choice(cm), rnd.uniform(1.0, 3.0))
    gr = K.mat('ground', (0.01, 0.012, 0.01), 0.0, 0.9)
    bpy.ops.mesh.primitive_plane_add(size=40000, location=(0, y0 + 4000, -0.5)); g = bpy.context.object; g.data.materials.append(gr); g.parent = root
    for f in range(0, int(dur * K.FPS) + 1, 2):
        t = f / K.FPS; root.location = (0, -speed * t, z0 + sink * t); root.keyframe_insert('location', frame=1 + f)
    return root


def frosted_screen(clear_edge=True):
    """sandblasted windscreen: milky, scattering glass; a narrow clearer strip at the side edge"""
    m = bpy.data.materials.new('frosted'); m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    nt.nodes.remove(nt.nodes['Principled BSDF']); out = nt.nodes['Material Output']
    tr = nt.nodes.new('ShaderNodeBsdfGlass'); tr.inputs['Roughness'].default_value = 0.22; tr.inputs['IOR'].default_value = 1.0
    tl = nt.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs['Color'].default_value = (0.8, 0.8, 0.82, 1)
    mx = nt.nodes.new('ShaderNodeMixShader'); L(tr.outputs[0], mx.inputs[1]); L(tl.outputs[0], mx.inputs[2])
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60; nz.inputs['Detail'].default_value = 10
    L(tc.outputs['Object'], nz.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
    edge = nt.nodes.new('ShaderNodeMapRange'); edge.inputs['From Min'].default_value = 0.0; edge.inputs['From Max'].default_value = 0.12
    edge.inputs['To Min'].default_value = 0.15 if clear_edge else 0.75; edge.inputs['To Max'].default_value = 0.75
    L(sep.outputs['X'], edge.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; L(edge.outputs['Result'], mul.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['To Min'].default_value = 0.9; mr.inputs['To Max'].default_value = 1.05
    L(nz.outputs['Fac'], mr.inputs['Value']); L(mr.outputs['Result'], mul.inputs[1])
    L(mul.outputs[0], mx.inputs['Fac']); L(mx.outputs[0], out.inputs['Surface'])
    for i, (loc, rot, sz) in enumerate((((0, -4.25, 2.95), (math.radians(68), 0, 0), (3.4, 1.4)),
                                        ((-1.75, -5.6, 2.9), (math.radians(90), 0, math.radians(80)), (2.6, 1.2)),
                                        ((1.75, -5.6, 2.9), (math.radians(90), 0, math.radians(-80)), (2.6, 1.2)))):
        bpy.ops.mesh.primitive_plane_add(size=1, location=loc, rotation=rot); p = bpy.context.object
        p.scale = (sz[0], sz[1], 1); p.name = f'frost{i}'; p.visible_shadow = False; p.data.materials.append(m)


def _approach_set(dur, y0, z0):
    B.night(moon_dir=(0.3, 1.0, 0.2), moon=0.15); r = B.plane(windows=1.0, gear=True)
    B.engines(r, 'dead', dur, live={1: -5, 3: -5, 4: -5}); B.cockpit_light()
    B.cockpit_cam(0.1); bpy.data.objects.remove(bpy.context.scene.camera)
    frosted_screen(); ground_lights(dur, y0, z0)
    K.point('frost_glow', (0, -3.6, 3.0), 30, (1.0, 0.82, 0.6), r=1.5)      # city glow scattered in the milky glass
    K.point('eng_fill', (0.35, -6.55, 3.35), 4, (1.0, 0.78, 0.55), r=0.25)


def f_frosted(dur):          # captain: "I can't see a thing. It's like frosted glass."  (view out through the milky glass)
    _approach_set(dur, RUNWAY_Y0, -330)
    crew3(dur, cap=[k(0, lean=0.38, yaw=0, pitch=-4, shake=0.3), k(3.0, yaw=10)], fo=[k(0, lean=0.2, pitch=12, shake=0.2)],
          eng=[k(0, lean=0.3, pitch=10, body=0.5)])
    cam_behind(dur, look=(-0.3, -4.0, 2.75))


def f_callouts(dur):         # FO close: "No glide slope. I'll call it out. Four miles. Thirteen hundred feet."
    _approach_set(dur, RUNWAY_Y0 - 600, -300)
    crew3(dur, cap=[k(0, lean=0.38, pitch=-4, shake=0.3)], fo=[k(0, lean=0.22, yaw=0, pitch=16, shake=0.2), k(2.5, yaw=-20, pitch=6), k(4.5, yaw=0, pitch=16)],
          eng=[k(0, lean=0.3, pitch=10, body=0.5)])
    cam_fo(dur, push=0.06)


def f_edge(dur):             # captain peers through the clearer edge: "I can see the lights. Through the edge. Just."
    _approach_set(dur, RUNWAY_Y0 - 1600, -200)
    crew3(dur, cap=[k(0, lean=0.4, yaw=0, pitch=-4, shake=0.2), k(1.5, yaw=28, lean=0.45)], fo=[k(0, lean=0.22, pitch=14)],
          eng=[k(0, lean=0.3, pitch=10, body=0.5)])
    cam_captain(dur, push=0.06)


def f_short_final(dur):      # FO: "Two miles. Seven hundred. One mile."  (lights swelling in the glass)
    _approach_set(dur, RUNWAY_Y0 - 2300, -120)
    crew3(dur, cap=[k(0, lean=0.42, pitch=-4, shake=0.3)], fo=[k(0, lean=0.25, pitch=14, shake=0.3)], eng=[k(0, lean=0.3, pitch=10, body=0.5)])
    cam_behind(dur, look=(0.0, -4.0, 2.7))


def f_touchdown(dur, t_td=5.0):   # outside, low by the runway: the wheels hit, tyre smoke, she rolls out
    B.night(moon_dir=(0.3, 1.0, 0.2), moon=0.12); r = B.plane(windows=3.0, gear=True)
    B.engines(r, 'dead', dur, live={1: -5, 3: -5, 4: -5})
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ Vector(c)).z for o in r.children_recursive if o.type == 'MESH' and not o.hide_render for c in o.bound_box)
    g = ground_lights(0.1, -400, zmin, speed=0, sink=0)
    v = 72.0
    for f in range(0, int(dur * K.FPS) + 1):
        t = f / K.FPS
        y = v * (t - t_td) if t < t_td else v * (t - t_td) - 0.5 * 2.2 * (t - t_td) ** 2
        z = max(0.0, (t_td - t) * 2.6) if t < t_td else 0.0
        pitch = 3.0 if t < t_td else max(0.0, 3.0 - (t - t_td) * 1.5)
        r.location = (0, y, z); r.rotation_euler = (math.radians(pitch), 0, 0)
        r.keyframe_insert('location', frame=1 + f); r.keyframe_insert('rotation_euler', frame=1 + f)
    # tyre smoke at the main gear on touchdown
    sm = bpy.data.materials.new('tyresmoke'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.7, 0.7, 0.7, 1); vs.inputs['Density'].default_value = 0.6
    nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    for x in (-3.0, 3.0):
        o = K.sphere((x, -26.0, zmin + 0.8), 1.0, sm, name='smoke'); o.visible_shadow = False
        for t, s_, yy in ((0, 0.001, 0), (t_td - 0.02, 0.001, 0), (t_td + 0.1, 1.2, 0), (t_td + 1.2, 3.2, -6), (t_td + 2.4, 0.001, -14)):
            o.scale = (s_, s_ * 1.8, s_ * 0.8); o.location = (x, -26.0 + v * 0 + yy, zmin + 0.8)
            o.keyframe_insert('scale', frame=1 + int(t * K.FPS)); o.keyframe_insert('location', frame=1 + int(t * K.FPS))
    K.point('apron', (60, 0, zmin + 25), 60000, (1.0, 0.8, 0.55), r=6)
    c = B.cam(30)
    for f in range(int(dur * K.FPS) + 1):          # camera by the runway edge, panning with the jet
        t = f / K.FPS
        y = v * (t - t_td) if t < t_td else v * (t - t_td) - 0.5 * 2.2 * (t - t_td) ** 2
        z = max(0.0, (t_td - t) * 2.6)
        K.look_at(c, (85, -10 + 0.15 * y, zmin + 2.5), (0, y - 22, z + 1.0))
        c.keyframe_insert('location', frame=1 + f); c.keyframe_insert('rotation_euler', frame=1 + f)


def f_applause(dur):         # cabin: a second of silence, then applause
    f_cheer(dur)


def f_welcome(dur):          # captain PA: "Ladies and gentlemen... welcome to Jakarta."
    B.s_pa(dur)


def f_parked(dur):           # the jet standing on the dark runway, engines winding down; the cards
    B.night(moon_dir=(0.3, 1.0, 0.2), moon=0.12); r = B.plane(windows=3.5, gear=True)
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ Vector(c)).z for o in r.children_recursive if o.type == 'MESH' and not o.hide_render for c in o.bound_box)
    ground_lights(0.1, -800, zmin, speed=0, sink=0)
    K.point('apron', (50, 30, zmin + 30), 50000, (1.0, 0.8, 0.55), r=8)
    c = B.cam(40)
    K.path_cam(c, lambda u: ((55 - 10 * u, 60 - 8 * u, zmin + 2.0 + 1.0 * u), (0, -10, zmin + 5.0)), dur)


SHOTS = P.SHOTS + [f_start_try, f_no_light, f_altimeter, f_radio, f_glide_side, f_note, f_mask, f_dive, f_mountains, f_ditch,
                   f_cabin_wide, f_glide_moon, f_start_again, f_relight, f_yes, f_gauges_up, f_climb, f_cheer, f_pa_again,
                   f_climbing, f_its_back, f_surge, f_shut_down, f_three, f_frosted, f_callouts, f_edge, f_short_final,
                   f_touchdown, f_applause, f_welcome, f_parked]
