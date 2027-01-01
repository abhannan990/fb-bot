"""Shared bits for the Ranger School 3D scenes: materials with distance fog, lights, render loop."""
import bpy, sys, math, os, numpy as np, mathutils as mu
V = mu.Vector
def start():
    bpy.ops.wm.read_factory_settings(use_empty=True); return bpy.context.scene
def nd(t, k, **p):
    x = t.nodes.new(k)
    for a, b in p.items():
        if a[0] == '_': setattr(x, a[1:], b)
        else: x.inputs[a.replace('__', ' ')].default_value = b
    return x
def ramp(t, *st):
    r = nd(t, 'ShaderNodeValToRGB'); E = r.color_ramp.elements
    while len(E) < len(st): E.new(.5)
    for e, (p, c) in zip(E, st): e.position = p; e.color = (*c, 1)
    return r
def mat(n, c1, c2, sc, stretch=(1, 1, 1), rough=.9, bump=.6, dist=.03, fog=None, k=.05, lo=.35, hi=.65, det=7):
    """noise coloured surface; fog = colour the distance fades to"""
    m = bpy.data.materials.new(n); m.use_nodes = True; t = m.node_tree; L = t.links.new; b = t.nodes['Principled BSDF']; o = t.nodes['Material Output']; g = nd(t, 'ShaderNodeNewGeometry'); mp = nd(t, 'ShaderNodeMapping', Scale=stretch); L(g.outputs['Position'], mp.inputs[0]); z = nd(t, 'ShaderNodeTexNoise', Scale=sc, Detail=det, Roughness=.62); L(mp.outputs[0], z.inputs['Vector']); r = ramp(t, (lo, c1), (hi, c2)); L(z.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; bp = nd(t, 'ShaderNodeBump', Strength=bump, Distance=dist); L(z.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    if fog: fogged(t, b, o, fog, k)
    return m
def fogged(t, b, o, fog, k):
    L = t.links.new; c = nd(t, 'ShaderNodeCameraData'); e = nd(t, 'ShaderNodeMath', _operation='MULTIPLY'); L(c.outputs['View Distance'], e.inputs[0]); e.inputs[1].default_value = -k; x = nd(t, 'ShaderNodeMath', _operation='EXPONENT'); L(e.outputs[0], x.inputs[0]); em = nd(t, 'ShaderNodeEmission', Color=(*fog, 1)); mx = nd(t, 'ShaderNodeMixShader'); L(x.outputs[0], mx.inputs[0]); L(em.outputs[0], mx.inputs[1]); L(b.outputs[0], mx.inputs[2]); L(mx.outputs[0], o.inputs[0])
def mesh(S, n, v, f, m, smooth=True):
    q = bpy.data.meshes.new(n); q.from_pydata([tuple(x) for x in v], [], f); q.materials.append(m); o = bpy.data.objects.new(n, q); S.collection.objects.link(o)
    if smooth: q.polygons.foreach_set('use_smooth', [True] * len(q.polygons))
    return o
def tube(P, R, n=14):
    """tube through the points P with radii R, a little irregular"""
    v, f = [], []
    for i, (p, r) in enumerate(zip(P, R)):
        d = (V(P[min(i + 1, len(P) - 1)]) - V(P[max(i - 1, 0)])).normalized(); a = d.orthogonal().normalized(); b = d.cross(a)
        for k in range(n): q = 2 * math.pi * k / n; v.append(V(p) + (a * math.cos(q) + b * math.sin(q)) * r * (1 + .06 * math.sin(3 * q + i * .7)))
    for i in range(len(P) - 1):
        for k in range(n): f.append((i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k))
    return v, f
def light(S, kind, l, aim, e, c, size=1):
    L = bpy.data.lights.new('l', kind); L.energy = e; L.color = c
    if kind == 'AREA': L.size = size
    if kind == 'SUN': L.angle = .02
    if kind == 'SPOT': L.spot_size = size; L.spot_blend = .7
    o = bpy.data.objects.new('l', L); S.collection.objects.link(o); o.location = l; o.rotation_euler = (V(aim) - V(l)).to_track_quat('-Z', 'Y').to_euler(); return o
def cam(S, lens):
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); S.collection.objects.link(o); S.camera = o; c.lens = lens; return o
def look(C, p, a, roll=0): C.location = p; C.rotation_euler = ((V(a) - V(p)).to_track_quat('-Z', 'Y') @ mu.Quaternion((0, 0, 1), roll)).to_euler()
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def run(S, pose, spp=48, exp=0, lookn='AgX - Medium High Contrast'):
    S.render.engine = 'CYCLES'; S.cycles.samples = spp; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.cycles.transparent_max_bounces = 24; S.view_settings.view_transform = 'AgX'; S.view_settings.look = lookn; S.view_settings.exposure = exp
    S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95; a = sys.argv; OUT = a[1]; os.makedirs(OUT, exist_ok=True)
    if len(a) > 5: todo, n = [int(x) for x in a[5].split(',')], int(a[4]); S.render.resolution_percentage = int(a[2]); S.cycles.samples = int(a[3])
    else: n = int(a[3]); todo = range(int(a[2]), n, int(a[4]))
    for i in todo: pose(i, n); S.render.filepath = f'{OUT}/{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
