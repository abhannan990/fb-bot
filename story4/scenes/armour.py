"""Military Machines 3D: Why is tank armour slanted?  (units: metres)
Plates rest on the floor and tilt back around their front-bottom edge; the shell flies level along +X at height H."""
import os, bpy, bmesh, math
from mathutils import Vector
from story4 import kit as K

T = 0.10          # 100 mm plate
L = 1.0           # plate length (bottom edge -> top edge)
W = 0.8           # plate width (Y)
H = 0.30          # shell flight height
CYAN = (0.25, 0.8, 1.0)
HOT = (1.0, 0.32, 0.08)


def steel(name='steel', col=(0.30, 0.31, 0.33), rough=0.34):
    m = K.mat(name, col, 1.0, rough); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 60.0; nz.inputs['Detail'].default_value = 8.0
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.08
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    rr = nt.nodes.new('ShaderNodeMapRange'); rr.inputs['To Min'].default_value = rough * 0.75; rr.inputs['To Max'].default_value = rough * 1.3
    nt.links.new(nz.outputs['Fac'], rr.inputs['Value']); nt.links.new(rr.outputs['Result'], p.inputs['Roughness'])
    return m


def common(lens=40, fstop=2.8, xray=False):
    fl = K.studio(world=(0.018, 0.02, 0.024) if not xray else (0.004, 0.012, 0.02), floor=0.0,
                  backdrop=(0.012, 0.011, 0.011) if not xray else (0.004, 0.009, 0.014))
    fl.active_material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.8
    K.area('key', (-1.4, -1.6, 2.6), 150, 0.9, (1.0, 0.88, 0.75), tgt=(0.2, 0, 0.5))
    K.area('rim', (1.5, 1.8, 1.6), 260, 0.7, (0.55, 0.75, 1.0), tgt=(0.2, 0, 0.4))
    K.area('strip', (-0.6, -1.2, 0.9), 40, 0.25, (1.0, 0.95, 0.9), tgt=(0.2, 0, 0.5))
    cam = K.camera(lens, fstop); cam.data.clip_start = 0.01
    return cam


def plate(theta=0.0, x0=0.0, y0=0.0, half=False, m=None, ghost=False):
    """theta = tilt back from vertical (deg). Returns pivot (front-bottom edge)."""
    piv = K.empty((x0, y0, 0), (0, math.radians(theta), 0), 'plate_piv')
    yc, wy = (W / 4, W / 2) if half else (0.0, W)
    b = K.box((T / 2, yc, L / 2), (T, wy, L), m or steel(), bevel=0.003, name='plate'); b.parent = piv
    if ghost:
        gm = K.mat('ghost', (0.3, 0.7, 1.0), 0.0, 0.2, emit=CYAN, es=0.15, alpha=0.08)
        g = K.box((T / 2, -W / 4, L / 2), (T, W / 2, L), gm, name='ghost'); g.parent = piv
        e = K.box((T / 2, -W / 4, L / 2), (T, W / 2, L), K.glow('edge', CYAN, 4.0), name='edge'); e.parent = piv
        wf = e.modifiers.new('wf', 'WIREFRAME'); wf.thickness = 0.003
    return piv


def ruler(piv, t_on, ys=-W / 2 - 0.004, f0=1):
    """glowing thickness marker on the top edge of a plate (child of the plate pivot)"""
    m = K.glow('ruler', CYAN, 0.0)
    for loc, size in [((T / 2, ys, L + 0.006), (T, 0.012, 0.008)), ((0, ys, L - 0.02), (0.006, 0.012, 0.07)), ((T, ys, L - 0.02), (0.006, 0.012, 0.07))]:
        o = K.box(loc, size, m, name='ruler'); o.parent = piv
    K.pulse_emit(m, [(t_on, 0.0), (t_on + 0.15, 14.0), (t_on + 0.5, 6.0)], f0)
    return m


def hit_x(theta): return H * math.tan(math.radians(theta))


def exit_x(theta): return hit_x(theta) + T / math.cos(math.radians(theta))


def shell(name='shell'):
    """75 mm AP shell pointing +X under an empty (move/rotate the empty)."""
    root = K.empty(name=name)
    body = K.mat('shell_steel', (0.55, 0.56, 0.58), 1.0, 0.22, coat=0.3); band = K.mat('band', (0.85, 0.45, 0.22), 1.0, 0.25)
    r = 0.0375
    for o in [K.cyl((-0.10, 0, 0), r, 0.20, body, rot=(0, math.radians(90), 0), name='sbody'),
              K.cone((0.045, 0, 0), r, 0.003, 0.09, body, rot=(0, math.radians(90), 0), name='snose'),
              K.cyl((-0.17, 0, 0), r * 1.06, 0.014, band, rot=(0, math.radians(90), 0), name='sband'),
              K.cyl((-0.13, 0, 0), r * 1.06, 0.010, band, rot=(0, math.radians(90), 0), name='sband2')]:
        o.parent = root
    tr = K.cone((-0.55, 0, 0), 0.03, 0.0, 0.7, K.mat('trail', (1, 0.6, 0.3), 0, 0.3, emit=(1.0, 0.55, 0.25), es=1.6, alpha=0.25),
                rot=(0, math.radians(-90), 0), name='trail')
    tr.parent = root
    return root


def fly(o, keys, spin=6.0, dur=None):
    """keys [(t, (x,y,z))]; spins around its axis (rifling) at spin rev/s."""
    K.key(o, 'location', keys, interp='LINEAR')
    t0, t1 = keys[0][0], keys[-1][0]
    K.key(o, 'rotation_euler', [(t0, (0, 0, 0)), (t1, (spin * (t1 - t0) * 2 * math.pi, 0, 0))], interp='LINEAR')


def path_lines(theta, t0, t1, y=-0.006, approach=True):
    a = hit_x(theta); b = exit_x(theta)
    if approach:
        K.draw_in(K.line((-1.4, y, H), (a, y, H), 0.0035, K.glow('appr', (0.9, 0.9, 1.0), 2.5), 'appr'), t0 - 0.4, t0)
    p = K.line((a, y, H), (b, y, H), 0.009, K.glow('path', HOT, 5.0), 'path'); K.draw_in(p, t0, t1)
    return p


def arc(theta, t0, t1, y=-W / 2 - 0.03, r=0.42):
    pts = [(r * math.sin(math.radians(a)), y, r * math.cos(math.radians(a))) for a in [theta * i / 30 for i in range(31)]]
    c = K.poly_curve(pts, 0.006, K.glow('arc', (1.0, 0.8, 0.3), 10.0), 'arc'); K.grow_curve(c, t0, t1)
    K.line((0, y, 0), (0, y, 0.75), 0.003, K.glow('vref', (0.8, 0.85, 0.9), 2.0), 'vref')
    return c


def num(txt, fn, u, frac, dz, size, cam, t_in):
    """in-world number on the camera->target line at shot time u (0..1), raised dz: always centred in frame"""
    r = fn(u); loc, tgt = Vector(r[0]), Vector(r[1])
    return K.number(txt, tuple(loc.lerp(tgt, frac) + Vector((0, 0, dz))), size, cam, t_in=t_in)


# ---------------- shots ----------------
SH0 = (-0.62, 0, H)          # where the slow-motion shell hangs in beat 0 (and where beat 8 ends)


def cam0(u):
    a = math.radians(250 - 55 * u); c = Vector(SH0) + Vector((0.12, 0, 0)); r = 0.55 - 0.08 * u
    return (c + Vector((r * math.cos(a), r * math.sin(a), 0.05 + 0.06 * u)), c + Vector((0.18 * u, 0, 0)))


def s0(dur):
    cam = common(38, 2.4); plate(60)
    s = shell(); fly(s, [(0, SH0), (dur, (SH0[0] + 0.10, 0, H))], spin=0.6)
    K.path_cam(cam, cam0, dur, focus=lambda t: (SH0[0] + 0.05 * t, 0, H), shake=0.002)


def s1(dur):
    cam = common(32, 4.0)
    piv = plate(0); ruler(piv, 0.35)
    fn = lambda u: ((-1.3 + 0.3 * u, -2.0 + 0.4 * u, 0.6 + 0.4 * u), (0.0, 0, 0.75 + 0.15 * u))
    num('100 mm', fn, 0.7, 0.75, 0.42, 0.16, cam, 0.45)
    K.path_cam(cam, fn, dur, focus=(0.05, -0.4, 0.9))


def s2(dur):
    cam = common(45, 8.0, xray=True); plate(0, half=True, ghost=True)
    s = shell(); fly(s, [(0, (-0.9, 0, H)), (dur, (0.55, 0, H))], spin=3)
    path_lines(0, dur * 0.42, dur * 0.62)
    K.path_cam(cam, lambda u: ((0.02 - 0.12 * u, -1.55 + 0.25 * u, H + 0.05), (0.02, 0, H)), dur, focus=(0, 0, H))


def s3(dur):
    cam = common(35, 5.0)
    piv = plate(0); ruler(piv, 0.0)
    K.key(piv, 'rotation_euler', [(0.15, (0, 0, 0)), (dur * 0.8, (0, math.radians(60), 0))])
    arc(60, 0.15, dur * 0.8)
    fn = lambda u: ((-0.7 + 0.4 * u, -2.2 + 0.2 * u, 0.6), (0.2 + 0.1 * u, 0, 0.5))
    num('60°', fn, 0.85, 0.72, 0.45, 0.16, cam, dur * 0.55)
    K.path_cam(cam, fn, dur, focus=(0.2, -0.4, 0.4))


def s4(dur):
    cam = common(42, 8.0, xray=True); plate(60, half=True, ghost=True)
    s = shell(); fly(s, [(0, (-0.7, 0, H)), (dur * 0.45, (hit_x(60) - 0.05, 0, H)), (dur, (hit_x(60) + 0.05, 0, H))], spin=1)
    path_lines(60, dur * 0.4, dur * 0.7)
    mid = (hit_x(60) + exit_x(60)) / 2
    fn = lambda u: ((mid - 0.45 + 0.3 * u, -1.9 + 0.35 * u, H + 0.3 - 0.1 * u), (mid - 0.05, 0, H + 0.12))
    num('200 mm', fn, 0.85, 0.8, 0.34, 0.13, cam, dur * 0.62)
    K.path_cam(cam, fn, dur, focus=(mid, 0, H))


def s5(dur):
    cam = common(22, 8.0, xray=True)
    for x0, th, lbl in [(-0.65, 0, '100 mm'), (0.05, 60, '200 mm')]:
        piv = plate(th, x0=x0, half=True, ghost=True); ruler(piv, 0.1)
        a, b = x0 + hit_x(th), x0 + exit_x(th)
        K.draw_in(K.line((a, -0.006, H), (b, -0.006, H), 0.009, K.glow('path', HOT, 5.0), 'path'), 0.3, 0.8)
        K.number(lbl, ((a + b) / 2, -0.2, 1.18 if th == 0 else 0.72), 0.15, cam, t_in=0.6 + (0.4 if th else 0))
    K.path_cam(cam, lambda u: ((0.05 + 0.12 * u, -2.75 + 0.2 * u, 0.75 - 0.08 * u), (0.12 + 0.08 * u, 0.0, 0.5)), dur, focus=(-0.1, -0.2, 0.4))


def s6(dur):
    th = 75; cam = common(30, 3.0); plate(th)
    hx = hit_x(th); hit = Vector((hx, 0, H)); n = Vector((-math.cos(math.radians(th)), 0, math.sin(math.radians(th))))
    d = Vector((1, 0, 0)); r = (d - 2 * d.dot(n) * n).normalized()
    th_ = dur * 0.4; s = shell()
    K.key(s, 'location', [(0, (hx - 1.3, 0, H)), (th_, tuple(hit - Vector((0.07, 0, 0)))), (dur, tuple(hit + r * 2.6 + Vector((0, -0.35, 0))))], interp='LINEAR')
    up = math.atan2(r.z, r.x)
    K.key(s, 'rotation_euler', [(0, (0, 0, 0)), (th_, (4 * math.pi, 0, 0)), (dur, (5 * math.pi, -up - 1.3, -0.4))], interp='LINEAR')
    K.sparks(tuple(hit), tuple(r + n * 0.4), th_, n=60, speed=2.6, spread=0.55)
    fl = K.point('flash', tuple(hit + n * 0.05), 0, (1.0, 0.6, 0.25))
    for t, e in [(th_ - 0.04, 0), (th_, 220), (th_ + 0.25, 0)]:
        fl.data.energy = e; fl.data.keyframe_insert('energy', frame=1 + int(t * K.FPS))
    cp = hit + r * 1.05 + Vector((0, -0.42, -0.18))
    K.path_cam(cam, lambda u: (cp + Vector((-0.15 * u, 0.05 * u, 0.0)), hit.lerp(hit + r * 0.35, u)), dur, focus=lambda t: tuple(hit), shake=0.003)
    K.shake_impact(cam, th_, amp=0.012)


def prism(profile, width, m, y0=0.0, name='hull'):
    """profile [(x,z)] in XZ, extruded in Y around y0"""
    me = bpy.data.meshes.new(name); bm = bmesh.new()
    a = [bm.verts.new((x, y0 - width / 2, z)) for x, z in profile]; b = [bm.verts.new((x, y0 + width / 2, z)) for x, z in profile]
    bm.faces.new(a[::-1]); bm.faces.new(b)
    for i in range(len(a)):
        j = (i + 1) % len(a); bm.faces.new((a[i], a[j], b[j], b[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(m)
    bv = o.modifiers.new('bv', 'BEVEL'); bv.width = 0.02; bv.segments = 2; bv.limit_method = 'ANGLE'
    return o


def paint(name='olive', col=(0.045, 0.055, 0.025)):
    m = K.mat(name, col, 0.0, 0.62); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 4.0; nz.inputs['Detail'].default_value = 10.0
    ramp = nt.nodes.new('ShaderNodeValToRGB'); ramp.color_ramp.elements[0].color = (col[0] * 0.55, col[1] * 0.55, col[2] * 0.5, 1)
    ramp.color_ramp.elements[1].color = (col[0] * 1.35, col[1] * 1.25, col[2] * 1.2, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Base Color'])
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.15
    nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], p.inputs['Normal'])
    return m


def tank(t_glow=0.6):
    """generic WW2-style medium tank, front (glacis) facing -X"""
    olive = paint(); dark = K.mat('track', (0.035, 0.033, 0.03), 0.6, 0.55); rub = K.mat('rub', (0.05, 0.05, 0.05), 0.0, 0.7)
    gz0, gz1 = 0.78, 1.38; run = (gz1 - gz0) * math.tan(math.radians(60))
    fx = -2.95
    prism([(2.75, 0.42), (2.75, 1.38), (fx + run, gz1), (fx, gz0), (fx + 0.25, 0.42)], 1.85, olive)
    # glacis plate: highlighted overlay, 45 mm thick, 60 deg from vertical
    gm = paint('glacis'); p = gm.node_tree.nodes['Principled BSDF']; p.inputs['Emission Color'].default_value = (1.0, 0.45, 0.12, 1)
    K.pulse_emit(gm, [(0, 0.0), (t_glow, 0.0), (t_glow + 0.25, 0.5), (t_glow + 0.9, 0.2), (t_glow + 1.6, 0.35)])
    gl = (gz1 - gz0) / math.cos(math.radians(60))
    g = K.box((0, 0, 0), (0.045, 1.9, gl), gm, bevel=0.01, name='glacis')
    g.rotation_euler = (0, math.radians(60), 0); g.location = (fx + run / 2 - 0.02, 0, (gz0 + gz1) / 2 + 0.012)
    edge = K.box((0, 0, 0), (0.075, 1.97, gl + 0.04), K.glow('gedge', (1.0, 0.5, 0.15), 0.0), name='gedge')
    edge.rotation_euler = g.rotation_euler; edge.location = g.location
    wf = edge.modifiers.new('wf', 'WIREFRAME'); wf.thickness = 0.012
    K.pulse_emit(edge.active_material, [(0, 0.0), (t_glow, 0.0), (t_glow + 0.25, 12.0), (t_glow + 1.6, 7.0)])
    for side in (-1, 1):
        y = side * 1.22
        prism([(2.95, 0.28), (2.75, 0.95), (fx + 0.15, 0.95), (fx - 0.05, 0.45), (fx + 0.45, 0.08), (2.55, 0.08)], 0.5, dark, y0=y, name='track')
        prism([(2.9, 0.96), (2.9, 1.02), (fx + 0.05, 1.02), (fx + 0.05, 0.96)], 0.56, olive, y0=y, name='fender')
        for i in range(5):
            K.cyl((fx + 0.75 + i * 0.95, y + side * 0.27, 0.42), 0.37, 0.08, rub, rot=(math.radians(90), 0, 0), name='wheel')
            K.cyl((fx + 0.75 + i * 0.95, y + side * 0.32, 0.42), 0.12, 0.04, olive, rot=(math.radians(90), 0, 0), name='hub')
    tu = K.cone((-0.35, 0, 1.68), 0.98, 0.78, 0.6, olive, v=8, name='turret'); tu.scale = (1.25, 1.0, 1.0)
    K.box((-1.48, 0, 1.68), (0.25, 0.62, 0.42), olive, bevel=0.03, name='mantlet')
    K.cyl((-2.85, 0, 1.70), 0.06, 2.6, olive, rot=(0, math.radians(90), 0), name='barrel')
    K.cyl((-0.1, 0.35, 2.0), 0.28, 0.1, olive, name='hatch')
    if os.environ.get('MOTION', '0') == '1': kit(olive, dark, g, fx, run)
    return fx + run / 2, (gz0 + gz1) / 2


def kit(olive, dark, glacis, fx, run):
    """13 Dec 'detailing is missing': the stowage + fittings a real tank carries (all low-poly, smooth-style)"""
    steel = K.mat('kitsteel', (0.16, 0.16, 0.15), 0.7, 0.4); glass = K.mat('lamp', (0.9, 0.85, 0.6), 0.0, 0.1, emit=(1.0, 0.9, 0.6), es=0.6)
    wood = K.mat('handle', (0.35, 0.22, 0.12), 0.0, 0.7)
    for i in range(9):                                                        # engine deck grille
        K.box((1.15 + i * 0.16, 0, 1.40), (0.07, 1.25, 0.04), steel, bevel=0.01, name='hullkit')
    K.box((1.78, 0, 1.385), (1.5, 1.38, 0.02), steel, name='hullkit')
    for y in (-0.62, 0.62):                                                   # jerry cans + exhausts on the rear plate
        K.box((2.86, y, 0.98), (0.16, 0.34, 0.46), olive, bevel=0.03, name='hullkit')
        K.cyl((2.83, y * 0.45, 0.62), 0.09, 0.24, steel, rot=(0, math.radians(90), 0), v=16, name='hullkit')
    for side in (-1, 1):                                                      # fender stowage: tools + tow cable + track pins
        y = side * 1.2
        K.cyl((0.55, y, 1.06), 0.025, 1.15, wood, rot=(0, math.radians(90), 0), v=10, name='fenderkit')
        K.box((1.2, y, 1.06), (0.22, 0.2, 0.03), steel, bevel=0.01, name='fenderkit')
        K.cyl((-0.9, y, 1.06), 0.025, 0.9, wood, rot=(0, math.radians(90), 0), v=10, name='fenderkit')
        K.box((-0.42, y, 1.06), (0.06, 0.42, 0.06), steel, bevel=0.01, name='fenderkit')
        K.cyl((-1.9, y - side * 0.12, 1.05), 0.03, 1.6, steel, rot=(0, math.radians(90), 0), v=10, name='fenderkit')
        for k in range(4): K.box((2.1 + k * 0.17, y, 1.05), (0.12, 0.3, 0.05), dark, bevel=0.01, name='fenderkit')
        lamp = K.cyl((fx + run + 0.05, side * 0.75, 1.47), 0.09, 0.12, steel, rot=(0, math.radians(90), 0), v=16, name='hullkit')
        K.cyl((fx + run - 0.02, side * 0.75, 1.47), 0.07, 0.02, glass, rot=(0, math.radians(90), 0), v=16, name='hullkit')
    for k, (zz, yy) in enumerate(((-0.25, -0.45), (-0.25, -0.15), (-0.25, 0.15), (-0.25, 0.45), (0.05, -0.3), (0.05, 0.0), (0.05, 0.3))):
        b = K.box((0, 0, 0), (0.05, 0.28, 0.13), dark, bevel=0.01, name='glaciskit'); b.parent = glacis; b.location = (-0.04, yy, zz)
    K.cyl((0.25, -0.38, 2.08), 0.3, 0.2, olive, v=24, name='turretkit')             # commander's cupola, hatch, MG, periscopes
    K.cyl((0.25, -0.38, 2.2), 0.24, 0.05, olive, v=24, name='turretkit')
    K.box((0.25, -0.38, 2.36), (0.32, 0.09, 0.12), steel, bevel=0.01, name='turretkit')
    K.cyl((-0.1, -0.38, 2.36), 0.03, 0.75, steel, rot=(0, math.radians(90), 0), v=10, name='turretkit')
    for a in range(5):
        ang = a * 2 * math.pi / 5
        K.box((0.25 + 0.27 * math.cos(ang), -0.38 + 0.27 * math.sin(ang), 2.2), (0.08, 0.08, 0.08), steel, name='turretkit')
    from mathutils import Matrix
    ant = K.cyl((0.75, 0.55, 1.98), 0.012, 2.2, steel, v=6, name='turretkit_ant'); ant.data.transform(Matrix.Translation((0, 0, 1.1)))
    ant.rotation_euler = (0.08, -0.12, 0)
    for fc_i in (0, 1):                                                       # the aerial whips as the tank moves
        ant.keyframe_insert('rotation_euler', index=fc_i, frame=1)
    for fc in K.fcurves(ant):
        m = fc.modifiers.new('NOISE'); m.scale = 6.0; m.strength = 0.12; m.phase = 2.0 + fc.array_index
    for y in (-0.62, 0.62): K.box((0.45, y, 1.98), (0.4, 0.04, 0.04), steel, name='turretkit')   # grab rails
    K.box((0.95, 0, 1.78), (0.35, 1.2, 0.3), olive, bevel=0.03, name='turretkit')                  # turret bustle box


def s7(dur):
    sc = bpy.context.scene; w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    bg = w.node_tree.nodes['Background']; sky = w.node_tree.nodes.new('ShaderNodeTexSky')
    try: sky.sky_type = 'NISHITA'
    except Exception:
        try: sky.sky_type = 'MULTIPLE_SCATTERING'
        except Exception: pass
    try: sky.sun_elevation = math.radians(9); sky.sun_rotation = math.radians(200)
    except Exception: pass
    w.node_tree.links.new(sky.outputs['Color'], bg.inputs['Color']); bg.inputs['Strength'].default_value = 0.12
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 2.2; sun.color = (1.0, 0.78, 0.55); sun.angle = math.radians(2)
    so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so); so.rotation_euler = (math.radians(78), 0, math.radians(-120))
    bpy.ops.mesh.primitive_plane_add(size=200); gr = bpy.context.object
    gm = paint('ground', (0.07, 0.055, 0.04)); gm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.9
    gr.data.materials.append(gm)
    gx, gz = tank()
    cam = K.camera(26, 5.6); cam.data.clip_end = 400
    fn = lambda u: (Vector((-6.2 + 1.0 * u, -3.4 + 2.4 * u, 0.5 + 0.25 * u)), Vector((gx + 0.9, 0.0, 1.45)))
    num('45 mm @ 60°', fn, 0.8, 0.62, 1.25, 0.34, cam, dur * 0.35)
    K.path_cam(cam, fn, dur,
               focus=(gx, 0, gz), shake=0.006)


def s8(dur):
    cam = common(38, 2.4); plate(60)
    s = shell(); fly(s, [(0, (SH0[0] - 0.35, 0, H)), (dur, SH0)], spin=0.6)
    K.path_cam(cam, lambda u: (cam0(0)[0] + Vector((0.35 * (1 - u), -0.55 * (1 - u), 0.25 * (1 - u))),
                               cam0(0)[1] - Vector((0.3 * (1 - u), 0, 0))), dur, focus=lambda t: (SH0[0] - 0.35 * (1 - t / dur), 0, H), shake=0.002)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
