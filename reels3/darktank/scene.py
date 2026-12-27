"""New realistic look, sample 1 (27 Dec 2026): two German tanks on a rainy night road. Blender Cycles, all shapes by code except the tank (credits.txt).
python3 scene.py -- frames=0,24 o=/tmp/f_ [spp=24 pct=100 test="shot:u,shot:u"]   camera and light per frame come from shots.py"""
import bpy, bmesh, sys, math, os, random, mathutils, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
A = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:]); V = mathutils.Vector; PI = math.pi; rnd = random.Random(5)
GLB = os.path.join(H, '..', '..', 'story3', 'assets', 'sketchfab', 'panzer4.glb')
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection
# ---------------------------------------------------------------- values that change per frame, read by the shaders
CTL = bpy.data.objects.new('CTL', None); COL.objects.link(CTL)
for k, v in dict(flash=0.0, time=0.0, lamp=1.0, fog=0.030, fr=.010, fg=.018, fb=.032).items(): CTL[k] = float(v)
def val(nt, k):
    n = nt.nodes.new('ShaderNodeAttribute'); n.attribute_type = 'VIEW_LAYER'; n.attribute_name = k; return n.outputs['Fac']
def setv(**k):
    for a, b in k.items(): sc[a] = float(b); bpy.context.view_layer[a] = float(b)
setv(flash=0, time=0, lamp=1, fog=.030, fire=0)
def M(nt, op, a, b=None, c=None):
    n = nt.nodes.new('ShaderNodeMath'); n.operation = op
    for i, x in enumerate((a, b, c)):
        if x is None: continue
        if isinstance(x, (int, float)): n.inputs[i].default_value = x
        else: nt.links.new(x, n.inputs[i])
    return n.outputs[0]
def ramp(nt, f, stops):
    n = nt.nodes.new('ShaderNodeValToRGB'); e = n.color_ramp.elements
    while len(e) < len(stops): e.new(.5)
    for q, (p, c) in zip(e, stops): q.position = p; q.color = (*c, 1) if len(c) == 3 else c
    nt.links.new(f, n.inputs[0]); return n.outputs[0]
FOGC = [(0.0065, .0125, .0235), (.105, .155, .25)]   # night air, and the same air in a lightning flash
def fogged(m):
    """mist by distance, for what the camera sees and for what the puddles mirror"""
    nt = m.node_tree; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); src = out.inputs['Surface'].links[0].from_socket
    lp = nt.nodes.new('ShaderNodeLightPath'); f = M(nt, 'SUBTRACT', 1, M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', lp.outputs['Ray Length'], val(nt, 'fog')), -1)))
    f = M(nt, 'MULTIPLY', f, M(nt, 'MAXIMUM', lp.outputs['Is Camera Ray'], lp.outputs['Is Glossy Ray']))
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[6].default_value = (*FOGC[0], 1); mx.inputs[7].default_value = (*FOGC[1], 1); nt.links.new(val(nt, 'flash'), mx.inputs[0])
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(mx.outputs[2], em.inputs[0]); ms = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(f, ms.inputs[0]); nt.links.new(src, ms.inputs[1]); nt.links.new(em.outputs[0], ms.inputs[2]); nt.links.new(ms.outputs[0], out.inputs['Surface']); return m
def pbr(name, col, rough=.5, met=0., coat=0.):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = met; b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = .08; return m
def obj(name, me, m=None, par=None):
    o = bpy.data.objects.new(name, me); COL.objects.link(o)
    if m: me.materials.clear(); me.materials.append(m)
    if par: o.parent = par
    return o
def mesh(name, v, f, smooth=True):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in v], [], f); me.update(); me.shade_smooth() if smooth else me.shade_flat(); return me
def box(name, lo, hi, m, par=None, bev=.004):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1); lo, hi = V(lo), V(hi); bmesh.ops.transform(bm, matrix=mathutils.Matrix.Translation((lo + hi) / 2) @ mathutils.Matrix.Diagonal((*(hi - lo), 1)), verts=bm.verts)
    if bev: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bev, segments=2, affect='EDGES', profile=.6)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return obj(name, me, m, par)
# ---------------------------------------------------------------- the tank: wet paint, turning wheels, running tracks
bpy.ops.import_scene.gltf(filepath=GLB); parts = [o for o in bpy.data.objects if o.type == 'MESH']
for m in {s.material for o in parts for s in o.material_slots}:
    nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links; r = b.inputs['Roughness'].links[0].from_socket; tc = nt.nodes.new('ShaderNodeNewGeometry')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Position'], n.inputs['Vector'])
    wetk = ramp(nt, n.outputs[0], [(.36, (.22,) * 3), (.62, (.62,) * 3)]); L.new(M(nt, 'MULTIPLY', r, wetk), b.inputs['Roughness'])
    # drops: small raised dots, wetter on top
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 62; ob = nt.nodes.new('ShaderNodeTexCoord'); L.new(ob.outputs['Object'], vo.inputs['Vector']); dr = M(nt, 'MAXIMUM', M(nt, 'SUBTRACT', .34, vo.outputs['Distance']), 0)
    bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .55; bp.inputs['Distance'].default_value = .004; L.new(dr, bp.inputs['Height']); nl = b.inputs['Normal'].links[0].from_socket; L.new(nl, bp.inputs['Normal']); b.inputs['Coat Weight'].default_value = .85 if m.name != 'track' else .35; b.inputs['Coat Roughness'].default_value = .07; L.new(bp.outputs[0], b.inputs['Coat Normal'])
    bc = b.inputs['Base Color'].links[0].from_socket; hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = .80 if m.name != 'track' else .55; L.new(bc, hs.inputs['Color'])
    # mud climbs up from the ground
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Position'], sp.inputs[0]); mk = M(nt, 'MULTIPLY', ramp(nt, M(nt, 'ADD', M(nt, 'MULTIPLY', sp.outputs[2], .55), M(nt, 'MULTIPLY', n.outputs[0], .5)), [(.42, (1,) * 3), (.74, (0,) * 3)]), .8); mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.045, .030, .018, 1); L.new(mk, mx.inputs[0]); L.new(hs.outputs[0], mx.inputs[6]); L.new(mx.outputs[2], b.inputs['Base Color']); fogged(m)
def co(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
STAT, WHEEL, TRACK = [], [], []; T0 = bpy.data.objects.new('TANK', None); COL.objects.link(T0)
for o in parts:
    mw = o.matrix_world.copy(); o.parent = None; o.data.transform(mw); o.matrix_world = mathutils.Matrix(); o.parent = T0; n = o.name
    if n.startswith('track_001'): TRACK.append([o, co(o)])
    elif n.split('_')[0] in ('wheel', 'driveSprocket', 'rearIdler', 'roller') and 'mount' not in n and n != 'driveSprocket_002_low_drivetrain_0':
        c = co(o)
        if n.startswith('wheel'): k = np.round((c[:, 1] + 1.50) / .4915); cy = -1.50 + k * .4915; cz = np.full(len(c), .27); R = .235
        else: cy = np.full(len(c), (c[:, 1].min() + c[:, 1].max()) / 2); cz = np.full(len(c), (c[:, 2].min() + c[:, 2].max()) / 2); R = (c[:, 2].max() - c[:, 2].min()) / 2
        WHEEL.append([o, c, cy, cz, R])
for o in [o for o in bpy.data.objects if o.type == 'EMPTY' and o not in (T0, CTL)]: bpy.data.objects.remove(o)
# belt path (side view) from the track itself: farthest point per angle, smoothed
P = np.concatenate([c for _, c in TRACK]); key = np.array([.25, .55]); from_c = P[:, 1:] - key; ang = np.arctan2(from_c[:, 1], from_c[:, 0]); NB = 360; bi = ((ang + PI) / (2 * PI) * NB).astype(int) % NB; rad = np.hypot(*from_c.T); inner = np.array([np.percentile(rad[bi == i], 45) if (bi == i).any() else np.nan for i in range(NB)]); ok = ~np.isnan(inner); inner = np.interp(np.arange(NB), np.arange(NB)[ok], inner[ok])
an = (np.arange(NB) + .5) / NB * 2 * PI - PI; PT = key + np.stack([np.cos(an), np.sin(an)], 1) * inner[:, None]
seg = np.diff(np.vstack([PT, PT[:1]]), axis=0); S = np.r_[0, np.cumsum(np.hypot(*seg.T))]; LEN = S[-1]; NS = 900; ss = np.arange(NS) / NS * LEN; PT = np.stack([np.interp(ss, S, np.r_[PT[:, k], PT[0, k]]) for k in (0, 1)], 1)
for _ in range(6): PT = (np.roll(PT, 1, 0) + PT * 2 + np.roll(PT, -1, 0)) / 4
TN = np.roll(PT, -1, 0) - np.roll(PT, 1, 0); TN /= np.hypot(*TN.T)[:, None]; NM = np.stack([-TN[:, 1], TN[:, 0]], 1)
from mathutils.kdtree import KDTree
kd = KDTree(NS)
for i, p in enumerate(PT): kd.insert((p[0], p[1], 0), i)
kd.balance()
for t in TRACK:
    q = np.round(t[1][:, 1:], 3); u, inv = np.unique(q, axis=0, return_inverse=True); ix = np.array([kd.find((a, b, 0))[1] for a, b in u])[inv.ravel()]; d = t[1][:, 1:] - PT[ix]; t += [ix, (d * TN[ix]).sum(1), (d * NM[ix]).sum(1)]
def drive(dist):
    """dist = metres driven forward (towards -y)"""
    sh = dist / LEN * NS
    for o, c, ix, a, b in TRACK:
        j = (ix + sh) % NS; i0 = j.astype(int); f = (j - i0)[:, None]; i1 = (i0 + 1) % NS; p = PT[i0] * (1 - f) + PT[i1] * f; tn = TN[i0] * (1 - f) + TN[i1] * f; nm = np.stack([-tn[:, 1], tn[:, 0]], 1); n = c.copy(); n[:, 1:] = p + tn * a[:, None] + nm * b[:, None]; o.data.vertices.foreach_set('co', n.ravel()); o.data.update()
    for o, c, cy, cz, R in WHEEL:
        a = dist / R; y, z = c[:, 1] - cy, c[:, 2] - cz; n = c.copy(); n[:, 1] = cy + y * math.cos(a) - z * math.sin(a); n[:, 2] = cz + y * math.sin(a) + z * math.cos(a); o.data.vertices.foreach_set('co', n.ravel()); o.data.update()
# ---------------------------------------------------------------- the little box with four green windows
IRON = fogged(pbr('iron', (.030, .033, .036), .42, .75, .6)); GRN = bpy.data.materials.new('green'); GRN.use_nodes = True
nt = GRN.node_tree; nt.nodes.clear(); e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.32, 1, .10, 1); nt.links.new(M(nt, 'MULTIPLY', val(nt, 'lamp'), 9), e.inputs[1]); o_ = nt.nodes.new('ShaderNodeOutputMaterial'); nt.links.new(e.outputs[0], o_.inputs[0])
LB = bpy.data.objects.new('LB', None); COL.objects.link(LB); LB.parent = T0; LB.location = (1.10, 3.03, 1.43); LB.scale = (1.35,) * 3
box('case', (-.105, -.05, -.075), (.105, .035, .075), IRON, LB, .010); box('hood', (-.115, -.05, .062), (.115, .085, .080), IRON, LB, .006); box('mid', (-.108, .03, -.010), (.108, .050, .004), IRON, LB, .003); box('flap', (-.095, .034, -.068), (.095, .044, -.014), IRON, LB, .004); box('foot', (-.03, -.03, -.20), (.03, .01, -.07), IRON, LB, .004)
for x in (-.108, .098): box('side', (x, .03, -.07), (x + .010, .07, .07), IRON, LB, .003)
WIN = []
for x in (-.074, -.036, .036, .074): WIN.append(box('win', (x - .0125, .030, .016), (x + .0125, .042, .052), GRN, LB, .002))
for x in (-.055, .055): box('bar', (x - .003, .030, .012), (x + .003, .047, .056), IRON, LB, .001)
for x, z in [(-.09, .0), (.09, .0), (0, .033)]:
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=8, radius=.0065); me = bpy.data.meshes.new('bolt'); bm.to_mesh(me); bm.free(); b_ = obj('bolt', me, IRON, LB); b_.location = (x, .046, z - .002)
GL = bpy.data.objects.new('gl', bpy.data.lights.new('gl', 'POINT')); GL.data.color = (.35, 1, .15); GL.data.shadow_soft_size = .03; COL.objects.link(GL); GL.parent = LB; GL.location = (0, .34, .06)
# second tank = linked copy
T1 = bpy.data.objects.new('TANK2', None); COL.objects.link(T1); GL2 = None
def dup(o, par):
    c = o.copy(); COL.objects.link(c); c.parent = par
    for k in list(o.children): dup(k, c)
    return c
for k in list(T0.children): dup(k, T1)
LB2 = next(k for k in T1.children if k.name.startswith('LB'))
# ---------------------------------------------------------------- road: ruts, mud, puddles with rings from the rain
def h2(x, y): return .5 * math.sin(x * 1.7 + y * .31) * math.sin(y * .83 + x * .4) + .3 * math.sin(x * 4.1 - y * 2.3) + .2 * math.sin(y * 5.7 + x * 3.1)
def ground(x, y):
    r = sum(math.exp(-((abs(x) - 1.18) / .27) ** 2) for _ in (0,)); bank = max(0, abs(x) - 3.3); return -.105 * r + (.035 * h2(x, y) + .05 * h2(x * 2.7, y * 2.3) * min(1, max(0, abs(x) - 1.6))) * (1 + .6 * bank) + .055 * math.exp(-((abs(x) - 1.72) / .22) ** 2) + min(.9, bank * .30)
xs = np.concatenate([np.linspace(-30, -4, 40), np.linspace(-3.9, 3.9, 150), np.linspace(4, 30, 40)]); ys = np.linspace(-95, 45, 900); W = len(xs)
vv = [(x, y, ground(x, y)) for y in ys for x in xs]; ff = [(j * W + i, j * W + i + 1, j * W + W + i + 1, j * W + W + i) for j in range(len(ys) - 1) for i in range(W - 1)]
RD = pbr('road', (.05, .035, .022), .5); nt = RD.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links; g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sp.inputs[0])
n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .9; n1.inputs['Detail'].default_value = 5; L.new(g.outputs['Position'], n1.inputs['Vector']); n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 14; n2.inputs['Detail'].default_value = 9; n2.inputs['Roughness'].default_value = .7; L.new(g.outputs['Position'], n2.inputs['Vector'])
wat = ramp(nt, M(nt, 'ADD', M(nt, 'MULTIPLY', sp.outputs[2], -3.4), M(nt, 'MULTIPLY', n1.outputs[0], .75)), [(.36, (0,) * 3), (.46, (1,) * 3)])   # low places hold water
L.new(ramp(nt, n2.outputs[0], [(.3, (.016, .011, .008)), (.7, (.046, .033, .023))]), b.inputs['Base Color']); L.new(M(nt, 'SUBTRACT', M(nt, 'ADD', .30, M(nt, 'MULTIPLY', n2.outputs[0], .35)), M(nt, 'MULTIPLY', wat, .47)), b.inputs['Roughness'])
b.inputs['Specular IOR Level'].default_value = .7; ring = None
for sc_, off in ((2.6, 0.), (3.7, 5.3), (5.1, 9.1)):
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '2D'; vo.inputs['Scale'].default_value = sc_; mp = nt.nodes.new('ShaderNodeVectorMath'); mp.inputs[1].default_value = (off, off * .7, 0); L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], vo.inputs['Vector']); cs = nt.nodes.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], cs.inputs[0])
    age = M(nt, 'FRACT', M(nt, 'ADD', M(nt, 'MULTIPLY', val(nt, 'time'), 1.7), cs.outputs[0])); dd = M(nt, 'SUBTRACT', vo.outputs['Distance'], M(nt, 'MULTIPLY', age, .42)); w_ = M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', M(nt, 'SINE', M(nt, 'MULTIPLY', dd, 60)), M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', dd, dd), -420))), M(nt, 'SUBTRACT', 1, age)); ring = w_ if ring is None else M(nt, 'ADD', ring, w_)
hgt = M(nt, 'ADD', M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', n2.outputs[0], M(nt, 'SUBTRACT', 1, wat)), 1.0), M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', ring, wat), .10)); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .035; L.new(hgt, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); fogged(RD); obj('road', mesh('road', vv, ff), RD)
# grass, trees, poles
GR = fogged(pbr('grass', (.030, .036, .014), .55, 0, .3)); gv, gf = [], []
for i in range(36000):
    s = rnd.choice((-1, 1)); x = s * (2.15 + abs(rnd.gauss(0, 2.4))); y = rnd.uniform(-60, 22); z = ground(x, y) - .02; a = rnd.uniform(0, PI); q = rnd.uniform(.10, .42); dx, dy = math.cos(a) * .010, math.sin(a) * .010; lx, ly = rnd.gauss(0, .10), rnd.gauss(0, .10); k = len(gv); gv += [(x - dx, y - dy, z), (x + dx, y + dy, z), (x + lx * .5 + dx * .6, y + ly * .5 + dy * .6, z + q * .6), (x + lx * 1.5, y + ly * 1.5, z + q)]; gf += [(k, k + 1, k + 2), (k, k + 2, k + 3)]
obj('grass', mesh('grass', gv, gf, False), GR)
BK = fogged(pbr('bark', (.040, .030, .022), .6, 0, .4))
def tree(sd):
    r = random.Random(sd); vv, ff = [], []
    def limb(p, d, ln, ra, n):
        kids = []; q = d.orthogonal().normalized(); e = d.cross(q); k = len(vv); m = 7 if ra > .03 else 4; st = 4
        for i in range(st + 1):
            u = i / st; c = p + d * ln * u + V((math.sin(u * 5 + sd), math.cos(u * 4 + sd), 0)) * ln * .035 * u; rr = ra * (1 - .40 * u)
            for j in range(m): a = 2 * PI * j / m; vv.append(tuple(c + (q * math.cos(a) + e * math.sin(a)) * rr))
            if i: ff.extend((k + (i - 1) * m + j, k + (i - 1) * m + (j + 1) % m, k + i * m + (j + 1) % m, k + i * m + j) for j in range(m))
            if n and i == st: kids.append((c, (d + V((r.uniform(-.22, .22), r.uniform(-.22, .22), .10))).normalized(), ln * r.uniform(.62, .80), rr * .98, n - 1))
            if n and i > 1 and (i > 2 or n < 4):
                for _ in range(1 if n > 2 else 2):
                    a = r.uniform(0, 2 * PI); nd = (d * r.uniform(.55, 1.0) + (q * math.cos(a) + e * math.sin(a)) * r.uniform(.5, .95) + V((0, 0, .12))).normalized(); kids.append((c, nd, ln * r.uniform(.50, .72), rr * r.uniform(.42, .6), n - 1))
        for a_ in kids: limb(*a_)
    limb(V((0, 0, -.2)), V((r.uniform(-.06, .06), r.uniform(-.06, .06), 1)).normalized(), r.uniform(4.2, 5.6), r.uniform(.17, .25), 4); return mesh('tree', vv, ff)
TR = [tree(s) for s in (3, 8, 14, 21)]
for me in TR: me.materials.append(BK)
for i in range(46):
    s = -1 if i % 2 else 1; o = obj('t', TR[i % 4]); x = s * (4.6 + rnd.uniform(0, 1.6) + (rnd.uniform(3, 12) if i % 5 == 4 else 0)); y = 24 - i * 2.35 + rnd.uniform(-.8, .8); o.location = (x, y, ground(x, y)); o.rotation_euler = (0, 0, rnd.uniform(0, 7)); o.scale = (rnd.uniform(.85, 1.3),) * 3
# ---------------------------------------------------------------- sky: broken cloud, a hidden moon, lightning inside the cloud
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; L = nt.links; bg = nt.nodes['Background']; tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'], sp.inputs[0]); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1, 1, 2.6); L.new(tc.outputs['Generated'], mp.inputs[0]); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.6; n.inputs['Detail'].default_value = 8; n.inputs['Roughness'].default_value = .58; L.new(mp.outputs[0], n.inputs['Vector'])
def mixc(f, a, b_, blend='MIX'):
    x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = blend
    for i, q in ((0, f), (6, a), (7, b_)):
        if isinstance(q, tuple): x.inputs[i].default_value = (*q, 1)
        elif isinstance(q, (int, float)): x.inputs[i].default_value = q
        else: L.new(q, x.inputs[i])
    return x.outputs[2]
night = mixc(M(nt, 'MULTIPLY', M(nt, 'MAXIMUM', sp.outputs[2], 0), 2.2), FOGC[0], ramp(nt, n.outputs[0], [(.34, (.004, .007, .015)), (.62, (.030, .046, .078)), (.78, (.075, .105, .16))])); bolt = mixc(M(nt, 'MULTIPLY', M(nt, 'MAXIMUM', sp.outputs[2], 0), 2.0), FOGC[1], ramp(nt, n.outputs[0], [(.30, (.035, .055, .10)), (.55, (.22, .30, .46)), (.74, (1.1, 1.3, 1.7))])); fd = M(nt, 'MULTIPLY', M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'POWER', M(nt, 'DIVIDE', M(nt, 'SUBTRACT', sp.outputs[0], .20), .42), 2), -1)), M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'ABSOLUTE', sp.outputs[2]), -5.5))); fd = M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', fd, M(nt, 'LESS_THAN', sp.outputs[1], 0)), val(nt, 'fire'))
L.new(mixc(fd, mixc(val(nt, 'flash'), night, bolt), (.95, .30, .07), 'ADD'), bg.inputs[0]); bg.inputs[1].default_value = 1
def lamp(name, kind, col, e, **k):
    l = bpy.data.objects.new(name, bpy.data.lights.new(name, kind)); l.data.color = col; l.data.energy = e; COL.objects.link(l)
    for a, b_ in k.items(): setattr(l.data, a, b_)
    return l
FIRE = lamp('fire', 'SUN', (1, .40, .12), 0, angle=.5); MOON = lamp('moon', 'SUN', (.55, .72, 1), .22, angle=.15); BOLT = lamp('bolt', 'SUN', (.80, .90, 1), 0, angle=.06); HEAD = lamp('head', 'SPOT', (1, .82, .55), 0, spot_size=.75, spot_blend=.6, shadow_soft_size=.05)
def sun(o, d): o.rotation_euler = (-V(d)).to_track_quat('-Z', 'Y').to_euler()
CAM = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); COL.objects.link(CAM); sc.camera = CAM; CAM.data.sensor_fit = 'VERTICAL'; CAM.data.sensor_height = 24; CAM.data.clip_start = .02; CAM.data.clip_end = 400
def look(p, t, fov=38, roll=0, focus=None, f=2.8):
    p, t = V(p), V(t); CAM.location = p; CAM.rotation_euler = ((t - p).to_track_quat('-Z', 'Y') @ mathutils.Quaternion((0, 0, 1), roll)).to_euler(); CAM.data.angle_y = math.radians(fov); CAM.data.dof.use_dof = focus is not None
    if focus: CAM.data.dof.focus_distance = focus; CAM.data.dof.aperture_fstop = f
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'CPU'; c.samples = int(A.get('spp', 24)); c.use_adaptive_sampling = True; c.adaptive_threshold = .03; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 4; c.diffuse_bounces = 2; c.glossy_bounces = 3; c.transmission_bounces = 1; c.caustics_reflective = False; c.caustics_refractive = False; c.sample_clamp_indirect = 3; c.blur_glossy = .3
sc.render.use_persistent_data = True; sc.render.resolution_x = 1080; sc.render.resolution_y = 1920; sc.render.resolution_percentage = int(A.get('pct', 100)); sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast'; sc.view_settings.exposure = .95; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 96
import shots, time, json
E = dict(FIRE=FIRE, V=V, T0=T0, T1=T1, LB=LB, LB2=LB2, MOON=MOON, BOLT=BOLT, HEAD=HEAD, look=look, sun=sun, setv=setv, drive=drive, ground=ground, CAM=CAM, sc=sc, WIN=WIN)
jobs = [(f'{i:02d}', *map(float, q.split(':'))) for i, q in enumerate(A['test'].split(','))] if 'test' in A else [(f'{int(f):04d}', *shots.at(int(f))) for f in eval('[' + A['frames'] + ']' if A['frames'][0] != '[' else A['frames'])]
info = {}
for name, s, t in jobs:
    k = time.time(); st = shots.frame(E, int(s), t); bpy.context.view_layer.update()
    # where the light box and the four windows land in the picture (for the glow and the rings added later)
    from bpy_extras.object_utils import world_to_camera_view as wc
    bpy.context.view_layer.update()  # the camera must have moved before we project
    info[name] = dict(s=int(s), t=round(t, 4), win=[[list(map(lambda v: round(v, 5), wc(sc, CAM, (lb.matrix_world @ V((x, .045, .034)))))) for x in (-.074, -.036, .036, .074)] for lb in (LB, LB2)], **(st or {}))
    sc.render.filepath = A['o'] + name + '.jpg'; A.get('dry') or bpy.ops.render.render(write_still=True); (info[name].update(head=list(map(float, wc(sc, CAM, HEAD.matrix_world.translation)))) if HEAD.data.energy > 0 else None); print('done', name, s, t, round(time.time() - k, 1), flush=True)
    json.dump(info, open(A['o'] + 'info_' + jobs[0][0] + '.json', 'w'))
