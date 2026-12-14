"""Zack-style "you" reel: "What Happens If You Swallow Gum" (~38 s, vertical, emotional narrator). Same teal studio kit as
ci.py (studio, skin_detail, tissue, lumpy, cams journeys), new cast (kid_boy, mom_gum) and new props: glowing pink gum,
X-ray torso, stomach cut-away with green acid, intestine fly-through (endoscope light), gum ball + forceps.
Colour code: gum = hot pink, acid = toxic green, body = wet red/salmon, studio = teal."""
import bpy, math, random
from mathutils import Vector, Matrix
from story4 import kit as K
from witness import crew
from story4.scenes import ci as C

BOY, MOM = 'kid_boy', 'mom_gum'
HIPS = (0.0, 0.0, 0.62)          # boy on a taller stool (a kid's head lands near the adult key-light height)
FACE = -math.pi / 2
FPS = 24
F = lambda t: 1 + int(round(t * FPS))
studio, cams, tissue, lumpy, flash_ring, key_emit, xray, orient = C.studio, C.cams, C.tissue, C.lumpy, C.flash_ring, C.key_emit, C.xray, C.orient
PINK = (1.0, 0.04, 0.32)
ACID = (0.12, 0.85, 0.02)


# ------------------------------------------------------------------ materials / props
def gum_mat(name='gum'):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.85, 0.015, 0.2, 1); bs.inputs['Roughness'].default_value = 0.35
    bs.inputs['Subsurface Weight'].default_value = 0.25; bs.inputs['Subsurface Radius'].default_value = (1.0, 0.15, 0.35); bs.inputs['Subsurface Scale'].default_value = 0.004
    bs.inputs['Coat Weight'].default_value = 0.5; bs.inputs['Coat Roughness'].default_value = 0.1
    bs.inputs['Emission Color'].default_value = (*PINK, 1); bs.inputs['Emission Strength'].default_value = 0.25     # reads through X-ray and dark gut
    return m


def gum_piece(loc, r=0.011, name='gum', seed=1):
    """a chewed lump of gum: squashed, dented, glossy pink"""
    o = K.sphere(loc, r, gum_mat(), name=name); o.scale = (1.0, 0.8, 0.65)
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    t = bpy.data.textures.new(name + '_n', 'CLOUDS'); t.noise_scale = r * 0.55; t.noise_depth = 3
    d = o.modifiers.new('disp', 'DISPLACE'); d.texture = t; d.strength = r * 0.45; d.texture_coords = 'OBJECT'
    o.rotation_euler = (seed * 0.7, seed * 1.3, seed * 0.4)
    return o


def acid_mat():
    m = bpy.data.materials.new('acid'); m.use_nodes = True; bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (0.03, 0.5, 0.0, 1); bs.inputs['Roughness'].default_value = 0.05
    bs.inputs['Transmission Weight'].default_value = 0.25; bs.inputs['IOR'].default_value = 1.33; bs.inputs['Coat Weight'].default_value = 1.0
    bs.inputs['Emission Color'].default_value = (0.05, 0.6, 0.0, 1); bs.inputs['Emission Strength'].default_value = 0.5
    return m


def bubbles(src, t0, t1, n, spread, rise, r=0.0025, col=ACID, es=4.0, seed=3, name='bub'):
    """small glowing bubbles rising from src (fizz)"""
    rnd = random.Random(seed); m = K.glow(name, col, es); out = []
    for k in range(n):
        ts = t0 + (t1 - t0) * rnd.random(); life = 0.5 + 0.5 * rnd.random()
        p = Vector(src) + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), 0)) * spread
        b = K.sphere(tuple(p), r * (0.5 + rnd.random()), m, name=name); b.visible_shadow = False
        b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=max(1, F(ts) - 1))
        b.scale = (1, 1, 1); b.keyframe_insert('scale', frame=F(ts)); b.keyframe_insert('location', frame=F(ts))
        b.location = p + Vector((rnd.uniform(-0.3, 0.3) * rise, rnd.uniform(-0.3, 0.3) * rise, rise * (0.6 + 0.6 * rnd.random())))
        b.keyframe_insert('location', frame=F(ts + life)); b.keyframe_insert('scale', frame=F(ts + life) - 1)
        b.scale = (0.001,) * 3; b.keyframe_insert('scale', frame=F(ts + life))
        out.append(b)
    return out


def stomach_path(c, s=1.0):
    """J-shaped stomach centre line (entry top-left, big body, pylorus up right) around c, in the X-Z plane, scale s (m)"""
    c = Vector(c)
    pts = C._bez(c + Vector((-0.045, 0, 0.075)) * s, c + Vector((-0.07, 0, -0.01)) * s, c + Vector((-0.02, 0, -0.085)) * s, c + Vector((0.045, 0, -0.06)) * s, n=20)
    pts += C._bez(c + Vector((0.045, 0, -0.06)) * s, c + Vector((0.085, 0, -0.04)) * s, c + Vector((0.09, 0, 0.0)) * s, c + Vector((0.075, 0, 0.02)) * s, n=10)[1:]
    return [Vector(p) for p in pts]


def stomach(c, s=1.0, cut=True, alpha=1.0, name='stom'):
    """stomach bag: thick tube along the J path (fat body, thin ends), turned into a mesh with a real wall; cut = front half
    removed so we see inside (wet ridged inner wall)"""
    P = stomach_path(c, s); n = len(P) - 1
    m_out = tissue(name + '_out', 'cochlea', 1.2, alpha=alpha)
    o = K.poly_curve([tuple(p) for p in P], 0.05 * s, m_out, name=name); o.data.bevel_resolution = 8; o.data.use_fill_caps = False
    for i, p in enumerate(o.data.splines[0].points):
        u = i / n; o.data.splines[0].points[i].radius = 0.25 + 0.95 * math.sin(math.pi * min(1.0, u * 1.15)) ** 0.7 if u < 0.87 else 0.25
    bpy.context.view_layer.objects.active = o; o.select_set(True); bpy.ops.object.convert(target='MESH')
    o = bpy.context.object; o.name = name
    if cut:                       # cut-away: drop the front half of the bag (faces nearer the camera side, -Y)
        import bmesh
        bm = bmesh.new(); bm.from_mesh(o.data); cy = Vector(c).y + 0.004 * s
        bmesh.ops.delete(bm, geom=[f for f in bm.faces if (o.matrix_world @ f.calc_center_median()).y < cy], context='FACES')
        bm.to_mesh(o.data); bm.free()
    sol = o.modifiers.new('wall', 'SOLIDIFY'); sol.thickness = 0.008 * s; sol.offset = 1.0; sol.use_rim = True
    lumpy(o, amt=0.0025 * s, scale=60.0 / s, subdiv=1)
    inner = tissue(name + '_in', 'muscle', 2.0)
    o.data.materials.append(inner)
    sol.material_offset = 1
    o.visible_shadow = True
    return o, P


def intestine_path(c, s=1.0, rows=5, cols=7, seed=2):
    """small intestine: packed serpentine coil in front of c (X-Z plane, slight depth wobble)"""
    rnd = random.Random(seed); c = Vector(c); pts = []
    W, Hh = 0.14 * s, 0.13 * s
    for r in range(rows):
        z = Hh / 2 - Hh * r / (rows - 1)
        xs = [(-W / 2 + W * k / (cols - 1)) for k in range(cols)]
        if r % 2: xs = xs[::-1]
        for k, x in enumerate(xs):
            pts.append(c + Vector((x, 0.012 * s * math.sin(k * 1.7 + r), z + 0.012 * s * math.sin(k * 2.3 + r * 0.7))))
    # smooth with catmull-rom-ish midpoints
    out = []
    for a, b in zip(pts, pts[1:]): out += [a, a.lerp(b, 0.5) + Vector((0, 0.01 * s * rnd.uniform(-1, 1), 0))]
    return out + [pts[-1]]


def smooth(o, order=4):
    """POLY -> NURBS spline: organic, rounded bends (guts were zig-zag strips)"""
    sp = o.data.splines[0]; sp.type = 'NURBS'; sp.order_u = order; sp.use_endpoint_u = True; o.data.resolution_u = 16
    return o


def along(P, u):
    L = [0.0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    d = max(0.0, min(1.0, u)) * L[-1]
    for i in range(len(P) - 1):
        if L[i + 1] >= d: return P[i].lerp(P[i + 1], (d - L[i]) / max(L[i + 1] - L[i], 1e-9))
    return P[-1]


def ride(o, P, t0, t1, u0=0.0, u1=1.0, step=2):
    for f in range(F(t0), F(t1) + 1, step):
        u = u0 + (u1 - u0) * K.ease((f - F(t0)) / max(1, F(t1) - F(t0)))
        o.location = along(P, u); o.keyframe_insert('location', frame=f)


def wobble(o, t0, t1, amt=0.08, hz=3.0, axis=None):
    """organ squeeze / pulse: scale breathes"""
    base = Vector(o.scale)
    for f in range(F(t0), F(t1) + 1, 2):
        t = (f - 1) / FPS; k = 1 + amt * math.sin(2 * math.pi * hz * t)
        o.scale = Vector((base.x * k, base.y * (2 - k) if axis else base.y * k, base.z * k)); o.keyframe_insert('scale', frame=f)


# ------------------------------------------------------------------ people
def outfit(name, top, waist_z, jeans=(0.03, 0.06, 0.16)):
    """one-piece MPFB suit -> coloured tee above the waist, dark denim below (the suits read as pyjamas otherwise)"""
    m = K.mat(name, top, 0.0, 0.8); nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = waist_z
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs['A'].default_value = (*jeans, 1); mx.inputs['B'].default_value = (*top, 1)
    nt.links.new(g.outputs['Position'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], gt.inputs[0]); nt.links.new(gt.outputs[0], mx.inputs['Factor'])
    nt.links.new(mx.outputs['Result'], bs.inputs['Base Color'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 400; bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], bs.inputs['Normal'])     # cloth weave
    return m


def person(name, hips, face, frames, tee, seed=4, acts=None):
    arm, new = crew.seated(name, hips=hips, face=face, frames=frames, arms='lap', idle=1.0, seed=seed, acts=acts)
    for o in new:
        if any(k in o.name.lower() for k in ('beard', 'moustache', 'mustache')): o.hide_render = True
        if o.type == 'MESH' and any(k in o.name.lower() for k in ('casualsuit', 'tshirt', 't-shirt', 'shirt', 'sportsuit')):
            o.data.materials.clear(); o.data.materials.append(outfit('tee_' + name, tee, hips[2] + 0.12))
    C.skin_detail(new)
    return arm, new


def boy(dur, acts=None):
    arm, new = person(BOY, HIPS, FACE, int(dur * FPS) + 2, (0.95, 0.62, 0.02), seed=4, acts=acts)      # sunflower-yellow tee
    return arm, new, C.head_frame(arm)


MOM_POS = Vector((0.78, 0.30, 0.55))       # beside-right of the boy, a little behind, looking at him


def mom(dur, acts=None):
    face = math.atan2(-MOM_POS.y, -MOM_POS.x) + 0.25
    arm, new = person(MOM, tuple(MOM_POS), face, int(dur * FPS) + 2, (0.10, 0.36, 0.85), seed=8, acts=acts)    # cobalt blue top
    mh = crew.head_pos(arm) + Vector((0, 0, 0.08)); fv = Vector((math.cos(face), math.sin(face), 0))
    K.area('mom_key', tuple(mh + fv * 0.9 + Vector((0, 0, 0.35)) + fv.cross(Vector((0, 0, 1))) * -0.4), 45, 0.8, (1.0, 0.92, 0.85), tgt=tuple(mh))
    return arm, new, mh


def jaw(arm, keys):
    """keys: [(t, value 0..1)] on the 'jaw' shape key (chewing, talking, open mouth)"""
    for mn in (arm.get('jaw_meshes') or '').split(','):
        o = bpy.data.objects.get(mn)
        if not o or not o.data.shape_keys: continue
        kb = o.data.shape_keys.key_blocks.get('jaw')
        if not kb: continue
        for t, v in keys: kb.value = v; kb.keyframe_insert('value', frame=F(t))


def chew(t0, t1, hz=2.3, amp=0.32):
    out, t = [], t0
    while t < t1:
        out += [(t, 0.03), (t + 0.45 / hz, amp)]; t += 1.0 / hz
    return out + [(t1, 0.0)]


def talk(t0, t1, amp=0.3):
    rnd = random.Random(5); out, t = [], t0
    while t < t1:
        out += [(t, 0.02), (t + 0.08, amp * (0.5 + 0.5 * rnd.random()))]; t += 0.17 + 0.08 * rnd.random()
    return out + [(t1, 0.0)]


def torso(arm):
    """X-ray anatomy anchors from the rig: neck base, chest, belly, forward, up, boy's left"""
    from story4 import mocap
    tb = mocap.find_bones(arm); bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    P = lambda r: arm.matrix_world @ arm.pose.bones[tb[r]].head
    neck, hips = P('neck'), (P('l_thigh') + P('r_thigh')) / 2
    up = (neck - hips).normalized(); side = (P('l_thigh') - P('r_thigh')).normalized()
    fwd = side.cross(up).normalized()
    if fwd.dot(Vector((math.cos(FACE), math.sin(FACE), 0))) < 0: fwd = -fwd
    L = (neck - hips).length
    return dict(neck=neck, hips=hips, up=up, left=side, fwd=fwd, L=L,
                chest=hips + up * L * 0.62 + fwd * 0.02, belly=hips + up * L * 0.25 + fwd * 0.03)


def organs(T):
    """X-ray kid organs (child scale): gullet, beating heart, stomach (no cut), intestine coil. Returns parts."""
    up, fwd, lf = T['up'], T['fwd'], T['left']; L = T['L']
    s = L / 0.5 * 0.75
    sc = T['hips'] + up * L * 0.47 + lf * 0.03 + fwd * 0.0
    # stomach in the body's frame: the J path is built in X-Z -> rotate into (left, up)
    st, SP = stomach(Vector((0, 0, 0)), s, cut=False, alpha=0.85, name='kid_stom')
    Rm = Matrix((tuple(-lf), tuple(fwd), tuple(up))).transposed()     # X -> boy's right (screen side), Z -> up
    st.matrix_world = Matrix.Translation(sc) @ Rm.to_4x4()
    SPw = [sc + Rm @ p for p in SP]
    top = SPw[0]
    gul = [T['neck'] + up * 0.06 + fwd * 0.01, T['neck'] - up * 0.05, top.lerp(T['neck'], 0.5) + fwd * -0.005, top]
    gm = tissue('gullet', 'cochlea', 2.0, alpha=0.8)
    g = K.poly_curve([tuple(p) for p in C._bez(*gul, n=16)], 0.007 * s, gm, name='gullet'); g.visible_shadow = False
    heart = K.sphere(tuple(T['chest'] + fwd * 0.035 + lf * 0.015), 0.042 * s, tissue('heart', 'muscle', 1.5), name='heart')
    heart.scale = (0.85, 0.75, 1.0); heart.rotation_euler = (0.4, 0.3, 0.2); lumpy(heart, 0.003, 40, 2)
    IP = intestine_path(Vector((0, 0, 0)), s * 0.8)
    ic = T['hips'] + up * L * 0.2 + fwd * 0.02
    IPw = [ic + Rm @ p for p in IP]
    it = K.poly_curve([tuple(p) for p in IPw], 0.009 * s, tissue('gut', 'cochlea', 1.5, alpha=0.75), name='gut'); smooth(it); it.visible_shadow = False
    return dict(stom=st, SP=SPw, gul=[Vector(p) for p in C._bez(*gul, n=16)], heart=heart, IP=IPw, gut=it, s=s)


def beat(o, t0, t1, bpm=95, amt=0.08):
    base = Vector(o.scale); per = 60.0 / bpm; t = t0
    while t < t1:
        for dt, k in ((0, 1.0), (0.08, 1 + amt), (0.2, 1.0), (0.3, 1 + amt * 0.6), (0.45, 1.0)):
            o.scale = base * k; o.keyframe_insert('scale', frame=F(t + dt))
        t += per


# ------------------------------------------------------------------ shots
def s_chew(dur):        # 0 "You just swallowed your gum."  boy chewing, pink gum between the teeth -> GULP on "swallowed"
    studio()
    gulp = 0.15 + K.wl('swallowed', 0.55)
    arm, new, H = boy(dur, acts=[(0, {'pitch': 0}), (gulp - 0.1, {'pitch': -10, 'lean': 0.02}), (gulp + 0.35, {'pitch': 6, 'lean': 0.04}), (dur, {'pitch': 3})])
    jaw(arm, chew(0.0, gulp - 0.1) + [(gulp + 0.05, 0.0), (gulp + 0.5, 0.12), (dur, 0.12)])
    ec, f, up, R = H['ec'], H['f'], H['up'], H['R']
    mouth = ec - up * 0.075 + f * 0.035
    cams([(0, gulp - 0.15, ec + f * 0.80 + R * 0.30 + up * 0.02, ec + f * 0.55 + R * 0.20, ec - up * 0.03, ec - up * 0.05, 85, 2.6, ec, 0.0015),
          (gulp - 0.15, dur + 1, ec + f * 0.42 - R * 0.12 - up * 0.16, ec + f * 0.30 - R * 0.08 - up * 0.12, ec - up * 0.03, ec - up * 0.04, 50, 2.6, ec, 0.003)], dur)


def s_mom(dur):         # 1 "Your mom said it stays inside you for seven years."  mom warns (talking), glowing "7 YEARS" pops
    studio()
    arm, new, H = boy(dur)
    marm, mnew, mh = mom(dur, acts=[(0, {'pitch': 4}), (0.6, {'pitch': -4, 'lean': 0.05}), (1.4, {'pitch': 6, 'yaw': 4}), (dur, {'pitch': 2})])
    jaw(marm, talk(0.2, dur - 0.3, 0.3))
    seven = 0.3 + K.wl('seven', 2.2)
    cam_tgt = mh - Vector((0, 0, 0.02))
    ec = H['ec']
    over = ec + Vector((0.12, 0.10, 0.06))     # over the boy's shoulder
    cams([(0, 1.3, over + (over - mh).normalized() * 0.15, over, mh, mh, 60, 3.2, mh, 0.0015),
          (1.3, dur + 1, mh + Vector((-0.55, -0.55, 0.02)), mh + Vector((-0.40, -0.40, 0.0)), cam_tgt + Vector((-0.12, -0.05, 0)), cam_tgt + Vector((-0.1, -0.05, 0)), 50, 3.5, mh, 0.0015)], dur)


def s_dive(dur):        # 2 "Let's follow it."  mouth opens, camera dives in
    studio()
    arm, new, H = boy(dur, acts=[(0, {'pitch': 2}), (dur, {'pitch': -2})])
    jaw(arm, [(0, 0.0), (0.35, 0.7), (dur, 0.7)])
    ec, f, up = H['ec'], H['f'], H['up']; mouth = ec - up * 0.075 + f * 0.04
    cams([(0, dur + 1, mouth + f * 0.40 + up * 0.03, mouth + f * 0.035, mouth, mouth - f * 0.05, 50, 4.0, mouth, 0.001)], dur)


def xray_kid(dur, top=(0.10, 0.42, 0.66), bottom=(0.01, 0.07, 0.14)):
    studio(top, bottom)
    bpy.context.scene.view_settings.exposure = -0.2
    arm, new, H = boy(dur)
    xray(new)
    T = torso(arm); O = organs(T)
    return arm, new, H, T, O


def s_gullet(dur):      # 3 "It slides down a tube right behind your heart,"  X-ray: gum slides down, heart beats in front
    arm, new, H, T, O = xray_kid(dur)
    g = gum_piece(tuple(O['gul'][0]), 0.013 * O['s'], name='gum'); gum_mat().node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0; ride(g, O['gul'], 0.1, dur, 0.0, 0.85)
    beat(O['heart'], 0, dur + 0.5, 100, 0.1)
    K.point('heartglow', tuple(O['heart'].location + T['fwd'] * 0.05), 2.0, (1.0, 0.2, 0.15), r=0.02)
    hz = K.wl('heart', 1.4)
    a = T['neck']; b = T['chest']
    cams([(0, hz, a + T['fwd'] * 0.95 + T['left'] * -0.35, a + T['fwd'] * 0.8 + T['left'] * -0.3, a - T['up'] * 0.03, a - T['up'] * 0.08, 50, 5.0, None, 0.0015),
          (hz, dur + 1, b + T['fwd'] * 0.62 + T['left'] * 0.25, b + T['fwd'] * 0.5 + T['left'] * 0.2, b + T['fwd'] * 0.02, b, 55, 5.0, None, 0.0015)], dur)


def s_drop(dur):        # 4 "and drops into your stomach."  plop: ring flash + jolt
    arm, new, H, T, O = xray_kid(dur)
    g = gum_piece(tuple(O['gul'][-4]), 0.013 * O['s'], name='gum'); gum_mat().node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 3.0
    land = 0.25 + K.wl('stomach', 1.0)
    SP = O['SP']; bot = SP[len(SP) // 2]
    ride(g, O['gul'][-4:] + [bot], 0.0, land, 0.0, 1.0)
    flash_ring(bot, T['fwd'], land, 0.005, 0.05, col=PINK, life=0.5, es=25.0, thick=0.05)
    wobble(O['stom'], land, dur + 0.3, 0.03, 4.0)
    c = O['stom'].matrix_world.translation
    cam = cams([(0, dur + 1, c + T['fwd'] * 0.45 + T['up'] * 0.12 - T['left'] * 0.1, c + T['fwd'] * 0.28 + T['up'] * 0.03, bot + T['up'] * 0.05, bot, 50, 5.0, bot, 0.0012)], dur)
    C.jolt(cam, land, 0.004)


def stomach_set(dur):
    """big cut-away stomach in the studio (organ alone): acid pool + bubbles; returns (stomach, path, acid pool centre)"""
    studio((0.06, 0.40, 0.46), (0.01, 0.12, 0.17))
    bpy.context.scene.view_settings.exposure = -0.35
    st, SP = stomach((0, 0, 1.2), 3.0, cut=True)
    c = SP[len(SP) // 2] + Vector((0, 0, 0.02))
    pool = K.sphere(tuple(c), 0.13, acid_mat(), name='acid'); pool.scale = (1.15, 0.9, 0.42)
    K.point('acidglow', tuple(c + Vector((0, -0.05, 0.08))), 6.0, ACID, r=0.05)
    bubbles(c + Vector((0, -0.02, 0.0)), 0.0, dur + 0.5, 40, 0.09, 0.12, r=0.006, seed=4)
    K.area('stomkey', (-0.8, -1.4, 1.9), 150, 1.0, (1.0, 0.92, 0.85), tgt=tuple(c))
    return st, SP, c


def s_acid(dur):        # 5 "A bag of acid strong enough to eat through metal."  a nail fizzes and shrinks in the acid
    st, SP, c = stomach_set(dur)
    steel = K.mat('nail', (0.6, 0.6, 0.62), 1.0, 0.25)
    nail = K.cyl(tuple(c + Vector((0.02, -0.04, 0.05))), 0.014, 0.22, steel, rot=(0.3, 1.1, 0.2), name='nail')
    K.cone(tuple(c + Vector((0.13, -0.06, 0.07))), 0.03, 0.03, 0.012, steel, rot=(0.3, 1.1, 0.2), name='nailhead')
    metal = 0.2 + K.wl('metal', 2.2)
    nail.keyframe_insert('scale', frame=F(metal - 0.6)); nail.scale = (0.35, 0.35, 0.25); nail.keyframe_insert('scale', frame=F(dur))
    bubbles(nail.location, metal - 0.8, dur + 0.3, 50, 0.03, 0.08, r=0.004, es=8.0, seed=9, name='fizz')
    cams([(0, 1.1, c + Vector((-0.9, -1.1, 0.5)), c + Vector((-0.7, -0.9, 0.35)), c + Vector((0, 0, 0.05)), c, 35, 6.0, c, 0.002),
          (1.1, dur + 1, nail.location + Vector((0.25, -0.35, 0.12)), nail.location + Vector((0.16, -0.24, 0.08)), nail.location, nail.location, 60, 5.0, nail.location, 0.0015)], dur)


def s_attack(dur):      # 6 "The acid attacks it... and nothing happens."  bubbles swarm the gum, flash, gum unharmed
    st, SP, c = stomach_set(dur)
    g = gum_piece(tuple(c + Vector((0, -0.03, 0.05))), 0.035, name='gum', seed=2)
    noth = 0.2 + K.wl('nothing', 1.6)
    swarm = bubbles(g.location - Vector((0, 0, 0.06)), 0.0, noth, 70, 0.06, 0.09, r=0.006, es=10.0, seed=6, name='swarm')
    flash_ring(g.location, Vector((0, -1, 0)), noth - 0.3, 0.03, 0.12, col=ACID, life=0.4, es=30.0, thick=0.03)
    g.rotation_euler.z = 0.0; g.keyframe_insert('rotation_euler', frame=1); g.rotation_euler.z = 0.6; g.keyframe_insert('rotation_euler', frame=F(dur))
    gp = g.location
    cams([(0, noth, gp + Vector((-0.35, -0.5, 0.15)), gp + Vector((-0.2, -0.33, 0.08)), gp, gp, 50, 4.0, gp, 0.002),
          (noth, dur + 1, gp + Vector((0.12, -0.22, 0.04)), gp + Vector((0.09, -0.16, 0.03)), gp, gp, 85, 5.0, gp, 0.0006)], dur)


def s_rubber(dur):      # 7 "Gum is made of a rubber your body can't break down."  gum stretches like rubber and snaps back
    st, SP, c = stomach_set(dur)
    g = gum_piece(tuple(c + Vector((0, -0.03, 0.05))), 0.035, name='gum', seed=2)
    rub = 0.2 + K.wl('rubber', 1.0)
    for t, sx in ((0, 1.0), (rub - 0.1, 1.0), (rub + 0.35, 2.4), (rub + 0.6, 0.8), (rub + 0.8, 1.1), (rub + 1.0, 1.0)):
        g.scale = (sx, 0.8 / sx ** 0.5, 0.65 / sx ** 0.5); g.keyframe_insert('scale', frame=F(t))
    gp = g.location
    cams([(0, dur + 1, gp + Vector((-0.28, -0.42, 0.10)), gp + Vector((0.05, -0.36, 0.06)), gp, gp, 55, 4.5, gp, 0.0012)], dur)


def s_squeeze(dur):     # 8 "So your stomach squeezes harder, and shoves it into eight metres of twisting intestine."
    st, SP, c = stomach_set(dur)
    wobble(st, 0.2, dur * 0.6, 0.07, 3.0)
    g = gum_piece(tuple(c + Vector((0, -0.03, 0.05))), 0.035, name='gum', seed=2)
    shove = 0.2 + K.wl('shoves', 1.6)
    out = SP[-1]
    IP = [out + Vector((0.12, 0, -0.05))] + [p + out + Vector((0.40, 0.05, -0.30)) for p in intestine_path(Vector((0, 0, 0)), 3.2, rows=5, cols=6)]
    gut = K.poly_curve([tuple(p) for p in IP], 0.035, tissue('gut', 'cochlea', 0.8, alpha=0.7), name='gut'); smooth(gut); gut.visible_shadow = False
    path = [g.location.copy(), SP[-6], out] + IP
    ride(g, path, shove, dur + 0.3, 0.0, 0.45)
    flash_ring(out, Vector((1, 0, 0)), shove + 0.2, 0.02, 0.08, col=PINK, life=0.4, es=20.0, thick=0.04)
    gp = g.location
    cams([(0, shove, c + Vector((-0.5, -0.85, 0.3)), c + Vector((-0.4, -0.7, 0.22)), c, c, 35, 6.0, c, 0.002),
          (shove, dur + 1, IP[2] + Vector((-0.3, -1.1, 0.4)), IP[4] + Vector((-0.2, -0.85, 0.25)), IP[3], IP[6], 30, 8.0, IP[5], 0.002)], dur)


def s_ride(dur):        # 9 "For two days it rides along with your food,"  fly-through INSIDE the gut, endoscope light, gum ahead
    sc = bpy.context.scene; w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs['Color'].default_value = (0.02, 0.0, 0.0, 1)
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    rnd = random.Random(3)
    P = [Vector((0.6 * math.sin(i * 0.5), i * 0.5, 0.4 * math.sin(i * 0.37) + 1.0)) for i in range(40)]
    tube = K.poly_curve([tuple(p) for p in P], 0.18, tissue('gutin', 'muscle', 0.35), name='gutin'); tube.data.bevel_resolution = 10
    bpy.context.view_layer.objects.active = tube; tube.select_set(True); bpy.ops.object.convert(target='MESH'); tube = bpy.context.object
    lumpy(tube, 0.03, 4.0, 1)
    rings = []                                    # gut folds (rings) for speed reading
    for i in range(2, 38):
        p = P[i]; d = (P[i + 1] - P[i - 1]).normalized()
        bpy.ops.mesh.primitive_torus_add(major_radius=0.17, minor_radius=0.025, location=tuple(p)); r_ = bpy.context.object
        orient(r_, d); r_.data.materials.append(bpy.data.materials['gutin']); rings.append(r_)
    g = gum_piece((0, 0, 0), 0.05, name='gum', seed=2)
    food = []
    fm = [K.mat('food%d' % k, col, 0.0, 0.5) for k, col in enumerate(((0.9, 0.7, 0.1), (0.3, 0.6, 0.1), (0.5, 0.25, 0.08)))]
    for k in range(24):
        u = 0.08 + 0.9 * k / 24; p = along(P, u) + Vector((rnd.uniform(-1, 1), 0, rnd.uniform(-1, 1))) * 0.07
        o = K.sphere(tuple(p), 0.02 + 0.02 * rnd.random(), fm[k % 3], name='food'); o.scale = (1, 0.7, 0.8); lumpy(o, 0.01, 30, 1)
        o.keyframe_insert('location', frame=1); o.location = along(P, min(1.0, u + 0.08)); o.keyframe_insert('location', frame=F(dur) + 2)
    c = K.camera(18); c.data.clip_start = 0.005; sc.camera = c
    lamp = K.point('scope', (0, 0, 0), 25.0, (1.0, 0.95, 0.85), r=0.02); lamp.parent = c
    for f in range(1, F(dur) + 3):
        u = 0.03 + 0.55 * (f - 1) / (dur * FPS)
        cp = along(P, u); gp_ = along(P, u + 0.035)
        c.location = cp + Vector((0.02 * math.sin(f * 0.3), 0, 0.02 * math.cos(f * 0.23)))
        q = (gp_ - c.location).to_track_quat('-Z', 'Y'); c.rotation_euler = q.to_euler('XYZ', c.rotation_euler) if f > 1 else q.to_euler('XYZ')
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
        g.location = gp_ - Vector((0, 0, 0.06)); g.rotation_euler = (f * 0.05, f * 0.03, 0); g.keyframe_insert('location', frame=f); g.keyframe_insert('rotation_euler', frame=f)


def s_flush(dur):       # 10 "until it comes out the other end."  boy's eyes go wide (jaw 'oh'), camera whips in
    studio()
    arm, new, H = boy(dur, acts=[(0, {'pitch': 0, 'yaw': 0}), (0.5, {'pitch': -4, 'yaw': -8, 'lean': -0.03}), (dur, {'pitch': -6, 'yaw': -10})])
    end = 0.2 + K.wl('end', 1.2)
    jaw(arm, [(0, 0.0), (end - 0.1, 0.0), (end + 0.15, 0.35), (dur, 0.3)])
    ec, f, up, R = H['ec'], H['f'], H['up'], H['R']
    cams([(0, end, ec + f * 0.9 - R * 0.2, ec + f * 0.7 - R * 0.15, ec - up * 0.05, ec - up * 0.05, 50, 2.8, ec, 0.0015),
          (end, dur + 1, ec + f * 0.55 + R * 0.08, ec + f * 0.45 + R * 0.06, ec - up * 0.02, ec - up * 0.02, 85, 2.4, ec, 0.002)], dur)


def s_laugh(dur):       # 11 "Seven years? More like three days."  two-shot: boy (front, pleased) and mom behind
    studio()
    arm, new, H = boy(dur, acts=[(0, {'pitch': 2, 'yaw': 10}), (0.8, {'pitch': -6, 'yaw': 14, 'lean': 0.03}), (dur, {'pitch': -4, 'yaw': 12})])
    marm, mnew, mh = mom(dur, acts=[(0, {'pitch': 6}), (1.0, {'pitch': -3, 'lean': -0.03}), (dur, {'pitch': -2})])
    jaw(arm, [(0, 0.0), (0.9, 0.0), (1.1, 0.25), (dur, 0.2)]); jaw(marm, [(0, 0.0), (0.5, 0.3), (dur, 0.3)])
    ec = H['ec']; mid = ec.lerp(mh, 0.35)
    cams([(0, dur + 1, ec + Vector((-0.75, -0.85, 0.05)), ec + Vector((-0.45, -0.62, 0.02)), mid, ec.lerp(mh, 0.2), 45, 2.8, ec, 0.0015)], dur)
    for k in range(3):    # three little glowing day ticks pop beside him on "three days"
        d = 0.3 + K.wl('days', 1.6) + k * 0.12
        o = K.sphere(tuple(ec + Vector((-0.22 + k * 0.07, -0.12, 0.18))), 0.018, K.glow('tick%d' % k, (1.0, 0.85, 0.2), 6.0), name='tick')
        o.scale = (0.001,) * 3; o.keyframe_insert('scale', frame=F(d) - 1); o.scale = (1.3,) * 3; o.keyframe_insert('scale', frame=F(d) + 3)
        o.scale = (1,) * 3; o.keyframe_insert('scale', frame=F(d) + 6)


def s_pack(dur):        # 12 "But swallow a whole pack every day,"  a stream of gum pieces flies into his open mouth
    studio()
    arm, new, H = boy(dur, acts=[(0, {'pitch': 4}), (dur, {'pitch': 0})])
    jaw(arm, [(0, 0.0), (0.25, 0.9), (dur, 0.9)])
    ec, f, up, R = H['ec'], H['f'], H['up'], H['R']; mouth = ec - up * 0.075 + f * 0.04
    for k in range(14):
        t0 = 0.1 + k * 0.13
        start = mouth + f * 0.55 + R * (0.45 - 0.02 * k) + up * (0.2 * math.sin(k))
        mid_ = mouth.lerp(start, 0.45) + up * 0.08
        g = gum_piece(tuple(start), 0.007, name='gp', seed=k)
        g.scale = (0.001,) * 3; g.keyframe_insert('scale', frame=max(1, F(t0) - 1)); g.scale = (1, 0.8, 0.65); g.keyframe_insert('scale', frame=F(t0))
        ride(g, [start, mid_, mouth], t0, t0 + 0.45, 0.0, 1.0, step=1)
        g.keyframe_insert('scale', frame=F(t0 + 0.45)); g.scale = (0.001,) * 3; g.keyframe_insert('scale', frame=F(t0 + 0.45) + 1)
    cams([(0, dur + 1, mouth + f * 0.6 + R * 0.35 + up * 0.05, mouth + f * 0.42 + R * 0.25 + up * 0.03, mouth + up * 0.05, mouth + up * 0.04, 50, 3.0, mouth, 0.0015)], dur)


def s_ball(dur):        # 13 "and it can glue into one giant ball that blocks everything."  pieces merge, gut bulges, red alarm
    studio((0.06, 0.40, 0.46), (0.01, 0.12, 0.17))
    IP = [p + Vector((0, 0, 1.2)) for p in intestine_path(Vector((0, 0, 0)), 4.0, rows=5, cols=6)]
    gut = K.poly_curve([tuple(p) for p in IP], 0.05, tissue('gut', 'cochlea', 0.8, alpha=0.4), name='gut'); smooth(gut); gut.visible_shadow = False
    bc = along(IP, 0.5); rnd = random.Random(7)
    glue = 0.2 + K.wl('glue', 0.4); block = 0.2 + K.wl('blocks', 2.0)
    ball = gum_piece(tuple(bc), 0.075, name='ball', seed=5); ball.scale = (0.001,) * 3; ball.keyframe_insert('scale', frame=1)
    ball.keyframe_insert('scale', frame=F(glue)); ball.scale = (1.15, 1.0, 1.0); ball.keyframe_insert('scale', frame=F(block))
    for k in range(16):
        u = rnd.random(); p = along(IP, u)
        g = gum_piece(tuple(p), 0.025, name='gp', seed=k + 2)
        g.keyframe_insert('location', frame=1); g.keyframe_insert('location', frame=F(glue)); g.location = bc; g.keyframe_insert('location', frame=F(block - 0.3))
        g.keyframe_insert('scale', frame=F(block - 0.4)); g.scale = (0.001,) * 3; g.keyframe_insert('scale', frame=F(block - 0.25))
    gum_mat().node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.2
    bul = K.sphere(tuple(bc), 0.095, bpy.data.materials['gut'], name='bulge'); bul.scale = (0.001,) * 3
    bul.keyframe_insert('scale', frame=F(glue)); bul.scale = (1.15, 1.0, 1.0); bul.keyframe_insert('scale', frame=F(block))
    alarm = K.point('alarm', tuple(bc + Vector((0, -0.2, 0.1))), 0.0, (1.0, 0.05, 0.03), r=0.05)
    for t, e in ((block - 0.05, 0), (block + 0.05, 30), (block + 0.35, 4), (block + 0.55, 30), (block + 0.85, 4), (dur + 0.5, 20)):
        alarm.data.energy = e; alarm.data.keyframe_insert('energy', frame=F(t))
    cams([(0, glue + 0.6, bc + Vector((-0.6, -1.4, 0.45)), bc + Vector((-0.4, -1.1, 0.3)), bc, bc, 35, 8.0, bc, 0.002),
          (glue + 0.6, dur + 1, bc + Vector((0.35, -1.0, 0.2)), bc + Vector((0.25, -0.8, 0.12)), bc, bc, 50, 5.0, bc, 0.003)], dur)


def s_doctor(dur):      # 14 "Doctors have had to pull them out of kids."  steel tray, forceps lift the giant gum ball, pull back
    studio()
    tray_m = K.brushed('tray', (0.72, 0.74, 0.76), 0.22)
    tray = K.box((0, 0, 0.9), (0.42, 0.30, 0.02), tray_m, bevel=0.01, name='tray')
    K.box((0, 0, 0.45), (0.06, 0.06, 0.9), tray_m, name='stand')
    ball = gum_piece((0, -0.02, 0.98), 0.065, name='ball', seed=5); ball.scale = (1.15, 1.0, 1.0)
    pull = 0.2 + K.wl('pull', 1.2)
    steel = K.mat('steel', (0.75, 0.76, 0.78), 1.0, 0.18)
    for sx in (-1, 1):
        arm_ = K.box((sx * 0.072, -0.02, 1.22), (0.014, 0.008, 0.40), steel, bevel=0.002, name='forceps'); arm_.rotation_euler = (0, sx * 0.12, 0)
        arm_.keyframe_insert('location', frame=1); arm_.keyframe_insert('location', frame=F(pull))
        arm_.location.z += 0.35; arm_.keyframe_insert('location', frame=F(pull + 0.8))
    ball.keyframe_insert('location', frame=F(pull)); ball.location.z += 0.35; ball.keyframe_insert('location', frame=F(pull + 0.8))
    K.area('dockey', (-0.6, -1.0, 1.8), 120, 0.8, (1.0, 0.95, 0.9), tgt=(0, 0, 1.0))
    b0 = Vector((0, -0.02, 1.02)); b1 = b0 + Vector((0, 0, 0.30))
    cams([(0, pull + 0.2, b0 + Vector((0.18, -0.42, 0.10)), b0 + Vector((0.14, -0.36, 0.08)), b0, b0, 50, 4.0, b0, 0.0012),
          (pull + 0.2, dur + 1, b1 + Vector((0.25, -0.70, 0.02)), b1 + Vector((0.40, -1.05, 0.05)), b1 - Vector((0, 0, 0.05)), b1 - Vector((0, 0, 0.08)), 45, 4.5, b1, 0.0015)], dur)


# ------------------------------------------------------------------ probes (character stills for the person's OK)
def p_boy(dur):
    studio(); arm, new, H = boy(dur)
    ec, f, R, up = H['ec'], H['f'], H['R'], H['up']
    C.dof_cam(85, tuple(ec + f * 0.75 + R * 0.28 + up * 0.02), tuple(ec - up * 0.04), 2.8, tuple(ec + R * 0.03))


def p_mom(dur):
    studio(); marm, mnew, mh = mom(dur)
    face = math.atan2(-MOM_POS.y, -MOM_POS.x) + 0.25; fv = Vector((math.cos(face), math.sin(face), 0))
    C.dof_cam(85, tuple(mh + fv * 0.85 + Vector((0, 0, 0.0)) + fv.cross(Vector((0, 0, 1))) * 0.3), tuple(mh - Vector((0, 0, 0.06))), 2.8, tuple(mh))


def p_two(dur):
    studio(); arm, new, H = boy(dur); marm, mnew, mh = mom(dur)
    ec = H['ec']; mid = ec.lerp(mh, 0.4)
    C.dof_cam(40, tuple(ec + Vector((-0.9, -1.4, 0.0))), tuple(mid - Vector((0, 0, 0.12))), 4.0, tuple(ec))


SHOTS = [s_chew, s_mom, s_dive, s_gullet, s_drop, s_acid, s_attack, s_rubber, s_squeeze, s_ride, s_flush, s_laugh, s_pack, s_ball, s_doctor,
         p_boy, p_mom, p_two]
