"""3D shot: what you see on the log walk. A narrow log, thirty five feet of air, black water. OUT PART FRAMES N  or  OUT pc spp frames f,f"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from r3d import *
S = start(); R = np.random.RandomState(5); HZ = (.55, .70, .86); H_ = 10.7
wood = mat('wood', (.05, .028, .014), (.34, .21, .11), 5, (5, .35, 5), .8, .9, .03); pole = mat('pole', (.04, .026, .016), (.17, .11, .07), 6, (4, 4, .3), .85, .8, .03, HZ, .004); earth = mat('earth', (.05, .06, .02), (.22, .20, .09), .6, fog=HZ, k=.0016); tree = mat('tree', (.008, .03, .008), (.06, .13, .03), .9, fog=HZ, k=.0016, bump=1, dist=.5); rope = mat('rope', (.25, .19, .10), (.55, .44, .27), 40, (1, 1, 6))
L_ = 22
v, f = tube([(0, y, 0) for y in np.linspace(-3, L_, 60)], [.155 + .008 * math.sin(y * 2.1) for y in np.linspace(-3, L_, 60)], 28); mesh(S, 'log', v, f, wood)
for y in (L_, L_ + .0, 8.5):
    for s in (-1, 1): a, b = tube([(s * .36, y, z) for z in np.linspace(-H_ - 1, 2.6 if y > 20 else -.16, 8)], [.17] * 8, 16); mesh(S, 'p', a, b, pole)
    a, b = tube([(-.9, y, -.34), (.9, y, -.34)], [.13, .13], 12); mesh(S, 'x', a, b, pole)
# three small steps in the middle of the log
for i, (y, h) in enumerate(((7.7, .2), (8.1, .4), (8.5, .6), (8.9, .4), (9.3, .2))):
    v = [(a * .27, y + b * .2, .12 + d * h) for a in (-1, 1) for b in (-1, 1) for d in (0, 1)]; o = mesh(S, 'st', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], wood, False); q = o.modifiers.new('b', 'BEVEL'); q.width = .015
# ladder and platform at the far end
v = [(a * 1.3, L_ + .2 + b, .1 + d * .12) for a in (-1, 1) for b in (0, 2.4) for d in (0, 1)]; mesh(S, 'pl', v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)], wood, False)
# water
m = bpy.data.materials.new('water'); m.use_nodes = True; t = m.node_tree; K = t.links.new; b = t.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.010, .035, .038, 1); b.inputs['Roughness'].default_value = .06; b.inputs['IOR'].default_value = 1.33
g = nd(t, 'ShaderNodeNewGeometry'); mp = nd(t, 'ShaderNodeMapping', Scale=(1, .55, 1)); K(g.outputs['Position'], mp.inputs[0]); hs = []
for sc, k in ((.55, .6), (2.6, .3), (9, .1)): z = nd(t, 'ShaderNodeTexNoise', _noise_dimensions='4D', Scale=sc, Detail=3); K(mp.outputs[0], z.inputs['Vector']); q = nd(t, 'ShaderNodeMath', _operation='MULTIPLY'); K(z.outputs[0], q.inputs[0]); q.inputs[1].default_value = k; hs.append((z, q, sc))
a = nd(t, 'ShaderNodeMath', _operation='ADD'); K(hs[0][1].outputs[0], a.inputs[0]); K(hs[1][1].outputs[0], a.inputs[1]); c = nd(t, 'ShaderNodeMath', _operation='ADD'); K(a.outputs[0], c.inputs[0]); K(hs[2][1].outputs[0], c.inputs[1]); bp = nd(t, 'ShaderNodeBump', Strength=.55, Distance=.5); K(c.outputs[0], bp.inputs['Height']); K(bp.outputs[0], b.inputs['Normal'])
mesh(S, 'w', [(-90, -60, -H_), (90, -60, -H_), (90, 100, -H_), (-90, 100, -H_)], [(0, 1, 2, 3)], m, False)
# far bank with trees
n = 90; X = np.linspace(-90, 90, n); mesh(S, 'bank', [(x, y, -H_ - .6 + (y - 62 - 5 * math.sin(x * .07)) * .16 + .3 * math.sin(x * .9 + y)) for y in np.linspace(56, 120, 30) for x in X], [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(29) for i in range(n - 1)], earth)
bm = []
for k in range(4):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=5, radius=1); o = bpy.context.object; d = o.data; co = np.zeros(len(d.vertices) * 3, np.float32); d.vertices.foreach_get('co', co); co = co.reshape(-1, 3); nz = np.array([mu.noise.fractal(V(c) * 1.9 + V((k * 7, 0, 0)), .8, 2, 5) for c in co]); nz2 = np.array([mu.noise.noise(V(c) * 9 + V((k * 3, 0, 0))) for c in co]); co *= (1 + .38 * nz + .13 * nz2)[:, None]; d.vertices.foreach_set('co', co.ravel()); d.materials.append(tree); bm.append(d); bpy.data.objects.remove(o)
for i in range(150): x = R.uniform(-85, 85); y = R.uniform(68, 100) + 5 * math.sin(x * .07); h = R.uniform(4, 8.5); o = bpy.data.objects.new('t', bm[i % 4]); S.collection.objects.link(o); o.location = (x, y, -H_ + (y - 64) * .16 + h * .75); o.scale = (h * .48, h * .48, h); o.rotation_euler = (0, 0, R.uniform(0, 6))
# marker buoys give the height a scale
for x, y in ((-5, 9), (4.6, 15), (-3.6, 24), (7, 31)): bpy.ops.mesh.primitive_uv_sphere_add(radius=.32, location=(x, y, -H_ + .12)); o = bpy.context.object; o.data.materials.append(mat('b', (.9, .13, .01), (1, .2, .02), 5, bump=0, rough=.35)); bpy.ops.object.shade_smooth()
light(S, 'SUN', (-14, 4, 20), (0, 10, -3), 4.2, (1, .93, .8))
W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; t = W.node_tree; K = t.links.new; g = nd(t, 'ShaderNodeTexCoord'); sx = nd(t, 'ShaderNodeSeparateXYZ'); K(g.outputs['Generated'], sx.inputs[0]); r = ramp(t, (0, HZ), (.09, (.42, .62, .86)), (.6, (.09, .26, .62))); K(sx.outputs['Z'], r.inputs[0]); mp = nd(t, 'ShaderNodeMapping', Scale=(1.4, 1.4, 5)); K(g.outputs['Generated'], mp.inputs[0]); z = nd(t, 'ShaderNodeTexNoise', Scale=2.2, Detail=8, Roughness=.6); K(mp.outputs[0], z.inputs['Vector']); cr = ramp(t, (.50, (0, 0, 0)), (.72, (1, 1, 1))); K(z.outputs[0], cr.inputs[0]); mx = nd(t, 'ShaderNodeMixRGB'); K(cr.outputs[0], mx.inputs[0]); K(r.outputs[0], mx.inputs[1]); mx.inputs[2].default_value = (.95, .95, .97, 1); K(mx.outputs[0], t.nodes['Background'].inputs[0]); t.nodes['Background'].inputs[1].default_value = .9
C = cam(S, 21); C.data.dof.use_dof = False
def pose(i, n):
    u = i / max(1, n - 1); s = i / 30
    for z, q, sc in hs: z.inputs['W'].default_value = s * (.35 + .12 * sc ** .5)
    y = -1.2 + 5.2 * u; sway = .10 * math.sin(s * 2.3) + .05 * math.sin(s * 5.1); dn = ease((u - .15) / .5) * (1 - .35 * ease((u - .75) / .25)); z = 1.62 + .03 * abs(math.sin(s * 4.2)); a = V((.1, y + 9, .2)).lerp(V((-.55 + sway, y + 2.0, -1.6)), dn); look(C, (sway * .8, y, z), a, .09 * math.sin(s * 2.3 + .4))
run(S, pose, 26, .25)
