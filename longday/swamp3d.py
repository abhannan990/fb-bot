"""3D shot: a cut through a flooded swamp. The cold water climbs from a soldier's waist to the neck while the heat leaves the body. Uses the glass soldier of body3d.py. OUT PART FRAMES N  or  OUT pc spp frames f,f"""
import os, sys; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
src = open(HERE + '/body3d.py').read().split('A = (0, 0, 1.35); light(')[0].replace('__file__', repr(HERE + '/body3d.py')); exec(src)
from r3d import nd, ramp, tube, ease, look, run, cam, mat
import r3d
for n_ in ('fat', 'mus'): S.collection.objects.unlink(bpy.data.objects[n_])
cm_ = bpy.data.objects['core'].data; import bmesh; b_m = bmesh.new(); b_m.from_mesh(cm_); bmesh.ops.delete(b_m, geom=[q for q in b_m.faces if any(abs(w.co.x) > .335 or (abs(w.co.x) > .235 and w.co.z < 1.08) for w in q.verts)], context='FACES'); b_m.to_mesh(cm_); b_m.free()
for n_ in ('skin', 'core', 'shorts', 'helmet'): bpy.data.objects[n_].rotation_euler = (0, 0, math.pi)      # seen from behind
# the core shows heat: orange inside, blue from the outside in and from the bottom up
m = bpy.data.materials['core']; t = m.node_tree; L = t.links.new; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); g = nd(t, 'ShaderNodeNewGeometry'); sx = nd(t, 'ShaderNodeSeparateXYZ'); L(g.outputs['Position'], sx.inputs[0]); z = nd(t, 'ShaderNodeTexNoise', Scale=5, Detail=4); L(g.outputs['Position'], z.inputs['Vector'])
mr = nd(t, 'ShaderNodeMapRange'); mr.inputs['From Min'].default_value = .6; mr.inputs['From Max'].default_value = 1.75; L(sx.outputs['Z'], mr.inputs[0]); a = nd(t, 'ShaderNodeMath', _operation='MULTIPLY_ADD'); L(z.outputs[0], a.inputs[0]); a.inputs[1].default_value = .55; L(mr.outputs[0], a.inputs[2]); h = nd(t, 'ShaderNodeMath', _operation='ADD'); L(a.outputs[0], h.inputs[0]); HEAT = h.inputs[1]
r = ramp(t, (.0, (.01, .06, .30)), (.35, (.02, .28, .9)), (.55, (.45, .10, .30)), (.72, (1, .10, .005)), (1, (1, .32, .02))); L(h.outputs[0], r.inputs[0]); e = nd(t, 'ShaderNodeEmission', Strength=1.15); L(r.outputs[0], e.inputs[0]); lw = nd(t, 'ShaderNodeLayerWeight', Blend=.45); mx = nd(t, 'ShaderNodeMixShader'); L(lw.outputs['Facing'], mx.inputs[0]); e2 = nd(t, 'ShaderNodeEmission', Strength=.16); L(r.outputs[0], e2.inputs[0]); L(e.outputs[0], mx.inputs[1]); L(e2.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
A = (0, 0, 1.35); light((-1.9, -2.4, 3.0), 60, (.7, .85, 1), 1.2, A); light((2.4, -2.2, 2.4), 60, (.6, .8, 1), 1, A)
# swamp behind him: cypress trunks with wide feet, mist
FOG = (.05, .11, .13); bark = mat('cy', (.012, .014, .012), (.09, .10, .085), 5, (1, 1, .2), .9, 1, .05, FOG, .16); R = np.random.RandomState(4); v_, f_ = [], []
for i in range(34):
    x = R.uniform(-7, 7); y = R.uniform(1.6, 9)
    if abs(x) < .55 and y < 4: continue
    r_ = R.uniform(.10, .26); P = [(x + .04 * math.sin(q * 2 + i), y, q) for q in np.linspace(-.3, 6, 16)]; a_, b_ = tube(P, [r_ * (1 + 1.5 * math.exp(-max(0, p[2]) * 1.6)) for p in P], 18); k = len(v_); v_ += a_; f_ += [tuple(j + k for j in q) for q in b_]
r3d.mesh(S, 'cypress', v_, f_, bark); mud = mat('mud', (.01, .012, .008), (.05, .045, .025), 4, fog=FOG, k=.16); n_ = 60; r3d.mesh(S, 'mud', [(x, y, .05 * math.sin(x * 3 + y * 2)) for y in np.linspace(-1, 10, n_) for x in np.linspace(-8, 8, n_)], [(j * n_ + i, j * n_ + i + 1, (j + 1) * n_ + i + 1, (j + 1) * n_ + i) for j in range(n_ - 1) for i in range(n_ - 1)], mud)
# water: a wavy top and a clear front like the glass of an aquarium
def water(front):
    m = bpy.data.materials.new('w'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); L = t.links.new; o = t.nodes.new('ShaderNodeOutputMaterial'); mx = nd(t, 'ShaderNodeMixShader'); tr = nd(t, 'ShaderNodeBsdfTransparent', Color=(.30, .66, .72, 1) if front else (.55, .8, .82, 1))
    if front: e = nd(t, 'ShaderNodeEmission', Color=(.01, .10, .13, 1), Strength=.9); mx.inputs[0].default_value = .30
    else: e = nd(t, 'ShaderNodeBsdfGlossy', Color=(.75, .9, .95, 1), Roughness=.08); lw = nd(t, 'ShaderNodeFresnel', IOR=1.5); L(lw.outputs[0], mx.inputs[0])
    L(tr.outputs[0], mx.inputs[1]); L(e.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0]); return m
NX, NY = 260, 90; X = np.linspace(-4.5, 4.5, NX); Y = np.linspace(-.55, 8, NY); XX, YY = np.meshgrid(X, Y)
WT = r3d.mesh(S, 'top', [(x, y, 0) for y in Y for x in X], [(j * NX + i, j * NX + i + 1, (j + 1) * NX + i + 1, (j + 1) * NX + i) for j in range(NY - 1) for i in range(NX - 1)], water(False)); WF = r3d.mesh(S, 'front', [(x, Y[0], 0) for x in X] + [(x, Y[0], -1) for x in X], [(i, i + 1, NX + i + 1, NX + i) for i in range(NX - 1)], water(True), False)
lm = bpy.data.materials.new('ln'); lm.use_nodes = True; lm.node_tree.nodes['Principled BSDF'].inputs['Emission Color'].default_value = (.6, .95, 1, 1); lm.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 1.6; WL = r3d.mesh(S, 'line', [(x, Y[0] - .004, 0) for x in X] + [(x, Y[0] - .004, -1) for x in X], [(i, i + 1, NX + i + 1, NX + i) for i in range(NX - 1)], lm, False)
# rain
rm = bpy.data.materials.new('rain'); rm.use_nodes = True; rb = rm.node_tree.nodes['Principled BSDF']; rb.inputs['Emission Color'].default_value = (.6, .8, .95, 1); rb.inputs['Emission Strength'].default_value = .55; rb.inputs['Alpha'].default_value = .5; rv, rf = tube([(0, 0, 0), (.012, 0, .17)], [.0016, .0016], 4); q = bpy.data.meshes.new('r'); q.from_pydata([tuple(x) for x in rv], [], rf); q.materials.append(rm); RA = []
for i in range(420): o = bpy.data.objects.new('r', q); S.collection.objects.link(o); RA.append((o, R.uniform(-2.6, 2.6), R.uniform(-.5, 3.5), R.rand(), R.uniform(1.6, 2.3)))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (*FOG, 1); W.node_tree.nodes['Background'].inputs[1].default_value = 1
S.view_settings.exposure = 0; C = cam(S, 50)
def waves(x, y, s): return .016 * np.sin(x * 4.1 + s * 2.2 + y) + .010 * np.sin(x * 9.3 - s * 3.1 + y * 5) + .008 * np.sin(y * 7 + s * 2.7) + .004 * np.sin(x * 23 + s * 5 + y * 11)
def pose(i, n):
    u = i / max(1, n - 1); s = i / 30; lv = 1.02 + .44 * ease((u - .08) / .75); z = lv + waves(XX, YY, s); WT.data.vertices.foreach_set('co', np.stack([XX, YY, z], -1).astype(np.float32).ravel()); WT.data.update(); e = z[0]
    for o, b, k in ((WF, np.zeros(NX) - .2, 0), (WL, e - .0045, .004)): o.data.vertices.foreach_set('co', np.concatenate([np.stack([X, np.full(NX, Y[0] - k), e], -1), np.stack([X, np.full(NX, Y[0] - k), b], -1)]).astype(np.float32).ravel()); o.data.update()
    HEAT.default_value = .55 - 1.15 * ease((u - .15) / .85)
    for o, x, y, p, sp in RA: q = (p + s * sp) % 1; o.location = (x, y, lv + .02 + 1.9 * (1 - q))
    look(C, (-.30 + .45 * u, -3.0 + .35 * ease(u), 1.60), (0, 0, 1.24 + .05 * u))
run(S, pose, 26, .25)
