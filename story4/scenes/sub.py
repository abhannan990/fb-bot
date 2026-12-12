"""Military Tech Explained (Tier 1, Cycles): How a submarine disappears in 60 seconds (ballast tanks).
Real scale (hull 100 m, 10 m wide), dusk ocean (Poly Haven CC0 sky HDRI + Blender ocean), cut-away ballast tanks that
flood with sea water, air venting out of the top as spray, underwater blow with bubbles. Labels are 2D screen text."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K

YEL = (255, 214, 10)
R_OUT, R_IN = 5.0, 4.0              # outer hull, pressure hull
Y_BOW_T, Y_STERN_T = (28.0, 42.0), (-42.0, -30.0)    # ballast tank spans
Z_FLOAT, Z_DIVE = -3.6, -26.0       # hull centre surfaced / dived
SKY = 'qwantani_dusk_2'


def cam(lens=35):
    c = K.camera(lens, None); c.data.clip_start = 0.05; c.data.clip_end = 8000
    bpy.context.scene.render.motion_blur_shutter = 0.06
    return c


def world(under=False):
    sc = bpy.context.scene
    try: K.hdri(SKY, 1.0 if not under else 0.25, rot=1.2)
    except Exception as e:
        print('hdri missing', e); K.studio(world=(0.05, 0.06, 0.09))
    sc.view_settings.exposure = 0.2
    try: sc.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.2; sun.color = (1.0, 0.72, 0.45); sun.angle = 0.02
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(78), 0, math.radians(-120))


def ocean(dur, z=0.0, size=260, clear=False):
    """clear=True: see-through sea (cut-away shots: the hull below the waterline stays visible)"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, z)); o = bpy.context.object; o.name = 'ocean'
    m = o.modifiers.new('ocean', 'OCEAN'); m.geometry_mode = 'GENERATE'; m.size = 1.0; m.spatial_size = size
    m.resolution = 16; m.wave_scale = 1.1; m.choppiness = 1.2; m.wind_velocity = 11.0; m.repeat_x = m.repeat_y = 6
    o.location = (-size * 2.5, -size * 2.5, z)      # 6 x 6 tiles start at the first tile: centre them
    m.time = 0.0; m.keyframe_insert('time', frame=1); m.time = dur; m.keyframe_insert('time', frame=1 + int(dur * K.FPS))
    for fc in K.fcurves(o):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    wm = bpy.data.materials.new('sea'); wm.use_nodes = True; p = wm.node_tree.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.006, 0.02, 0.03, 1); p.inputs['Roughness'].default_value = 0.06
    p.inputs['IOR'].default_value = 1.33; p.inputs['Specular IOR Level'].default_value = 0.6
    if clear:
        p.inputs['Base Color'].default_value = (0.3, 0.7, 0.8, 1); p.inputs['Transmission Weight'].default_value = 1.0
        p.inputs['Roughness'].default_value = 0.03
    o.data.materials.append(wm)
    for pl in o.data.polygons: pl.use_smooth = True
    return o


def hull_mats():
    tiles = bpy.data.materials.new('anechoic'); tiles.use_nodes = True; nt = tiles.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.028, 0.03, 0.032, 1); p.inputs['Roughness'].default_value = 0.62
    tc = nt.nodes.new('ShaderNodeTexCoord'); vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 1.6
    vo.feature = 'DISTANCE_TO_EDGE'; nt.links.new(tc.outputs['Object'], vo.inputs['Vector'])
    bm = nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value = 0.25; bm.inputs['Distance'].default_value = 0.02
    nt.links.new(vo.outputs['Distance'], bm.inputs['Height']); nt.links.new(bm.outputs['Normal'], p.inputs['Normal'])
    inner = K.brushed('pressure_hull', col=(0.42, 0.43, 0.45), rough=0.35, scale=(1.0, 20.0, 1.0))
    tankm = K.mat('tank_inside', (0.16, 0.17, 0.18), 0.6, 0.45)
    return tiles, inner, tankm


def _cyl_y(loc, r, length, m, name, v=96):
    o = K.cyl(loc, r, length, m, rot=(math.radians(90), 0, 0), v=v, name=name); return o


def submarine(cutaway=False, z=Z_FLOAT):
    """hull along +Y (bow at +Y). cutaway: the near side (-X) of the outer hull and tanks is cut open over the tanks"""
    tiles, inner, tankm = hull_mats()
    root = K.empty((0, 0, z), name='sub')
    parts = []
    body = _cyl_y((0, -6, 0), R_OUT, 72, tiles, 'hull'); parts.append(body)
    bow = K.sphere((0, 30, 0), R_OUT, tiles, name='bow'); bow.scale = (1, 2.6, 1); parts.append(bow)
    st = K.cone((0, -52, 0), R_OUT, 0.6, 28, tiles, rot=(math.radians(-90), 0, 0), name='stern'); parts.append(st)
    sail = K.box((0, 18, 6.4), (2.6, 12.0, 8.0), tiles, bevel=1.0, name='sail'); parts.append(sail)
    for sx in (-1, 1):
        fp = K.box((sx * 4.2, 18, 8.0), (6.0, 2.2, 0.35), tiles, bevel=0.15, name='sailplane'); parts.append(fp)
    for rot in (0, 90):
        fin = K.box((0, -62, 0), (0.4, 5.0, 12.0), tiles, bevel=0.2, name='rudder'); fin.rotation_euler = (0, math.radians(rot), 0); parts.append(fin)
    prop = K.cyl((0, -66.2, 0), 1.4, 1.0, K.mat('bronze', (0.55, 0.35, 0.18), 1.0, 0.3), rot=(math.radians(90), 0, 0), name='prop'); parts.append(prop)
    for o in parts: o.parent = root
    tanks = []
    for i, (y0, y1) in enumerate((Y_BOW_T, Y_STERN_T)):
        if not cutaway: break
        L = y1 - y0; yc = (y0 + y1) / 2
        ph = _cyl_y((0, yc, 0), R_IN, L, inner, f'phull{i}'); ph.parent = root
        tanks.append((yc, L))
        for yy in (y0, y1):                 # bulkheads
            b = _cyl_y((0, yy, 0), R_OUT * 0.99, 0.25, tankm, 'bulkhead'); b.parent = root
    if cutaway:
        mid = _cyl_y((0, (Y_STERN_T[1] + Y_BOW_T[0]) / 2, 0), R_IN, Y_BOW_T[0] - Y_STERN_T[1], inner, 'phull_mid'); mid.parent = root
        cutter = K.box((-R_OUT * 1.5, 0, 0), (R_OUT * 3, 200, R_OUT * 3), None, name='cutter'); cutter.parent = root
        cutter.display_type = 'WIRE'; cutter.hide_render = True
        for o in (body, bow, st):
            md = o.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cutter; md.solver = 'EXACT'
        cm = K.mat('cutedge', (0.75, 0.2, 0.08), 0.0, 0.5)       # painted cut edge (red) reads as "cut-away"
        for o in (body, bow, st): o.data.materials.append(cm)
    return root, tanks


def water_in_tanks(root, tanks, t0, t1, dur, empty_at=None, f0=1):
    """sea water rising inside the cut tanks between t0..t1 (or falling from empty_at); blue, slightly glowing on the cut"""
    wm = bpy.data.materials.new('tankwater'); wm.use_nodes = True; nt = wm.node_tree; p = nt.nodes['Principled BSDF']
    p.inputs['Base Color'].default_value = (0.02, 0.25, 0.45, 1); p.inputs['Roughness'].default_value = 0.12
    p.inputs['Emission Color'].default_value = (0.05, 0.4, 0.8, 1); p.inputs['Emission Strength'].default_value = 0.6
    for i, (yc, L) in enumerate(tanks):
        w = K.cyl((0, yc, 0), R_OUT * 0.97, L - 0.4, wm, rot=(math.radians(90), 0, 0), v=96, name=f'water{i}'); w.parent = root
        lvl = K.box((0, yc, -R_OUT), (R_OUT * 2.2, L + 1, 0.01), None, name=f'level{i}'); lvl.parent = root; lvl.hide_render = True
        lvl.display_type = 'WIRE'
        md = w.modifiers.new('lvl', 'BOOLEAN'); md.operation = 'INTERSECT'; md.object = lvl; md.solver = 'EXACT'
        cut = bpy.data.objects.get('cutter')
        if cut: md2 = w.modifiers.new('cut', 'BOOLEAN'); md2.operation = 'DIFFERENCE'; md2.object = cut; md2.solver = 'EXACT'
        H = 2 * R_OUT
        keys = [(0, 0.02), (t0, 0.02), (t1, H)] if empty_at is None else [(0, H), (empty_at[0], H), (empty_at[1], 0.02)]
        for t, h in keys:
            lvl.scale = (1, 1, max(h, 0.02) / 0.01); lvl.location = (0, yc, -R_OUT + h / 2)
            lvl.keyframe_insert('scale', frame=f0 + int(t * K.FPS)); lvl.keyframe_insert('location', frame=f0 + int(t * K.FPS))


def spray(root, t0, dur, ys=(31.0, 35.0, 39.0, -40.0, -36.0, -32.0), f0=1, seed=3):
    """air venting from the tank tops: white spray columns + droplets shooting up"""
    rnd = random.Random(seed)
    sm = bpy.data.materials.new('spray'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.95, 0.97, 1.0, 1)
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 3.5; nz.inputs['Detail'].default_value = 8
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    gr = nt.nodes.new('ShaderNodeTexGradient'); gr.gradient_type = 'SPHERICAL'; nt.links.new(tc.outputs['Object'], gr.inputs['Vector'])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.45; mr.inputs['From Max'].default_value = 0.8
    nt.links.new(nz.outputs['Fac'], mr.inputs['Value'])
    mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(mr.outputs['Result'], mm.inputs[0]); nt.links.new(gr.outputs['Fac'], mm.inputs[1])
    mk = nt.nodes.new('ShaderNodeMath'); mk.operation = 'MULTIPLY'; mk.inputs[1].default_value = 3.0; nt.links.new(mm.outputs[0], mk.inputs[0])
    nt.links.new(mk.outputs[0], vs.inputs['Density'])
    nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    dm = K.mat('drop', (0.9, 0.95, 1.0), 0.0, 0.1, alpha=0.6)
    for y in ys:
        c = K.sphere((0, y, R_OUT + 3), 1.0, None, name='spraycol'); c.data.materials.append(sm); c.parent = root
        tv = t0 + rnd.uniform(0, 0.25)
        for t, s in ((0, 0.001), (tv, 0.001), (tv + 0.3, 1.0), (dur, 1.25)):
            c.scale = (1.3 * s, 1.3 * s, 5.0 * s); c.location = (0, y, R_OUT - 0.3 + 4.6 * s)
            c.keyframe_insert('scale', frame=f0 + int(t * K.FPS)); c.keyframe_insert('location', frame=f0 + int(t * K.FPS))
        for j in range(14):
            d = K.sphere((0, y, R_OUT), rnd.uniform(0.06, 0.16), dm, name='drop'); d.parent = root
            v = Vector((rnd.uniform(-2, 2), rnd.uniform(-2, 2), rnd.uniform(9, 16))); ts = tv + rnd.uniform(0, 1.5)
            for f in range(0, int(dur * K.FPS) + 1, 2):
                t = f / K.FPS; a = max(0.0, t - ts)
                d.location = (v.x * a, y + v.y * a, R_OUT + v.z * a - 4.9 * a * a) if t > ts else (0, y, R_OUT - 1.0)
                d.keyframe_insert('location', frame=f0 + f)


def sink(root, t0, t1, z0=Z_FLOAT, z1=Z_DIVE, f0=1):
    for t, z, p in ((0, z0, 0), (t0, z0, 0), (t0 + (t1 - t0) * 0.4, z0 + (z1 - z0) * 0.25, -3), (t1, z1, -1)):
        root.location = (0, 0, z); root.rotation_euler = (math.radians(p), 0, 0)
        root.keyframe_insert('location', frame=f0 + int(t * K.FPS)); root.keyframe_insert('rotation_euler', frame=f0 + int(t * K.FPS))


def underwater(dur):
    """camera below the surface: blue murk with light shafts from the dusk sky"""
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, -150)); v = bpy.context.object; v.scale = (900, 900, 300); v.name = 'sea_volume'
    vm = bpy.data.materials.new('seavol'); vm.use_nodes = True; nt = vm.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    vs = nt.nodes.new('ShaderNodeVolumePrincipled'); vs.inputs['Color'].default_value = (0.25, 0.6, 0.7, 1)
    vs.inputs['Density'].default_value = 0.012; vs.inputs['Absorption Color'].default_value = (0.05, 0.35, 0.45, 1)
    nt.links.new(vs.outputs[0], nt.nodes['Material Output'].inputs['Volume']); v.data.materials.append(vm)
    sp = bpy.data.lights.new('shaft', 'SPOT'); sp.energy = 4e6; sp.spot_size = math.radians(40); sp.color = (0.8, 0.95, 1.0)
    so = bpy.data.objects.new('shaft', sp); bpy.context.scene.collection.objects.link(so); so.location = (20, 10, 60); so.rotation_euler = (math.radians(10), 0, 0)


def bubbles(root, t0, dur, ys=(30.0, 40.0, -40.0, -32.0), n=40, f0=1, seed=7):
    """compressed air blowing the water out of the bottom of the tanks: bubbles stream out and rise"""
    rnd = random.Random(seed); bm = K.mat('bubble', (0.9, 0.97, 1.0), 0.0, 0.02, alpha=0.35)
    for y in ys:
        for j in range(n):
            b = K.sphere((0, y, -R_OUT), rnd.uniform(0.12, 0.45), bm, name='bub'); b.parent = root
            ts = t0 + rnd.uniform(0, dur - t0); dx, dy = rnd.uniform(-3, 3), rnd.uniform(-2, 2)
            for f in range(0, int(dur * K.FPS) + 1, 2):
                t = f / K.FPS; a = t - ts
                b.location = (dx * min(a, 0.4) * 2.5, y + dy * max(a, 0), -R_OUT - 0.5 + max(a, 0) * 5.5 + (0 if a > 0 else -50))
                b.keyframe_insert('location', frame=f0 + f)


def num(txt, t_in, t_out=None, y=0.17): K.overlay(txt, t_in, t_out, col=YEL, y=y)


# ------------------------------------------------------------------ beats
# 1. "This submarine weighs eight thousand tonnes. Watch it vanish."   (low, at dusk, waves slapping the hull)
def s0(dur):
    world(); ocean(dur); root, _ = submarine()
    c = cam(30)
    K.path_cam(c, lambda u: ((-36 + 6 * u, 66 - 10 * u, 7.0 + 0.6 * u), (0, 8, 1.0)), dur, shake=0.01)
    num('8,000 TONNES', dur * 0.35)


# 2. "It has no motor that pulls it down. So how does it sink?"   (camera rises along the hull to the sail)
def s1(dur):
    world(); ocean(dur); submarine()
    c = cam(26)
    K.path_cam(c, lambda u: ((-26 + 4 * u, -40 + 50 * u, 7 + 10 * u), (0, 18 * u, 2 + 4 * u)), dur)


# 3. "Between its two hulls are giant tanks. Full of air."   (cut-away: tanks revealed)
def s2(dur):
    world(); ocean(dur, clear=True); root, tanks = submarine(cutaway=True)
    c = cam(32)
    K.path_cam(c, lambda u: ((-46 + 4 * u, 52 - 6 * u, 16 - 2 * u), (0, 30, -3)), dur)
    num('BALLAST TANKS', dur * 0.3)


# 4. "Air makes it lighter than the water. So it floats."
def s3(dur):
    world(); ocean(dur, clear=True); root, tanks = submarine(cutaway=True)
    c = cam(24)
    K.path_cam(c, lambda u: ((-70 + 6 * u, -10 + 6 * u, 16), (0, -6, -2)), dur)
    num('AIR = FLOATS', dur * 0.35)


# 5. "Now the crew opens vents on top."   (spray shoots up)
def s4(dur):
    world(); ocean(dur); root, tanks = submarine()
    spray(root, 0.6, dur)
    c = cam(30)
    K.path_cam(c, lambda u: ((-32 + 3 * u, 60 - 4 * u, 13 + 1 * u), (0, 34, 4)), dur, shake=0.012)
    num('VENTS OPEN', 0.7)


# 6. "Air rushes out. Seawater floods in from below."   (cut-away: blue water rising in the tanks)
def s5(dur):
    world(); ocean(dur, clear=True); root, tanks = submarine(cutaway=True)
    water_in_tanks(root, tanks, 0.3, dur - 0.2, dur); spray(root, 0.0, dur)
    c = cam(32)
    K.path_cam(c, lambda u: ((-44 + 4 * u, 50 - 5 * u, 15), (0, 33, -2)), dur)
    num('FLOODING', 0.6)


# 7. "Heavier than the water around it... it slips under."   (waves close over the sail)
def s6(dur):
    world(); ocean(dur); root, _ = submarine(); sink(root, 0.2, dur, z1=-11.0)
    c = cam(30)
    K.path_cam(c, lambda u: ((-34 + 4 * u, 62 - 6 * u, 7.5), (0, 16, 0.5 - 4 * u)), dur, shake=0.008)


# 8. "To come back up, it blasts compressed air into the tanks."   (underwater, bubbles pour out of the bottom)
def s7(dur):
    world(under=True); underwater(dur); root, tanks = submarine(cutaway=True, z=Z_DIVE)
    water_in_tanks(root, tanks, 0, 0, dur, empty_at=(0.4, dur)); bubbles(root, 0.3, dur)
    c = cam(26)
    K.path_cam(c, lambda u: ((-46 + 5 * u, 40 - 6 * u, Z_DIVE - 6 + 2 * u), (0, 20, Z_DIVE)), dur)
    num('BLOW!', 0.4)


# 9. "Water out. Air in. And it rises again."   (bursts back up through the surface)
def s8(dur):
    world(); ocean(dur); root, _ = submarine(); sink(root, 0.0, dur * 0.7, z0=-24.0, z1=Z_FLOAT + 1.5)
    root.rotation_euler = (math.radians(12), 0, 0); root.keyframe_insert('rotation_euler', frame=1)
    spray(root, dur * 0.45, dur, ys=(10.0, 20.0, 30.0, 0.0, -10.0, -20.0))
    c = cam(26)
    K.path_cam(c, lambda u: ((-48 + 6 * u, 46 - 10 * u, 8 + 1.5 * u), (0, 10, 1)), dur, shake=0.012)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
