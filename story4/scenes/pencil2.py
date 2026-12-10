"""Factory Inside 3D, pencil v2: real scale (metres), Poly Haven CC0 HDRI + PBR textures + models, steady cameras,
sharp frames (light motion blur, gentle depth of field), crisp outlined labels. 7 beats of ~3.5-5 s."""
import bpy, math, random
from mathutils import Vector
from story4 import kit as K

PW = 0.0073          # pencil across flats (7.3 mm)
PL = 0.175           # pencil length
LEAD = 0.0011        # lead radius (2.2 mm lead)
SLAT = (0.185, 0.073, 0.005)   # half-thickness slat: 8 pencils wide
NG = 8


def gy(i): return (i - (NG - 1) / 2) * (SLAT[1] / NG)


# ---------- materials ----------
def cedar():
    return K.pbr('oak_veneer_01', scale=8.0, tint=(1.15, 0.82, 0.62), rough_mul=1.1)


def steel(): return K.brushed('steel')


def dark_steel(): return K.brushed('dark_steel', col=(0.22, 0.22, 0.23), rough=0.4)


def painted_steel(col=(0.16, 0.32, 0.45)): return K.pbr('painted_metal_shutter', scale=2.0, tint=col)


def graphite(): return K.mat('graphite', (0.025, 0.025, 0.028), 0.15, 0.6)


def lacquer(col=(1.0, 0.42, 0.0)): return K.mat('lacquer', col, 0.0, 0.25, coat=1.0)


# ---------- set ----------
def factory(hdri='machine_shop_02', strength=0.9, rot=0.6, props=True, floor_z=0.0):
    K.hdri(hdri, strength, rot)
    bpy.context.scene.view_settings.exposure = 0.3
    try: bpy.context.scene.view_settings.look = 'AgX - Punchy'
    except Exception: pass
    bpy.ops.mesh.primitive_plane_add(size=60, location=(0, 0, floor_z)); fl = bpy.context.object
    fl.data.materials.append(K.pbr('concrete_floor_worn_001', scale=0.5))
    if not props: return fl
    rnd = random.Random(4)
    for name, loc, rot, sc in [('worn_metal_rack', (-3.2, 3.5, floor_z), (0, 0, 0.1), 1.0), ('worn_metal_rack', (-1.6, 3.7, floor_z), (0, 0, -0.05), 1.0),
                               ('tool_cart', (2.4, 2.6, floor_z), (0, 0, -0.6), 1.0), ('drill_press_01', (3.6, 3.4, floor_z), (0, 0, 2.6), 1.0),
                               ('wooden_crate_01', (-2.6, 1.8, floor_z), (0, 0, 0.4), 1.0), ('wooden_crate_01', (-2.5, 1.85, floor_z + 0.5), (0, 0, 0.9), 1.0),
                               ('industrial_storage_cart', (1.2, 4.2, floor_z), (0, 0, 0.2), 1.0), ('old_military_compressor', (4.5, 1.0, floor_z), (0, 0, -1.2), 1.0)]:
        try: K.model(name, loc, rot, sc)
        except Exception as e: print('model fail', name, e)
    for x in (-2.0, 0.0, 2.0):
        try: K.model('hanging_industrial_lamp', (x, 1.2, 3.2), (0, 0, 0), 1.0)
        except Exception as e: print('lamp fail', e)
        K.point('lamp', (x, 1.2, 2.9), 120, (1.0, 0.82, 0.6), r=0.15)
    return fl


def bench(loc=(0, 0, 0), size=(1.6, 0.8, 0.9), top_mat=None):
    x, y, z = loc
    top = K.box((x, y, z + size[2] - 0.02), (size[0], size[1], 0.04), top_mat or K.pbr('oak_veneer_01', scale=2.0, rough_mul=0.9), bevel=0.004, name='benchtop')
    leg = dark_steel()
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box((x + sx * (size[0] / 2 - 0.05), y + sy * (size[1] / 2 - 0.05), z + (size[2] - 0.04) / 2), (0.05, 0.05, size[2] - 0.04), leg, bevel=0.003, name='leg')
    return z + size[2]


# ---------- hero objects ----------
def pencil(loc, rot=(0, 0, 0), paint=None, sharpened=True, length=PL, name='pencil'):
    """hexagonal pencil along local +X: painted body, cedar cone, graphite tip"""
    root = K.empty(loc, rot, name)
    cone_l = 0.022 if sharpened else 0.0
    R = PW / 2 / math.cos(math.radians(30))
    body = K.cyl((-cone_l / 2, 0, 0), R, length - cone_l, paint or lacquer(), v=6, smooth=False, bevel=0.0004, name='body')
    body.rotation_mode = 'ZYX'; body.rotation_euler = (0, math.radians(90), math.radians(30)); body.parent = root
    if sharpened:
        be = length / 2 - cone_l; wl = cone_l * 0.82; gl = cone_l - wl
        c = K.cone((be + wl / 2, 0, 0), R * 0.98, LEAD * 1.3, wl, cedar(), rot=(0, math.radians(90), 0), v=48, name='wood_cone'); c.parent = root
        t = K.cone((be + wl + gl / 2, 0, 0), LEAD * 1.3, 0.00012, gl, graphite(), rot=(0, math.radians(90), 0), v=32, name='tip'); t.parent = root
    else:
        K.cyl((length / 2 + 0.0001, 0, 0), LEAD, 0.0004, graphite(), rot=(0, math.radians(90), 0), v=24, name='lead_end').parent = root
    return root


def slat(loc, grooved=True, name='slat'):
    o = K.box(loc, SLAT, cedar(), bevel=0.0004, name=name)
    if grooved:
        for i in range(NG):
            c = K.cyl((loc[0], loc[1] + gy(i), loc[2] + SLAT[2] / 2), LEAD * 1.06, SLAT[0] * 1.2, rot=(0, math.radians(90), 0), v=24, name='cut')
            c.hide_render = True; c.display_type = 'WIRE'
            b = o.modifiers.new(f'g{i}', 'BOOLEAN'); b.object = c; b.operation = 'DIFFERENCE'
    return o


def rod(loc, length=SLAT[0]):
    return K.cyl(loc, LEAD, length, graphite(), rot=(0, math.radians(90), 0), v=24, name='rod')


YEL = (255, 214, 10)


def cam(lens=50, fstop=8.0):
    """sharp by default: depth of field only on macro lenses (and then very deep), barely-there motion blur"""
    c = K.camera(lens, None); c.data.clip_start = 0.002; c.data.clip_end = 200
    bpy.context.scene.render.motion_blur_shutter = 0.06
    return c


# ---------- shots ----------
TIP = Vector((0.0, 0.0, 0.9 + PW / 2))    # hero pencil lies on the bench, tip at origin x


def hero_pencil():
    pencil(TIP - Vector((PL / 2 - 0.004, 0, 0)), (0, 0, 0))
    for i, (dx, dy, rz) in enumerate([(-0.06, 0.05, 0.25), (-0.04, -0.06, -0.18), (-0.12, 0.12, 0.5)]):
        pencil(TIP + Vector((dx - PL / 2, dy, 0)), (0, 0, rz), paint=lacquer([(0.98, 0.66, 0.04), (0.12, 0.35, 0.75), (0.85, 0.1, 0.08)][i]))


def C0(u):   # hook framing: low macro on the tip, slow push and arc
    a = math.radians(-35 + 25 * u)
    d = 0.16 - 0.05 * u
    return (TIP + Vector((math.cos(a) * d, math.sin(a) * d, 0.035 - 0.01 * u)), TIP + Vector((-0.03 + 0.02 * u, 0, 0.0)))


def s0(dur):
    factory(); bench((0, 0, 0)); hero_pencil()
    c = cam(85, 16.0)
    K.area('key', (0.6, -0.8, 1.6), 25, 0.6, (1.0, 0.92, 0.82), tgt=tuple(TIP))
    K.path_cam(c, C0, dur, focus=tuple(TIP))



def legs(x, y, z, w, d, m):
    for sx in (-1, 1):
        for sy in (-1, 1):
            K.box((x + sx * w / 2, y + sy * d / 2, z / 2), (0.05, 0.05, z), m, bevel=0.004, name='leg')


def s1(dur):
    """graphite + clay mixed for up to three days"""
    factory(); st = steel(); dk = dark_steel()
    z0 = 0.9; R = 0.6
    shell = K.cyl((0, 0, z0 + 0.4), R, 0.8, st, v=96, name='vat')
    inner = K.cyl((0, 0, z0 + 0.42), R - 0.03, 0.8, v=96, name='vat_in'); inner.hide_render = True; inner.display_type = 'WIRE'
    b = shell.modifiers.new('hollow', 'BOOLEAN'); b.object = inner; b.operation = 'DIFFERENCE'
    bpy.ops.mesh.primitive_torus_add(major_radius=R, minor_radius=0.025, location=(0, 0, z0 + 0.8), major_segments=96, minor_segments=12)
    rim = bpy.context.object; rim.data.materials.append(st)
    legs(0, 0, z0, R * 1.3, R * 1.3, dk)
    bpy.ops.mesh.primitive_circle_add(vertices=128, radius=R - 0.035, fill_type='NGON', location=(0, 0, z0 + 0.62)); paste = bpy.context.object
    sd = paste.modifiers.new('sub', 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = 5; sd.render_levels = 6
    tx = bpy.data.textures.new('swirl', 'CLOUDS'); tx.noise_scale = 0.32
    dp = paste.modifiers.new('disp', 'DISPLACE'); dp.texture = tx; dp.strength = 0.07; dp.texture_coords = 'OBJECT'
    pm = K.mat('paste', (0.05, 0.05, 0.055), 0.1, 0.62); paste.data.materials.append(pm)
    for p_ in paste.data.polygons: p_.use_smooth = True
    K.key(paste, 'rotation_euler', [(0, (0, 0, 0)), (dur, (0, 0, -1.4))], interp='LINEAR')
    shaft = K.empty((0, 0, z0 + 0.6), name='paddle')
    K.cyl((0, 0, 0.5), 0.03, 1.0, st, v=32, name='shaft').parent = shaft
    for a in (0, math.pi):
        bl = K.box((math.cos(a) * 0.27, math.sin(a) * 0.27, 0.02), (0.44, 0.05, 0.14), st, bevel=0.006, name='blade'); bl.rotation_euler = (0.35, 0, a); bl.parent = shaft
    K.key(shaft, 'rotation_euler', [(0, (0, 0, 0)), (dur, (0, 0, -2.2))], interp='LINEAR')
    K.box((0, 0, z0 + 1.55), (0.25, 0.25, 0.3), K.brushed('motor', col=(0.25, 0.26, 0.28), rough=0.4), bevel=0.01, name='motor')
    c = cam(28, 11.0)
    fn = lambda u: (Vector((0.95 - 0.2 * u, -1.3 + 0.3 * u, 2.75 - 0.25 * u)), Vector((0.0, 0.05, z0 + 0.55)))
    K.overlay('UP TO 3 DAYS', dur * 0.3, col=YEL)
    K.area('key', (1.5, -1.5, 3.0), 250, 1.5, (1.0, 0.93, 0.85), tgt=(0, 0, z0 + 0.6))
    K.path_cam(c, fn, dur, focus=(0, 0, z0 + 0.6))


def kiln(x):
    shell = painted_steel((0.22, 0.24, 0.26))
    K.box((x + 0.45, 0, 1.25), (0.9, 0.9, 0.7), shell, bevel=0.01, name='kiln')
    hole = K.box((x + 0.2, 0, 1.2), (0.6, 0.45, 0.3), name='kiln_cut'); hole.hide_render = True; hole.display_type = 'WIRE'
    k = bpy.data.objects['kiln']; b = k.modifiers.new('mouth', 'BOOLEAN'); b.object = hole; b.operation = 'DIFFERENCE'
    K.box((x + 0.5, 0, 1.2), (0.02, 0.45, 0.3), K.mat('hot', (1, 0.4, 0.1), 0, 0.5, emit=(1.0, 0.3, 0.04), es=9.0), name='glow')
    K.point('kiln_light', (x + 0.3, 0, 1.2), 30, (1.0, 0.32, 0.06), r=0.1)


def hot_rod():
    """graphite that starts glowing orange as it nears the kiln mouth (world x > 0.45)"""
    m = graphite(); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = 0.1; mr.inputs['From Max'].default_value = 0.75; mr.inputs['To Min'].default_value = 0.0; mr.inputs['To Max'].default_value = 30.0
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector']); nt.links.new(sep.outputs['X'], mr.inputs['Value'])
    p.inputs['Emission Color'].default_value = (1.0, 0.3, 0.04, 1); nt.links.new(mr.outputs['Result'], p.inputs['Emission Strength'])
    return m


def s2(dur):
    """squeezed into thin rods and baked at about 1,000 C"""
    factory(); st = steel()
    z = 1.08
    K.box((-0.35, 0, z), (0.4, 0.3, 0.3), dark_steel(), bevel=0.01, name='extruder')
    K.cyl((-0.14, 0, z), 0.08, 0.04, st, rot=(0, math.radians(90), 0), v=64, name='die')
    K.box((0.35, 0, z - 0.035), (1.2, 0.2, 0.01), machine_bed(), bevel=0.002, name='tray')
    legs(0.35, 0, z - 0.04, 1.0, 0.15, dark_steel())
    kiln(0.75)
    for i in range(6):
        y = (i - 2.5) * 0.012
        piv = K.empty((-0.12, y, z - 0.028), name='rodpiv')
        r = K.cyl((0.5, 0, 0), LEAD * 1.6, 1.0, hot_rod(), rot=(0, math.radians(90), 0), v=24, name='rod'); r.parent = piv
        piv.scale = (0.001, 1, 1); piv.keyframe_insert('scale', frame=1)
        piv.scale = (0.9, 1, 1); piv.keyframe_insert('scale', frame=1 + int(dur * 0.8 * K.FPS))
    c = cam(30, 14.0)
    fn = lambda u: (Vector((-0.42 + 0.12 * u, -0.3 + 0.04 * u, z + 0.2 - 0.04 * u)), Vector((0.55, 0.0, z + 0.03)))
    K.overlay('1,000°C', dur * 0.5, col=YEL)
    K.area('key', (0.2, -1.2, 2.2), 150, 1.2, (1.0, 0.93, 0.85), tgt=(0.2, 0, z))
    K.path_cam(c, fn, dur, focus=(0.3, 0, z))


def machine_bed(): return K.brushed('bed', col=(0.16, 0.17, 0.18), rough=0.35)


def toothed_blade(r, th, teeth, m, name='blade'):
    import bmesh
    me = bpy.data.meshes.new(name); bm = bmesh.new(); vs = []
    for k in range(teeth * 2):
        a = k * math.pi / teeth; rr = r if k % 2 == 0 else r * 0.9
        a += (math.pi / teeth * 0.6) if k % 2 == 0 else 0
        vs.append(bm.verts.new((rr * math.cos(a), 0, rr * math.sin(a))))
    f = bm.faces.new(vs); ex = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in ex['geom']:
        if isinstance(v, bmesh.types.BMVert): v.co.y += th
    bmesh.ops.translate(bm, verts=bm.verts, vec=(0, -th / 2, 0)); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.data.materials.append(m)
    hub = K.cyl((0, 0, 0), r * 0.35, th * 1.6, K.brushed('hub', col=(0.3, 0.3, 0.32)), rot=(math.radians(90), 0, 0), v=48, name='hub'); hub.parent = o
    return o


def gang_saw(x, z, spin_dur):
    st = K.brushed('blade', col=(0.5, 0.52, 0.56), rough=0.22); root = K.empty((x, 0, z), name='saw')
    for i in range(NG):
        bl = toothed_blade(0.035, 0.0016, 40, st); bl.location = (0, gy(i) + SLAT[1] / NG / 2, 0); bl.parent = root
    K.cyl((0, 0, 0), 0.008, SLAT[1] * 1.6, dark_steel(), rot=(math.radians(90), 0, 0), v=24, name='arbor').parent = root
    K.key(root, 'rotation_euler', [(0, (0, 0, 0)), (spin_dur, (0, -spin_dur * 40, 0))], interp='LINEAR')
    return root


def s3(dur):
    """a cedar slat is cut with eight grooves"""
    factory(); z = bench((0, 0, 0), (1.2, 0.6, 0.9), machine_bed())
    zc = z + SLAT[2] / 2
    g = slat((0, 0, zc), False, 'slat_g')     # static cutters from the saw onwards: grooves appear as the slat passes the blades
    for i in range(NG):
        c_ = K.cyl((0.2, gy(i), zc + SLAT[2] / 2), LEAD * 1.06, 0.4, rot=(0, math.radians(90), 0), v=24, name='cut')
        c_.hide_render = True; c_.display_type = 'WIRE'
        bm = g.modifiers.new(f'g{i}', 'BOOLEAN'); bm.object = c_; bm.operation = 'DIFFERENCE'
    K.key(g, 'location', [(0, (-0.12, 0, zc)), (dur, (0.12, 0, zc))], interp='LINEAR')
    gang_saw(0.0, zc + 0.03, dur)
    c = cam(45, 22.0)
    fn = lambda u: (Vector((0.30 - 0.04 * u, -0.13 + 0.03 * u, zc + 0.12 - 0.02 * u)), Vector((0.03, 0, zc + 0.005)))
    K.overlay('8 GROOVES', dur * 0.35, col=YEL)
    K.area('key', (0.4, -0.6, z + 0.8), 60, 0.6, (1.0, 0.93, 0.85), tgt=(0, 0, zc))
    K.area('graze', (0.9, 0.1, zc + 0.08), 30, 0.3, (1.0, 0.95, 0.9), tgt=(0, 0, zc))
    K.path_cam(c, fn, dur, focus=(0.06, 0, zc))


def s4(dur):
    """rods drop into the grooves, glue, second slat on top"""
    factory(); z = bench((0, 0, 0), (1.2, 0.6, 0.9), machine_bed())
    zc = z + SLAT[2] / 2
    slat((0, 0, zc), True, 'slat_g')
    for i in range(NG):
        r = rod((0, gy(i), zc + 0.05))
        t0 = 0.1 + i * 0.12
        K.key(r, 'location', [(0, (0, gy(i), zc + 0.05)), (t0, (0, gy(i), zc + 0.05)), (t0 + 0.35, (0, gy(i), zc + SLAT[2] / 2 - LEAD * 0.1))])
    gm = K.mat('glue', (0.62, 0.6, 0.52), 0.0, 0.3, coat=0.3)
    for j in range(NG - 1):     # white glue beads drawn along each land between grooves
        piv = K.empty((-SLAT[0] / 2, (gy(j) + gy(j + 1)) / 2, zc + SLAT[2] / 2), name='gluepiv')
        b_ = K.cyl((SLAT[0] / 2, 0, 0), 0.0006, SLAT[0] * 0.96, gm, rot=(0, math.radians(90), 0), v=12, name='glue'); b_.parent = piv
        t0 = 1 + int(dur * (0.38 + 0.02 * j) * K.FPS); t1 = 1 + int(dur * (0.56 + 0.02 * j) * K.FPS)
        piv.scale = (0.001, 1, 1); piv.keyframe_insert('scale', frame=t0); piv.scale = (1, 1, 1); piv.keyframe_insert('scale', frame=t1)
    top = slat((0, 0, zc + 0.12), True, 'slat_top'); top.rotation_euler = (math.pi, 0, 0)
    K.key(top, 'location', [(0, (0, 0, zc + 0.12)), (dur * 0.62, (0, 0, zc + 0.12)), (dur * 0.92, (0, 0, zc + SLAT[2]))])
    c = cam(50, 11.0)
    fn = lambda u: (Vector((math.cos(-1.1 + 0.5 * u) * 0.21, math.sin(-1.1 + 0.5 * u) * 0.21, zc + 0.12 - 0.03 * u)), Vector((0, 0, zc + 0.01)))
    K.area('key', (0.4, -0.6, z + 0.8), 60, 0.6, (1.0, 0.93, 0.85), tgt=(0, 0, zc))
    K.path_cam(c, fn, dur, focus=(0, 0, zc))


def paint_curtain_mat(col=(1.0, 0.42, 0.0)):
    """wood where world x < 0, glossy paint where x > 0 (pencils pass through a paint station at x = 0)"""
    m = K.mat('paintmix', col, 0.0, 0.25, coat=1.0); nt = m.node_tree; p = nt.nodes['Principled BSDF']
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); gt = nt.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'
    gt.inputs[1].default_value = 0.0
    nt.links.new(geo.outputs['Position'], sep.inputs['Vector']); nt.links.new(sep.outputs['X'], gt.inputs[0])
    mix = nt.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs['A'].default_value = (0.62, 0.32, 0.17, 1); mix.inputs['B'].default_value = (*col, 1)
    nt.links.new(gt.outputs['Value'], mix.inputs['Factor']); nt.links.new(mix.outputs['Result'], p.inputs['Base Color'])
    cw = nt.nodes.new('ShaderNodeMath'); cw.operation = 'MULTIPLY'; cw.inputs[1].default_value = 1.0
    nt.links.new(gt.outputs['Value'], cw.inputs[0]); nt.links.new(cw.outputs['Value'], p.inputs['Coat Weight'])
    return m


def s5(dur):
    """sliced into eight pencils, painted coat after coat"""
    factory(); z = bench((0, 0, 0), (1.4, 0.6, 0.9), machine_bed())
    pm = paint_curtain_mat()
    for i in range(NG):
        pr = pencil((0, 0, 0), (0, 0, math.radians(90)), paint=pm, sharpened=False, length=PL)
        y = (i - 3.5) * 0.02
        K.key(pr, 'location', [(0, (-0.22 + 0.0 * i, y, z + PW / 2)), (dur, (0.18, y, z + PW / 2))], interp='LINEAR')
        pr.rotation_euler = (0, 0, 0)
        K.key(pr, 'rotation_euler', [(0, (0, 0, 0)), (dur, (math.radians(360), 0, 0))], interp='LINEAR')
    K.box((0, 0, z + PW / 2), (0.03, 0.2, 0.016), painted_steel((0.25, 0.27, 0.3)), bevel=0.003, name='paint_head')
    c = cam(45, 11.0)
    fn = lambda u: (Vector((0.26 + 0.03 * u, -0.13 + 0.02 * u, z + 0.07 - 0.015 * u)), Vector((0.03 + 0.01 * u, 0, z + 0.004)))
    K.overlay('8 PENCILS', dur * 0.3, col=YEL)
    K.area('key', (0.4, -0.6, z + 0.8), 70, 0.6, (1.0, 0.93, 0.85), tgt=(0, 0, z))
    K.path_cam(c, fn, dur, focus=(0.03, 0, z))


def s6(dur):
    """payoff: the pencil was built around the lead -> ends on the opening framing"""
    factory(); bench((0, 0, 0)); hero_pencil()
    for i in range(10):
        pencil(TIP + Vector((-0.12 - PL / 2, 0.09 + i * 0.009, 0)), (0, 0, 0), paint=lacquer(), sharpened=False)
    c = cam(85, 16.0)
    K.area('key', (0.6, -0.8, 1.6), 25, 0.6, (1.0, 0.92, 0.82), tgt=tuple(TIP))
    start = (TIP + Vector((0.05, -0.32, 0.22)), TIP + Vector((-0.06, 0.05, 0)))
    end = C0(0)
    K.path_cam(c, lambda u: (Vector(start[0]).lerp(Vector(end[0]), u), Vector(start[1]).lerp(Vector(end[1]), u)), dur, focus=tuple(TIP))


SHOTS = [s0, s1, s2, s3, s4, s5, s6]
