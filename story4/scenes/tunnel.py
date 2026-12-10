"""What If You 3D: What if you jumped into a tunnel through the Earth?  (units: metres; hypothetical: no air, no heat)
The person is the realistic MPFB human saved by the story3 person_asset Kaggle job (person.blend, CC0); a plain mannequin
stands in when that file is not attached (local framing tests)."""
import bpy, bmesh, math, os, glob, random
from mathutils import Vector, Matrix
from story4 import kit as K

TR = 2.2            # tunnel radius
RING = 6.0          # ring spacing


# ---------------- person ----------------
def person_path():
    p = os.environ.get('PERSON_BLEND')
    if p and os.path.exists(p): return p
    return next(iter(glob.glob('/kaggle/input/**/person.blend', recursive=True)), None)


class Person:
    def __init__(self):
        self.arm = None; self.root = None; p = person_path()
        if p:
            with bpy.data.libraries.load(p, link=False) as (src, dst): dst.objects = list(src.objects)
            for o in dst.objects:
                if o is None or o.type in ('CAMERA', 'LIGHT'): continue
                bpy.context.scene.collection.objects.link(o)
            arms = [o for o in dst.objects if o is not None and o.type == 'ARMATURE']
            self.arm = arms[0] if arms else None
            tops = [o for o in dst.objects if o is not None and o.parent is None and o.type not in ('CAMERA', 'LIGHT')]
            self.root = K.empty(name='person_root')
            for o in tops:
                o.parent = self.root
        else:
            self.root = K.empty(name='person_root'); m = K.mat('skin', (0.55, 0.36, 0.26), 0, 0.5, sss=0.1)
            cl = K.mat('cloth', (0.08, 0.12, 0.2), 0, 0.7)
            for loc, r, d, mm in [((0, 0, 1.28), 0.17, 0.55, cl), ((0.09, 0, 0.45), 0.08, 0.85, cl), ((-0.09, 0, 0.45), 0.08, 0.85, cl),
                                  ((0.27, 0, 1.25), 0.05, 0.6, m), ((-0.27, 0, 1.25), 0.05, 0.6, m)]:
                K.cyl(loc, r, d, mm, name='mq').parent = self.root
            K.sphere((0, 0, 1.68), 0.12, m, name='mqhead').parent = self.root
        self.m0 = self.arm.matrix_world.to_3x3().copy() if self.arm else None
        self.bones = {}
        if self.arm:
            norm = {b.name.lower().replace('.', '_'): b for b in self.arm.pose.bones}
            want = {'ua': ['upperarm01_{s}', 'upperarm_{s}', 'upper_arm_{s}'], 'la': ['lowerarm01_{s}', 'lowerarm_{s}', 'forearm_{s}'],
                    'ul': ['upperleg01_{s}', 'upperleg_{s}', 'thigh_{s}'], 'll': ['lowerleg01_{s}', 'lowerleg_{s}', 'shin_{s}', 'calf_{s}']}
            for k, pats in want.items():
                for s in ('l', 'r'):
                    b = next((norm[p.format(s=s)] for p in pats if p.format(s=s) in norm), None)
                    if b: self.bones[k + s] = b
        print('person', p, 'bones', {k: b.name for k, b in self.bones.items()}, flush=True)

    def aim(self, pb, d):
        """point bone pb along character-local direction d (x = their left, -y = forward, z = up)"""
        bpy.context.view_layer.update()
        dl = (self.m0.inverted() @ Vector(d)).normalized()
        cur = (pb.tail - pb.head).normalized()
        q = cur.rotation_difference(dl); m = pb.matrix.copy()
        new = (q.to_matrix() @ m.to_3x3()).to_4x4(); new.translation = m.translation; pb.matrix = new

    def pose(self, spec, t, f0=1):
        if not self.arm: return
        for pb in self.arm.pose.bones:
            pb.rotation_quaternion = (1, 0, 0, 0); pb.rotation_euler = (0, 0, 0)
        order = ['ual', 'lal', 'uar', 'lar', 'ull', 'lll', 'ulr', 'llr']
        for k in order:
            if k in spec and k in self.bones: self.aim(self.bones[k], spec[k])
        bpy.context.view_layer.update()
        fr = f0 + int(round(t * K.FPS))
        for k in order:
            if k in self.bones:
                pb = self.bones[k]; pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode == 'QUATERNION' else 'rotation_euler', frame=fr)


def sym(ua, la, ul, ll):
    """mirror a pose given for the LEFT side (x>0) onto the right"""
    f = lambda v: (-v[0], v[1], v[2])
    return dict(ual=ua, lal=la, uar=f(ua), lar=f(la), ull=ul, lll=ll, ulr=f(ul), llr=f(ll))


POSE = {
    'jump': dict(ual=(0.35, -0.45, 0.8), lal=(0.2, -0.6, 0.75), uar=(-0.35, -0.3, 0.85), lar=(-0.15, -0.55, 0.8),
                 ull=(0.08, -0.75, -0.65), lll=(0.05, 0.25, -1), ulr=(-0.08, 0.3, -0.95), llr=(-0.05, 0.85, -0.55)),
    'fall': sym((0.85, 0.1, 0.5), (0.6, -0.2, 0.8), (0.15, -0.12, -1), (0.1, 0.25, -1)),
    'fall2': sym((0.92, 0.15, 0.35), (0.75, -0.1, 0.65), (0.2, -0.2, -1), (0.12, 0.35, -1)),
    'float': sym((1.0, -0.1, 0.15), (1.0, -0.3, 0.3), (0.07, -0.05, -1), (0.05, 0.12, -1)),
}


def sway(p, dur, a='fall', b='fall2', every=0.45):
    t = 0.0; i = 0
    while t <= dur + 0.01:
        p.pose(POSE[a if i % 2 == 0 else b], t); t += every; i += 1


# ---------------- sets ----------------
def rock(name, dark, light, glow=None, gs=0.0, scale=1.2):
    m = K.mat(name, dark, 0.0, 0.85); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    tc = nt.nodes.new('ShaderNodeTexCoord')      # object space: textures in metres, not stretched over long walls
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = scale; nz.inputs['Detail'].default_value = 12.0
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (*dark, 1); ramp.color_ramp.elements[1].color = (*light, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.6; bp.inputs['Distance'].default_value = 0.2
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    if glow:
        vr = nt.nodes.new('ShaderNodeTexVoronoi'); vr.feature = 'DISTANCE_TO_EDGE'; vr.inputs['Scale'].default_value = scale * 1.5
        nt.links.new(tc.outputs['Object'], vr.inputs['Vector'])
        cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.0; cr.inputs['From Max'].default_value = 0.025
        cr.inputs['To Min'].default_value = gs; cr.inputs['To Max'].default_value = 0.0
        nt.links.new(vr.outputs['Distance'], cr.inputs['Value']); nt.links.new(cr.outputs['Result'], p.inputs['Emission Strength'])
        p.inputs['Emission Color'].default_value = (*glow, 1)
    return m


def tunnel(length=480, wall=None, ring_col=(1.0, 0.75, 0.45), ring_es=10.0, z_top=60.0):
    """tunnel along -Z from z_top, under an empty (animate its z to make the walls rush past)"""
    root = K.empty((0, 0, 0), name='tunnel')
    wall = wall or rock('crust', (0.05, 0.04, 0.035), (0.16, 0.12, 0.09))
    w = K.cyl((0, 0, z_top - length / 2), TR, length, wall, v=64, name='wall'); w.parent = root
    rm = K.glow('ring', ring_col, ring_es)
    for i in range(int(length / RING)):
        bpy.ops.mesh.primitive_torus_add(major_radius=TR - 0.04, minor_radius=0.035, location=(0, 0, z_top - 2 - i * RING), major_segments=64, minor_segments=8)
        r = bpy.context.object; r.data.materials.append(rm); r.parent = root
    sm = K.glow('streak', (0.75, 0.85, 1.0), 1.5); rnd = random.Random(5)
    for i in range(int(length / 10)):
        a = rnd.random() * 2 * math.pi; z = z_top - rnd.random() * length; L = 1.5 + rnd.random() * 3
        s = K.cyl((math.cos(a) * (TR - 0.06), math.sin(a) * (TR - 0.06), z), 0.004, L, sm, v=6, name='streak'); s.parent = root
    return root


def rush(root, dur, v0, v1, z0=0.0):
    """walls move up past the faller: speed v0 -> v1 (m/s, linear change)"""
    n = int(dur * K.FPS); z = z0
    for f in range(n + 1):
        t = f / K.FPS; v = v0 + (v1 - v0) * t / max(dur, 1e-6)
        root.location.z = z; root.keyframe_insert('location', index=2, frame=1 + f); z += v / K.FPS
    return z


def sky_world(elev=6, rot=200, strength=0.25):
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    for st in ('NISHITA', 'MULTIPLE_SCATTERING', 'SINGLE_SCATTERING'):
        try: sky.sky_type = st; break
        except Exception: pass
    try: sky.sun_elevation = math.radians(elev); sky.sun_rotation = math.radians(rot)
    except Exception: pass
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = strength


def night_world(col=(0.004, 0.006, 0.014)):
    sc = bpy.context.scene; w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True
    nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = 1.0
    vr = nt.nodes.new('ShaderNodeTexVoronoi'); vr.inputs['Scale'].default_value = 900.0
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.035
    mr.inputs['To Min'].default_value = 3.0; mr.inputs['To Max'].default_value = 0.0
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (*col, 1); mix.inputs['B'].default_value = (1, 1, 1, 1)
    nt.links.new(vr.outputs['Distance'], mr.inputs['Value']); nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], bg.inputs['Color'])


def ground_with_hole(m, r=TR, glow=(1.0, 0.6, 0.25)):
    bpy.ops.mesh.primitive_plane_add(size=300); g = bpy.context.object; g.data.materials.append(m)
    sub = g.modifiers.new('sub', 'SUBSURF'); sub.subdivision_type = 'SIMPLE'; sub.levels = 6; sub.render_levels = 6
    c = K.cyl((0, 0, 0), r, 4, v=96, name='cut'); c.hide_render = True; c.hide_viewport = True
    b = g.modifiers.new('hole', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'
    bpy.ops.mesh.primitive_torus_add(major_radius=r + 0.02, minor_radius=0.05, location=(0, 0, 0.0), major_segments=96, minor_segments=10)
    rim = bpy.context.object; rim.data.materials.append(K.glow('rim', glow, 14.0))
    tunnel(60, ring_es=14.0, z_top=0.0)
    p = K.point('holeglow', (0, 0, -3.0), 3000, glow, r=1.0)
    return g


def asphalt():
    m = rock('asphalt', (0.035, 0.035, 0.04), (0.08, 0.08, 0.085), scale=40.0)
    m.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.75
    return m


def street():
    sky_world(5, 210, 0.3)
    K.area('fill', (2.5, -3.5, 1.2), 250, 2.0, (1.0, 0.9, 0.8), tgt=(0, 0, 1.4))
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.5; sun.color = (1.0, 0.7, 0.45); sun.angle = math.radians(3)
    so = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(so); so.rotation_euler = (math.radians(80), 0, math.radians(-150))
    ground_with_hole(asphalt())
    lm = K.glow('lane', (0.9, 0.85, 0.6), 0.3)
    for i in range(-12, 13):
        if abs(i * 4) < 4: continue
        K.box((-5.0, i * 4.0, 0.005), (0.15, 2.0, 0.01), lm, name='lane')
    win = K.mat('facade', (0.03, 0.03, 0.035), 0.0, 0.6); nt = win.node_tree; p = nt.nodes['Principled BSDF']
    br = nt.nodes.new('ShaderNodeTexBrick'); br.inputs['Color1'].default_value = (1.0, 0.75, 0.4, 1); br.inputs['Color2'].default_value = (0.2, 0.12, 0.06, 1)
    br.inputs['Mortar'].default_value = (0, 0, 0, 1); br.inputs['Scale'].default_value = 1.6; br.inputs['Mortar Size'].default_value = 0.06
    nt.links.new(br.outputs['Color'], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = 1.2
    rnd = random.Random(2)
    for i in range(14):
        side = -1 if i % 2 else 1; y = -40 + i * 7 + rnd.random() * 3; h = 12 + rnd.random() * 30
        K.box((side * (14 + rnd.random() * 6), y, h / 2), (8 + rnd.random() * 4, 6, h), win, name='bldg')
    for i in range(6):
        K.cyl((4.5, -20 + i * 9, 3.0), 0.06, 6, K.mat('pole', (0.05, 0.05, 0.05), 0.8, 0.4), name='pole')
        K.point('lamp', (4.0, -20 + i * 9, 6.0), 150, (1.0, 0.8, 0.55), r=0.2)


def desert_night():
    night_world()
    sand = rock('sand', (0.18, 0.13, 0.08), (0.32, 0.24, 0.15), scale=3.0)
    ground_with_hole(sand, glow=(0.45, 0.75, 1.0))
    moon = bpy.data.lights.new('moon', 'SUN'); moon.energy = 0.6; moon.color = (0.6, 0.7, 1.0)
    mo = bpy.data.objects.new('moon', moon); bpy.context.scene.collection.objects.link(mo); mo.rotation_euler = (math.radians(60), 0, math.radians(40))
    rnd = random.Random(9)
    for i in range(10):
        a = rnd.random() * 2 * math.pi; d = 25 + rnd.random() * 40
        s = K.sphere((math.cos(a) * d, math.sin(a) * d, -6), 9 + rnd.random() * 8, sand, name='dune'); s.scale.z = 0.35


def arrows(n=4, r=1.1, col=(0.35, 0.85, 1.0)):
    root = K.empty(name='arrows'); m = K.glow('arrow', col, 9.0)
    for i in range(n):
        a = i * 2 * math.pi / n + 0.4; piv = K.empty((math.cos(a) * r, math.sin(a) * r, 0.9), name='arrow_piv'); piv.parent = root
        K.cyl((0, 0, 0.2), 0.025, 0.4, m, v=12, name='shaft').parent = piv
        K.cone((0, 0, -0.06), 0.07, 0.0, 0.16, m, rot=(math.pi, 0, 0), v=16, name='head').parent = piv
    return root


def counter(values, loc, size, cam, t0, t1, col=(1.0, 0.82, 0.35)):
    """number that counts through values between t0 and t1 (one text object per value, switched with hide_render keys)"""
    objs = []
    for i, v in enumerate(values):
        o = K.number(v, loc, size, cam, col=col, t_in=-1)
        o.scale = (1, 1, 1); o.animation_data_clear(); objs.append(o)
    n = len(values)
    for i, o in enumerate(objs):
        on = t0 + (t1 - t0) * i / max(1, n - 1); off = t0 + (t1 - t0) * (i + 1) / max(1, n - 1) if i < n - 1 else 1e9
        for t, hid in [(0, True), (on, False), (min(off, 999), True)]:
            o.hide_render = hid; o.keyframe_insert('hide_render', frame=1 + int(round(max(0, t) * K.FPS)))
    return objs


def cam_rig(lens=24, fstop=None):
    c = K.camera(lens, fstop); c.data.clip_start = 0.02; c.data.clip_end = 2000; return c


def num(txt, fn, u, frac, dz, size, cam, t_in):
    """in-world number on the camera->target line at shot time u, raised dz (stays centred in frame)"""
    r = fn(u); return K.number(txt, tuple(Vector(r[0]).lerp(Vector(r[1]), frac) + Vector((0, 0, dz))), size, cam, t_in=t_in)


# ---------------- shots ----------------
APEX = Vector((0, 0.3, 1.1))          # where the jumper hangs at the start of beat 0 (and at the end of beat 7)
C0 = (Vector((1.1, -1.9, 0.2)), Vector((0, 0.3, 1.5)))      # low angle at the rim, looking up


def jumper(p, keys):
    K.key(p.root, 'location', keys)


def s0(dur):
    street(); p = Person(); p.pose(POSE['jump'], 0); p.pose(POSE['fall'], dur)
    jumper(p, [(0, tuple(APEX)), (dur * 0.35, tuple(APEX + Vector((0, -0.15, 0.12)))), (dur, (0, -0.1, -2.6))])
    K.path_cam(cam_rig(22, 4.0), lambda u: (C0[0].lerp(Vector((0.7, -0.9, -0.6)), u), C0[1].lerp(Vector((0, 0, -2.5)), u)), dur,
               focus=lambda t: tuple(APEX + Vector((0, 0, 0.8 - 2.5 * t / dur))), shake=0.01)


def s1(dur):
    p = Person(); p.root.location = (0, 0, -1.0); sway(p, dur)
    root = tunnel(); rush(root, dur, 12, 30)
    K.point('fill', (0.6, -0.8, 1.5), 60, (1.0, 0.85, 0.7), r=0.3)
    K.path_cam(cam_rig(20, 5.6), lambda u: (Vector((0.35, -0.55, 2.4 - 0.3 * u)), Vector((0, 0, -3.0))), dur, focus=(0, 0, 0.0), shake=0.015)


def earth_layers():
    """cutaway Earth (radius 6): crust, mantle, outer core, inner core; quarter removed facing the camera"""
    specs = [('crust', 6.0, rock('crustE', (0.04, 0.09, 0.2), (0.1, 0.25, 0.12), scale=1.5)),
             ('mantle', 5.85, K.mat('mantle', (0.35, 0.06, 0.02), 0, 0.7, emit=(0.8, 0.15, 0.02), es=0.25)),
             ('outer', 3.3, K.mat('outer', (0.9, 0.4, 0.05), 0, 0.5, emit=(1.0, 0.45, 0.05), es=1.5)),
             ('inner', 1.15, K.mat('inner', (1.0, 0.9, 0.6), 0, 0.4, emit=(1.0, 0.85, 0.5), es=6.0))]
    for k, (nm, r, m) in enumerate(specs):
        d = 0.02 * k      # inner layers' cut faces sit slightly in front: no z-fighting
        cut = K.box((4 + d, -4 - d, 4 + d), (8, 8, 8), name='cutter'); cut.hide_render = True; cut.hide_viewport = True
        s = K.sphere((0, 0, 0), r, m, name=nm)
        b = s.modifiers.new('cut', 'BOOLEAN'); b.object = cut; b.operation = 'DIFFERENCE'
    K.cyl((0, 0, 0), 0.05, 12.4, K.glow('tline', (0.4, 0.9, 1.0), 12.0), v=16, name='tunnel_line')


def s2(dur):
    night_world((0.002, 0.003, 0.008)); earth_layers()
    K.area('key', (-12, -10, 10), 4000, 6, (1.0, 0.95, 0.9), tgt=(0, 0, 0))
    dot = K.sphere((0, 0, 6.0), 0.12, K.glow('you', (1.0, 1.0, 1.0), 30.0), name='you')
    K.key(dot, 'location', [(0, (0, 0, 6.0)), (dur, (0, 0, 0.0))])
    cam = cam_rig(30)
    fn = lambda u: (Vector((9 + 6 * u, -10 - 8 * u, 9 - 3 * u)), Vector((0, 0, 3.0 - 2.0 * u)))
    num('19 MIN', fn, 0.8, 0.55, 3.2, 1.0, cam, dur * 0.45)
    K.path_cam(cam, fn, dur)


def s3(dur):
    bpy.context.scene.render.motion_blur_shutter = 0.15
    p = Person(); p.root.location = (0, 0, -1.0); sway(p, dur, every=0.3)
    root = tunnel(wall=rock('mantleW', (0.12, 0.03, 0.01), (0.3, 0.08, 0.02), glow=(1.0, 0.35, 0.05), gs=3.0), ring_col=(1.0, 0.55, 0.2), ring_es=14.0)
    rush(root, dur, 60, 85)
    K.point('fill', (-0.6, -0.8, 1.2), 80, (1.0, 0.7, 0.45), r=0.3)
    cam = cam_rig(26, 5.6)
    vals = [f'{v:.1f} km/s' for v in [7.9, 8.2, 8.5, 8.8, 9.0, 9.2, 9.4, 9.5, 9.6, 9.7]]
    fn = lambda u: (Vector((math.cos(-1.9 + 0.6 * u) * 1.35, math.sin(-1.9 + 0.6 * u) * 1.35, 1.6 - 0.4 * u)), Vector((0.1, 0, 0.9)))
    r = fn(0.5); counter(vals, tuple(r[0].lerp(r[1], 0.55) + Vector((0, 0, 0.3))), 0.075, cam, 0.15, dur * 0.75)
    K.path_cam(cam, fn, dur,
               focus=(0, 0, 1.0), shake=0.01)


def s4(dur):
    bpy.context.scene.render.motion_blur_shutter = 0.15
    p = Person(); p.root.location = (0, 0, -0.9); sway(p, dur, 'fall', 'float', 0.6)
    K.key(p.root, 'rotation_euler', [(dur * 0.25, (0, 0, 0)), (dur * 0.75, (0, math.pi, 0))])
    root = tunnel(wall=rock('coreW', (0.12, 0.06, 0.015), (0.3, 0.17, 0.05), glow=(1.0, 0.75, 0.3), gs=1.5), ring_col=(1.0, 0.9, 0.7), ring_es=8.0)
    rush(root, dur, 90, 80)
    ar = arrows(); ar.location = (0, 0, -0.9)
    for c in ar.children:
        K.key(c, 'rotation_euler', [(dur * 0.4, (0, 0, 0)), (dur * 0.6, (math.pi, 0, 0))])
    K.point('fill', (0.8, -0.8, 0.8), 70, (1.0, 0.9, 0.7), r=0.3)
    K.path_cam(cam_rig(24, 5.6), lambda u: (Vector((math.cos(-1.6 + 2.6 * u) * 1.4, math.sin(-1.6 + 2.6 * u) * 1.4, 0.6 + 0.4 * math.sin(u * math.pi))),
                                             Vector((0, 0, 0.0))), dur, focus=(0, 0, 0.0), shake=0.008)


def s5(dur):
    # after the flip: head first, travelling "up" (-Z in this set, so the walls rush past toward +Z); light ahead
    p = Person(); p.root.rotation_euler = (0, math.pi, 0); p.root.location = (0, 0, 0.8); sway(p, dur, 'float', 'fall2', 0.7)
    root = tunnel(wall=rock('mantleW2', (0.1, 0.03, 0.01), (0.25, 0.07, 0.02), glow=(1.0, 0.35, 0.05), gs=1.5), ring_col=(1.0, 0.6, 0.3))
    rush(root, dur, 25, 6)
    end = K.cyl((0, 0, -60), TR, 0.1, K.glow('daylight', (0.75, 0.85, 1.0), 12.0), v=64, name='exit')
    K.key(end, 'location', [(0, (0, 0, -70)), (dur, (0, 0, -25))])
    K.point('fill', (0.5, -0.7, 0.0), 50, (0.8, 0.9, 1.0), r=0.3)
    K.path_cam(cam_rig(22, 5.6), lambda u: (Vector((0.3, -0.5, 2.6 - 0.4 * u)), Vector((0, 0, -6))), dur, focus=(0, 0, 0.0), shake=0.006)


def s6(dur):
    desert_night(); p = Person(); sway(p, dur, 'float', 'float', 1.0)
    top = Vector((0, 0, 1.0))
    K.key(p.root, 'location', [(0, (0, 0, -2.4)), (dur * 0.55, tuple(top)), (dur, tuple(top + Vector((0, 0, 0.04))))])
    K.point('rimlight', (0, 0, -0.5), 300, (0.45, 0.75, 1.0), r=0.5)
    cam = cam_rig(24, 4.0)
    fn = lambda u: (Vector((-1.6 + 0.4 * u, -3.2 + 0.5 * u, 0.25 + 0.1 * u)), Vector((0, 0, 1.2 + 0.6 * u)))
    num('38 MIN', fn, 0.8, 0.85, 1.25, 0.3, cam, dur * 0.6)
    K.path_cam(cam, fn, dur,
               focus=(0, 0, 1.6), shake=0.004)


def s7(dur):
    # far side: they drop back in; ends on the framing that opens beat 0 (loop)
    street(); p = Person(); p.pose(POSE['float'], 0); p.pose(POSE['jump'], dur)
    jumper(p, [(0, tuple(APEX + Vector((0, 0, 2.2)))), (dur, tuple(APEX))])
    K.path_cam(cam_rig(22, 4.0), lambda u: (C0[0].lerp(Vector((3.5, -5.0, 1.2)), 1 - u), C0[1] + Vector((0, 0, 1.6 * (1 - u)))), dur,
               focus=lambda t: tuple(APEX + Vector((0, 0, 2.2 * (1 - t / dur) + 0.5))), shake=0.006)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7]
