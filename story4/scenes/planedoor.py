"""What If (What If You channel): What If You Tried to Open a Plane Door Mid-Flight?  (edited reel, low-poly)
Facts (Live Science, 'Can You Open a Plane Door Midflight?'): above ~8,000 ft the cabin is pressurised higher than the
air outside; on a 767-size door that is about 10,700 kg of force (nearly two African elephants); the doors are plugs
that open INWARD first (pull in, turn, push out), so nobody can push one open in flight; below ~8,000 ft / on the
ground the pressure is equal and the door opens normally. Wikipedia 'Plug door'. Story: first3.json 'door'."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import gunner as G
from story4.scenes.stripes import L3, mcam, lerp, glassish

F = lambda t: 1 + int(round(t * K.FPS))
flat = G.flat
R = 2.4                                      # fuselage radius; cabin floor at z = 0, axis at z = 1.0
DOOR = Vector((0.0, -2.28, 1.05))            # door centre (left wall)


def sky(dark=False):
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['Generated'], sep.inputs[0]); ramp = nt.nodes.new('ShaderNodeValToRGB')
    ramp.color_ramp.elements[0].position = 0.0; ramp.color_ramp.elements[0].color = (0.75, 0.88, 1.0, 1)
    ramp.color_ramp.elements[1].position = 0.4; ramp.color_ramp.elements[1].color = (0.05, 0.25, 0.75, 1)
    nt.links.new(sep.outputs['Z'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 1.0
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.5; sun.color = (1.0, 0.95, 0.88); sun.angle = math.radians(3)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(45), 0, math.radians(150))


def clouds(n=60, z=-30.0, spread=300, seed=2, drift=None, dur=3.0):
    """flat white low-poly cloud clumps below / around; drift=(vx,vy): they slide past (plane speed feel)"""
    rnd = random.Random(seed); m = flat('cloud', (0.97, 0.98, 1.0), 0.9)
    for k in range(n):
        c = K.empty((rnd.uniform(-spread, spread), rnd.uniform(-spread, spread), z + rnd.uniform(-4, 4)), name='cloud')
        for j in range(rnd.randint(3, 6)):
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=rnd.uniform(4, 9), location=(rnd.uniform(-9, 9), rnd.uniform(-6, 6), rnd.uniform(0, 4)))
            o = bpy.context.object; o.name = 'cloudp'; o.data.materials.append(m); o.parent = c; o.scale = (1.4, 1.0, 0.6); o['no_ink'] = 1
        if drift:
            for t in (0, dur):
                c.location.x += 0 if t == 0 else drift[0] * dur; c.keyframe_insert('location', frame=F(t))
            for fc in K.fcurves(c):
                for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'


# ------------------------------------------------------------------ cabin interior
def cabin(door_glow=False):
    wall = flat('cabinwall', (0.88, 0.88, 0.86), 0.6); seat = flat('seat', (0.12, 0.28, 0.6), 0.7); carpet = flat('carpet', (0.25, 0.27, 0.32), 0.9)
    bpy.ops.mesh.primitive_cylinder_add(vertices=28, radius=R, depth=24, location=(0, 0, 1.0), rotation=(0, math.radians(90), 0))
    f = bpy.context.object; f.name = 'fuselage'; f.data.materials.append(wall); f['no_ink'] = 1
    K.box((0, 0, -0.05), (24, 4.4, 0.1), carpet, name='floor')
    for x in (-8, -6.5, -5, 3.5, 5, 6.5, 8):                               # seat rows (gap by the door)
        for y in (-1.5, -0.95, 0.95, 1.5):
            K.box((x, y, 0.25), (0.6, 0.5, 0.5), seat, bevel=0.04, name='seat'); K.box((x + 0.28, y, 0.75), (0.12, 0.5, 0.9), seat, bevel=0.04, name='seat')
    for sd in (-1, 1): K.box((0, sd * 1.65, 2.55), (24, 0.9, 0.5), flat('bin', (0.95, 0.95, 0.94), 0.5), bevel=0.05, name='bin')
    win = glassish('window', (0.75, 0.9, 1.0), 4.0, 0.9)
    for x in [k * 1.1 for k in range(-10, 11) if abs(k) > 1]:
        for sd in (-1, 1):
            w = K.box((x, sd * 2.31, 1.35), (0.32, 0.06, 0.45), win, bevel=0.1, name='window')
    dm = flat('door', (0.8, 0.82, 0.83), 0.45)
    door = K.empty(DOOR, name='doorpiv'); d = K.box((0, 0, 0), (1.07, 0.14, 1.9), dm, bevel=0.05, name='door'); d.parent = door
    dw = K.box((0, 0.02, 0.3), (0.3, 0.12, 0.42), win, bevel=0.1, name='window'); dw.parent = door
    hm = K.mat('handle', (0.75, 0.1, 0.08), 0.3, 0.35, emit=(1.0, 0.1, 0.05), es=0.0)
    hp = K.empty((0.0, 0.1, 0.38), name='handlepiv'); hp.parent = door
    h = K.box((0.0, 0.0, 0.0), (0.7, 0.09, 0.09), hm, bevel=0.03, name='handle'); h.parent = hp
    for sd in (-1, 1):
        b = K.box((sd * 0.55, 0.0, 0.0), (0.06, 0.1, 2.0), flat('doorframe', (0.55, 0.57, 0.6), 0.4), name='frame'); b.parent = door; b.location = (sd * 0.6, 0.03, 0)
    for nm, loc, e in (('cab1', (0, 0, 2.6), 400), ('cab2', (-5, 0, 2.6), 250), ('cab3', (5, 0, 2.6), 250)):
        L = bpy.data.lights.new(nm, 'AREA'); L.energy = e; L.size = 3; L.color = (1.0, 0.97, 0.92); o = bpy.data.objects.new(nm, L)
        bpy.context.scene.collection.objects.link(o); o.location = loc
    return door, hp, hm, dm


def legs(piv, col=(0.15, 0.17, 0.22)):
    """the crew figure is a bust: give it legs so it can stand"""
    m = flat('pants', col, 0.8); body = next(c for c in piv.children if c.name.startswith('body'))
    for sd in (-1, 1):
        l = K.cyl((0, sd * 0.09, -0.4), 0.075, 0.82, m, v=24, name='leg'); l.parent = body
        kn = K.sphere((0, sd * 0.09, 0.0), 0.08, m, name='el'); kn.parent = body
        s = K.sphere((-0.05, sd * 0.09, -0.83), 0.09, flat('shoe', (0.05, 0.05, 0.05), 0.6), name='shoe'); s.parent = body; s.scale = (1.5, 0.85, 0.55)
    hip = K.sphere((0, 0, 0.04), 0.16, m, name='el'); hip.parent = body; hip.scale = (0.9, 1.1, 0.6)


def passenger(loc, face, dur, talk=(), sweat=False, shirt=(0.1, 0.55, 0.35), seed=3, shake=0.2):
    old = dict(G.PAL); G.PAL['suit'] = shirt; G.PAL['helmet'] = (0.12, 0.08, 0.05)      # 'helmet' = hair
    try: piv, head = G.person(None, loc, face=face, scale=1.0, dur=dur, shake=shake, talk=talk, sweat=sweat, seed=seed, arms='levers')
    finally: G.PAL.clear(); G.PAL.update(old)
    for o in piv.children_recursive:
        if o.name.startswith('earcup'): o.hide_render = True
    legs(piv); return piv, head


def tug(piv, times, amp=0.12):
    """leans back hard on each pull (the door doesn't move)"""
    body = next(c for c in piv.children if c.name.startswith('body'))
    base = piv.location.copy()
    for t0, t1 in times:
        t = t0
        while t < t1:
            for dt, a in ((0, 0.0), (0.18, 1.0), (0.42, 0.3)):
                piv.location = base + Vector((0, amp * a, 0)); piv.rotation_euler = (math.radians(-10 * a), 0, piv.rotation_euler.z)
                piv.keyframe_insert('location', frame=F(t + dt)); piv.keyframe_insert('rotation_euler', frame=F(t + dt))
            t += 0.5


def in_cam(dur, segs):
    mcam(dur, segs)


def pressure_arrows(t0, dur, n=28, seed=3, to=DOOR):
    """yellow arrows streaming across the cabin and pressing on the door"""
    rnd = random.Random(seed); m = K.glow('push', (1.0, 0.78, 0.05), 3.0)
    for k in range(n):
        p0 = Vector((rnd.uniform(-1.6, 1.6), rnd.uniform(0.6, 2.0), rnd.uniform(0.3, 2.2)))
        p1 = Vector((to.x + rnd.uniform(-0.45, 0.45), to.y + 0.45, to.z + rnd.uniform(-0.8, 0.8)))
        a = K.cone((0, 0, 0), 0.12, 0.0, 0.35, m, v=4, name='arw'); a['no_ink'] = 1; d = (p1 - p0)
        a.rotation_euler = d.to_track_quat('Z', 'Y').to_euler(); tb = t0 + rnd.uniform(0, 0.6)
        a.scale = (0.001,) * 3; a.keyframe_insert('scale', frame=max(1, F(t0) - 1))
        while tb < dur:
            for dt, u, s in ((0, 0.0, 1.0), (0.55, 1.0, 1.0), (0.6, 1.0, 0.001)):
                a.location = p0.lerp(p1, u); a.scale = (s,) * 3; a.keyframe_insert('location', frame=F(tb + dt)); a.keyframe_insert('scale', frame=F(tb + dt))
            tb += 0.6


# ------------------------------------------------------------------ outside: the plane
def plane(loc=(0, 0, 0), dur=3.0, v=0.0):
    w = flat('planewhite', (0.95, 0.95, 0.96), 0.4); bl = flat('planeblue', (0.08, 0.25, 0.65), 0.5)
    root = K.empty(loc, name='plane')
    parts = [K.cyl((0, 0, 0), R, 26, w, rot=(0, math.radians(90), 0), v=24, name='pl'),
             K.cone((-14.5, 0, -0.2), R, 0.4, 3.0, w, rot=(0, math.radians(-90), 0), v=24, name='pl'),
             K.cone((15.5, 0, 0.5), R, 0.3, 5.0, w, rot=(0, math.radians(90), 0), v=24, name='pl'),
             K.box((15.8, 0, 3.6), (3.2, 0.3, 5.0), bl, bevel=0.1, name='pl'),
             K.box((1.0, 0, -1.4), (5.0, 34.0, 0.35), w, bevel=0.1, name='pl'),
             K.box((15.5, 0, 0.9), (2.4, 10.0, 0.25), w, bevel=0.1, name='pl')]
    for sd in (-1, 1): parts.append(K.cyl((-0.5, sd * 7.5, -2.3), 1.0, 3.6, flat('engine', (0.6, 0.62, 0.66), 0.4), rot=(0, math.radians(90), 0), v=16, name='pl'))
    win = flat('pwin', (0.1, 0.12, 0.18), 0.3)
    for k in range(-10, 12):
        parts.append(K.box((k * 1.1, -R + 0.02, 0.55), (0.3, 0.06, 0.4), win, bevel=0.08, name='pl'))
    parts.append(K.box((-11.6, -R + 0.05, 0.9), (0.8, 0.08, 0.5), win, name='pl'))
    dd = K.box((DOOR.x, -R + 0.03, -0.05), (1.07, 0.06, 1.9), flat('doorout', (0.85, 0.87, 0.9), 0.4), name='pl'); parts.append(dd)
    for o in parts: o.parent = root; o['no_ink'] = 1
    if v:
        for t in (0, dur): root.location.x = loc[0] - v * t; root.keyframe_insert('location', index=0, frame=F(t))
        for fc in K.fcurves(root):
            for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    return root, dd


def elephant(loc, face=0.0, s=1.0):
    g = flat('eleph', (0.3, 0.3, 0.33), 0.85); dk = flat('eleph_dk', (0.22, 0.22, 0.25), 0.85); tk = flat('tusk', (0.95, 0.93, 0.85), 0.5)
    e = K.empty(loc, rot=(0, 0, face), name='elephant'); e.scale = (s,) * 3
    parts = [K.sphere((0, 0, 1.9), 1.2, g, name='el')]; parts[0].scale = (1.45, 1.0, 0.95)
    parts.append(K.sphere((-1.7, 0, 2.4), 0.75, g, name='el'))
    for sd in (-1, 1):
        ear = K.sphere((-1.45, sd * 0.75, 2.5), 0.6, dk, name='el'); ear.scale = (0.25, 1.0, 1.1); parts.append(ear)
        parts.append(K.cone((-2.15, sd * 0.25, 2.0), 0.08, 0.02, 0.7, tk, rot=(0, math.radians(-120), 0), v=6, name='el'))
        for dx in (-0.8, 0.8): parts.append(K.cyl((dx, sd * 0.55, 0.6), 0.32, 1.3, g, v=8, name='el'))
    for k in range(4):
        parts.append(K.cyl((-2.25 - 0.05 * k, 0, 2.1 - 0.38 * k), 0.22 - 0.03 * k, 0.42, g, rot=(0, math.radians(-12 * k), 0), v=8, name='el'))
    for sd in (-1, 1):
        ey = K.sphere((-2.2, sd * 0.35, 2.65), 0.08, flat('eyeb', (0.02, 0.02, 0.02), 0.3), name='el'); parts.append(ey)
    for o in parts: o.parent = e; o['no_ink'] = 1
    return e


# ------------------------------------------------------------------ top-down cut (plug door diagram)
def plug_view(dur, keys, outside_arrows=True, red_x=None, ground=False):
    """2D-style top view of the door in the wall: the door is WIDER than its hole (stops overlap the frame).
    keys [(t, inward_m, turn_deg, out_m)] animate the door. The camera looks straight down."""
    sc = bpy.context.scene; sky(); bg = K.box((0, 0, -1.0), (30, 30, 0.1), flat('bgplate', (0.05, 0.12, 0.3) if not ground else (0.32, 0.34, 0.36), 0.9), name='bg')
    wall = flat('wallcut', (0.9, 0.9, 0.88), 0.5); stop = flat('stop', (1.0, 0.75, 0.05), 0.4)
    for sd in (-1, 1): K.box((sd * 2.2, 0, 0), (2.6, 0.35, 0.3), wall, name='wall')
    K.box((0, 1.6, 0.0), (6.0, 2.6, 0.05), flat('cabinfloor', (0.25, 0.27, 0.32), 0.9), name='cabinpl')
    d = K.empty((0, 0.0, 0.05), name='plug'); db = K.box((0, 0, 0), (1.5, 0.3, 0.3), flat('door', (0.8, 0.82, 0.83), 0.45), bevel=0.03, name='door'); db.parent = d
    for sd in (-1, 1):
        st = K.box((sd * 0.82, 0.05, 0), (0.22, 0.12, 0.32), stop, name='stop'); st.parent = d
    for t, inn, turn, out in keys:
        d.location = (0, inn - out, 0.05); d.rotation_euler = (0, 0, math.radians(turn)); d.keyframe_insert('location', frame=F(t)); d.keyframe_insert('rotation_euler', frame=F(t))
    if outside_arrows:
        m = K.glow('push', (1.0, 0.78, 0.05), 3.0)
        for k, x in enumerate((-0.5, 0.0, 0.5)):
            a = K.cone((x, 1.2, 0.2), 0.22, 0.0, 0.6, m, rot=(math.radians(90), 0, 0), v=4, name='arw'); a['no_ink'] = 1
            for t in [i * 0.1 for i in range(int(dur / 0.1) + 1)]:
                a.location.y = 1.25 - 0.25 * ((t * 1.6 + k * 0.3) % 1.0); a.keyframe_insert('location', index=1, frame=F(t))
    if red_x is not None:
        xm = K.glow('redx', (1.0, 0.08, 0.05), 6.0)
        for ang in (45, -45):
            b = K.box((0, 0.9, 0.5), (1.4, 0.18, 0.05), xm, name='redx'); b.rotation_euler = (0, 0, math.radians(ang)); b['no_ink'] = 1
            b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=max(1, F(red_x) - 1)); b.scale = (1.15, 1, 1); b.keyframe_insert('scale', frame=F(red_x) + 2)
            b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=F(red_x) + 4)
    for txt, y, col in (('CABIN', 1.6, (1, 1, 1)), ('OUTSIDE', -1.3, (0.6, 0.8, 1.0))):
        tm = K.glow('lbl' + txt, col, 2.0); o = K.text3d(txt, (0, y, 0.3), 0.32, tm, name='label'); o['no_ink'] = 1
        try: o.data.align_x = 'CENTER'
        except Exception: pass
    c = G.cam(30); c.data.type = 'ORTHO'; c.data.ortho_scale = 4.2; c.location = (0, 0.2, 10); c.rotation_euler = (0, 0, 0)
    for t, z in ((0, 4.6), (dur, 4.0)): c.data.ortho_scale = z; c.data.keyframe_insert('ortho_scale', frame=F(t))
    sc.camera = c
    return d


# ------------------------------------------------------------------ shots
# 0 "What if you tried to open a plane door mid-flight?"  - a passenger's hands on the big red handle, sky in the window
def s0(dur):
    sky(); clouds(z=-40, n=30); door, hp, hm, dm = cabin(); K.pulse_emit(hm, [(0, 0.6)])
    p, h = passenger((0.0, -1.62, 0.95), math.radians(90), dur, seed=3, sweat=True); G.stylize()
    in_cam(dur, [(0, dur, L3((1.5, -2.0, 1.75), (1.15, -1.95, 1.7)), L3((-0.1, -1.75, 1.55), (-0.1, -1.8, 1.55)), 22, 0.006)])


# 1 "You grab the handle, and pull."  - he leans back and heaves, the door doesn't budge
def s1(dur):
    sky(); clouds(z=-40, n=30); door, hp, hm, dm = cabin(); tp = K.wl('pull', dur * 0.6)
    p, h = passenger((0.0, -1.62, 0.95), math.radians(90), dur, seed=3, sweat=True, shake=0.5); tug(p, [(tp - 0.05, dur)])
    G.stylize()
    in_cam(dur, [(0, dur, L3((2.4, -0.4, 1.8), (2.0, -0.7, 1.7)), L3((0.0, -1.8, 1.3), (0.0, -1.85, 1.3)), 24, 0.01)])


# 2 "Nothing. Not even a wiggle."  - close on his face: straining, sweating
def s2(dur):
    sky(); clouds(z=-40, n=20); door, hp, hm, dm = cabin()
    p, h = passenger((0.0, -1.55, 0.95), math.radians(90), dur, seed=3, sweat=True, shake=0.6); tug(p, [(0.0, dur)], amp=0.06)
    G.stylize()
    in_cam(dur, [(0, dur, L3((0.55, -2.12, 1.78), (0.45, -2.12, 1.76)), L3((0.0, -1.55, 1.73), (0.0, -1.55, 1.73)), 18, 0.008)])


# 3 "Because the air inside is pushing this door outward,"  - arrows stream across the cabin and press on the door
def s3(dur):
    sky(); clouds(z=-40, n=20); door, hp, hm, dm = cabin(); pressure_arrows(0.1, dur); G.stylize()
    in_cam(dur, [(0, dur, L3((3.2, 1.6, 2.2), (2.4, 1.2, 2.0)), L3((0.0, -1.0, 1.1), (0.0, -1.4, 1.05)), 22, 0.004)])


# 4 "with about ten thousand kilos of force."  - outside: the plane flies on, the door glows red under the load
def s4(dur):
    sky(); clouds(z=-25, n=50, drift=(60, 0), dur=dur); pl, dd = plane((0, 0, 0)); tk = K.wl('ten', 0.4)
    gm = K.mat('doorhot', (1.0, 0.2, 0.05), 0.0, 0.4, emit=(1.0, 0.15, 0.03), es=0.0); dd.data.materials.clear(); dd.data.materials.append(gm)
    K.pulse_emit(gm, [(0, 0.0), (tk, 0.0), (tk + 0.2, 6.0), (tk + 0.5, 3.0), (tk + 0.8, 6.0), (dur, 4.0)]); G.stylize()
    mcam(dur, [(0, dur, L3((-6, -16, 2.0), (-2, -10, 1.0)), L3((0, -2, 0.5), (0, -2.3, 0.4)), 30, 0.01)])


# 5 "That's like lifting two elephants."  - on the clouds: the door slab with two elephants on it, a tiny man underneath
def s5(dur):
    sky(); clouds(z=-14, n=40, spread=80); slab = K.box((0, 0, 1.5), (4.4, 2.2, 0.3), flat('slabred', (0.85, 0.2, 0.1), 0.45), bevel=0.05, name='slab')
    e1 = elephant((-1.0, 0.0, 1.65), face=math.radians(10), s=0.6); e2 = elephant((1.1, 0.1, 1.65), face=math.radians(170), s=0.6)
    te = K.wl('elephants', dur * 0.6)
    for k, e in enumerate((e1, e2)):
        z = e.location.z; ti = te - 0.35 + 0.18 * k
        for t, dz in ((0, 6.0), (ti - 0.25, 6.0), (ti, 0.0), (ti + 0.08, -0.06), (ti + 0.16, 0.0)): e.location.z = z + dz; e.keyframe_insert('location', index=2, frame=F(t))
    p, h = passenger((0.2, -0.4, 0.45), math.radians(90), dur, seed=5, sweat=True, shake=0.6)
    for t, z in ((0, 1.35), (te, 1.35), (te + 0.12, 1.2)): slab.location.z = z + 0.15; slab.keyframe_insert('location', index=2, frame=F(t))
    G.stylize()
    mcam(dur, [(0, dur, L3((2.0, -6.2, 1.2), (1.6, -5.4, 1.1)), L3((0, 0, 1.9), (0, 0, 1.8)), 28, 0.006)], jolts=[(te, 0.08), (te + 0.18, 0.08)])


# 6 "And there's a second trick."  - flyby: the plane swoops past the camera
def s6(dur):
    sky(); clouds(z=-25, n=50, drift=(40, 0), dur=dur); pl, dd = plane((10, 0, 0), dur, v=12.0); G.stylize()
    mcam(dur, [(0, dur, L3((-22, -20, 4), (-10, -24, 3)), L3((6, 0, 0), (-12, 0, 0)), 26, 0.01)])


# 7 "The door is a plug: it's bigger than its hole."  - top view: the door's stops overlap the frame
def s7(dur):
    tb = K.wl('bigger', dur * 0.6); d = plug_view(dur, [(0, 0, 0, 0)], outside_arrows=False)
    sm = bpy.data.materials.get('stop')
    if sm:
        p = sm.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (1.0, 0.7, 0.05, 1)
        K.pulse_emit(sm, [(0, 0.0), (tb - 0.05, 0.0), (tb + 0.1, 4.0), (tb + 0.4, 1.0), (tb + 0.6, 4.0), (dur, 2.0)])
    G.stylize()


# 8 "To open it, you must first pull it INTO the cabin."  - top view: the door slides inward (on the ground it would turn and go out)
def s8(dur):
    ti = K.wl('into', dur * 0.5); plug_view(dur, [(0, 0, 0, 0), (ti - 0.1, 0, 0, 0), (ti + 0.5, 0.5, 0, 0), (dur, 0.5, 0, 0)], outside_arrows=False, ground=True)
    G.stylize()


# 9 "Against all that pressure. Impossible."  - top view in flight: it shudders but the arrows hold it shut, red X
def s9(dur):
    ti = K.wl('impossible', dur * 0.7)
    keys = [(0, 0, 0, 0)] + [(0.2 + 0.12 * k, 0.04 if k % 2 == 0 else 0.0, 0, 0) for k in range(int((ti - 0.2) / 0.12))] + [(ti, 0, 0, 0)]
    plug_view(dur, keys, outside_arrows=True, red_x=ti); G.stylize()


# 10 "On the ground, the pressure is equal,"  - the plane parked at the gate, steps up to the door
def s10(dur):
    sky(); g = K.box((0, 0, -3.95), (400, 400, 0.1), flat('tarmac', (0.32, 0.33, 0.35), 0.9), name='tarmac')
    for k in range(-6, 7): K.box((k * 12, -14, -3.89), (6, 0.3, 0.02), flat('paint', (0.95, 0.85, 0.1), 0.6), name='paint')
    pl, dd = plane((0, 0, 0)); G.stylize()
    mcam(dur, [(0, dur, L3((-12, -20, 0.5), (-8, -16, 0.2)), L3((0, -2, -0.5), (0, -2.3, -0.5)), 28, 0.006)])


# 11 "so the crew opens it with one hand."  - inside: an attendant pulls the door in, turns it, and out it swings: daylight
def s11(dur):
    sky(); door, hp, hm, dm = cabin(); to = K.wl('one', dur * 0.4)
    p, h = passenger((1.05, -1.5, 0.95), math.radians(150), dur, seed=8, shirt=(0.08, 0.15, 0.4))
    hp.keyframe_insert('rotation_euler', frame=1); hp.keyframe_insert('rotation_euler', frame=F(to - 0.2))
    hp.rotation_euler = (0, math.radians(80), 0); hp.keyframe_insert('rotation_euler', frame=F(to))
    for t, y, rz, x in ((0, DOOR.y, 0, DOOR.x), (to, DOOR.y, 0, DOOR.x), (to + 0.35, DOOR.y + 0.35, 0, DOOR.x), (to + 0.7, DOOR.y + 0.35, 20, DOOR.x - 0.3),
                        (to + 1.2, DOOR.y - 0.6, 60, DOOR.x - 1.0), (dur, DOOR.y - 0.8, 75, DOOR.x - 1.2)):
        door.location = (x, y, DOOR.z); door.rotation_euler = (0, 0, math.radians(rz)); door.keyframe_insert('location', frame=F(t)); door.keyframe_insert('rotation_euler', frame=F(t))
    hole = K.box((DOOR.x, -R - 0.02, DOOR.z), (1.0, 0.6, 1.85), K.glow('daylight', (1.0, 0.97, 0.9), 3.0), name='daylight'); hole['no_ink'] = 1
    hole.scale = (0.001,) * 3; hole.keyframe_insert('scale', frame=F(to + 0.3)); hole.scale = (1, 1, 1); hole.keyframe_insert('scale', frame=F(to + 0.35))
    G.stylize()
    in_cam(dur, [(0, dur, L3((-2.6, 0.4, 1.8), (-2.2, 0.1, 1.7)), L3((0.2, -1.9, 1.1), (-0.1, -2.0, 1.1)), 24, 0.006)])


# 12 "Up there, the air itself locks the door."  - the plane climbs away into the clouds, camera pulls back
def s12(dur):
    sky(); clouds(z=-25, n=60, drift=(30, 0), dur=dur); pl, dd = plane((0, 0, 0), dur, v=6.0); G.stylize()
    mcam(dur, [(0, dur, L3((-10, -18, 3), (8, -46, 14)), L3((-2, 0, 0), (-6, 0, -1)), 30, 0.006)])


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9, s10, s11, s12]
