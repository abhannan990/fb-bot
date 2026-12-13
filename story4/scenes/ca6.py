"""WITNESS 1-minute reel: China Airlines 006 (19 Feb 1985), the 747 that fell six miles. DAYTIME over the Pacific.
Number four engine flames out at 41,000 ft, the autopilot hides a growing right roll, the jet rolls over and dives
~30,000 ft in 2.5 minutes through cloud, the crew pulls out at 9,500 ft; landed at San Francisco with the wings bent and
parts of the tail torn off; all 274 survived. Timeline witness/ca6/shots.json (witness/ca6/make.py)."""
import bpy, math, os, random
from mathutils import Vector, Matrix, Euler
from story4 import kit as K
from story4.scenes import ba9t as B
from story4.scenes import ba9p as P
from story4.scenes import ba9f as F
from witness import crew

# a Taiwanese crew (fictional faces), same airline-style uniform
B.CAPTAIN, B.FO, B.ENGINEER = 'crew_captain_tw', 'crew_fo_tw', 'crew_engineer_tw'
CLOUD_TOP = -700.0


# ------------------------------------------------------------------ daylight world
def day(sun_dir=(0.45, 0.6, 0.55), sun=3.2, sky=1.0):
    """clear high-altitude day sky: deep blue overhead, pale at the horizon; warm sun"""
    sc = bpy.context.scene; w = bpy.data.worlds.new('day'); sc.world = w; w.use_nodes = True; nt = w.node_tree
    bg = nt.nodes['Background']; L = nt.links.new
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); L(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (0.55, 0.68, 0.85, 1)
    el[1].position, el[1].color = 0.55, (0.06, 0.16, 0.42, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = -0.1; mr.inputs['From Max'].default_value = 0.7
    L(sep.outputs['Z'], mr.inputs['Value']); L(mr.outputs['Result'], ramp.inputs['Fac'])
    L(ramp.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = sky
    d = Vector(sun_dir).normalized()
    sl = bpy.data.lights.new('sun', 'SUN'); sl.energy = sun; sl.color = (1.0, 0.95, 0.86); sl.angle = math.radians(1.5)
    so = bpy.data.objects.new('sun', sl); sc.collection.objects.link(so); so.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
    return so


def day_clouds(z=CLOUD_TOP, dur=10.0, speed=B.SPEED, under=False):
    """sunlit cloud tops (or, under=True, the grey cloud base seen from below)"""
    o = B.cloud_sea(z=z, dur=dur, speed=speed)
    if under:      # seen from below: don't let the cloud deck shadow the whole sky and the jet
        for ob in ([o] if o else []) + [b for b in bpy.data.objects if 'cloud' in b.name.lower()]:
            ob.visible_shadow = False
    m = bpy.data.materials.get('cloud')
    if m:
        p = m.node_tree.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (0.5, 0.52, 0.56, 1) if under else (0.92, 0.93, 0.95, 1)
    hz = bpy.data.materials.get('haze')
    if hz:
        for nd in hz.node_tree.nodes:
            if nd.type == 'PRINCIPLED_VOLUME': nd.inputs['Color'].default_value = (0.85, 0.9, 1.0, 1)
    return o


def ocean(z, size=80000):
    """the Pacific below the cloud base: dark blue, sun glitter from a fine noise bump"""
    bpy.ops.mesh.primitive_plane_add(size=size, location=(0, 0, z)); o = bpy.context.object; o.name = 'ocean'
    m = K.mat('ocean', (0.01, 0.035, 0.06), 0.0, 0.12)
    nt = m.node_tree; nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 900
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25
    nt.links.new(nz.outputs['Fac'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], nt.nodes['Principled BSDF'].inputs['Normal'])
    o.data.materials.append(m)
    return o


# ------------------------------------------------------------------ the jet's attitude
def fly(root, dur, keys, f0=1):
    """keys: [(t, roll_deg (right wing down > 0), pitch_deg (nose up > 0), z_m)] eased; nose = +y"""
    for t, roll, pitch, z in keys:
        root.location = (0, 0, z); root.rotation_euler = (math.radians(pitch), math.radians(roll), 0)
        root.keyframe_insert('location', frame=f0 + int(round(t * K.FPS))); root.keyframe_insert('rotation_euler', frame=f0 + int(round(t * K.FPS)))


def roll_rig(keys, keep=('clouds', 'haze', 'sun', 'ocean', 'fog')):
    """cockpit/cabin shots: put the whole aircraft side (jet, crew, lamps, camera) on one pivot and roll it, so the
    horizon outside tilts the way it does from inside a banking jet. keys [(t, roll_deg, pitch_deg)]"""
    bpy.context.scene.frame_set(1); bpy.context.view_layer.update()
    piv = K.empty((0, -6.0, 3.0), name='body')
    for o in list(bpy.context.scene.objects):
        if o is piv or o.parent is not None or o.name.split('.')[0] in keep: continue
        mw = o.matrix_world.copy(); o.parent = piv; o.matrix_parent_inverse = piv.matrix_world.inverted(); o.matrix_world = mw
    for t, roll, pitch in keys:
        piv.rotation_euler = (math.radians(pitch), math.radians(roll), 0)
        piv.keyframe_insert('rotation_euler', frame=1 + int(round(t * K.FPS)))
    return piv


def shake_obj(o, dur, amp, f0=1, seed=3, path='location'):
    """turbulence buffeting added on top of an object's keys (camera / pivot): small random offsets every 2 frames"""
    rnd = random.Random(seed)
    for f in range(0, int(dur * K.FPS) + 1, 2):
        bpy.context.scene.frame_set(f0 + f)
        v = getattr(o, path).copy()
        setattr(o, path, v + Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-1, 1))) * amp)
        o.keyframe_insert(path, frame=f0 + f)


# ------------------------------------------------------------------ cockpit, daytime
def cockpit(dur, cloud=False, warning=None):
    day(sun_dir=(0.3, 0.9, 0.5), sun=2.6)
    day_clouds(dur=dur)
    r = B.plane(windows=0.0); B.cockpit_light()
    B.cockpit_cam(0.1); bpy.data.objects.remove(bpy.context.scene.camera)
    if cloud:   # inside the cloud: white-grey fog all around the nose
        bpy.ops.mesh.primitive_cube_add(size=1, location=(0, -2, 3)); fg = bpy.context.object; fg.name = 'fog'
        fg.scale = (400, 400, 400)
        fm = bpy.data.materials.new('fog'); fm.use_nodes = True; nt = fm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
        vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Density'].default_value = 0.05; vs.inputs['Color'].default_value = (0.9, 0.92, 0.95, 1)
        nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume']); fg.data.materials.append(fm)
    if warning is not None: P.master_warning(warning, dur)
    K.point('eng_fill', (0.35, -6.55, 3.35), 5, (1.0, 0.85, 0.7), r=0.25)
    K.point('eng_face', (1.02, -6.55, 3.3), 4, (1.0, 0.85, 0.7), r=0.2)
    K.point('day_fill', (0, -4.6, 3.3), 10, (0.85, 0.9, 1.0), r=0.8)       # daylight through the windscreen
    return r


TENSE = {'lean': 0.28, 'yaw': 0, 'pitch': 6, 'shake': 0.6}
k = F.k


def c_engine(dur):     # engineer: "Number four is losing power!"  captain: "Autopilot is holding her. It's fine."
    cockpit(dur)
    F.crew3(dur, cap=[k(0, lean=0.05, pitch=2, shake=0.1), k(3.0, yaw=-20), k(5.0, yaw=-10)],
            fo=[k(0, lean=0.05, pitch=4, shake=0.1)],
            eng=[k(0, lean=0.2, yaw=0, pitch=12, body=0.4, shake=0.3), k(0.3, yaw=85, body=0.6, pitch=2), k(2.9, yaw=80), k(3.7, yaw=10, pitch=12)])
    c = P.cut_cam([F.seg_eng(0, 3.35), F.seg_cap(3.35, dur)], dur); c.data.clip_start = 0.3     # engineer speaks 0.4-3.3; r40: clip the panel corner near the cam


def c_rolling(dur):    # FO: "Captain, we're rolling right!"  captain: "Autopilot off. I have control."
    cockpit(dur, warning=1.2)
    F.crew3(dur, cap=[k(0, **TENSE), k(2.6, lean=0.35, pitch=8, shake=0.8)],
            fo=[k(0, lean=0.3, yaw=-30, pitch=2, shake=0.6), k(2.4, yaw=-10)],
            eng=[k(0, lean=0.3, pitch=12, body=0.5, shake=0.6)])
    c = P.cut_cam([(0, 2.5, (0.27, -5.5, 3.16), (0.3, -5.56, 3.15), (0.6, -5.97, 3.12), (0.6, -5.97, 3.12), 27, 0.004),
                   F.seg_cap(2.5, dur, push=0.1)], dur, jolts=[(1.2, 0.006)]); c.data.clip_start = 0.1
    roll_rig([(0, 18, 0), (dur, 42, -4)])


def c_blind(dur):      # inside cloud, rolled past 90: FO "I can't tell which way is up!"  captain "Pull up! Pull up now!"
    cockpit(dur, cloud=True, warning=0.0)
    F.crew3(dur, cap=[k(0, lean=0.4, pitch=10, shake=1.4), k(3.2, lean=0.45, pitch=-4, shake=1.6)],
            fo=[k(0, lean=0.4, yaw=-25, pitch=-6, shake=1.4), k(1.6, yaw=10, pitch=8)],
            eng=[k(0, lean=0.35, pitch=-8, body=0.6, shake=1.4)])
    c = P.cut_cam([(0, 3.1, (0.27, -5.5, 3.16), (0.29, -5.55, 3.15), (0.6, -5.97, 3.12), (0.6, -5.97, 3.12), 27, 0.008),
                   F.seg_cap(3.1, dur, push=0.06)], dur, jolts=[(0.3, 0.012), (2.0, 0.01), (3.3, 0.014), (4.6, 0.012)]); c.data.clip_start = 0.1
    piv = roll_rig([(0, 95, -30), (2.5, 120, -40), (dur, 70, -20)])
    shake_obj(piv, dur, 0.006, path='location')


def c_normal(dur):     # captain (radio, calm): "San Francisco, condition normal now."  engineer: "...the landing gear is down..."
    cockpit(dur)
    F.crew3(dur, cap=[k(0, lean=0.1, pitch=2, shake=0.15)], fo=[k(0, lean=0.1, pitch=2, shake=0.2)],
            eng=[k(0, lean=0.3, yaw=0, pitch=14, body=0.5, shake=0.3), k(3.3, yaw=0, pitch=14), k(3.9, yaw=88, body=0.65, pitch=0), k(dur, yaw=88)])
    c = P.cut_cam([F.seg_cap(0, 3.7, push=0.06), F.seg_eng(3.7, dur)], dur); c.data.clip_start = 0.3     # captain 1.5-3.5, engineer 4.4-


# ------------------------------------------------------------------ cabin, daytime
def cabin_day(dur, haze=0.02, lights=1.0):
    day(sun=1.5); B.plane(windows=0.0)
    B.cabin(haze=haze, lights=lights, warm=(1.0, 0.92, 0.82), real_seats=[], sphere_from=99)


def c_calm(dur):       # 0: a calm cabin in the morning, people dozing; card: 19 FEB 1985 · 41,000 FT · 274 ON BOARD
    cabin_day(dur, haze=0.015, lights=0.9)
    row = B.ROWS[8]
    F._thin_silhouettes(row)
    F._pax([(-0.95, row), (-0.45, row)], [[k(0, lean=0.0, yaw=-15, pitch=20, shake=0.0)], [k(0, lean=0.05, yaw=20, pitch=14, shake=0.0)]])
    hy = row + 0.24
    K.point('pax_fill', (-0.3, hy + 1.1, 0.4), 6, (1.0, 0.9, 0.75), r=0.3)
    c = B.cam(32)
    K.path_cam(c, lambda u: ((-0.6 + 0.1 * u, hy + 1.4 - 0.35 * u, 0.05), (-0.7, hy, -0.12)), dur, shake=0.001)


def c_gforce(dur):     # 5: passengers pinned by the pull-out, bags and cups flying: "What's happening to us?!"
    cabin_day(dur, haze=0.03, lights=0.8)
    row = B.ROWS[8]
    F._thin_silhouettes(row)
    a = F._pax([(-0.95, row), (-0.45, row)], [[k(0, lean=-0.1, yaw=-10, pitch=-14, shake=1.6), k(2.5, yaw=15, pitch=-20)],
                                              [k(0, lean=-0.1, yaw=25, pitch=-18, shake=1.6), k(3.0, yaw=-10)]], names=[B.PAX[1], B.PAX[0]])
    hy = row + 0.24
    K.point('pax_fill', (-0.3, hy + 1.1, 0.4), 7, (1.0, 0.9, 0.75), r=0.3)
    rnd = random.Random(4)                     # loose things: cups, books, bags tumbling through the aisle
    for i in range(9):
        col = rnd.choice([(0.9, 0.9, 0.88), (0.15, 0.2, 0.45), (0.5, 0.12, 0.1), (0.85, 0.75, 0.3)])
        sz = (rnd.uniform(0.06, 0.25), rnd.uniform(0.05, 0.18), rnd.uniform(0.03, 0.12))
        o = K.box((rnd.uniform(-1.3, 0.3), hy + rnd.uniform(-0.6, 0.6), rnd.uniform(-0.2, 0.5)), sz, K.mat(f'thing{i}', col, 0.0, 0.6), bevel=0.01, name=f'thing{i}')
        p0 = o.location.copy(); v = Vector((rnd.uniform(-1, 1), rnd.uniform(-1.2, 1.2), rnd.uniform(0.6, 2.2)))
        for f in range(0, int(dur * K.FPS) + 1, 3):
            t = f / K.FPS; o.location = p0 + v * t + Vector((0, 0, -0.6 * t * t))
            o.rotation_euler = (t * rnd.uniform(2, 6), t * rnd.uniform(2, 6), t * rnd.uniform(1, 4))
            o.keyframe_insert('location', frame=1 + f); o.keyframe_insert('rotation_euler', frame=1 + f)
    hd = crew.head_pos(a[0])
    c = P.cut_cam([(0, dur, (hd.x - 0.05, hd.y + 1.0, hd.z + 0.08), (hd.x - 0.04, hd.y + 0.85, hd.z + 0.06),
                    tuple(hd + Vector((0, 0.05, -0.02))), tuple(hd + Vector((0, 0.05, -0.02))), 30, 0.006)], dur,
                  jolts=[(0.2, 0.02), (1.4, 0.015), (2.8, 0.02), (4.0, 0.015)])
    roll_rig([(0, 30, -20), (dur, 15, 10)])


# ------------------------------------------------------------------ outside, daytime
def chase(c, r, dur, off_fn, look_off=(0, -20, 0), lens=None):
    """camera that rides with the jet: off_fn(u) -> camera offset from the jet's origin (world axes)"""
    n = int(round(dur * K.FPS))
    for f in range(n + 1):
        bpy.context.scene.frame_set(1 + f); u = f / max(n, 1); u = u * u * (3 - 2 * u)
        p = r.matrix_world.translation
        tgt = r.matrix_world @ Vector(look_off)
        K.look_at(c, tuple(p + Vector(off_fn(u))), tuple(tgt))
        c.keyframe_insert('location', frame=1 + f); c.keyframe_insert('rotation_euler', frame=1 + f)


def x_lean(dur):       # 2: high above sunlit cloud, the jet slowly banks right (autopilot fighting the dead engine)
    day(sun_dir=(-0.4, 0.5, 0.6)); day_clouds(dur=dur)
    r = B.plane(windows=0.0); B.engines(r, 'dead', dur, live={1: -5, 2: -5, 3: -5})
    fly(r, dur, [(0, 4, 0, 0), (dur, 22, -2, -6)])
    c = B.cam(35)
    chase(c, r, dur, lambda u: (-46 + 8 * u, 40 - 10 * u, 8 - 2 * u), look_off=(0, -24, 0))


def x_dive(dur):       # 4: she rolls past 60 degrees and the nose falls into the cloud tops
    day(sun_dir=(-0.4, 0.5, 0.6)); day_clouds(z=-260, dur=dur, speed=60)
    r = B.plane(windows=0.0); B.engines(r, 'dead', dur, live={1: -5, 2: -5, 3: -5})
    fly(r, dur, [(0, 30, -3, 0), (1.5, 62, -14, -15), (3.5, 95, -38, -110), (dur, 105, -50, -170)])
    c = B.cam(28)
    n = int(round(dur * K.FPS))                  # fixed camera above the cloud tops: she falls away past it
    for f in range(n + 1):
        bpy.context.scene.frame_set(1 + f); p = r.matrix_world.translation
        K.look_at(c, (-70, -10, 18), tuple(p + Vector((0, -20, 0))))
        c.keyframe_insert('location', frame=1 + f); c.keyframe_insert('rotation_euler', frame=1 + f)


def x_breakout(dur):   # 7: out of the cloud base, the ocean close below, she pulls up hard (wings flexing)
    day(sun_dir=(-0.3, 0.4, 0.7), sun=2.6, sky=0.85)
    day_clouds(z=420, dur=dur, speed=80, under=True)
    ocean(-2900)
    r = B.plane(windows=0.0); B.engines(r, 'dead', dur, live={1: -5, 2: -5, 3: -5})
    fly(r, dur, [(0, 40, -35, 260), (2.0, 20, -18, 80), (4.0, 6, 2, 10), (dur, 0, 6, 20)])
    c = B.cam(42)
    chase(c, r, dur, lambda u: (-85 + 15 * u, -45 + 25 * u, 26 - 8 * u), look_off=(0, -20, 0))     # above-left: the jet against the ocean


def x_landed(dur):     # 9: San Francisco, the jet stopped on the runway; the camera finds the torn tail. ALL 274 SURVIVED
    day(sun_dir=(0.5, -0.3, 0.6), sun=3.0)
    r = B.plane(windows=0.0, gear=True)
    bpy.context.view_layer.update()
    zmin = min((o.matrix_world @ Vector(cc)).z for o in r.children_recursive if o.type == 'MESH' and not o.hide_render for cc in o.bound_box)
    g = K.box((0, -40, zmin - 0.25), (3000, 3000, 0.5), K.mat('tarmac', (0.07, 0.07, 0.075), 0.0, 0.85), name='ground')
    K.box((0, -40, zmin + 0.005), (45, 3000, 0.01), K.mat('runway', (0.11, 0.11, 0.115), 0.0, 0.8), name='runway')
    for y in range(-400, 400, 30): K.box((0, y, zmin + 0.012), (0.9, 18, 0.01), K.mat('stripe', (0.85, 0.85, 0.8), 0.0, 0.6), name='stripe')
    # torn tail: cut the outer parts off both horizontal stabilisers with jagged cutters
    tailp = [o for o in r.children_recursive if o.type == 'MESH' and any(m and 'HStab' in m.name for m in o.data.materials)]
    for i, sx in enumerate((-1, 1)):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=4.6, subdivisions=2, location=(sx * 10.8, -67.5, 1.9)); cut = bpy.context.object
        cut.name = f'tear{i}'; cut.display_type = 'WIRE'; cut.hide_render = True
        d = cut.modifiers.new('rough', 'DISPLACE'); tx = bpy.data.textures.new(f'tear{i}', 'CLOUDS'); tx.noise_scale = 0.8; d.texture = tx; d.strength = 1.6
        for o in tailp:
            bo = o.modifiers.new(f'tear{i}', 'BOOLEAN'); bo.operation = 'DIFFERENCE'; bo.object = cut; bo.solver = 'EXACT'
    c = B.cam(30)
    K.path_cam(c, lambda u: ((-34 + 22 * u, -40 - 58 * u, zmin + 6 + 7 * u), (-6 + 6 * u, -45 - 18 * u, zmin + 5 + 2 * u)), dur, shake=0.001)     # side -> behind/above the tail: both torn stabilisers
    print('dbg tail parts', [o.name for o in tailp], flush=True)


def _portrait(fn, zoom):
    """9:16 frames: keep each camera's horizontal view (sensor fit HORIZONTAL) and zoom in by `zoom` (lens x zoom, keyed lenses too),
    so faces fill the phone and the jet keeps its wings in frame with more sky/ocean above and below"""
    def run(dur):
        r = fn(dur)
        sc = bpy.context.scene; c = sc.camera
        if c is not None and sc.render.resolution_y > sc.render.resolution_x:
            c.data.sensor_fit = 'HORIZONTAL'; c.data.lens *= zoom
            ad = c.data.animation_data
            if ad and ad.action:
                fcs = getattr(ad.action, 'fcurves', None)
                if fcs is None:      # Blender 5 layered actions
                    fcs = [fc for l in ad.action.layers for st in l.strips for cb in st.channelbags for fc in cb.fcurves]
                for fc in fcs:
                    if fc.data_path == 'lens':
                        for kp in fc.keyframe_points:
                            kp.co[1] *= zoom; kp.handle_left[1] *= zoom; kp.handle_right[1] *= zoom
        return r
    run.__name__ = fn.__name__
    return run


ZOOM = {'x_lean': 1.25, 'x_dive': 1.4, 'x_breakout': 1.2, 'x_landed': 1.0}     # 9:16: exteriors keep the wings in frame
SHOTS = [_portrait(f, ZOOM.get(f.__name__, 1.45))
         for f in (c_calm, c_engine, x_lean, c_rolling, x_dive, c_gforce, c_blind, x_breakout, c_normal, x_landed)]
