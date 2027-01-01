"""3D shot: a see-through soldier. Under the skin a layer of fat burns away like paper, then the muscle starts to burn too.
python3 longday/body3d.py OUTDIR [PART FRAMES N] or [f0 f1 step pc]; 30 fps, 1920x1080. Body: MakeHuman (CC0), the look is our own."""
import bpy, sys, math, os, numpy as np, mathutils as mu
HERE = os.path.dirname(os.path.abspath(__file__)); V = mu.Vector; bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
d = np.load(HERE + '/assets/body.npz'); v, f = d['v'], d['f']
def mesh(n, v, f, m):
    q = bpy.data.meshes.new(n); q.from_pydata(v.tolist(), [], [tuple(dict.fromkeys(x)) for x in f.tolist()]); q.materials.append(m); o = bpy.data.objects.new(n, q); S.collection.objects.link(o); q.polygons.foreach_set('use_smooth', [True] * len(q.polygons)); q.update(); return o
def normals(v, f):
    a = np.cross(v[f[:, 2]] - v[f[:, 0]], v[f[:, 3]] - v[f[:, 1]]); n = np.zeros_like(v)
    for k in range(4): np.add.at(n, f[:, k], a)
    return n / (np.linalg.norm(n, axis=1, keepdims=True) + 1e-9)
N = normals(v, f)
def nodes(n):
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); return m, t, t.nodes.new('ShaderNodeOutputMaterial')
def add(t, k, **p):
    x = t.nodes.new(k)
    for a, b in p.items():
        if a[0] == '_': setattr(x, a[1:], b)
        else: x.inputs[a.replace('__', ' ')].default_value = b
    return x
def skin():
    m, t, o = nodes('skin'); fr = add(t, 'ShaderNodeLayerWeight', Blend=.22); r = add(t, 'ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .25; r.color_ramp.elements[1].position = .95
    e = add(t, 'ShaderNodeEmission', Color=(.25, .68, 1, 1), Strength=2.0); tr = add(t, 'ShaderNodeBsdfTransparent'); mx = add(t, 'ShaderNodeMixShader'); L = t.links.new
    L(fr.outputs['Facing'], r.inputs[0]); L(r.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
def burn(n, c1, c2, sc, stretch, rough, bump, z0, z1):
    """solid layer that burns away: everything whose noise is under the value 'cut' is gone, the rim glows"""
    m, t, o = nodes(n); L = t.links.new; g = add(t, 'ShaderNodeNewGeometry'); mp = add(t, 'ShaderNodeMapping', Scale=stretch); L(g.outputs['Position'], mp.inputs['Vector'])
    tx = add(t, 'ShaderNodeTexNoise', Scale=sc, Detail=6); L(mp.outputs[0], tx.inputs['Vector']); cr = add(t, 'ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (*c1, 1); cr.color_ramp.elements[1].color = (*c2, 1); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .65; L(tx.outputs[0], cr.inputs[0])
    b = add(t, 'ShaderNodeBsdfPrincipled', Roughness=rough); b.inputs['Coat Weight'].default_value = .5; b.inputs['Subsurface Weight'].default_value = .15; b.inputs['Subsurface Radius'].default_value = (.02, .008, .004); L(cr.outputs[0], b.inputs['Base Color']); bp = add(t, 'ShaderNodeBump', Strength=bump, Distance=.01); L(tx.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    bn = add(t, 'ShaderNodeTexNoise', Scale=7.5, Detail=5, Roughness=.62); L(g.outputs['Position'], bn.inputs['Vector']); sx = add(t, 'ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sx.inputs[0])
    mr = add(t, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = z0; mr.inputs['From Max'].default_value = z1; mr.inputs['To Min'].default_value = -.35; mr.inputs['To Max'].default_value = .35; L(sx.outputs['Z'], mr.inputs[0]); a = add(t, 'ShaderNodeMath', _operation='ADD'); L(bn.outputs[0], a.inputs[0]); L(mr.outputs[0], a.inputs[1])
    s = add(t, 'ShaderNodeMath', _operation='SUBTRACT'); L(a.outputs[0], s.inputs[0]); cut = s.inputs[1]
    gone = add(t, 'ShaderNodeMath', _operation='LESS_THAN'); L(s.outputs[0], gone.inputs[0]); gone.inputs[1].default_value = 0
    rim = add(t, 'ShaderNodeMapRange'); rim.inputs['From Min'].default_value = 0; rim.inputs['From Max'].default_value = .055; rim.inputs['To Min'].default_value = 1; rim.inputs['To Max'].default_value = 0; L(s.outputs[0], rim.inputs[0]); pw = add(t, 'ShaderNodeMath', _operation='POWER'); L(rim.outputs[0], pw.inputs[0]); pw.inputs[1].default_value = 2
    em = add(t, 'ShaderNodeEmission', Color=(1, .28, .02, 1), Strength=16); m1 = add(t, 'ShaderNodeMixShader'); L(pw.outputs[0], m1.inputs[0]); L(b.outputs[0], m1.inputs[1]); L(em.outputs[0], m1.inputs[2])
    tr = add(t, 'ShaderNodeBsdfTransparent'); m2 = add(t, 'ShaderNodeMixShader'); L(gone.outputs[0], m2.inputs[0]); L(m1.outputs[0], m2.inputs[1]); L(tr.outputs[0], m2.inputs[2]); L(m2.outputs[0], o.inputs[0]); return m, cut
fat, CF = burn('fat', (1, .46, .03), (1, .68, .12), 26, (1, 1, 1), .32, .55, .9, 1.75); mus, CM = burn('mus', (.42, .012, .012), (.86, .07, .045), 30, (1.6, 1.6, .16), .38, .9, .9, 1.75)
core, _t, _o = nodes('core'); _e = add(_t, 'ShaderNodeBsdfPrincipled', Roughness=.5); _e.inputs['Base Color'].default_value = (.012, .022, .045, 1); _t.links.new(_e.outputs[0], _o.inputs[0])
head = np.clip((v[:, 2:] - v[:, 2].max() + .30) / .08, 0, 1); hand = np.clip((np.abs(v[:, :1]) - .30) / .08, 0, 1); thin = 1 - .7 * np.maximum(head, hand)
top = v[:, 2].max(); inner = f[(v[f][:, :, 2] < top - .235).all(1)]          # the head stays clear glass: no layers behind a face
sk = mesh('skin', v + N * .004 * thin, f, skin()); sk.shape_key_add(name='b'); KS = sk.shape_key_add(name='lean'); KS.data.foreach_set('co', (v - N * .013 * thin).ravel())
mesh('fat', v - N * .004 * thin, inner, fat); mesh('mus', v - N * .018 * thin, inner, mus); mesh('core', v - N * .034 * thin, f, core)
# shorts (always covered)
z = v[:, 2]; keep = ((z[f] > .66) & (z[f] < .985) & (np.abs(v[f][:, :, 0]) < .27)).all(1); cl, t, o = nodes('cloth'); c = add(t, 'ShaderNodeBsdfPrincipled', Roughness=.9); c.inputs['Base Color'].default_value = (.055, .065, .04, 1); t.links.new(c.outputs[0], o.inputs[0]); sh = mesh('shorts', v + N * .016, f[keep], cl); sm = sh.modifiers.new('s', 'SMOOTH'); sm.iterations = 12; sm.factor = .6
# a soldier's helmet (our own plain shape), strap round the chin
hv = v[v[:, 2] > top - .16]; hc = (hv.min(0) + hv.max(0)) / 2; a_, b_ = 48, 20; H = []; HF = []
for j in range(b_ + 1):
    for k in range(a_):
        t_ = 2 * math.pi * k / a_; fr_ = -math.cos(t_); low = 1.45 + .18 * abs(math.sin(t_)) ** 2 + .18 * max(0, -fr_); ph = low * j / b_; sx_ = 1 + .10 * max(0, 1 - abs(ph - low) / .22)
        H.append((hc[0] + math.sin(ph) * math.sin(t_) * .094 * (1 + .03 * sx_), hc[1] - .006 - math.sin(ph) * math.cos(t_) * .114 * (1 + .03 * sx_), top - .094 + math.cos(ph) * .112))
for j in range(b_):
    for k in range(a_): HF.append((j * a_ + k, j * a_ + (k + 1) % a_, (j + 1) * a_ + (k + 1) % a_, (j + 1) * a_ + k))
hm, t, o = nodes('helm'); L = t.links.new; c = add(t, 'ShaderNodeBsdfPrincipled', Roughness=.85); g = add(t, 'ShaderNodeNewGeometry'); nz = add(t, 'ShaderNodeTexNoise', Scale=22, Detail=2); L(g.outputs['Position'], nz.inputs['Vector']); r = add(t, 'ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; E_ = r.color_ramp.elements; E_[0].color = (.10, .115, .055, 1); E_[1].position = .47; E_[1].color = (.23, .21, .12, 1); q = E_.new(.58); q.color = (.065, .05, .028, 1); L(nz.outputs[0], r.inputs[0]); L(r.outputs[0], c.inputs['Base Color']); L(c.outputs[0], o.inputs[0])
he = mesh('helmet', np.array(H, np.float32), np.array(HF, np.int32), hm); he.modifiers.new('t', 'SOLIDIFY').thickness = .012; he.rotation_euler = (0, 0, 0)
for o in S.collection.objects:
    if o.type == 'MESH' and o.name not in ('back',) and not o.name.startswith(('sp', 'Ico')): q = o.modifiers.new('sub', 'SUBSURF'); q.levels = q.render_levels = 1
def light(l, e, c, sz, aim):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.color = c; L.size = sz; o = bpy.data.objects.new('l', L); S.collection.objects.link(o); o.location = l; o.rotation_euler = (V(aim) - V(l)).to_track_quat('-Z', 'Y').to_euler()
A = (0, 0, 1.35); light((-1.8, 2.3, 2.3), 110, (1, .95, .88), 1.0, A); light((2.3, 1.4, 1.5), 70, (.45, .7, 1), 1.0, A); light((-1.6, -2, 2.1), 130, (1, .55, .25), .8, A); light((1.5, -2, 1.8), 110, (.3, .6, 1), .8, A)
# soft glow behind him, sparks that rise from the burning layers
bm, t, o = nodes('back'); L = t.links.new; tc = add(t, 'ShaderNodeTexCoord'); mp = add(t, 'ShaderNodeMapping', Location=(-.5, 0, -.5), Scale=(1, 0, 1)); L(tc.outputs['Generated'], mp.inputs['Vector']); gr = add(t, 'ShaderNodeVectorMath', _operation='LENGTH'); L(mp.outputs[0], gr.inputs[0]); r = add(t, 'ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (.05, .24, .42, 1); r.color_ramp.elements[1].color = (.006, .014, .035, 1); r.color_ramp.elements[1].position = .42; L(gr.outputs['Value'], r.inputs[0]); em = add(t, 'ShaderNodeEmission', Strength=.32); L(r.outputs[0], em.inputs[0]); L(em.outputs[0], o.inputs[0])
BK = mesh('back', np.array([(-4, 0, -2.25), (4, 0, -2.25), (4, 0, 2.25), (-4, 0, 2.25)], np.float32), np.array([(0, 1, 2, 3)], np.int32), bm)
RN = np.random.RandomState(3); sm_, t, o = nodes('spark'); em = add(t, 'ShaderNodeEmission', Color=(1, .32, .04, 1), Strength=22); t.links.new(em.outputs[0], o.inputs[0]); bpy.ops.mesh.primitive_ico_sphere_add(radius=.0032, subdivisions=1, location=(0, 0, -9)); S0 = bpy.context.object.data; S0.materials.append(sm_); SP = []
ti = np.unique(inner); ti = ti[v[ti, 2] > 1.0]
for k in range(170): o = bpy.data.objects.new('sp', S0); S.collection.objects.link(o); q = RN.choice(ti); SP.append((o, v[q] + N[q] * .01, RN.rand() * 4, .8 + RN.rand(), RN.rand() * 6, N[q]))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (.012, .022, .045, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1
cd = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', cd); S.collection.objects.link(C); S.camera = C; cd.lens = 62
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
B_ = os.environ.get('VAR') == 'b'   # a second, closer shot for the hunger chapter
def pose(fr, n):
    u = fr / max(1, n - 1); a = math.radians((228 - 62 * ease(u)) if B_ else (152 + 42 * u)); r = (1.35 + .75 * ease(u)) if B_ else (2.05 - .15 * ease(u)); C.location = (math.sin(a) * r, -math.cos(a) * r, (1.62 - .1 * u) if B_ else (1.50 + .05 * u)); C.rotation_euler = (V((0, 0, (1.36 + .04 * u) if B_ else 1.42)) - C.location).to_track_quat('-Z', 'Y').to_euler()
    d_ = V((math.sin(a), -math.cos(a), 0)); BK.location = V((0, 0, 1.4)) - d_ * 2.2; BK.rotation_euler = (0, 0, a); t_ = fr / 30
    for o, b0, t0, life, h, nn in SP:
        w = ((t_ + t0) % life) / life; on = ease((u - .06) / .12); o.location = (b0[0] + nn[0] * .05 * w + .025 * math.sin(t_ * 3 + h) * w, b0[1] + nn[1] * .10 * w, b0[2] + .34 * w); k = on * (1 - w) * min(1, w * 9) * (.5 + (h % 1)); o.scale = (k, k, k)
    KS.value = ease((u - .15) / .7)
    CF.default_value = -.1 + 1.15 * ease(u / .72); CM.default_value = -.1 + .62 * ease((u - .55) / .45)
S.render.engine = 'CYCLES'; S.cycles.samples = 48; S.cycles.use_denoising = True; S.cycles.transparent_max_bounces = 12; S.cycles.max_bounces = 6; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = .5
S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95
a = sys.argv; OUT = a[1]; os.makedirs(OUT, exist_ok=True)
if len(a) > 5: todo, n = [int(x) for x in a[5].split(',')], int(a[4]); S.render.resolution_percentage = int(a[2]); S.cycles.samples = int(a[3])
else: n = int(a[3]); todo = range(int(a[2]), n, int(a[4]))
for i in todo: pose(i, n); S.render.filepath = f'{OUT}/{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
