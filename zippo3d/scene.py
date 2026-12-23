"""Black-studio Sherman flame tank for the Iwo Jima real-footage Short (23 Dec 2026). Blender Cycles via pip bpy 5.3.
Shot 'swap': the 75 mm barrel slides out of the mantlet and the flame gun (cyan glow) slides in.
Shot 'xray': the hull turns to ghost glass, amber fuel tanks + feed pipe + flame gun glow inside.
python zippo3d/scene.py -- shot=swap fs=1 fe=96 o=/tmp/f_ [w=1080 h=1920 s=32]   (frames 1-based within the shot)"""
import bpy, sys, math, mathutils, bmesh
V = mathutils.Vector
A = dict(x.split('=', 1) for x in sys.argv[sys.argv.index('--') + 1:])
SHOT = A.get('shot', 'swap'); FS, FE = int(A.get('fs', '1')), int(A.get('fe', '96')); OUT = A.get('o', '/tmp/f_')
W, H, S = int(A.get('w', '1080')), int(A.get('h', '1920')), int(A.get('s', '32'))
GLB = A.get('f', 'story3/assets/sketchfab/m4a3_sherman_tosh.glb')
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=GLB)
sc = bpy.context.scene
K = 3.05e-4                      # model units -> metres (hull+gun ~6.2 m)
bpy.context.view_layer.update()
M54 = bpy.data.objects['Object_54'].matrix_world.copy()     # model-space world matrix (before our scale) for the barrel test
root = bpy.data.objects.new('root', None); sc.collection.objects.link(root)
for o in list(sc.objects):
    if o.parent is None and o is not root: o.parent = root
root.scale = (K, K, K); bpy.context.view_layer.update()
_b = [o.matrix_world @ V(c) for o in sc.objects if o.type == 'MESH' for c in o.bound_box]
root.location = (-(min(v.x for v in _b) + max(v.x for v in _b)) / 2, -(min(v.y for v in _b) + max(v.y for v in _b)) / 2, -min(v.z for v in _b))   # centred, tracks on the floor
bpy.context.view_layer.update()
# ---- split the barrel off the turret mesh (verts in front of the mantlet plane y < -6202 model units)
t = bpy.data.objects['Object_54']; bm = bmesh.new(); bm.from_mesh(t.data)
for f in bm.faces: f.select = all((M54 @ v.co).y < -6150 for v in f.verts)
sel = [f for f in bm.faces if f.select]
bar_bm = bmesh.new(); vm = {}
for f in sel:
    vs = []
    for v in f.verts:
        if v not in vm: vm[v] = bar_bm.verts.new(v.co)
        vs.append(vm[v])
    try: bar_bm.faces.new(vs)
    except ValueError: pass
bmesh.ops.delete(bm, geom=sel, context='FACES'); bm.to_mesh(t.data); bm.free()
bme = bpy.data.meshes.new('barrel'); bar_bm.to_mesh(bme); bar_bm.free()
BAR = bpy.data.objects.new('BARREL', bme); sc.collection.objects.link(BAR)
BAR.matrix_world = t.matrix_world.copy(); BAR.data.materials.append(t.data.materials[0])
bpy.context.view_layer.update()
bw = [BAR.matrix_world @ v.co for v in BAR.data.vertices]
BC = sum(bw, V()) / len(bw)
ext = [max(v[i] for v in bw) - min(v[i] for v in bw) for i in range(3)]; ax = ext.index(max(ext))
lo = min(bw, key=lambda v: v[ax]); hi = max(bw, key=lambda v: v[ax])
allv = [o.matrix_world @ V(c) for o in sc.objects if o.type == 'MESH' and o is not BAR for c in o.bound_box]; HC = sum(allv, V()) / len(allv)
TIP, MANT = (lo, hi) if abs(lo[ax] - HC[ax]) > abs(hi[ax] - HC[ax]) else (hi, lo)
DIR = V([0, 0, 0]); DIR[ax] = 1 if TIP[ax] > MANT[ax] else -1          # gun points along DIR
SIDE = V((-DIR.y, DIR.x, 0))
GX, GZ = BC.x, BC.z; GM = V((BC.x, BC.y, BC.z)); GM[ax] = MANT[ax]    # mantlet point on the gun axis
print('gun axis', ax, 'dir', tuple(DIR), 'mantlet', tuple(round(x, 2) for x in GM), 'hull centre', tuple(round(x, 2) for x in HC), 'len', round(ext[ax], 2))
BAR0 = BAR.location.copy()
# ---- materials
def node(nt, t, **kw):
    n = nt.nodes.new(t)
    for k, v in kw.items(): n.inputs[k].default_value = v
    return n
XR = []                                     # value nodes driving the x-ray mix
OD = (0.08, 0.09, 0.045); STL = (0.05, 0.05, 0.048); RUB = (0.025, 0.025, 0.025); WOOD = (0.25, 0.16, 0.08)
def base_col(name):
    n = name.lower()
    if any(k in n for k in ('track', 'rueda', 'black', 'grey')): return STL, 0.55, 0.6
    if 'cajas' in n: return WOOD, 0.8, 0.0
    if 'metal' in n or 'chrom' in n: return (0.04, 0.04, 0.04), 0.4, 0.8
    return OD, 0.6, 0.0
def paint(m):
    if m.name.startswith('m4-name'): keep = True
    else: keep = False
    m.use_nodes = True; nt = m.node_tree; L = nt.links.new
    if keep:
        b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); sh = b.outputs[0]
        b.inputs['Roughness'].default_value = 0.65
    else:
        nt.nodes.clear(); out = node(nt, 'ShaderNodeOutputMaterial'); b = node(nt, 'ShaderNodeBsdfPrincipled')
        c, r, met = base_col(m.name); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = met
        geo = node(nt, 'ShaderNodeNewGeometry')
        nz = node(nt, 'ShaderNodeTexNoise', Scale=9.0, Detail=8.0)
        tc = node(nt, 'ShaderNodeTexCoord')
        L(tc.outputs['Generated'], nz.inputs['Vector'])
        g = nt.nodes.new('ShaderNodeMix'); g.data_type = 'RGBA'; g.blend_type = 'MULTIPLY'; g.inputs[0].default_value = 0.45
        g.inputs[6].default_value = (*c, 1); L(nz.outputs['Fac'], g.inputs[7])
        ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = 0.2; ao.samples = 8
        g2 = nt.nodes.new('ShaderNodeMix'); g2.data_type = 'RGBA'; g2.blend_type = 'MULTIPLY'; g2.inputs[0].default_value = 0.6; L(g.outputs[2], g2.inputs[6]); L(ao.outputs['AO'], g2.inputs[7])
        pt = node(nt, 'ShaderNodeMapRange'); L(geo.outputs['Pointiness'], pt.inputs['Value']); pt.inputs['From Min'].default_value = 0.53; pt.inputs['From Max'].default_value = 0.6
        ew = nt.nodes.new('ShaderNodeMix'); ew.data_type = 'RGBA'; ew.blend_type = 'SCREEN'; L(pt.outputs[0], ew.inputs[0]); L(g2.outputs[2], ew.inputs[6]); ew.inputs[7].default_value = (0.2, 0.19, 0.15, 1)
        L(ew.outputs[2], b.inputs['Base Color']); sh = b.outputs[0]
    # x-ray ghost: transparent + cyan fresnel rim
    v = node(nt, 'ShaderNodeValue'); v.outputs[0].default_value = 0.0; XR.append(v)
    fr = node(nt, 'ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.35
    em = node(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (0.25, 0.85, 1.0, 1)
    pw = node(nt, 'ShaderNodeMath'); pw.operation = 'MULTIPLY'; pw.inputs[1].default_value = 1.4; L(fr.outputs['Facing'], pw.inputs[0]); L(pw.outputs[0], em.inputs['Strength'])
    tr = node(nt, 'ShaderNodeBsdfTransparent')
    ad = node(nt, 'ShaderNodeAddShader'); L(tr.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1])
    mx = node(nt, 'ShaderNodeMixShader'); L(v.outputs[0], mx.inputs[0]); L(sh, mx.inputs[1]); L(ad.outputs[0], mx.inputs[2])
    L(mx.outputs[0], out.inputs['Surface'])
    m.blend_method = 'HASHED' if hasattr(m, 'blend_method') else None
for m in bpy.data.materials: paint(m)
def glow_mat(name, col, strength, base=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new
    out = node(nt, 'ShaderNodeOutputMaterial'); b = node(nt, 'ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value = (*(base or col), 1)
    b.inputs['Metallic'].default_value = 0.7; b.inputs['Roughness'].default_value = 0.35
    fr = node(nt, 'ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.4
    em = node(nt, 'ShaderNodeEmission'); em.inputs['Color'].default_value = (*col, 1)
    st = node(nt, 'ShaderNodeValue'); st.outputs[0].default_value = strength; st.name = 'S'
    mul = node(nt, 'ShaderNodeMath'); mul.operation = 'MULTIPLY'; L(fr.outputs['Facing'], mul.inputs[0]); L(st.outputs[0], mul.inputs[1])
    a2 = node(nt, 'ShaderNodeMath'); a2.operation = 'ADD'; a2.inputs[1].default_value = 0.0; L(mul.outputs[0], a2.inputs[0])
    L(a2.outputs[0], em.inputs['Strength'])
    ad = node(nt, 'ShaderNodeAddShader'); L(b.outputs[0], ad.inputs[0]); L(em.outputs[0], ad.inputs[1]); L(ad.outputs[0], out.inputs['Surface'])
    return m
CY = glow_mat('cyan', (0.2, 0.8, 1.0), 6.0, base=(0.05, 0.06, 0.06))
AM = glow_mat('amber', (1.0, 0.45, 0.08), 5.0, base=(0.35, 0.18, 0.05))
# ---- flame gun: thick short tube with two collars + nozzle, on the gun axis
def cyl(r, d, loc, mat, rot=(math.pi / 2, 0, 0), name='c'):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=48)
    o = bpy.context.active_object; o.name = name; o.data.materials.append(mat)
    bpy.ops.object.shade_smooth(); return o
FG = bpy.data.objects.new('FLAMEGUN', None); sc.collection.objects.link(FG)
L_ = 1.25
for o in [cyl(0.075, L_, (0, -L_ / 2, 0), CY, name='fg_tube'), cyl(0.1, 0.12, (0, -0.25, 0), CY, name='fg_c1'), cyl(0.095, 0.1, (0, -0.85, 0), CY, name='fg_c2'), cyl(0.06, 0.12, (0, -L_ - 0.04, 0), CY, name='fg_tip')]:
    o.parent = FG
FG.rotation_euler = (0, 0, math.atan2(DIR.y, DIR.x) + math.pi / 2)    # tube built along -y -> along DIR
def P(f, sd, z): return V((0, 0, 0)) + DIR * f + SIDE * sd + V((0, 0, z))   # tank frame: f forward, sd side, z up (origin = hull centre on the floor)
FG_HOME = GM - DIR * 0.02
# ---- fuel tanks + feed pipe (inside the hull, only seen in x-ray)
FUEL = []
for i, (x, y) in enumerate([(-0.42, -0.25), (0.42, -0.25), (-0.42, 0.45), (0.42, 0.45)]):
    o = cyl(0.26, 0.85, tuple(P(-y, x, 0.95)), AM, rot=(0, 0, 0), name=f'fuel{i}'); FUEL.append(o)
pts = [P(-0.1, 0, 1.4), P(0.5, 0, 1.75), GM - DIR * 0.25]
cu = bpy.data.curves.new('pipe', 'CURVE'); cu.dimensions = '3D'; sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
for p, q in zip(sp.points, pts): p.co = (*q, 1)
cu.bevel_depth = 0.03; cu.bevel_resolution = 6; PIPE = bpy.data.objects.new('pipe', cu); sc.collection.objects.link(PIPE); PIPE.data.materials.append(AM); FUEL.append(PIPE)
# ---- studio: black glossy floor, warm key, cool rim, all lights hidden from glossy
bpy.ops.mesh.primitive_plane_add(size=80, location=(0, 0, 0)); fl = bpy.context.active_object
fm = bpy.data.materials.new('floor'); fm.use_nodes = True; fb = fm.node_tree.nodes['Principled BSDF']; fb.inputs['Base Color'].default_value = (0.006, 0.006, 0.007, 1); fb.inputs['Roughness'].default_value = 0.3; fl.data.materials.append(fm)
def area(name, loc, rot, size, energy, col):
    l = bpy.data.lights.new(name, 'AREA'); l.size = size; l.energy = energy; l.color = col
    o = bpy.data.objects.new(name, l); o.location = loc; o.rotation_euler = rot; sc.collection.objects.link(o); o.visible_glossy = False; return o
def aim(o, tgt): o.rotation_euler = (V(tgt) - o.location).to_track_quat('-Z', 'Y').to_euler()
k = area('key', (-4.5, -5.5, 5.5), (0, 0, 0), 4, 2600, (1.0, 0.9, 0.78)); aim(k, (0, 0, 1))
r = area('rim', (4.5, 5.0, 3.5), (0, 0, 0), 5, 2200, (0.6, 0.78, 1.0)); aim(r, (0, 0, 1.2))
f = area('fill', (5, -4, 1.5), (0, 0, 0), 6, 350, (1, 1, 1)); aim(f, (0, 0, 1))
top = area('top', (0, 0, 7), (0, 0, 0), 8, 600, (1, 0.95, 0.9))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.004, 0.005, 1)
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); sc.camera = cam
cam.data.lens = 32 if W > H else 40; cam.data.sensor_width = 36; cam.data.clip_start = 0.05
sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = S; sc.cycles.use_denoising = True
sc.cycles.filter_width = 1.0; sc.render.resolution_x = W; sc.render.resolution_y = H; sc.render.film_transparent = False
sc.view_settings.view_transform = 'AgX'; 
sc.cycles.max_bounces = 6; sc.cycles.transparent_max_bounces = 16
def ease(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def lerp(a, b, u): return a + (b - a) * u
def setcam(p, l):
    cam.location = V(p); cam.rotation_euler = (V(l) - cam.location).to_track_quat('-Z', 'Y').to_euler()
def set_glow(m, v): m.node_tree.nodes['S'].outputs[0].default_value = v
N = int(A.get('n' + SHOT, 96))
for fr in range(FS, FE + 1):
    u = (fr - 1) / (N - 1)
    if SHOT == 'swap':
        # barrel out (0.1-0.42), gun in (0.5-0.8); camera: front-left three-quarter, slow push
        a = ease((u - 0.1) / 0.32); BAR.hide_render = a >= 0.999
        BAR.location = BAR0 + DIR * (a * 2.6) + V((0, 0, -a * a * 0.5))
        b = ease((u - 0.5) / 0.3); FG.hide_render = b <= 0.0
        for c in FG.children: c.hide_render = b <= 0.0
        FG.location = FG_HOME + DIR * ((1 - b) * 2.4)
        set_glow(CY, lerp(9.0, 4.0, ease((u - 0.8) / 0.2)))
        for o in FUEL: o.hide_render = True
        setcam(P(lerp(7.6, 6.8, u), lerp(-4.4, -3.9, u), lerp(2.2, 2.0, u)), P(1.1 if W > H else 1.5, 0, 1.25))
    elif SHOT == 'orbit':   # hero turn around the finished flame tank (long video), low camera, glow settles
        BAR.hide_render = True; FG.location = FG_HOME
        for o in FUEL: o.hide_render = True
        set_glow(CY, 4.0)
        ang = math.radians(lerp(-35, 55, ease(u))); r = lerp(9.6, 8.8, u)
        setcam(P(r * math.cos(ang), -r * math.sin(ang) * 1.0, lerp(1.5, 1.9, u)), P(0.8, 0, 1.15))
    else:   # xray: side view, hull fades to ghost, tanks + pipe + flame gun glow
        BAR.hide_render = True; FG.location = FG_HOME
        x = ease((u - 0.12) / 0.3)
        for v in XR: v.outputs[0].default_value = 0.9 * x
        for o in FUEL: o.hide_render = x < 0.02
        set_glow(AM, lerp(0.0, 7.0, x)); set_glow(CY, lerp(2.0, 6.0, x))
        setcam(P(lerp(1.0, 0.3, u), lerp(-11.0, -10.2, u), lerp(2.4, 2.2, u)), P(-0.15 if W > H else 0.4, 0, 1.2))
    sc.render.filepath = f'{OUT}{SHOT}_{fr:03d}.png'; bpy.ops.render.render(write_still=True)
