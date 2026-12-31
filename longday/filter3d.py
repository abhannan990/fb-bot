"""3D shot: a gas mask filter cut in half. Tear gas (yellow-green grains) hits the folded paper filter and stops; clean air (pale blue) goes on through the charcoal.
python3 longday/filter3d.py OUTDIR [f0 f1 step] [scale%] ; 90 frames, 30 fps, 1920x1080. Our own model (generic round filter, not a copy of one brand)."""
import bpy, sys, math, os, random, mathutils as mu
OUT = sys.argv[1]; F0, F1, ST = [int(x) for x in sys.argv[2:5]] if len(sys.argv) > 4 else (0, 90, 1); PC = int(sys.argv[5]) if len(sys.argv) > 5 else 100
bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; R = random.Random(4); V = mu.Vector
def mat(n, c, r=.5, me=0, e=0, tr=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = me; b.inputs['Transmission Weight'].default_value = tr
    if e: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = e
    return m
def mesh(n, v, f, m, sm=True):
    d = bpy.data.meshes.new(n); d.from_pydata(v, [], f); d.materials.append(m); o = bpy.data.objects.new(n, d); S.collection.objects.link(o)
    if sm:
        for p in d.polygons: p.use_smooth = True
    return o
# axis = X (gas comes from +x), the half facing the camera (-y) is cut away: keep angles 180 deg at the back
def half(n, prof, m, a0=0, a1=180, seg=72, cap=True):
    """revolve a closed (x, r) profile round the X axis over the back half; caps show the cut"""
    v, f, k = [], [], len(prof)
    for j in range(seg + 1):
        a = math.radians(a0 + (a1 - a0) * j / seg); v += [(x, math.sin(a) * r, math.cos(a) * r) for x, r in prof]
    for j in range(seg):
        for i in range(k): f.append((j * k + i, j * k + (i + 1) % k, (j + 1) * k + (i + 1) % k, (j + 1) * k + i))
    o = mesh(n, v, f, m); 
    if cap: mesh(n + 'c', [v[i] for i in range(k)], [tuple(range(k))], CUT, False); mesh(n + 'd', [v[seg * k + i] for i in range(k)], [tuple(range(k))], CUT, False)
    return o
rub = mat('shell', (.10, .125, .07), .42); CUT = mat('cut', (.95, .42, .03), .5); paper = mat('paper', (.86, .82, .70), .8); coal = mat('coal', (.012, .012, .014), .35); steel = mat('mesh', (.45, .46, .46), .3, 1)
half('shell', [(-1.0, .55), (-1.0, 1.72), (-.9, 1.82), (1.0, 1.82), (1.12, 1.72), (1.12, 1.5), (1.0, 1.5), (.98, 1.64), (-.84, 1.64), (-.84, .55)], rub)
half('neck', [(-1.55, .42), (-1.55, .58), (-.84, .58), (-.84, .42)], rub)
for i in range(7): half(f'rib{i}', [(-.7 + i * .24, 1.81), (-.7 + i * .24, 1.88), (-.62 + i * .24, 1.88), (-.62 + i * .24, 1.81)], rub, cap=False)
# front grille
for r in (.35, .72, 1.09, 1.44): half(f'g{r}', [(1.02, r), (1.02, r + .07), (1.1, r + .07), (1.1, r)], rub)
# folded paper: zigzag plate, half disc
zz, n = [], 44; v, f = [], []
for i in range(n + 1):
    z = -1.6 + 3.2 * i / n; x = .72 if i % 2 else .26; d = math.sqrt(max(0, 1.62 ** 2 - z * z)); v += [(x, 0, z), (x, d, z)]
for i in range(n): f.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
p = mesh('pleat', v, f, paper, False); p.modifiers.new('s', 'SOLIDIFY').thickness = .022
half('sieve', [(.12, 0), (.12, 1.63), (.15, 1.63), (.15, 0)], steel); half('sieve2', [(-.72, 0), (-.72, 1.63), (-.69, 1.63), (-.69, 0)], steel)
# charcoal grains (instances)
def ico(n, r, m, sub=1):
    bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=sub, location=(0, 0, -90)); o = bpy.context.object; o.data.materials.append(m); o.name = n; return o
g = ico('grain', .058, coal, 1)
for q in range(3400):
    r = 1.6 * math.sqrt(R.random()); a = math.radians(180 * R.random()); y = math.sin(a) * r; y = y if R.random() > .3 else R.random() * .06
    o = bpy.data.objects.new('c', g.data); o.location = (-.64 + .7 * R.random(), y, math.cos(a) * r); o.rotation_euler = [R.random() * 6 for _ in 'xyz']; k = .7 + .7 * R.random(); o.scale = (k, k * .8, k); S.collection.objects.link(o)
gas, air = mat('gas', (.62, .80, .08), .4, 0, 1.6), mat('air', (.35, .78, 1), .3, 0, 3.2); gm, am = ico('gm', .042, gas, 2), ico('am', .026, air, 2); G, A = [], []
for i in range(330):
    r = 1.42 * math.sqrt(R.random()); a = math.radians(180 * R.random()); o = bpy.data.objects.new('g', gm.data); k = .55 + .9 * R.random(); o.scale = (k,) * 3; S.collection.objects.link(o); G.append((o, max(.03, math.sin(a) * r) * .8, math.cos(a) * r, R.uniform(-2.6, 1), .9 + .5 * R.random(), R.random() * 6))
for i in range(130): o = bpy.data.objects.new('a', am.data); S.collection.objects.link(o); A.append((o, R.random() ** 2 * .9, R.uniform(-1.4, 1.4), R.random(), .32 + .16 * R.random(), R.random() * 6))
def pose(f):
    t = f / 30
    for o, y, z, t0, sp, h in G:
        x = 4.6 - (t - t0) * sp * 1.7; i = (z + 1.6) / 3.2 * n; stop = .3 + .42 * abs(((i + 1) % 2) - 1); 
        if x < stop + .05: x = stop + .05; o.location = (x, y, z)              # stuck in a fold
        else: w = min(1, (x - stop) / 1.2); o.location = (x, y + .12 * w * math.sin(t * 2.4 + h), z + .16 * w * math.sin(t * 1.9 + h * 2))
    for o, y, z, u0, sp, h in A:
        u = (u0 + t * sp) % 1; x = .2 - 3.6 * u; q = min(1, max(0, (-.55 - x) / .6)); o.location = (x, y * (1 - .7 * q) + .02, z * (1 - .75 * q) + .05 * math.sin(t * 3 + h)); s = min(1, u * 8, (1 - u) * 6); o.scale = (s * (1 + 1.6 * q), s, s)
def light(l, e, c, sz, aim=(0, 0, 0)):
    L = bpy.data.lights.new('l', 'AREA'); L.energy = e; L.color = c; L.size = sz; o = bpy.data.objects.new('l', L); S.collection.objects.link(o); o.location = l; o.rotation_euler = (V(aim) - V(l)).to_track_quat('-Z', 'Y').to_euler()
light((-3, -5, 5), 620, (1, .93, .82), 2.5); light((5, 1.5, 3.5), 700, (.8, .95, .5), 1.6); light((-5, 3, 1), 420, (.45, .7, 1), 2); light((1, -6, -2.5), 120, (1, 1, 1), 3)
w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.085, .11, .055, 1); S.world = w
c = bpy.data.cameras.new('c'); c.lens = 46; co = bpy.data.objects.new('c', c); S.collection.objects.link(co); S.camera = co
S.render.engine = 'CYCLES'; S.cycles.samples = 26; S.cycles.use_denoising = True; S.cycles.max_bounces = 5; S.render.resolution_x, S.render.resolution_y, S.render.resolution_percentage = 1920, 1080, PC; S.view_settings.view_transform = 'AgX'; S.view_settings.look = 'AgX - Punchy'; S.view_settings.exposure = .35; S.render.image_settings.file_format = 'JPEG'; S.render.image_settings.quality = 95; S.render.use_persistent_data = True
for f in range(F0, F1, ST):
    p = f'{OUT}/{f:04d}.jpg'
    if os.path.exists(p): continue
    pose(f); u = f / 90; u = u * u * (3 - 2 * u); a = math.radians(-14 + 26 * u); d = 8.4 - 1.5 * u; co.location = (.25 + d * math.sin(a), -d * math.cos(a), 1.35 - .5 * u); co.rotation_euler = (V((.35 - .2 * u, 0, -.02)) - co.location).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = p; bpy.ops.render.render(write_still=True)
