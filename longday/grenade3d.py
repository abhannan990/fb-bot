"""3D shot: three blue practice grenades, then the green live one lands beside them and its ring is pulled tight. Outside view only (training aid look, no inner parts).
python3 longday/grenade3d.py OUTDIR [f0 f1 step] [scale%] ; 120 frames, 30 fps."""
import bpy, sys, math, os, mathutils as mu
OUT = sys.argv[1]; F0, F1, ST = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (0, 120, 1); PC = int(sys.argv[5]) if len(sys.argv) > 5 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; V = mu.Vector
def mat(n, c, r=.5, me=0, bump=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; T = m.node_tree; b = T.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me
    if bump: x = T.nodes.new('ShaderNodeTexNoise'); x.inputs['Scale'].default_value = 38; x.inputs['Detail'].default_value = 6; y = T.nodes.new('ShaderNodeBump'); y.inputs['Strength'].default_value = bump; T.links.new(x.outputs[0], y.inputs['Height']); T.links.new(y.outputs[0], b.inputs['Normal'])
    return m
def rev(prof, m, par, seg=64):
    k = len(prof); v = [(math.cos(2 * math.pi * j / seg) * r, math.sin(2 * math.pi * j / seg) * r, z) for j in range(seg) for r, z in prof]; f = [(j * k + i, ((j + 1) % seg) * k + i, ((j + 1) % seg) * k + i + 1, j * k + i + 1) for j in range(seg) for i in range(k - 1)]
    d = bpy.data.meshes.new('r'); d.from_pydata(v, [], f); d.materials.append(m); [setattr(p, 'use_smooth', True) for p in d.polygons]; o = bpy.data.objects.new('r', d); S.collection.objects.link(o); o.parent = par; return o
def tube(pts, r, m, par, cyc=False):
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1); s.use_endpoint_u = True; s.order_u = 3; s.use_cyclic_u = cyc
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    c.materials.append(m); o = bpy.data.objects.new('t', c); S.collection.objects.link(o); o.parent = par; return o
def grenade(body, lev, x, y, rz):
    e = bpy.data.objects.new('g', None); S.collection.objects.link(e); e.location = (x, y, 0); e.rotation_euler = (0, 0, rz)
    pr = [(0, .0)] + [(1.0 * math.sin(a), 1.0 - 1.0 * math.cos(a)) for a in [math.pi * i / 40 for i in range(3, 38)]] + [(.30, 1.98), (.30, 2.06), (0, 2.06)]; pr[1] = (.22, .0); rev(pr, body, e); rev([(1.0, .96), (1.028, .97), (1.028, 1.03), (1.0, 1.04)], body, e)
    rev([(.30, 2.0), (.33, 2.02), (.33, 2.2), (.29, 2.23), (.29, 2.5), (.24, 2.56), (0, 2.56)], STEEL, e)
    # safety lever: flat strip over the top and down the side
    P = [(-.32, 2.52), (-.20, 2.66), (.22, 2.68), (.52, 2.60), (.86, 2.30), (1.10, 1.85), (1.20, 1.35), (1.18, .85), (1.10, .55)]; v, f = [], []
    n = 60; C = []
    for i in range(n + 1):
        u = i / n * (len(P) - 1); k = min(int(u), len(P) - 2); q = u - k; g = lambda j, a: P[max(0, min(len(P) - 1, j))][a]; C.append([.5 * (2 * g(k, a) + (g(k + 1, a) - g(k - 1, a)) * q + (2 * g(k - 1, a) - 5 * g(k, a) + 4 * g(k + 1, a) - g(k + 2, a)) * q * q + (-g(k - 1, a) + 3 * g(k, a) - 3 * g(k + 1, a) + g(k + 2, a)) * q ** 3) for a in (0, 1)])
    for a, z in C: v += [(a, -.17, z), (a, .17, z)]
    f = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n)]; d = bpy.data.meshes.new('l'); d.from_pydata(v, [], f); d.materials.append(lev); [setattr(p, 'use_smooth', True) for p in d.polygons]; o = bpy.data.objects.new('l', d); S.collection.objects.link(o); o.parent = e; s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .045; w = o.modifiers.new('b', 'BEVEL'); w.width = .012
    pin = bpy.data.objects.new('p', None); S.collection.objects.link(pin); pin.parent = e; pin.location = (0, 0, 2.40)
    tube([(.0, -.62, 0), (0, .46, 0)], .032, STEEL, pin); tube([(math.sin(a) * .36, -.96 + math.cos(a) * .36, -.04) for a in [2 * math.pi * i / 12 for i in range(12)]], .036, STEEL, pin, True); pin.rotation_euler = (0, 0, math.radians(38)); return e, pin
STEEL = mat('st', (.62, .62, .60), .28, 1); BL, BLL = mat('bl', (.05, .20, .55), .42, 0, .12), mat('bll', (.045, .16, .45), .4, 0, .05); GR, GRL = mat('gr', (.095, .125, .045), .48, 0, .22), mat('grl', (.12, .15, .06), .4, 0, .06)
g = [grenade(BL, BLL, x, y, r) for x, y, r in ((-5.2, .5, -.5), (-2.75, .15, -.35), (-.35, .5, -.6))]; live, pin = grenade(GR, GRL, 2.9, -.55, -.45)
# yellow band on the live one
Yb = mat('yb', (.95, .62, .03), .5); rev([(.795, 1.62), (.80, 1.625), (.735, 1.70), (.72, 1.70)], Yb, live)
tb = mat('tb', (.30, .20, .11), .55, 0, .3); bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(tb)
def light(l, e, c, sz, aim=(0, 0, 1)):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.color = c; L.size = sz; o = bpy.data.objects.new('l', L); S.collection.objects.link(o); o.location = l; o.rotation_euler = (V(aim) - V(l)).to_track_quat('-Z', 'Y').to_euler()
light((-6, -7, 8), 1500, (1, .92, .8), 3); light((8, 4, 6), 1500, (.65, .8, 1), 2.5); light((0, -9, 3), 260, (1, 1, 1), 5); light((3, 6, 7), 700, (1, .75, .4), 2, (2.9, -.5, 1))
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.09, .11, .06, 1); S.world = w
c = bpy.data.cameras.new('c'); c.lens = 50; c.dof.use_dof = True; c.dof.aperture_fstop = .35; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.samples = 28; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.render.use_motion_blur = False; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920, 1080, PC; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .3; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95; S.render.use_persistent_data = True
sm = lambda u: (lambda q: q * q * (3 - 2 * q))(max(0, min(1, u)))
def fall(k, t0):                      # drop + two little bounces
    t = (k - t0) / 30
    if t < 0: return 30
    T1 = .32
    if t < T1: return 5 * (1 - (t / T1) ** 2)
    t -= T1
    for h, d in ((.32, .2), (.08, .11)):
        if t < d: q = t / d; return h * 4 * q * (1 - q)
        t -= d
    return 0
for f in range(F0, F1, ST):
    p = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    for i, (e, _) in enumerate(g): e.location.z = fall(f, -6 + i * 7)
    live.location.z = fall(f, 38); u = sm((f - 34) / 34); u2 = sm((f - 62) / 50); pull = sm((f - 74) / 34)
    shake = .012 * math.sin(f * 2.7) * pull; pin.location = (shake, -.10 * pull + shake, 2.40); 
    aim = V((-2.6, .2, 1.2)).lerp(V((2.75, -.6, 1.45)), u).lerp(V((2.85, -.75, 2.0)), u2); pos = V((-3.0, -12.5, 3.6)).lerp(V((1.6, -9.0, 3.2)), u).lerp(V((1.5, -5.6, 3.5)), u2)
    hit = f - 47.6; pos.z += (.10 * math.exp(-hit / 4) * math.sin(hit * 2.2)) if hit > 0 else 0
    co.location = pos; co.rotation_euler = (aim - pos).to_track_quat('-Z', 'Y').to_euler(); c.dof.focus_distance = (V((aim.x, -.6 if u > .5 else .2, 1.2)) - pos).length; S.render.filepath = p; bpy.ops.render.render(write_still=True)
