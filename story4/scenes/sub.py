"""Military Tech Explained (Tier 1, Cycles): How a submarine disappears in 60 seconds (ballast tanks).
Real scale (hull 100 m, 10 m wide), dusk ocean (Poly Haven CC0 sky HDRI + Blender ocean), cut-away ballast tanks that
flood with sea water, air venting out of the top as spray, underwater blow with bubbles. Labels are 2D screen text."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K

YEL = (255, 214, 10)
R_OUT, R_IN = 5.0, 4.0              # outer hull, pressure hull
Y_BOW_T, Y_STERN_T = (23.0, 35.0), (-40.0, -28.0)    # ballast tank spans (bow tank just ahead of the sail: big, readable in a cut-away)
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
    if clear:     # v2: no refraction (it showed the HDRI ground as 'seabed grass'): tinted see-through surface + faint reflection
        nt = wm.node_tree; out = nt.nodes['Material Output']
        tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs['Color'].default_value = (0.55, 0.85, 0.95, 1)
        gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.05
        lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.25
        cl = nt.nodes.new('ShaderNodeMath'); cl.operation = 'MULTIPLY'; cl.inputs[1].default_value = 0.35
        nt.links.new(lw.outputs['Fresnel'], cl.inputs[0])
        mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(cl.outputs[0], mx.inputs[0])
        nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
        deep = K.mat('deep', (0.0, 0.0, 0.0), 0.0, 1.0, emit=(0.006, 0.05, 0.08), es=1.0)       # dark blue depth below the hull
        K.box((0, 0, z - 70), (2000, 2000, 1), deep, name='deep')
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
    bronze = bpy.data.materials.get('bronze')
    sp = K.empty((0, -66.9, 0), name='spinner'); sp.parent = root
    sp.driver_add('rotation_euler', 1).driver.expression = 'frame*0.32'      # propeller always turning
    for k in range(7):
        pv = K.empty((0, 0, 0), rot=(0, 2 * math.pi * k / 7, 0), name='bladepiv'); pv.parent = sp
        b = K.box((0, 0, 1.7), (1.1, 0.14, 2.6), bronze, bevel=0.06, name='blade'); b.parent = pv; b.rotation_euler = (0, 0, math.radians(28))
    tanks = []
    for i, (y0, y1) in enumerate((Y_BOW_T, Y_STERN_T)):
        if not cutaway: break
        L = y1 - y0; yc = (y0 + y1) / 2
        tanks.append((yc, L))               # v2: tank = whole hull section (no pressure hull inside): one big chamber to fill
        for yy in (y0, y1):                 # bulkheads (follow the bow taper: no flanges sticking out of the nose)
            rr = R_OUT * 0.99 if yy <= 30 else R_OUT * math.sqrt(max(0.0, 1 - ((yy - 30) / 13.0) ** 2)) - 0.08
            b = _cyl_y((0, yy, 0), rr, 0.25, tankm, 'bulkhead'); b.parent = root
    if cutaway:
        mid = _cyl_y((0, (Y_STERN_T[1] + Y_BOW_T[0]) / 2, 0), R_IN, Y_BOW_T[0] - Y_STERN_T[1], inner, 'phull_mid'); mid.parent = root
        cutter = K.box((-R_OUT * 1.5, 0, 0), (R_OUT * 3, 200, R_OUT * 3), None, name='cutter'); cutter.parent = root
        cutter.display_type = 'WIRE'; cutter.hide_render = True; root['cutter'] = cutter.name
        for o in (body, bow, st):
            md = o.modifiers.new('cut', 'BOOLEAN'); md.operation = 'DIFFERENCE'; md.object = cutter; md.solver = 'EXACT'
        cm = K.mat('cutedge', (0.75, 0.2, 0.08), 0.0, 0.5)       # painted cut edge (red) reads as "cut-away"
        for o in (body, bow, st): o.data.materials.append(cm)
    return root, tanks


def water_in_tanks(root, tanks, t0, t1, dur, empty_at=None, f0=1, keys=None):
    """v2: each cut tank holds AIR (soft white glow) above a level and SEA WATER (bright blue) below it.
    keys = [(t, share of tank height filled with water)]; default: rises t0..t1, or falls over empty_at"""
    wm = K.mat('tankwater', (0.0, 0.18, 0.55), 0.0, 0.12, emit=(0.0, 0.32, 0.95), es=1.6)
    am = K.mat('tankair', (0.85, 0.92, 1.0), 0.0, 0.5, emit=(0.8, 0.9, 1.0), es=0.55)
    if keys is None:
        keys = [(0, 0.0), (t0, 0.0), (t1, 1.0)] if empty_at is None else [(0, 1.0), (empty_at[0], 1.0), (empty_at[1], 0.0)]
    cut = bpy.data.objects.get('cutter'); H = 2 * R_OUT; levels = []
    for i, (yc, L) in enumerate(tanks):
        lvl = K.box((0, yc, -R_OUT), (R_OUT * 2.2, L + 1, 0.01), None, name=f'level{i}'); lvl.parent = root; lvl.hide_render = True
        lvl.display_type = 'WIRE'; levels.append(lvl)
        for nm, m, op in (('water', wm, 'INTERSECT'), ('air', am, 'DIFFERENCE')):
            w = K.cyl((0, yc, 0), R_OUT * 0.9, L - 0.4, m, rot=(math.radians(90), 0, 0), v=96, name=f'{nm}{i}'); w.parent = root
            md = w.modifiers.new('lvl', 'BOOLEAN'); md.operation = op; md.object = lvl; md.solver = 'EXACT'
            if cut: md2 = w.modifiers.new('cut', 'BOOLEAN'); md2.operation = 'DIFFERENCE'; md2.object = cut; md2.solver = 'EXACT'
        for t, sh in keys:
            h = max(sh * H, 0.02)
            lvl.scale = (1, 1, h / 0.01); lvl.location = (0, yc, -R_OUT - 0.05 + h / 2)
            lvl.keyframe_insert('scale', frame=f0 + int(t * K.FPS)); lvl.keyframe_insert('location', frame=f0 + int(t * K.FPS))
    return levels


def tank_labels(cam, root_z, words, t_in=0.3, size=2.8):
    """in-world labels beside the bow tank cut: [(text, z offset, colour)]"""
    for k, (s, dz, col) in enumerate(words):
        K.label(s, (-R_OUT - 2.2, sum(Y_BOW_T) / 2, root_z + dz), size, cam, t_in=t_in + 0.25 * k, col=col)


def spray(root, t0, dur, ys=(26.0, 29.5, 33.0, -38.0, -34.0, -30.0), f0=1, seed=3):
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


def bubbles(root, t0, dur, ys=(26.0, 32.0, -37.0, -31.0), n=40, f0=1, seed=7):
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


# ------------------------------------------------------------------ motion (v2: every shot moves, cuts inside beats)
V = 6.0                                   # cruise speed m/s (~12 knots)


def cruise(root, dur, v=V, f0=1):
    """the whole boat travels along +Y (parent 'travel' empty); returns y offset fn(t) for cameras"""
    tr = K.empty((0, 0, 0), name='travel'); root.parent = tr
    for t in (0.0, dur):
        tr.location = (0, v * t, 0); tr.keyframe_insert('location', frame=f0 + int(round(t * K.FPS)))
    for fc in K.fcurves(tr):
        for kp in fc.keyframe_points: kp.interpolation = 'LINEAR'
    foam(tr)
    return lambda t: v * t


def foam(parent):
    """white water: a churning collar along the hull at the waterline + a widening wake behind the stern"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, 0)); o = bpy.context.object; o.name = 'foam'
    o.scale = (60, 250, 1); bpy.ops.object.transform_apply(scale=True); o.parent = parent; o.location = (0, -80, 0.22)
    fm = bpy.data.materials.new('foam'); fm.use_nodes = True; nt = fm.node_tree; out = nt.nodes['Material Output']
    pr = nt.nodes['Principled BSDF']; pr.inputs['Base Color'].default_value = (0.92, 0.95, 0.97, 1); pr.inputs['Roughness'].default_value = 0.7
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    def M(op, a, b=None, v=None):
        n = nt.nodes.new('ShaderNodeMath'); n.operation = op
        for k, x in enumerate((a, b)):
            if x is None: continue
            if isinstance(x, (int, float)): n.inputs[k].default_value = x
            else: nt.links.new(x, n.inputs[k])
        return n.outputs[0]
    y = sep.outputs['Y']                                  # local y: 0 at plane centre (= world y -80 rel. to boat)
    behind = M('MAXIMUM', M('SUBTRACT', -(-66 + 80), y), 0.0)        # metres behind the stern
    w = M('ADD', M('MULTIPLY', behind, 0.14), 6.2)                     # wake widens behind the boat
    r = M('DIVIDE', M('ABSOLUTE', sep.outputs['X']), w)
    band = nt.nodes.new('ShaderNodeMapRange'); band.inputs['From Min'].default_value = 0.55; band.inputs['From Max'].default_value = 1.0
    band.inputs['To Min'].default_value = 1.0; band.inputs['To Max'].default_value = 0.0; nt.links.new(r, band.inputs['Value'])
    fade = nt.nodes.new('ShaderNodeMapRange'); fade.inputs['From Min'].default_value = 0.0; fade.inputs['From Max'].default_value = 110.0
    fade.inputs['To Min'].default_value = 1.0; fade.inputs['To Max'].default_value = 0.0; nt.links.new(behind, fade.inputs['Value'])
    front = nt.nodes.new('ShaderNodeMapRange'); front.inputs['From Min'].default_value = 120.0; front.inputs['From Max'].default_value = 126.0
    front.inputs['To Min'].default_value = 1.0; front.inputs['To Max'].default_value = 0.0; nt.links.new(y, front.inputs['Value'])
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 0.35; nz.inputs['Detail'].default_value = 9
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
    dr = nz.inputs['W'].driver_add('default_value'); dr.driver.expression = 'frame*0.04'
    ns = nt.nodes.new('ShaderNodeMapRange'); ns.inputs['From Min'].default_value = 0.42; ns.inputs['From Max'].default_value = 0.62
    nt.links.new(nz.outputs['Fac'], ns.inputs['Value'])
    a = M('MULTIPLY', M('MULTIPLY', M('MULTIPLY', band.outputs[0], fade.outputs[0]), front.outputs[0]), ns.outputs[0])
    tr = nt.nodes.new('ShaderNodeBsdfTransparent'); mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(a, mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(pr.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface']); o.data.materials.append(fm)
    return o


def bob(root, dur, amp=0.35, z=Z_FLOAT, f0=1):
    for f in range(0, int(dur * K.FPS) + 1, 3):
        t = f / K.FPS; root.location = (0, 0, z + amp * math.sin(t * 2.1)); root.rotation_euler = (math.radians(0.6 * math.sin(t * 1.7)), math.radians(1.2 * math.sin(t * 1.3)), 0)
        root.keyframe_insert('location', frame=f0 + f); root.keyframe_insert('rotation_euler', frame=f0 + f)


def reveal(root, t0=0.1, t1=0.9, f0=1):
    """the cut-away saw sweeps in: the hull opens on camera"""
    c = bpy.data.objects.get(root.get('cutter', 'cutter'))
    if not c: return
    for t, x in ((0, -R_OUT * 1.5 - 18), (t0, -R_OUT * 1.5 - 18), (t1, -R_OUT * 1.5)):
        c.location.x = x; c.keyframe_insert('location', index=0, frame=f0 + int(t * K.FPS))


def arrows(root, p0, p1, t0, dur, col, n=3, size=0.9, period=0.8, f0=1, name='arrow'):
    """glowing arrowheads flowing from p0 to p1 (root space), looping: shows which way air / water moves"""
    m = K.mat('arw_' + name, col, 0.0, 0.3, emit=col, es=3.0)
    d = Vector(p1) - Vector(p0); q = d.normalized().to_track_quat('Z', 'Y')
    for j in range(n):
        a = K.cone((0, 0, 0), size, 0.0, size * 1.4, m, v=4, name=name); a.parent = root
        a.rotation_mode = 'QUATERNION'; a.rotation_quaternion = q
        for f in range(0, int(dur * K.FPS) + 1, 1):
            t = f / K.FPS
            u = ((t - t0) / period + j / n) % 1.0 if t >= t0 else 0.0
            sc = 0.001 if t < t0 else max(0.001, min(1.0, u / 0.15, (1 - u) / 0.15))
            a.location = Vector(p0) + d * u; a.scale = (sc,) * 3
            a.keyframe_insert('location', frame=f0 + f); a.keyframe_insert('scale', frame=f0 + f)


def multi_cam(segs, dur, jolts=(), f0=1):
    """segs: [(t0, t1, fn(u, t) -> (loc, tgt), lens, shake)]: one camera that CUTS between moving angles inside a beat"""
    c = cam(segs[0][3]); n = int(round(dur * K.FPS)); rnd = random.Random(5); ph = [rnd.random() * 9 for _ in range(6)]; cuts = set()
    seg = lambda t: next((g for g in segs if g[0] <= t < g[1]), segs[-1])
    for f in range(n + 1):
        t = f / K.FPS; sg = seg(t); u = K.ease((t - sg[0]) / max(sg[1] - sg[0], 1e-6))
        loc, tgt = (Vector(v) for v in sg[2](u, t))
        amp = sg[4] + sum(a * math.exp(-(t - tj) / 0.3) for tj, a in jolts if t >= tj)
        loc += Vector((math.sin(t * 7.1 + ph[0]), math.sin(t * 6.3 + ph[1]), math.sin(t * 8.7 + ph[2]))) * amp
        tgt += Vector((math.sin(t * 5.3 + ph[3]), math.sin(t * 4.9 + ph[4]), math.sin(t * 6.1 + ph[5]))) * amp * 0.5
        K.look_at(c, loc, tgt); c.data.lens = sg[3]
        for dp in ('location', 'rotation_euler'): c.keyframe_insert(dp, frame=f0 + f)
        c.data.keyframe_insert('lens', frame=f0 + f)
        if seg(t + 1 / K.FPS) is not sg: cuts.add(f0 + f)
    for idb in (c, c.data):
        for fc in K.fcurves(idb):
            for kp in fc.keyframe_points:
                if int(round(kp.co.x)) in cuts: kp.interpolation = 'CONSTANT'
    return c


def orbit(cx, cy, cz, r0, r1, a0, a1, h0, h1):
    """camera position on an arc around (cx,cy): angle in degrees from +Y toward -X (the cut side)"""
    def f(u):
        a = math.radians(a0 + (a1 - a0) * u); r = r0 + (r1 - r0) * u
        return (cx - r * math.sin(a), cy + r * math.cos(a), cz + h0 + (h1 - h0) * u)
    return f


YC = sum(Y_BOW_T) / 2


# ------------------------------------------------------------------ beats
# 1. "This submarine weighs eight thousand tonnes. Watch it vanish."   (cruising at dusk: wave-skim pass, then drone arc)
def s0(dur):
    world(); ocean(dur); root, _ = submarine(); yo = cruise(root, dur)
    A = lambda u, t: ((-13 + 1 * u, yo(t) + 50 - 9 * u, 1.5 + 0.4 * u), (0, yo(t) + 30, 0.2))
    o = orbit(0, 0, 0, 62, 50, 20, 62, 24, 15)
    B = lambda u, t: ((o(u)[0], o(u)[1] + yo(t), o(u)[2]), (0, yo(t) + 6, -1.0))
    c = multi_cam([(0, 1.7, A, 22, 0.035), (1.7, dur, B, 28, 0.01)], dur)
    num('8,000 TONNES', 1.75)


# 2. "It has no motor that pulls it down. So how does it sink?"   (stern + churning wake, then crane up the sail)
def s1(dur):
    world(); ocean(dur); root, _ = submarine(); yo = cruise(root, dur)
    A = lambda u, t: ((-14 + 3 * u, yo(t) - 84 + 4 * u, 2.2), (0, yo(t) - 58, 0.5))
    B = lambda u, t: ((-17 + 4 * u, yo(t) + 7 - 3 * u, 1.2 + 11 * u), (0, yo(t) + 18, 3.5 + 3 * u))
    multi_cam([(0, 1.05, A, 24, 0.03), (1.05, dur, B, 24, 0.012)], dur)


# 3. "Between its two hulls are giant tanks. Full of air."   (the cut-away saw opens the hull while the camera arcs in)
def s2(dur):
    world(); ocean(dur, clear=True); root, tanks = submarine(cutaway=True); bob(root, dur, amp=0.2)
    water_in_tanks(root, tanks, 0, 0, dur, keys=[(0, 0.0)]); reveal(root, 0.15, 1.0)
    o = orbit(0, YC, 0, 40, 27, 30, 72, 14, 8)
    c = multi_cam([(0, dur, lambda u, t: (o(u), (0, YC + 1, Z_FLOAT - 1.0)), 30, 0.008)], dur)
    tank_labels(c, Z_FLOAT, [('AIR', 1.2, (1.0, 1.0, 1.0))], t_in=1.15)
    num('BALLAST TANKS', 0.3)


# 4. "Air makes it lighter than the water. So it floats."   (both glowing tanks, yellow lift arrows; then side view at the waterline)
def s3(dur):
    world(); ocean(dur, clear=True); root, tanks = submarine(cutaway=True); bob(root, dur)
    water_in_tanks(root, tanks, 0, 0, dur, keys=[(0, 0.0)])
    for yc, L in tanks:
        arrows(root, (-1.5, yc, -R_OUT - 7), (-1.5, yc, -R_OUT - 0.8), 0.2, dur, (1.0, 0.8, 0.05), size=1.1, name='lift')
    A = lambda u, t: ((-30 + 6 * u, 70 - 12 * u, 12 - 3 * u), (0, -2, Z_FLOAT - 1.0))
    B = lambda u, t: ((-52 + 3 * u, -14 + 12 * u, 0.6), (0, -4 + 6 * u, Z_FLOAT - 0.5))
    multi_cam([(0, 1.35, A, 24, 0.01), (1.35, dur, B, 26, 0.02)], dur)
    num('AIR = FLOATS', 0.35)


# 5. "Now the crew opens vents on top."   (deck close-up, spray bursts with a jolt; then high arc)
def s4(dur):
    world(); ocean(dur); root, tanks = submarine(); yo = cruise(root, dur, v=3.0)
    spray(root, 0.25, dur, ys=(26.0, 29.5, 33.0))
    A = lambda u, t: ((-9 + 1 * u, yo(t) + YC + 10 - 3 * u, 6.2 + 0.8 * u), (0, yo(t) + YC, 1.2))
    o = orbit(0, YC, 0, 44, 38, 25, 55, 26, 20)
    B = lambda u, t: ((o(u)[0], o(u)[1] + yo(t), o(u)[2]), (0, yo(t) + YC - 4, 2.0))
    multi_cam([(0, 0.9, A, 22, 0.02), (0.9, dur, B, 30, 0.01)], dur, jolts=[(0.3, 0.12)])
    num('VENTS OPEN', 0.3)


# 6. "Air rushes out. Seawater floods in from below."   (cut-away close: water rushes up, air arrows out the top)
def s5(dur):
    world(); ocean(dur, clear=True); root, tanks = submarine(cutaway=True); bob(root, dur, amp=0.15)
    water_in_tanks(root, tanks, 0.15, dur - 0.1, dur); spray(root, 0.0, dur, ys=(26.0, 29.5, 33.0))
    arrows(root, (-1.2, YC, R_OUT - 0.5), (-1.2, YC, R_OUT + 7), 0.0, dur, (0.95, 0.97, 1.0), name='airout')
    for dy in (-3.5, 3.5):
        arrows(root, (-1.2, YC + dy, -R_OUT - 7), (-1.2, YC + dy, -R_OUT + 1.2), 0.1, dur, (0.1, 0.55, 1.0), name='waterin')
    A = orbit(0, YC, 0, 25, 21, 20, 48, 6.5, 4.0)
    B = lambda u, t: ((-15 + 1 * u, YC - 10 + 2 * u, Z_FLOAT - 7.5 + 1 * u), (0, YC + 1, Z_FLOAT + 0.5))
    c = multi_cam([(0, 1.4, lambda u, t: (A(u), (0, YC, Z_FLOAT - 0.5)), 28, 0.012), (1.4, dur, B, 24, 0.015)], dur, jolts=[(0.05, 0.06)])
    tank_labels(c, Z_FLOAT, [('AIR OUT', 3.6, (1.0, 1.0, 1.0)), ('WATER IN', -3.2, (0.45, 0.8, 1.0))], t_in=0.35)
    num('FLOODING', 0.2)


# 7. "Heavier than the water around it... it slips under."   (waterline: waves wash over the deck; then top-down drone)
def s6(dur):
    world(); ocean(dur); root, _ = submarine(); yo = cruise(root, dur, v=4.0); sink(root, 0.2, dur, z1=-11.0)
    A = lambda u, t: ((-17 + 2 * u, yo(t) + 30 - 4 * u, 1.3), (0, yo(t) + 17, 0.6 - 1.5 * u))
    B = lambda u, t: ((-7 + 2 * u, yo(t) - 2 + 8 * u, 46 - 8 * u), (0, yo(t) + 14, -1.0))
    multi_cam([(0, 1.5, A, 26, 0.03), (1.5, dur, B, 30, 0.006)], dur)


# 8. "To come back up, it blasts compressed air into the tanks."   (underwater orbit; then from below, bubbles pouring out)
def s7(dur):
    world(under=True); underwater(dur); root, tanks = submarine(cutaway=True, z=Z_DIVE)
    water_in_tanks(root, tanks, 0, 0, dur, empty_at=(0.4, dur)); bubbles(root, 0.3, dur)
    for dy in (-3.5, 3.5):
        arrows(root, (-1.2, YC + dy, -R_OUT + 1.0), (-1.2, YC + dy, -R_OUT - 7), 0.35, dur, (0.1, 0.55, 1.0), name='waterout')
    A = orbit(0, YC, 0, 26, 22, 28, 66, -3.0, 0.5)
    B = lambda u, t: ((-11 + 2 * u, YC - 15 + 4 * u, Z_DIVE - 16 + 2 * u), (0, YC, Z_DIVE))
    c = multi_cam([(0, 1.7, lambda u, t: ((A(u)[0], A(u)[1], Z_DIVE + A(u)[2]), (0, YC, Z_DIVE - 0.5)), 28, 0.012),
                   (1.7, dur, B, 22, 0.02)], dur, jolts=[(0.35, 0.08)])
    tank_labels(c, Z_DIVE, [('AIR IN', 3.6, (1.0, 1.0, 1.0)), ('WATER OUT', -3.4, (0.45, 0.8, 1.0))], t_in=0.5)
    num('BLOW!', 0.35)


# 9. "Water out. Air in. And it rises again."   (bow bursts up at the camera; then drone pulls up and away)
def s8(dur):
    world(); ocean(dur); root, _ = submarine(); yo = cruise(root, dur, v=4.0)
    sink(root, 0.0, dur * 0.6, z0=-24.0, z1=Z_FLOAT + 1.5)
    root.rotation_euler = (math.radians(12), 0, 0); root.keyframe_insert('rotation_euler', frame=1)
    spray(root, dur * 0.4, dur, ys=(10.0, 20.0, 30.0, 0.0, -10.0, -20.0))
    A = lambda u, t: ((-15 + 1 * u, yo(t) + 66 - 4 * u, 0.9 + 0.3 * u), (0, yo(t) + 36, 0.5))
    B = lambda u, t: ((-26 - 22 * u, yo(t) + 34 + 18 * u, 8 + 26 * u), (0, yo(t) + 8, 0.0))
    multi_cam([(0, 2.0, A, 24, 0.035), (2.0, dur, B, 28, 0.01)], dur, jolts=[(1.3, 0.1)])


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
