"""New realistic look, shared kit (Blender Cycles): wet or snowy road, trees, sky, mist, and any tank model with running tracks, turning turret and gun recoil.
Used by blinkgun.py and tigerflame.py (scenes).  python3 scene.py -- story=blinkgun frames=0,24 o=/tmp/f_ [spp=10 pct=33 test="shot:sec,.." dry=1]"""
import bpy, bmesh, sys, math, os, random, mathutils, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H)
A = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:]); V = mathutils.Vector; PI = math.pi; rnd = random.Random(5); SNOW = A['story'] == 'tigerflame'; WARM = A['story'] == 'mealtime'   # WARM: low evening sun, no rain
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; COL = sc.collection; FIREFLY = 'firefly.glb'; TIGER = 'tiger1_miron.glb'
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
FOGC = [(0.0065, .0125, .0235), (.105, .155, .25)] if not WARM else [(.10, .08, .07), (.42, .40, .40)]   # night air, and the same air in a lightning flash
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
# ---------------------------------------------------------------- any tank: wet paint, belts that run, turret, recoil
from mathutils.kdtree import KDTree
def co(o): a = np.empty(len(o.data.vertices) * 3); o.data.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def put(o, c): o.data.vertices.foreach_set('co', c.ravel()); o.data.update()
WETTED = set()
def wet(m, dark=.80):
    if m.name in WETTED: return
    WETTED.add(m.name); nt = m.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); L = nt.links; r = b.inputs['Roughness'].links[0].from_socket; tc = nt.nodes.new('ShaderNodeNewGeometry')
    n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 3.2; n.inputs['Detail'].default_value = 6; L.new(tc.outputs['Position'], n.inputs['Vector'])
    L.new(M(nt, 'MULTIPLY', r, ramp(nt, n.outputs[0], [(.36, (.30 if not SNOW else .75,) * 3), (.62, (.75,) * 3)])), b.inputs['Roughness'])
    if not SNOW:
        vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 62; ob = nt.nodes.new('ShaderNodeTexCoord'); L.new(ob.outputs['Object'], vo.inputs['Vector']); dr = M(nt, 'MAXIMUM', M(nt, 'SUBTRACT', .34, vo.outputs['Distance']), 0)
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .5; bp.inputs['Distance'].default_value = .004; L.new(dr, bp.inputs['Height']); L.new(b.inputs['Normal'].links[0].from_socket, bp.inputs['Normal']); b.inputs['Coat Weight'].default_value = .6; b.inputs['Coat Roughness'].default_value = .09; L.new(bp.outputs[0], b.inputs['Coat Normal'])
    hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value = dark; L.new(b.inputs['Base Color'].links[0].from_socket, hs.inputs['Color'])
    sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Position'], sp.inputs[0]); mk = M(nt, 'MULTIPLY', ramp(nt, M(nt, 'ADD', M(nt, 'MULTIPLY', sp.outputs[2], .55), M(nt, 'MULTIPLY', n.outputs[0], .5)), [(.42, (1,) * 3), (.74, (0,) * 3)]), .75); base = hs.outputs[0]
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.045, .030, .018, 1) if not SNOW else (.55, .60, .68, 1); L.new(mk, mx.inputs[0]); L.new(base, mx.inputs[6]); base = mx.outputs[2]
    if SNOW:   # snow lies on everything that looks up
        sn = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Normal'], sn.inputs[0]); up = M(nt, 'MULTIPLY', ramp(nt, M(nt, 'ADD', M(nt, 'MULTIPLY', sn.outputs[2], .75), M(nt, 'MULTIPLY', n.outputs[0], .5)), [(.88, (0,) * 3), (1.0, (1,) * 3)]), .9)
        mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.inputs[7].default_value = (.62, .68, .78, 1); L.new(up, mx.inputs[0]); L.new(base, mx.inputs[6]); base = mx.outputs[2]
    L.new(base, b.inputs['Base Color']); fogged(m)
def islands(o, c):
    """loose parts, after welding equal positions -> label per vertex"""
    u, inv = np.unique(np.round(c, 4), axis=0, return_inverse=True); inv = inv.ravel(); p = np.arange(len(u)); e = np.empty(len(o.data.edges) * 2, int); o.data.edges.foreach_get('vertices', e); e = inv[e].reshape(-1, 2)
    while True:   # label spreading with pointer jumping
        q = p.copy(); np.minimum.at(q, e[:, 0], p[e[:, 1]]); np.minimum.at(q, e[:, 1], p[e[:, 0]]); q = q[q]; q = np.minimum(q, q[q])
        if (q == p).all(): return p[inv]
        p = q
def split(o, mask, name):
    """move the masked vertices' faces to a new object"""
    me = o.data; sel = mask; bm = bmesh.new(); bm.from_mesh(me); bm.verts.ensure_lookup_table(); b2 = bm.copy(); b2.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[v for v, s in zip(bm.verts, sel) if s], context='VERTS'); bmesh.ops.delete(b2, geom=[v for v, s in zip(b2.verts, sel) if not s], context='VERTS')
    m2 = me.copy(); b2.to_mesh(m2); bm.to_mesh(me); bm.free(); b2.free(); n = o.copy(); n.data = m2; n.name = name; COL.objects.link(n); return n
class Tank:
    """root (moves over the ground) > hull parts, tur (turns) > turret parts; barrel slides back"""
    def __init__(s, glb):
        old = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.join(H, '..', '..', 'story3', 'assets', 'sketchfab', glb)); new = [o for o in bpy.data.objects if o not in old]; s.fly = glb == FIREFLY; k = 2.0 if s.fly else 1.
        s.root = bpy.data.objects.new('ROOT', None); s.tur = bpy.data.objects.new('TUR', None); COL.objects.link(s.root); COL.objects.link(s.tur); s.tur.parent = s.root; piv = V((0, .20 if s.fly else -.12, 0)); s.tur.location = piv; s.belt = []; s.guns = []; s.parts = []
        fix = mathutils.Matrix.Translation((0, 0, 1.286 if s.fly else .055)) @ mathutils.Matrix.Diagonal((k, k, k, 1))
        for o in [o for o in new if o.type == 'MESH']:
            mw = fix @ o.matrix_world; mt = o.data.materials[0].name; o.parent = None; o.data.transform(mw); o.matrix_world = mathutils.Matrix(); c = co(o); s.parts.append(o)
            t = (any(x in mt for x in ('Tower', 'Bullet', 'MG_')) and c[:, 2].min() > 1.75) if s.fly else mt.startswith('turret')
            wet(o.data.materials[0]); o.parent = s.tur if t else s.root
            if t:
                c = c - np.array(piv); put(o, c)
                gun = c[:, 1] < (-1.35 if s.fly else -1.95)
                if gun.any() and (not s.fly or c[:, 1].min() < -3): s.guns.append((o, c, gun)); s.muzzle = V((float(c[gun, 0].mean()), float(c[:, 1].min()), float(c[c[:, 1] < c[:, 1].min() + .25, 2].mean())))
            elif 'Tracks' in mt: s.belt.append([o, c, np.ones(len(c), bool)])
            elif mt.startswith('chassis'):   # links of the Tiger track: wide, thin loose parts
                lb = islands(o, c); ids, iv = np.unique(lb, return_inverse=True); lo = np.full(len(ids), 9e9); hi = -lo; np.minimum.at(lo, iv, c[:, 0]); np.maximum.at(hi, iv, c[:, 0]); mid = (lo + hi) / 2; w = hi - lo; yl = np.full(len(ids), 9e9); yh = -yl; np.minimum.at(yl, iv, c[:, 1]); np.maximum.at(yh, iv, c[:, 1])
                ok = (np.abs(mid) > 1.0) & (yh - yl < .35) & (w < .80); s.belt.append([o, c, ok[iv]])
        for o in new:
            if o.type == 'EMPTY': bpy.data.objects.remove(o)
        s.path()
    def path(s):
        P = np.concatenate([c[k] for _, c, k in s.belt]); lo, hi = np.percentile(P[:, 1:], 1, 0), np.percentile(P[:, 1:], 99, 0); key = (lo + hi) / 2; q = P[:, 1:] - key; NB = 360; ang = np.arctan2(q[:, 1] * 3, q[:, 0]); bi = ((ang + PI) / (2 * PI) * NB).astype(int) % NB; rad = np.hypot(*q.T); R = np.array([np.percentile(rad[bi == i], 88) if (bi == i).sum() > 3 else np.nan for i in range(NB)]); ok = ~np.isnan(R); R = np.interp(np.arange(NB), np.arange(NB)[ok], R[ok])
        an = (np.arange(NB) + .5) / NB * 2 * PI - PI; dr = np.stack([np.cos(an), np.sin(an) / 3], 1); dr /= np.hypot(*dr.T)[:, None]; PT = key + dr * (R[:, None] - .03); seg = np.diff(np.vstack([PT, PT[:1]]), axis=0); S = np.r_[0, np.cumsum(np.hypot(*seg.T))]; s.LEN = S[-1]; s.NS = NS = 900; x = np.arange(NS) / NS * s.LEN; PT = np.stack([np.interp(x, S, np.r_[PT[:, k], PT[0, k]]) for k in (0, 1)], 1)
        for _ in range(8): PT = (np.roll(PT, 1, 0) + PT * 2 + np.roll(PT, -1, 0)) / 4
        T = np.roll(PT, -1, 0) - np.roll(PT, 1, 0); T /= np.hypot(*T.T)[:, None]; s.P, s.T, s.N = PT, T, np.stack([-T[:, 1], T[:, 0]], 1); kd = KDTree(NS)
        for i, p in enumerate(PT): kd.insert((p[0], p[1], 0), i)
        kd.balance()
        for b in s.belt:
            q = np.round(b[1][:, 1:], 3); u, inv = np.unique(q, axis=0, return_inverse=True); ix = np.array([kd.find((a, c, 0))[1] for a, c in u])[inv.ravel()]; d = b[1][:, 1:] - PT[ix]; far = np.hypot(*d.T) > .22
            if not s.fly: lb = islands(b[0], b[1]); bad = np.unique(lb[far & b[2]]); b[2] &= ~np.isin(lb, bad)
            b += [ix, (d * s.T[ix]).sum(1), (d * s.N[ix]).sum(1)]
    def drive(s, dist):
        sh = dist / s.LEN * s.NS
        for o, c, k, ix, a, b in s.belt:
            j = (ix + sh) % s.NS; i0 = j.astype(int); f = (j - i0)[:, None]; i1 = (i0 + 1) % s.NS; n = c.copy(); mv = s.P[i0] * (1 - f) + s.P[i1] * f; tn = s.T[i0] * (1 - f) + s.T[i1] * f; nm = np.stack([-tn[:, 1], tn[:, 0]], 1); n[k, 1:] = (mv + tn * a[:, None] + nm * b[:, None])[k]; put(o, n)
    def recoil(s, r):
        for o, c, g in s.guns: n = c.copy(); n[g, 1] += r; put(o, n)
    def at(s, x=0., y=0., yaw=0., pitch=0., roll=0., z=-.085): s.root.location = (x, y, z); s.root.rotation_euler = (pitch, roll, yaw)
    def show(s, v=True):
        for o in s.root.children_recursive: o.hide_render = not v
# ---------------------------------------------------------------- road: ruts, mud, puddles with rings from the rain
def h2(x, y): return .5 * math.sin(x * 1.7 + y * .31) * math.sin(y * .83 + x * .4) + .3 * math.sin(x * 4.1 - y * 2.3) + .2 * math.sin(y * 5.7 + x * 3.1)
def ground(x, y):
    r = sum(math.exp(-((abs(x) - 1.18) / .27) ** 2) for _ in (0,)); bank = max(0, abs(x) - 3.3); return -.105 * r + (.035 * h2(x, y) + .05 * h2(x * 2.7, y * 2.3) * min(1, max(0, abs(x) - 1.6))) * (1 + .6 * bank) + .055 * math.exp(-((abs(x) - 1.72) / .22) ** 2) + min(.9, bank * .30)
xs = np.concatenate([np.linspace(-30, -4, 40), np.linspace(-3.9, 3.9, 150), np.linspace(4, 30, 40)]); ys = np.linspace(-95, 45, 900); W = len(xs)
vv = [(x, y, ground(x, y)) for y in ys for x in xs]; ff = [(j * W + i, j * W + i + 1, j * W + W + i + 1, j * W + W + i) for j in range(len(ys) - 1) for i in range(W - 1)]
RD = pbr('road', (.05, .035, .022), .5); nt = RD.node_tree; b = nt.nodes['Principled BSDF']; L = nt.links; g = nt.nodes.new('ShaderNodeNewGeometry'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'], sp.inputs[0])
n1 = nt.nodes.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value = .9; n1.inputs['Detail'].default_value = 5; L.new(g.outputs['Position'], n1.inputs['Vector']); n2 = nt.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 14; n2.inputs['Detail'].default_value = 9; n2.inputs['Roughness'].default_value = .7; L.new(g.outputs['Position'], n2.inputs['Vector'])
wat = ramp(nt, M(nt, 'ADD', M(nt, 'MULTIPLY', sp.outputs[2], -3.4), M(nt, 'MULTIPLY', n1.outputs[0], .75)), [(.36, (0,) * 3), (.46, (1,) * 3)]) if not SNOW else M(nt, 'MULTIPLY', n1.outputs[0], 0)   # low places hold water
L.new(ramp(nt, n2.outputs[0], [(.3, (.016, .011, .008)), (.7, (.046, .033, .023))] if not SNOW else [(.25, (.30, .35, .43)), (.6, (.62, .68, .77))]), b.inputs['Base Color']); L.new(M(nt, 'SUBTRACT', M(nt, 'ADD', .30, M(nt, 'MULTIPLY', n2.outputs[0], .35)), M(nt, 'MULTIPLY', wat, .47)), b.inputs['Roughness'])
b.inputs['Specular IOR Level'].default_value = .7; ring = None
for sc_, off in ((2.6, 0.), (3.7, 5.3), (5.1, 9.1)):
    vo = nt.nodes.new('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '2D'; vo.inputs['Scale'].default_value = sc_; mp = nt.nodes.new('ShaderNodeVectorMath'); mp.inputs[1].default_value = (off, off * .7, 0); L.new(g.outputs['Position'], mp.inputs[0]); L.new(mp.outputs[0], vo.inputs['Vector']); cs = nt.nodes.new('ShaderNodeSeparateColor'); L.new(vo.outputs['Color'], cs.inputs[0])
    age = M(nt, 'FRACT', M(nt, 'ADD', M(nt, 'MULTIPLY', val(nt, 'time'), 1.7), cs.outputs[0])); dd = M(nt, 'SUBTRACT', vo.outputs['Distance'], M(nt, 'MULTIPLY', age, .42)); w_ = M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', M(nt, 'SINE', M(nt, 'MULTIPLY', dd, 60)), M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', dd, dd), -420))), M(nt, 'SUBTRACT', 1, age)); ring = w_ if ring is None else M(nt, 'ADD', ring, w_)
hgt = M(nt, 'ADD', M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', n2.outputs[0], M(nt, 'SUBTRACT', 1, wat)), 1.0), M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', ring, wat), .10 if not WARM else 0)); bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .8; bp.inputs['Distance'].default_value = .035; L.new(hgt, bp.inputs['Height']); L.new(bp.outputs[0], b.inputs['Normal']); fogged(RD); obj('road', mesh('road', vv, ff), RD)
# grass, trees, poles
GR = fogged(pbr('grass', (.055, .085, .018) if WARM else (.030, .036, .014) if not SNOW else (.10, .09, .07), .55, 0, .3)); gv, gf = [], []
for i in range(36000 if not SNOW else 9000):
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
night = mixc(M(nt, 'MULTIPLY', M(nt, 'MAXIMUM', sp.outputs[2], 0), 2.2), FOGC[0], ramp(nt, n.outputs[0], [(.34, (.004, .007, .015)), (.62, (.030, .046, .078)), (.78, (.075, .105, .16))])); bolt = mixc(M(nt, 'MULTIPLY', M(nt, 'MAXIMUM', sp.outputs[2], 0), 2.0), FOGC[1], ramp(nt, n.outputs[0], [(.30, (.035, .055, .10)), (.55, (.22, .30, .46)), (.74, (1.1, 1.3, 1.7))] if not WARM else [(.32, (.10, .20, .40)), (.52, (.40, .46, .56)), (.70, (1.7, 1.30, .92))])); fd = M(nt, 'MULTIPLY', M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'POWER', M(nt, 'DIVIDE', M(nt, 'SUBTRACT', sp.outputs[0], .20), .42), 2), -1)), M(nt, 'EXPONENT', M(nt, 'MULTIPLY', M(nt, 'ABSOLUTE', sp.outputs[2]), -5.5))); fd = M(nt, 'MULTIPLY', M(nt, 'MULTIPLY', fd, M(nt, 'LESS_THAN', sp.outputs[1], 0)), val(nt, 'fire'))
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
def world_pts(d):
    from bpy_extras.object_utils import world_to_camera_view as wc
    return {k: [round(x, 5) for x in wc(sc, CAM, V(p))] for k, p in d.items()}
def cards(name, pts, m, r0=.05, r1=.13, seed=1):
    """small leaves around the given points"""
    r = random.Random(seed); v, f = [], []
    for p in pts:
        a, b = V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), V((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(); q = r.uniform(r0, r1); k = len(v); p = V(p); v += [p - a * q, p + b * q * .5, p + a * q, p - b * q * .5]; f.append((k, k + 1, k + 2, k + 3))
    return obj(name, mesh(name, v, f, False), m)
import importlib, time, json
E = {k: v for k, v in globals().items() if not k.startswith('__')}; ST = importlib.import_module(A['story']); TL = json.load(open(f"{H}/{A['story']}/timeline.json")); ST.setup(E)
def at(f):
    t = f / 24
    for i, (a, b) in enumerate(TL):
        if t < b or i == len(TL) - 1: return i, t - a
jobs = [(f'{i:02d}', *map(float, q.split(':'))) for i, q in enumerate(A['test'].split(','))] if 'test' in A else [(f'{int(f):04d}', *at(int(f))) for f in eval('[' + A['frames'].strip('[]') + ']')]
info = {}
for name, s, t in jobs:
    k = time.time(); st = ST.frame(E, int(s), t); bpy.context.view_layer.update(); bpy.context.view_layer.update(); st['pts'] = world_pts({a: (b() if callable(b) else b) for a, b in st.get('pts', {}).items()}); info[name] = dict(s=int(s), t=round(t, 4), **st)
    sc.render.filepath = A['o'] + name + '.jpg'; A.get('dry') or bpy.ops.render.render(write_still=True); print('done', name, s, t, round(time.time() - k, 1), flush=True); json.dump(info, open(A['o'] + 'info_' + jobs[0][0] + '.json', 'w'))
