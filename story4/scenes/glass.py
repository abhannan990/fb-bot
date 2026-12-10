"""Factory Inside 3D (Tier 1, Cycles): How are glass bottles made?  (units: metres; 330 ml bottle)
Facts (Wikipedia: Glass container production): furnace up to 1,575 C; molten stream cut into gobs by shears; gob -> blank mould
(parison) -> inverted into blow mould -> blown to shape; annealing lehr ~580 C, cooled over 20-60 min; a typical factory makes
1-3 million containers a day."""
import bpy, bmesh, math, random
from mathutils import Vector
from story4 import kit as K
from story4.scenes import pencil2 as P

YEL = (255, 214, 10)
HOT = (1.0, 0.2, 0.015)
SEG = 64
# lathe profiles (r, z), same point count: finished bottle and the small parison it is blown from
BOTTLE = [(0.0, 0.0), (0.026, 0.0), (0.031, 0.004), (0.032, 0.012), (0.032, 0.135), (0.0305, 0.152), (0.024, 0.172), (0.017, 0.188),
          (0.0138, 0.200), (0.0135, 0.214), (0.0152, 0.217), (0.0152, 0.226), (0.0135, 0.229), (0.0105, 0.229)]
PARISON = [(0.0, 0.07), (0.010, 0.07), (0.015, 0.075), (0.017, 0.085), (0.0175, 0.15), (0.017, 0.165), (0.016, 0.178), (0.0148, 0.19),
           (0.0138, 0.200), (0.0135, 0.214), (0.0152, 0.217), (0.0152, 0.226), (0.0135, 0.229), (0.0105, 0.229)]


def hot_glass(name='hotglass', es=3.0):
    """molten glass: white-yellow where you look straight in, deep orange-red at the edges (thickness cue), glossy skin"""
    m = K.mat(name, (0.35, 0.1, 0.01), 0.0, 0.12, emit=HOT, es=es * 0.7)
    nt = m.node_tree; p = nt.nodes['Principled BSDF']
    lw = nt.nodes.new('ShaderNodeLayerWeight'); lw.inputs['Blend'].default_value = 0.45
    ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.0, (1.0, 0.5, 0.08, 1)
    el[1].position, el[1].color = 0.85, (0.75, 0.07, 0.004, 1)
    e = el.new(0.45); e.color = (1.0, 0.3, 0.03, 1)
    nt.links.new(lw.outputs['Facing'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    return m


def clear_glass(name='glass', tint=(0.55, 0.85, 0.6), glow=None):
    m = K.mat(name, tint, 0.0, 0.02); p = m.node_tree.nodes['Principled BSDF']
    for k, v in (('Transmission Weight', 1.0), ('Transmission', 1.0), ('IOR', 1.5)):
        try: p.inputs[k].default_value = v
        except Exception: pass
    p.inputs['Emission Color'].default_value = (*HOT, 1)
    if glow: K.pulse_emit(m, glow)
    return m


def lathe(prof, m, loc=(0, 0, 0), name='bottle', shape=None, thick=0.0025):
    """revolve a profile around Z (own bmesh so a second profile can be a shape key with the same vertices)"""
    me = bpy.data.meshes.new(name); bm = bmesh.new(); rings = []
    for r, z in prof:
        rings.append([bm.verts.new((r * math.cos(2 * math.pi * i / SEG), r * math.sin(2 * math.pi * i / SEG), z)) for i in range(SEG)])
    for a, b in zip(rings, rings[1:]):
        for i in range(SEG):
            j = (i + 1) % SEG
            try: bm.faces.new((a[i], a[j], b[j], b[i]))
            except ValueError: pass
    bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.location = loc; me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    if shape:
        o.shape_key_add(name='Basis'); k = o.shape_key_add(name='parison')
        for n, (r, z) in enumerate(shape):
            for i in range(SEG):
                k.data[n * SEG + i].co = (r * math.cos(2 * math.pi * i / SEG), r * math.sin(2 * math.pi * i / SEG), z)
    if thick:
        s = o.modifiers.new('wall', 'SOLIDIFY'); s.thickness = thick; s.offset = -1
    o.modifiers.new('sub', 'SUBSURF').levels = 1
    return o


def blow(o, t0, t1, f0=1):
    k = o.data.shape_keys.key_blocks['parison']
    for t, v in ((t0, 1.0), (t1, 0.0)):
        k.value = v; k.keyframe_insert('value', frame=f0 + int(round(t * K.FPS)))


def iron(): return K.mat('mould', (0.07, 0.07, 0.075), 1.0, 0.36)   # cast iron (brushed grain read as wood under the orange glow)


def mould(loc, r=0.045, h=0.25, open_t=None, opened=False, name='mould'):
    """two half-cylinder mould halves (split along Y); open_t=(t0, t1) swings them apart"""
    halves = []
    for s in (-1, 1):
        piv = K.empty((loc[0], loc[1] + s * 0.001, loc[2]), name=name + '_half')
        bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=r, depth=h, location=(0, 0, h / 2)); c = bpy.context.object
        c.data.materials.append(iron())
        cut = K.box((0, -s * r, h / 2), (2.2 * r, 2 * r, h * 1.2), name='halfcut'); cut.display_type = 'WIRE'; cut.hide_render = True
        bo = c.modifiers.new('half', 'BOOLEAN'); bo.object = cut; bo.operation = 'DIFFERENCE'
        cav = K.cyl((0, 0, h / 2 + 0.005), 0.033, h, name='cavity'); cav.display_type = 'WIRE'; cav.hide_render = True
        bo2 = c.modifiers.new('cav', 'BOOLEAN'); bo2.object = cav; bo2.operation = 'DIFFERENCE'
        for o in (c, cut, cav): o.parent = piv
        y_open = loc[1] + s * 0.09
        if open_t: K.key(piv, 'location', [(open_t[0], (loc[0], loc[1] + s * 0.001, loc[2])), (open_t[1], (loc[0], y_open, loc[2]))])
        elif opened: piv.location.y = y_open
        halves.append(piv)
    return halves


def foundry(exposure=0.0):
    """dark glassworks: the HDRI lights the scene but the camera sees it dimmed, so the hot glass is the brightest thing"""
    K.hdri('industrial_workshop_foundry', 0.35, 2.6, blur_bg=0.12)
    sc = bpy.context.scene; sc.view_settings.exposure = exposure - 0.3
    try:                                   # hot glass: AgX turns bright orange into pastel peach; Filmic keeps it molten
        sc.view_settings.view_transform = 'Filmic'; sc.view_settings.look = 'Filmic - High Contrast'
    except Exception:
        try: sc.view_settings.look = 'AgX - Punchy'
        except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=60); fl = bpy.context.object; fl.data.materials.append(K.pbr('concrete_floor_worn_001', scale=0.5))
    # dark steel back wall with a warm haze band, so no bright curtain fills the frame
    K.box((0, 9.0, 3.0), (40, 0.2, 6.0), K.pbr('painted_metal_shutter', scale=0.25, tint=(0.1, 0.1, 0.11)), name='backwall')
    K.point('haze', (0, 7.0, 2.4), 500, (1.0, 0.45, 0.12), r=1.5)
    return fl


cam = P.cam
num = lambda txt, t_in, t_out=None: K.overlay(txt, t_in, t_out, col=YEL)
Z = 0.9                        # machine table height


def table():
    return K.box((0, 0, Z / 2), (1.2, 0.8, Z), K.brushed('table', col=(0.14, 0.14, 0.15), rough=0.4), bevel=0.01, name='table')


# 1. This glowing blob is about to become a bottle.   (slow-motion gob falling past the lens)
def s0(dur):
    foundry(0.2)
    g = K.sphere((0, 0, 0), 1.0, hot_glass(es=4.0), name='gob'); g.scale = (0.017, 0.017, 0.05)
    K.key(g, 'location', [(0, (0, 0, 1.75)), (dur, (0, 0, 1.45))], interp='LINEAR')
    K.point('gobglow', (0.05, -0.05, 1.6), 6, HOT, r=0.05)
    c = cam(85)
    K.path_cam(c, lambda u: ((0.12 - 0.05 * u, -0.42 + 0.05 * u, 1.66 - 0.12 * u), (0, 0, 1.62 - 0.14 * u)), dur)


# 2. Sand, soda ash and limestone melt in a furnace at up to 1,575 degrees.   (push into a glowing furnace port)
def s1(dur):
    foundry(-0.1)
    wall = K.pbr('brick_wall_02', scale=1.2, tint=(0.45, 0.34, 0.3))
    fw = K.box((0, 1.2, 1.2), (4.0, 0.6, 2.4), wall, name='furnace')
    hole = K.box((0, 1.0, 0.95), (1.0, 1.2, 0.7), name='port'); hole.display_type = 'WIRE'; hole.hide_render = True
    bo = fw.modifiers.new('port', 'BOOLEAN'); bo.object = hole; bo.operation = 'DIFFERENCE'
    # inside: white-hot walls and a churning orange melt surface
    melt = K.mat('melt', (0.3, 0.06, 0.01), 0, 0.15, emit=(1.0, 0.2, 0.02), es=2.2)
    nt = melt.node_tree; p = nt.nodes['Principled BSDF']
    nz = nt.nodes.new('ShaderNodeTexNoise'); nz.noise_dimensions = '4D'; nz.inputs['Scale'].default_value = 5.0; nz.inputs['Detail'].default_value = 6
    w = nz.inputs['W']; w.default_value = 0.0; w.keyframe_insert('default_value', frame=1); w.default_value = dur * 0.5; w.keyframe_insert('default_value', frame=1 + int(dur * K.FPS))
    ramp = nt.nodes.new('ShaderNodeValToRGB'); el = ramp.color_ramp.elements
    el[0].position, el[0].color = 0.35, (0.8, 0.04, 0.0, 1); el[1].position, el[1].color = 0.7, (1.0, 0.55, 0.1, 1)
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac']); nt.links.new(ramp.outputs['Color'], p.inputs['Emission Color'])
    K.box((0, 2.2, 0.62), (3.0, 2.0, 0.04), melt, name='pool')
    inner = K.mat('inner', (0.4, 0.15, 0.05), 0, 0.8, emit=(1.0, 0.25, 0.04), es=0.7)
    K.box((0, 3.2, 1.2), (3.0, 0.1, 2.0), melt, name='farwall'); K.box((0, 2.2, 1.9), (3.0, 2.0, 0.1), inner, name='roof')
    K.point('heat', (0, 0.6, 0.95), 120, HOT, r=0.4)
    c = cam(30)
    K.path_cam(c, lambda u: ((0.5 - 0.35 * u, -1.9 + 0.9 * u, 1.05 - 0.05 * u), (0, 1.6, 0.85)), dur)
    num('1,575°C', dur * 0.4)


# 3. A blade slices the stream into blobs called gobs.
def s2(dur):
    foundry(0.1); tc = dur * 0.4
    K.cyl((0, 0, 2.0), 0.08, 0.25, K.pbr('rusty_metal_02', scale=2.0), name='feeder')
    stream = K.cyl((0, 0, 1.72), 0.016, 0.32, hot_glass(es=3.5), name='stream')
    g = K.sphere((0, 0, 0), 1.0, hot_glass(es=3.5), name='gob'); g.scale = (0.017, 0.017, 0.05)
    K.key(g, 'location', [(0, (0, 0, 1.62)), (tc, (0, 0, 1.58)), (dur, (0, 0, 1.58 - 4.9 * (dur - tc) ** 2))])
    for s in (-1, 1):
        b = K.box((0, 0, 0), (0.14, 0.006, 0.03), K.brushed('shear', col=(0.5, 0.5, 0.52), rough=0.25), name='blade')
        K.key(b, 'location', [(0, (s * 0.1, s * 0.004, 1.545)), (tc - 0.05, (s * 0.06, s * 0.004, 1.545)), (tc, (s * 0.0, s * 0.004, 1.545)), (tc + 0.2, (s * 0.1, s * 0.004, 1.545))])
    K.point('glow', (0.06, -0.06, 1.6), 8, HOT, r=0.05)
    c = cam(70)
    K.path_cam(c, lambda u: ((0.25 - 0.06 * u, -0.5 + 0.08 * u, 1.62 - 0.04 * u), (0, 0, 1.57 - 0.02 * u)), dur)


# 4. Each gob drops into a mould and gets a puff of air.   (blank mould opens: glowing parison)
def s3(dur):
    foundry(0.1); table()
    to = dur * 0.55
    mould((0, 0, Z), open_t=(to, to + 0.4))
    par = lathe(BOTTLE, hot_glass(es=3.0), (0, 0, Z - 0.07), name='parison', shape=PARISON, thick=0)
    par.data.shape_keys.key_blocks['parison'].value = 1.0
    g = K.sphere((0, 0, 0), 1.0, hot_glass(es=3.5), name='gob'); g.scale = (0.017, 0.017, 0.05)
    K.key(g, 'location', [(0, (0, 0, Z + 0.55)), (dur * 0.25, (0, 0, Z + 0.12))], interp='LINEAR')
    K.key(g, 'scale', [(dur * 0.24, (0.017, 0.017, 0.05)), (dur * 0.26, (0, 0, 0))])
    K.point('glow', (0.15, -0.15, Z + 0.15), 10, HOT, r=0.05)
    c = cam(50)
    K.path_cam(c, lambda u: ((0.22 - 0.06 * u, -0.4 + 0.07 * u, Z + 0.42 - 0.08 * u), (0, 0, Z + 0.17)), dur)
    num('PUFF', to + 0.3)


# 5. The half-made bottle flips over into a second mould.
def s4(dur):
    foundry(0.1); table()
    mould((-0.12, 0, Z), opened=True, name='blank'); mould((0.12, 0, Z), opened=True, name='blowm')
    arm = K.empty((0, 0, Z + 0.24), name='invert')
    par = lathe(BOTTLE, hot_glass(es=3.0), (0, 0, 0), name='parison', shape=PARISON, thick=0)
    par.data.shape_keys.key_blocks['parison'].value = 1.0
    par.parent = arm; par.location = (-0.12, 0, -0.24 + 0.229); par.rotation_euler = (math.pi, 0, 0)    # held upside-down by its neck
    K.key(arm, 'rotation_euler', [(dur * 0.15, (0, 0, 0)), (dur * 0.75, (0, math.pi, 0))])
    K.point('glow', (0.0, -0.2, Z + 0.3), 10, HOT, r=0.05)
    c = cam(32)
    K.path_cam(c, lambda u: ((0.05 + 0.1 * u, -0.75 + 0.1 * u, Z + 0.32), (0, 0, Z + 0.16)), dur)


# 6. Another blast of air blows it to full size.   (cut-away mould: the parison inflates to the bottle)
def s5(dur):
    foundry(0.1); table()
    halves = mould((0, 0, Z), opened=False)
    for o in halves[0].children: o.hide_render = True          # front half removed: cut-away view into the mould
    b = lathe(BOTTLE, hot_glass(es=3.0), (0, 0, Z + 0.0), name='bottle', shape=PARISON, thick=0.0025)
    blow(b, dur * 0.25, dur * 0.7)
    K.point('glow', (0.1, -0.25, Z + 0.2), 8, HOT, r=0.05)
    c = cam(60)
    K.path_cam(c, lambda u: ((0.18 - 0.08 * u, -0.6 + 0.08 * u, Z + 0.16), (0, 0, Z + 0.11)), dur)


# 7. Then it cools slowly for up to an hour, so it doesn't crack.   (lehr tunnel, bottles fade from orange to clear)
def s6(dur):
    foundry(0.2)
    belt = K.box((0, 0, 0.8), (6.0, 0.5, 0.04), K.pbr('metal_plate_02', scale=3.0), name='belt')
    K.box((1.6, 0, 1.1), (2.6, 0.7, 0.6), K.pbr('painted_metal_shutter', scale=1.0), name='lehr')
    K.box((0.3, 0, 1.0), (0.02, 0.62, 0.38), K.mat('lehrmouth', (0.02, 0.02, 0.02), 0, 0.9, emit=HOT, es=1.5), name='mouth')
    for i in range(18):
        for j in (-1, 0, 1):
            x0 = -2.6 + i * 0.16
            m = clear_glass(f'g{i}{j}', glow=[(0, 1.2 * max(0.0, 1 - (x0 + 2.6) / 3.0)), (dur, 1.2 * max(0.0, 1 - (x0 + 2.6 + 0.4) / 3.0))])
            b = lathe(BOTTLE, m, (x0, j * 0.12, 0.82), name='b')
            K.key(b, 'location', [(0, (x0, j * 0.12, 0.82)), (dur, (x0 + 0.4, j * 0.12, 0.82))], interp='LINEAR')
    c = cam(30)
    K.path_cam(c, lambda u: ((-1.6 + 0.4 * u, -1.1, 1.25), (0.1 + 0.3 * u, 0, 0.9)), dur)
    num('20-60 MINUTES', dur * 0.35)


# 8. One factory can make up to three million bottles a day.
def s7(dur):
    foundry(0.3)
    K.box((0, 0, 0.8), (14, 0.5, 0.04), K.pbr('metal_plate_02', scale=3.0), name='belt')
    gm = clear_glass('glass')
    rnd = random.Random(3)
    for i in range(60):
        for j in (-1, 0, 1):
            x0 = -4 + i * 0.13
            b = lathe(BOTTLE, gm, (x0, j * 0.12, 0.82), name='b', thick=0.002)
            K.key(b, 'location', [(0, (x0, j * 0.12, 0.82)), (dur, (x0 + 0.5, j * 0.12, 0.82))], interp='LINEAR')
    c = cam(50)
    K.path_cam(c, lambda u: ((-2.6 + 0.4 * u, -0.55, 1.05), (1.0 + 0.3 * u, 0, 0.88)), dur)
    num('UP TO 3,000,000 A DAY', dur * 0.3)


# 9. All from a glowing blob.   (loop to shot 1)
def s8(dur):
    s0(dur)


SHOTS = [s0, s1, s2, s3, s4, s5, s6, s7, s8]
