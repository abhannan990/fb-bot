"""Factory Inside 3D: How does the lead get INSIDE a pencil?  (units: 1 = 10 cm)"""
import bpy, math
from mathutils import Vector
from story4 import kit as K

SLAT = (1.85, 0.73, 0.05)        # half-slat, 5 mm thick
GROOVES = 8
R = 0.011                          # lead radius (2.2 mm lead)


def groove_y(i): return (i - (GROOVES - 1) / 2) * (SLAT[1] / GROOVES)


def common(cam_lens=50, fstop=2.0):
    fl = K.studio(world=(0.010, 0.009, 0.010), floor=-0.06, backdrop=(0.02, 0.018, 0.017))
    fl.active_material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.62
    K.area('key', (-1.6, -2.2, 2.4), 260, 1.8, (1.0, 0.9, 0.78))
    K.area('rim', (1.8, 2.0, 1.2), 380, 1.0, (0.55, 0.75, 1.0))
    K.area('fill', (2.4, -1.8, 0.6), 50, 2.5)
    cam = K.camera(cam_lens, fstop); cam.data.clip_start = 0.005
    return cam


def slat(z=0.0, flip=False, name='slat', mat=None):
    m = mat or K.wood()
    o = K.box((0, 0, z), SLAT, m, name=name)
    zc = z + (-SLAT[2] / 2 if flip else SLAT[2] / 2)
    for i in range(GROOVES):
        c = K.cyl((0, groove_y(i), zc), R * 1.05, SLAT[0] * 1.2, rot=(0, math.radians(90), 0), v=24, name='cut')
        c.hide_render = True; c.hide_viewport = True
        b = o.modifiers.new(f'g{i}', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'
    return o


def rods_mat(): return K.mat('graphite', (0.05, 0.05, 0.055), 0.65, 0.32)


def rod(x, y, z, length=SLAT[0], m=None):
    return K.cyl((x, y, z), R, length, m or rods_mat(), rot=(0, math.radians(90), 0), v=24, name='rod')


def hex_pencil(loc, length=1.75, paint=None, rot=(0, math.radians(90), 0)):
    paint = paint or K.mat('paint', (0.95, 0.62, 0.05), 0.0, 0.28, coat=0.6)
    body = K.cyl(loc, 0.036, length, paint, rot=rot, v=6, name='pencil', smooth=False)
    return body


# ---------- shots (each: build(dur, cam) animates over [0, dur] seconds) ----------
def s0(dur):
    cam = common(60, 1.6)
    slat(0)
    g = rods_mat()
    r = rod(0, groove_y(3), SLAT[2] / 2, m=g)
    K.key(r, 'location', [(0, (2.2, groove_y(3), SLAT[2] / 2)), (dur * 0.85, (0.0, groove_y(3), SLAT[2] / 2))])
    tgt = (0.6, groove_y(3), 0.03)
    K.move_cam(cam, [(0, (1.95, groove_y(3) - 0.10, 0.10), tgt), (dur, (1.35, groove_y(3) - 0.05, 0.06), (0.2, groove_y(3), 0.025))], dur,
               focus=lambda t: (1.2, groove_y(3), 0.03), shake=0.002)


def s1(dur):
    cam = common(45, 2.8)
    hex_pencil((0, 0, 0.04))
    wood_tip = K.cone((0.98, 0, 0.04), 0.036, 0.008, 0.22, K.wood(), rot=(0, math.radians(90), 0))
    K.cone((1.1, 0, 0.04), 0.008, 0.0, 0.03, rods_mat(), rot=(0, math.radians(90), 0))
    steel = K.mat('steel', (0.75, 0.76, 0.78), 1.0, 0.18)
    drill = K.cyl((2.2, 0, 0.04), 0.012, 0.9, steel, rot=(0, math.radians(90), 0))
    K.key(drill, 'location', [(0, (2.6, 0, 0.04)), (dur * 0.45, (1.62, 0, 0.04))])
    red = K.mat('red', (1, 0.05, 0.05), 0, 0.4, emit=(1, 0.05, 0.03), es=8)
    xe = bpy.data.objects.new('x', None); bpy.context.scene.collection.objects.link(xe); xe.location = (1.3, -0.15, 0.3)
    c = xe.constraints.new('TRACK_TO'); c.target = cam; c.track_axis = 'TRACK_Z'; c.up_axis = 'UP_Y'
    for s in (1, -1):
        b = K.box((0, 0, 0), (0.05, 0.42, 0.01), red); b.parent = xe; b.rotation_euler = (0, 0, math.radians(45 * s))
        b.scale = (0.001,) * 3; K.key(b, 'scale', [(dur * 0.5, (0.001,) * 3), (dur * 0.62, (1.15,) * 3), (dur * 0.7, (1, 1, 1))])
    K.move_cam(cam, [(0, (0.75, -1.25, 0.32), (1.15, 0, 0.08)), (dur, (0.9, -1.05, 0.28), (1.25, 0, 0.1))], dur, focus=(1.2, 0, 0.06), shake=0.004)


def s2(dur):
    cam = common(28, 4.0)
    steel = K.mat('drum', (0.55, 0.56, 0.58), 1.0, 0.3)
    drum = K.cyl((0, 0, 0), 1.2, 0.9, steel, v=96); sol = drum.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.06
    for p in drum.data.polygons:
        if p.normal.z > 0.9: p.select = True
    bpy.context.view_layer.objects.active = drum; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='DESELECT')
    bpy.ops.object.mode_set(mode='OBJECT')
    import bmesh
    bm = bmesh.new(); bm.from_mesh(drum.data); top = [f for f in bm.faces if f.normal.z > 0.9]; bmesh.ops.delete(bm, geom=top, context='FACES'); bm.to_mesh(drum.data); bm.free()
    slurry = K.mat('slurry', (0.06, 0.06, 0.065), 0.3, 0.18)
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=1.16, fill_type='NGON', location=(0, 0, 0.2)); s = bpy.context.object; s.data.materials.append(slurry)
    sub = s.modifiers.new('sub', 'SUBSURF'); sub.levels = 4; sub.render_levels = 5; sub.subdivision_type = 'SIMPLE'
    tex = bpy.data.textures.new('n', 'CLOUDS'); tex.noise_scale = 0.35
    d = s.modifiers.new('d', 'DISPLACE'); d.texture = tex; d.strength = 0.08
    K.key(s, 'rotation_euler', [(0, (0, 0, 0)), (dur, (0, 0, math.radians(160)))], interp='LINEAR')
    for k in range(3):
        a = k * 2 * math.pi / 3
        p = K.box((0.5 * math.cos(a), 0.5 * math.sin(a), 0.25), (0.9, 0.06, 0.35), steel); p.rotation_euler = (0, 0, a)
    hub = bpy.data.objects.new('hub', None); bpy.context.scene.collection.objects.link(hub)
    for o in [o for o in bpy.data.objects if o.name.startswith('box')]: o.parent = hub
    K.key(hub, 'rotation_euler', [(0, (0, 0, 0)), (dur, (0, 0, math.radians(-240)))], interp='LINEAR')
    K.point('glow', (0, 0, 1.6), 300, (1.0, 0.85, 0.7), 0.5)
    K.number('3 DAYS', (0, -0.2, 1.1), 0.42, cam, t_in=dur * 0.45)
    K.move_cam(cam, [(0, (0.2, -0.6, 3.2), (0, 0, 0.2)), (dur, (0.6, -1.6, 2.4), (0, 0, 0.4))], dur, focus=(0, 0, 0.5), shake=0.006)


def s3(dur):
    cam = common(40, 2.4)
    steel = K.mat('steel', (0.7, 0.71, 0.73), 1.0, 0.22)
    K.box((-0.6, 0, 0.25), (0.8, 0.7, 0.7), steel, bevel=0.03)
    K.cone((-0.12, 0, 0.25), 0.18, 0.03, 0.25, steel, rot=(0, math.radians(90), 0))
    r = K.cyl((0, 0, 0.25), R * 1.4, 1.0, rods_mat(), rot=(0, math.radians(90), 0), v=24)
    r.data.transform(__import__('mathutils').Matrix.Translation((0, 0, -0.5)))  # origin at nozzle end
    r.location = (0.0, 0, 0.25); r.rotation_euler = (0, math.radians(-90), 0)
    K.key(r, 'scale', [(0, (1, 1, 0.02)), (dur, (1, 1, 3.0))], interp='LINEAR')
    cam.data.lens = 35
    K.move_cam(cam, [(0, (0.2, -0.95, 0.5), (0.0, 0, 0.25)), (dur, (2.4, -0.9, 0.45), (2.6, 0, 0.25))], dur,
               focus=lambda t: (0.1 + 2.9 * t / dur, 0, 0.25), shake=0.004)


def s4(dur):
    cam = common(32, 3.2)
    brick = K.mat('brick', (0.05, 0.032, 0.026), 0.0, 0.9)
    for x, y, z, sx, sy, sz in [(0, 0.75, 0.6, 2.2, 0.2, 1.4), (0, -0.75, 0.6, 2.2, 0.2, 1.4), (0, 0, 1.35, 2.2, 1.7, 0.2), (0.95, 0, 0.6, 0.2, 1.7, 1.4), (0, 0, -0.05, 2.2, 1.7, 0.1)]:
        K.box((x, y, z), (sx, sy, sz), brick, bevel=0.01)
    hot = K.mat('hot', (1, 0.35, 0.05), 0, 0.5, emit=(1, 0.32, 0.05), es=12)
    K.box((0.84, 0, 0.6), (0.02, 1.3, 1.2), hot)
    K.point('fire', (0.4, 0, 0.8), 900, (1, 0.45, 0.12), 0.4)
    tray = bpy.data.objects.new('tray', None); bpy.context.scene.collection.objects.link(tray)
    plate = K.box((0, 0, 0.2), (1.2, 0.8, 0.03), K.mat('tray', (0.35, 0.35, 0.36), 1.0, 0.4)); plate.parent = tray
    g = rods_mat()
    for i in range(12):
        rr = K.cyl((0, -0.33 + i * 0.06, 0.235), R * 1.4, 1.1, g, rot=(0, math.radians(90), 0), v=16); rr.parent = tray
    K.key(tray, 'location', [(0, (-2.0, 0, 0)), (dur, (-0.15, 0, 0))])
    K.number('1,000°C', (-1.42, -1.21, 0.9), 0.2, cam, col=(1.0, 0.55, 0.15), t_in=dur * 0.25)
    K.move_cam(cam, [(0, (-2.6, -2.2, 0.55), (-0.8, 0, 0.4)), (dur, (-1.9, -2.2, 0.8), (-0.3, 0, 0.55))], dur, focus=lambda t: (-1.2 + 0.6 * t / dur, 0, 0.3), shake=0.006)


def s5(dur):
    cam = common(42, 2.8)
    o = slat(0)
    K.key(o, 'location', [(0, (0, 0, -0.8)), (dur * 0.35, (0, 0, 0))])
    for i in range(GROOVES):
        m = K.mat(f'glow{i}', (1, 0.75, 0.3), 0, 0.4, emit=(1, 0.7, 0.25), es=0.0)
        g = K.cyl((0, groove_y(i), SLAT[2] / 2 - 0.004), R * 0.7, SLAT[0] * 0.98, m, rot=(0, math.radians(90), 0), v=16); g.parent = o
        node = m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        t_on = dur * 0.4 + i * dur * 0.05
        node.default_value = 0.0; node.keyframe_insert('default_value', frame=1 + int(t_on * K.FPS))
        node.default_value = 25.0; node.keyframe_insert('default_value', frame=1 + int((t_on + 0.12) * K.FPS))
        node.default_value = 6.0; node.keyframe_insert('default_value', frame=1 + int((t_on + 0.4) * K.FPS))
    K.number('8', (0.0, 0.0, 0.55), 0.5, cam, t_in=dur * 0.75)
    K.move_cam(cam, [(0, (1.4, -1.6, 1.3), (0, 0, 0)), (dur, (0.9, -1.25, 1.05), (0, 0, 0.05))], dur, focus=(0, 0, 0), shake=0.004)


def s6(dur):
    cam = common(40, 3.0)
    slat(0)
    g = rods_mat(); glue = K.mat('glue', (0.95, 0.94, 0.9), 0, 0.2, coat=1.0)
    for i in range(GROOVES):
        rr = rod(0, groove_y(i), SLAT[2] / 2, m=g)
        t0 = i * dur * 0.045
        K.key(rr, 'location', [(t0, (0, groove_y(i), 0.9)), (t0 + dur * 0.32, (0, groove_y(i), SLAT[2] / 2))])
        if i < GROOVES - 1:
            gl = K.cyl((0, groove_y(i) + SLAT[1] / GROOVES / 2, SLAT[2] / 2 + 0.003), 0.006, SLAT[0] * 0.98, glue, rot=(0, math.radians(90), 0), v=12)
            gl.scale = (1, 1, 0.001); K.key(gl, 'scale', [(dur * 0.45, (1, 1, 0.001)), (dur * 0.6, (1, 1, 1))], interp='LINEAR')
    top = slat(0, flip=True, name='top'); top.rotation_euler = (math.radians(180), 0, 0)
    t_hit = dur * 0.78
    K.key(top, 'location', [(0, (0, 0, 1.6)), (dur * 0.6, (0, 0, 1.4)), (t_hit, (0, 0, SLAT[2]))], interp='LINEAR')
    K.move_cam(cam, [(0, (1.6, -1.5, 0.55), (0.1, 0, 0.05)), (dur, (1.2, -1.15, 0.42), (0.05, 0, 0.05))], dur, focus=(0.3, 0, 0.05), shake=0.003)
    K.shake_impact(cam, t_hit, amp=0.03)


def s7(dur):
    cam = common(38, 3.2)
    paint = K.mat('wood2', (0.62, 0.38, 0.22), 0, 0.5)
    blade_m = K.mat('blade', (0.8, 0.8, 0.82), 1.0, 0.15)
    pitch = SLAT[1] / GROOVES
    pencils = []
    for i in range(GROOVES):
        p = K.box((0, groove_y(i), 0.05), (SLAT[0], pitch * 0.98, SLAT[2] * 2), K.wood(f'w{i}')); pencils.append(p)
    t_cut = dur * 0.4
    for i in range(GROOVES - 1):
        y = groove_y(i) + pitch / 2
        b = K.cyl((0, y, 0.7), 0.5, 0.008, blade_m, rot=(math.radians(90), 0, 0), v=64)
        K.key(b, 'location', [(0, (0.3, y, 0.9)), (t_cut, (0.3, y, 0.25)), (t_cut + 0.3, (0.3, y, 0.9))])
        K.key(b, 'rotation_euler', [(0, (math.radians(90), 0, 0)), (dur, (math.radians(90), math.radians(2400), 0))], interp='LINEAR')
    for i, p in enumerate(pencils):
        spread = (i - (GROOVES - 1) / 2) * 0.22
        K.key(p, 'location', [(t_cut + 0.2, (0, groove_y(i), 0.05)), (dur, (-0.5 + abs(spread) * 0.6, spread, 0.05 + abs(spread) * 0.2))])
        K.key(p, 'rotation_euler', [(t_cut + 0.2, (0, 0, 0)), (dur, (math.radians(i * 25), 0, math.radians(spread * 20)))])
    K.move_cam(cam, [(0, (2.2, -0.9, 0.9), (0, 0, 0.05)), (dur, (2.3, -0.2, 0.45), (-0.3, 0, 0.15))], dur, focus=(0.3, 0, 0.1), shake=0.004)


def s8(dur):
    cam = common(45, 2.8)
    cols = [(0.95, 0.62, 0.05), (0.85, 0.08, 0.06), (0.05, 0.25, 0.85), (0.05, 0.55, 0.2), (0.95, 0.62, 0.05)]
    paint = K.mat('paint', cols[0], 0.0, 0.25, coat=0.8)
    bc = paint.node_tree.nodes['Principled BSDF'].inputs['Base Color']
    for j, c in enumerate(cols):
        bc.default_value = (*c, 1); bc.keyframe_insert('default_value', frame=1 + int(j * dur / (len(cols) - 1) * K.FPS))
    for i in range(5):
        p = hex_pencil((0, (i - 2) * 0.14, 0.05), paint=paint)
        K.key(p, 'rotation_euler', [(0, (0, math.radians(90), 0)), (dur, (math.radians(720 + i * 40), math.radians(90), 0))], interp='LINEAR')
        K.key(p, 'location', [(0, (-0.6, (i - 2) * 0.14, 0.05)), (dur, (0.6, (i - 2) * 0.14, 0.05))], interp='LINEAR')
    mist = K.mat('mist', (1, 1, 1), 0, 0.2, alpha=0.15)
    K.box((0, 0, 0.3), (0.02, 1.2, 0.8), mist)
    K.number('x8', (-0.01, -0.68, 0.34), 0.1, cam, t_in=dur * 0.35)
    K.move_cam(cam, [(0, (0.6, -1.3, 0.35), (0, 0, 0.08)), (dur, (-0.5, -1.2, 0.3), (0.1, 0, 0.08))], dur, focus=(0, 0, 0.05), shake=0.004)


def s9(dur):
    # loop: end on the exact opening frame of s0
    cam = common(60, 1.6)
    slat(0)
    r = rod(2.2, groove_y(3), SLAT[2] / 2)
    K.move_cam(cam, [(0, (1.0, -1.2, 0.8), (0.4, 0, 0.0)), (dur, (1.95, groove_y(3) - 0.10, 0.10), (0.6, groove_y(3), 0.03))], dur,
               focus=lambda t: (1.2, groove_y(3), 0.03), shake=0.002)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8, s9]
