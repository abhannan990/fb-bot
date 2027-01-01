"""3D shot: the Ranger tab, a small arc of black cloth with six sewn gold letters, falls on a wooden table and the light finds it. python3 longday/tab3d.py OUT PART FRAMES N  or  OUT pc spp frames f,f,f"""
import bpy, sys, math, os, mathutils as mu
V = mu.Vector; HERE = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene
def nm(n): m = bpy.data.materials.new(n); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']
def thread(n, c, sc, rough, sheen, bump, ang=0):
    m, t, b = nm(n); L = t.links.new; tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value = (0, 0, ang); L(tc.outputs['Object'], mp.inputs[0]); w = t.nodes.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value = sc; w.inputs['Distortion'].default_value = 1.2; w.inputs['Detail'].default_value = 2; L(mp.outputs[0], w.inputs[0])
    r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color = (*[x * .45 for x in c], 1); r.color_ramp.elements[1].color = (*c, 1); L(w.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough; b.inputs['Sheen Weight'].default_value = sheen; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump; bp.inputs['Distance'].default_value = .006; L(w.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
black, gold = thread('black', (.012, .012, .014), 75, .9, .06, .7, .78), thread('gold', (1, .50, .03), 60, .42, .3, .9, .2)
RAD, W_, H_ = 4.4, 2.05, .80          # arc radius, half length, height
def arc(r0, r1, a, z0, z1, m, n=90):
    v, f = [], []
    for i in range(n + 1):
        q = -a + 2 * a * i / n
        for r in (r0, r1):
            for z in (z0, z1): v.append((math.sin(q) * r, math.cos(q) * r - RAD, z))
    for i in range(n):
        b = i * 4; c = b + 4; f += [(b + 1, b + 3, c + 3, c + 1), (b, c, c + 2, b + 2), (b, b + 1, c + 1, c), (b + 2, c + 2, c + 3, b + 3)]
    f += [(0, 2, 3, 1), (n * 4, n * 4 + 1, n * 4 + 3, n * 4 + 2)]; d = bpy.data.meshes.new('a'); d.from_pydata(v, [], f); d.materials.append(m); o = bpy.data.objects.new('a', d); S.collection.objects.link(o); q = o.modifiers.new('b', 'BEVEL'); q.width = .025; q.segments = 3; return o
R_ = bpy.data.objects.new('root', None); S.collection.objects.link(R_); A_ = W_ / RAD; P = [arc(RAD - H_ / 2, RAD + H_ / 2, A_, 0, .07, black)]
e = .085; P += [arc(RAD + H_ / 2 - e, RAD + H_ / 2 + .01, A_, .02, .125, gold), arc(RAD - H_ / 2 - .01, RAD - H_ / 2 + e, A_, .02, .125, gold)]
for s in (-1, 1):
    o = arc(RAD - H_ / 2 - .01, RAD + H_ / 2 + .01, e / 2 / RAD, .02, .125, gold, 4); o.rotation_euler = (0, 0, 0); q = s * (A_ - e / 2 / RAD); M = mu.Matrix.Translation((0, -RAD, 0)) @ mu.Matrix.Rotation(-q, 4, 'Z') @ mu.Matrix.Translation((0, RAD, 0)); o.matrix_world = M; P.append(o)
font = bpy.data.fonts.load(HERE + '/../assets/fonts/Inter-Black.ttf') if os.path.exists(HERE + '/../assets/fonts/Inter-Black.ttf') else bpy.data.fonts.load(HERE + '/assets/Inter-Black.ttf')
wd = [.62, .68, .68, .69, .57, .62]; x = -sum(wd) / 2
for c, w in zip('RANGER', wd):
    t = bpy.data.curves.new(c, 'FONT'); t.body = c; t.font = font; t.size = .74; t.align_x = 'CENTER'; t.extrude = .012; t.bevel_depth = .016; t.bevel_resolution = 3; t.materials.append(gold); o = bpy.data.objects.new(c, t); S.collection.objects.link(o); q = (x + w / 2) * .94 / RAD; x += w
    o.matrix_world = mu.Matrix.Translation((math.sin(q) * RAD, math.cos(q) * RAD - RAD, .078)) @ mu.Matrix.Rotation(-q, 4, 'Z') @ mu.Matrix.Translation((0, -.27, 0)); P.append(o)
for o in P: m = o.matrix_world.copy(); o.parent = R_; o.matrix_world = m
# an old table
m, t, b = nm('wood'); L = t.links.new; tc = t.nodes.new('ShaderNodeTexCoord'); mp = t.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.35, 4.5, 1); L(tc.outputs['Object'], mp.inputs[0]); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 1.6; nz.inputs['Detail'].default_value = 9; nz.inputs['Distortion'].default_value = .8; L(mp.outputs[0], nz.inputs[0]); r = t.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .3; r.color_ramp.elements[1].position = .72; r.color_ramp.elements[0].color = (.035, .016, .007, 1); r.color_ramp.elements[1].color = (.25, .115, .045, 1); L(nz.outputs[0], r.inputs[0]); L(r.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .5; bp = t.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .03; L(nz.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
for k in range(-6, 7): bpy.ops.mesh.primitive_cube_add(size=1, location=(0, k * 1.5 + .4, -.16)); o = bpy.context.object; o.scale = (30, 1.485, .3); o.data.materials.append(m); o.modifiers.new('b', 'BEVEL').width = .01
def light(l, e, c, sz):
    q = bpy.data.lights.new('l', 'AREA'); q.energy = e; q.color = c; q.size = sz; o = bpy.data.objects.new('l', q); S.collection.objects.link(o); o.location = l; o.rotation_euler = (-V(l)).to_track_quat('-Z', 'Y').to_euler(); return o
key = light((-4, 3.5, 3.2), 520, (1, .86, .66), .7); light((5, 2, 2.2), 260, (.5, .72, 1), 1.5); light((0, -5, 4), 120, (1, .95, .9), 3)
w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.05, .06, .08, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .5
cd = bpy.data.cameras.new('c'); C = bpy.data.objects.new('c', cd); S.collection.objects.link(C); S.camera = C; cd.lens = 36; cd.dof.use_dof = True; cd.dof.focus_object = R_; cd.dof.aperture_fstop = 1.1
def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)
def pose(fr, n):
    t = fr / 30; T = .42; h = max(0, 2.6 * (1 - (t / T) ** 2)) if t < T else .22 * math.exp(-(t - T) * 9) * abs(math.sin((t - T) * 13)); w = max(0, 1 - t / T) if t < T else .10 * math.exp(-(t - T) * 8) * math.sin((t - T) * 22)
    R_.location = (0, 0, h); R_.rotation_euler = (w * 1.3, w * .7, math.radians(-7) + w * .9); u = fr / max(1, n - 1); C.location = (-.5 + .8 * u, -3.5 + .30 * ease(u), 3.35 - .75 * ease(u)); C.rotation_euler = (V((0, -.06, .05)) - C.location).to_track_quat('-Z', 'Y').to_euler(); key.location.x = -4.6 + 3.4 * u; key.rotation_euler = (-key.location).to_track_quat('-Z', 'Y').to_euler()
S.render.engine = 'CYCLES'; S.cycles.samples = 64; S.cycles.use_denoising = True; S.render.use_motion_blur = True; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Medium High Contrast'; S.view_settings.exposure = -.25
S.render.resolution_x, S.render.resolution_y = 1920, 1080; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95; a = sys.argv; OUT = a[1]; os.makedirs(OUT, exist_ok=True)
if len(a) > 5: todo, n = [int(x) for x in a[5].split(',')], int(a[4]); S.render.resolution_percentage = int(a[2]); S.cycles.samples = int(a[3])
else: n = int(a[3]); todo = range(int(a[2]), n, int(a[4]))
for i in todo:
    for k in (i - 1, i, i + 1):
        pose(max(0, k) if k >= 0 else 0, n); [o.keyframe_insert(p, frame=i + (k - i)) for o in (R_, C, key) for p in ('location', 'rotation_euler')]
    S.frame_set(i); S.render.filepath = f'{OUT}/{i:04d}.jpg'; bpy.ops.render.render(write_still=True)
