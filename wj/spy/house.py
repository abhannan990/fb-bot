"""the house: bedroom at 3 AM, kitchen in the morning. python3 house.py SHOT out.exr scale spp"""
from toon import *; import random
def area(loc, at, e, size=1, c=(1, 1, 1), sy=None):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c
    if sy: l.shape = 'RECTANGLE'; l.size_y = sy
    o = bpy.data.objects.new('a', l); w.S.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def spot(loc, at, e, ang=40, c=(1, 1, 1), r=.05, blend=.3):
    l = bpy.data.lights.new('s', 'SPOT'); l.energy = e; l.spot_size = math.radians(ang); l.spot_blend = blend; l.shadow_soft_size = r; l.color = c; o = bpy.data.objects.new('s', l); w.S.collection.objects.link(o); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def dark(st=.02, c=(.10, .16, .28)):
    W = bpy.data.worlds.new('w'); w.S.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = st
def fix(o): o.data.transform(mu.Matrix.Translation(o.location)); o.location = (0, 0, 0); return o
def wall_y(y, x0, x1, h, holes, m, t=.14):
    """wall along X at depth y with holes (xa, xb, za, zb)"""
    xs = sorted({x0, x1, *[q for a in holes for q in a[:2]]})
    for a, b in zip(xs, xs[1:]):
        hs = [q for q in holes if q[0] <= a and q[1] >= b]; z = 0
        for q in hs:
            if q[2] > z: fix(box(((a + b) / 2, y + t / 2, (z + q[2]) / 2), (b - a, t, q[2] - z), m))
            z = q[3]
        fix(box(((a + b) / 2, y + t / 2, (z + h) / 2), (b - a, t, h - z), m))
def frame(x0, x1, z0, z1, y, m, d=.07, t=.18, bottom=True):
    for c, s in (((x0, y, (z0 + z1) / 2), (d, t, z1 - z0 + d)), ((x1, y, (z0 + z1) / 2), (d, t, z1 - z0 + d)), (((x0 + x1) / 2, y, z1), (x1 - x0 + d + .004, t + .006, d + .004))): box(c, s, m, .004)
    if bottom: box(((x0 + x1) / 2, y - .03, z0), (x1 - x0 + .2, t + .08, .045), m, .008)
def noise_sheet(x0, x1, y0, y1, fz, m, st=.014):
    nx, ny = int((x1 - x0) / st), int((y1 - y0) / st); X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny)); Z = fz(X, Y); v = np.stack([X, Y, Z], -1).reshape(-1, 3); f = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(ny - 1) for i in range(nx - 1)]
    me = bpy.data.meshes.new('sheet'); me.from_pydata(v.tolist(), [], f); me.polygons.foreach_set('use_smooth', [True] * len(f)); o = bpy.data.objects.new('sheet', me); w.S.collection.objects.link(o); me.materials.append(m); return o
def folds(X, Y, seed=1, n=26, a=.016):
    R = np.random.default_rng(seed); Z = 0 * X
    for i in range(n):
        th = R.uniform(0, math.pi); u = (X - R.uniform(-1, 1)) * math.cos(th) + (Y - R.uniform(-.5, .5)) * math.sin(th); v = -(X - R.uniform(-1, 1)) * math.sin(th) + (Y - R.uniform(-.5, .5)) * math.cos(th); s = R.uniform(.025, .06); Z += a * R.uniform(.4, 1) * np.exp(-(u + .06 * np.sin(v * 5 + i)) ** 2 / (2 * s * s)) * np.exp(-v ** 2 / .18)
    return Z
def rain(n, x0, x1, y0, y1, z0, z1, seed=3):
    R = random.Random(seed); m = flat((.5, .65, .9), .2, .5)
    for i in range(n): box((R.uniform(x0, x1), R.uniform(y0, y1), R.uniform(z0, z1)), (.0022, .0022, R.uniform(.09, .2)), m)['drop'] = 1
WX, DX = (.55, 1.75, .85, 2.15), (-1.75, -.90, 0, 2.05)
def bedroom(door=0, hall=1.0, win_open=.0):
    """back wall y 2.6 with a door (left) and a window (right); bed along X in front"""
    dark(.018); pl = tex('painted_plaster_wall', 2.2, tint=(.34, .42, .50)); fl = tex('wood_floor_deck', 1.9, rough=.38, tint=(.62, .5, .42)); wd = flat((.50, .47, .43), .45); dk = flat((.05, .045, .05), .5)
    box((0, .5, -.05), (7, 6.5, .1), fl); wall_y(2.6, -2.6, 2.6, 2.6, [WX, DX], pl); box((-2.67, .5, 1.3), (.14, 6, 2.6), pl); box((2.67, .5, 1.3), (.14, 6, 2.6), pl); box((0, .5, 2.67), (7, 6, .14), flat((.35, .36, .4), .9)); box((0, 2.585, .06), (5.2, .03, .12), wd)
    for a, b in ((-2.6, DX[0]), (DX[1], 2.6)): box(((a + b) / 2, 2.58, .07), (b - a, .03, .14), wd)
    frame(*WX, 2.60, wd); frame(DX[0], DX[1], 0, DX[3], 2.60, wd, bottom=False); xm = (WX[0] + WX[1]) / 2; box((xm, 2.66, 1.5), (.035, .04, 1.3), wd); box((xm, 2.66, 1.5), (1.2, .046, .035), wd)
    # hall behind the door, warm
    hw = tex('painted_plaster_wall', 2.2, tint=(.8, .66, .5)); box((-1.3, 4.3, 1.3), (4, .1, 2.6), hw); box((-3.0, 3.55, 1.3), (.1, 1.56, 2.6), hw); box((.25, 3.55, 1.3), (.1, 1.56, 2.6), hw); box((-1.3, 3.5, -.05), (4, 1.8, .1), fl); box((-1.3, 3.5, 2.55), (4, 1.8, .1), hw); pass
    if hall: area((-1.3, 3.55, 2.4), (-1.3, 3.5, 0), 46 * hall, .5, (1, .74, .46)); spot((-1.32, 4.15, 1.9), (-1.0, .6, 0), 210 * hall * (door > 0), 60, (1, .72, .44), .06) if door else None
    dm = flat((.44, .41, .38), .5); D = bpy.data.objects.new('door', None); w.S.collection.objects.link(D); wd_ = DX[1] - DX[0] - .07; zc = DX[3] / 2
    L = [box((wd_ / 2, 0, zc + .008), (wd_, .045, DX[3] - .055), dm, .004)] + [box((wd_ / 2, -.026, z), (wd_ - .26, .016, h), dm, .01) for z, h in ((.55, .72), (1.45, .86))]; bpy.ops.mesh.primitive_uv_sphere_add(radius=.032, location=(wd_ - .07, -.07, 1.0)); L.append(bpy.context.object); L[-1].data.materials.append(flat((.6, .45, .2), .25, metal=1))
    for o in L: o.parent = D
    D.location = (DX[0] + .035, 2.60, 0); D.rotation_euler = (0, 0, math.radians(-door))
    # furniture
    put(proto('shelf', ph('wooden_bookshelf_worn')), (-.28, 2.36, 0), 0, .82); put(proto('enc', ph('book_encyclopedia_set_01')), (-.45, 2.3, 1.005), 0, .8); put(proto('enc', ph('book_encyclopedia_set_01')), (-.50, 2.3, .30), 0, .8); put(proto('enc', ph('book_encyclopedia_set_01')), (-.35, 2.3, 1.335), 0, .7); put(proto('pl', ph('potted_plant_04')), (-.62, 2.28, 1.69), 0, 1.1);  put(proto('boom', ph('boombox')), (-.28, 2.3, .55), 0, .7)
    put(proto('desk', ph('metal_office_desk')), (2.05, 1.5, 0), -90, .78); put(proto('lamp', ph('desk_lamp_arm_01')), (2.2, 1.95, .62), 120, .7); put(proto('book', ph('binder_notebook')), (1.95, 1.3, .62), 70)
    posters(); return D
def poster(x, y, z, W, H, svg, rot=(math.pi / 2, 0, 0)):
    import cairosvg, hashlib; p = f'{TMP}/p{hashlib.md5(svg.encode()).hexdigest()[:8]}.png'; cairosvg.svg2png(bytestring=svg.encode(), write_to=p); bpy.ops.mesh.primitive_plane_add(size=1, location=(x, y, z), rotation=rot); o = bpy.context.object; o.scale = (W, H, 1); m = bpy.data.materials.new('p'); m.use_nodes = True; N = m.node_tree; i = N.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); N.links.new(i.outputs[0], N.nodes['Principled BSDF'].inputs['Base Color']); N.nodes['Principled BSDF'].inputs['Roughness'].default_value = .7; o.data.materials.append(m); return o
def posters():
    H = '<svg xmlns="http://www.w3.org/2000/svg" width="600" height="850" viewBox="0 0 600 850">'
    poster(-2.18, 2.585, 1.55, .5, .7, H + '<rect width="600" height="850" fill="#20304a"/><circle cx="300" cy="330" r="190" fill="#e0a13a"/><path d="M0 560 L180 400 L300 520 L430 360 L600 540 V850 H0Z" fill="#141c2c"/><text x="300" y="770" font-family="DejaVu Sans" font-weight="bold" font-size="74" fill="#e8dcc4" text-anchor="middle">NORTH</text></svg>')
    poster(2.18, 2.585, 1.75, .48, .62, H + '<rect width="600" height="850" fill="#8a2f24"/><path d="M90 640 L300 130 L510 640Z" fill="none" stroke="#f0dcb8" stroke-width="26"/><circle cx="300" cy="470" r="60" fill="#f0dcb8"/><text x="300" y="770" font-family="DejaVu Sans" font-weight="bold" font-size="66" fill="#f0dcb8" text-anchor="middle">ECHO 9</text></svg>')
def outside(e=1.0):
    """wet street behind the glass: dark houses, two lit windows, a lamp, rain"""
    R = random.Random(5); bk = flat((.012, .018, .032), .9); box((3, 24, 8), (60, .2, 30), flat((.035, .06, .11), 1, 1.0))
    for i in range(9): x = -6 + i * 2.6; h = R.uniform(2.5, 4.5); box((x, 14 + R.uniform(-1, 1), h / 2 - 1.5), (2.3, 2, h + 1.5), bk)
    for x, z in ((1.0, .9), (4.6, 1.9), (3.1, .6)): box((x, 12.9, z), (.5, .1, .6), flat((1, .6, .25), .5, 5))
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.14, location=(2.1, 9, 2.35)); bpy.context.object.data.materials.append(flat((1, .62, .28), .4, 30)); box((2.1, 9.05, .3), (.07, .07, 4), bk); rain(420, -1, 5, 3.0, 9, 0, 4)
    spot((2.9, 7.2, 4.6), (-.2, 1.5, .5), 3000 * e, 42, (.50, .68, 1), .10)      # moon through the window
def plaid():
    m = flat((.05, .10, .22), .95); N, L = m.node_tree.nodes, m.node_tree.links; tc = N.new('ShaderNodeTexCoord'); out = None
    for ax in ('X', 'Y'):
        wv = N.new('ShaderNodeTexWave'); wv.bands_direction = ax; wv.inputs['Scale'].default_value = 1.9; L.new(tc.outputs['Object'], wv.inputs['Vector']); r = N.new('ShaderNodeValToRGB'); r.color_ramp.interpolation = 'CONSTANT'; r.color_ramp.elements[0].color = (.035, .075, .16, 1); r.color_ramp.elements[1].position = .62; r.color_ramp.elements[1].color = (.10, .19, .32, 1); L.new(wv.outputs['Fac'], r.inputs[0])
        if out is None: out = r.outputs[0]
        else: x = N.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.inputs[0].default_value = .5; L.new(out, x.inputs[6]); L.new(r.outputs[0], x.inputs[7]); out = x.outputs[2]
    L.new(out, N['Principled BSDF'].inputs['Base Color']); return m
def bed(body=None, head=(.95, .74)):
    m = plaid(); wh = flat((.60, .62, .66), .95); wd = tex('brown_planks_03', 1.2, tint=(.6, .5, .4)); box((0, -.55, .22), (2.15, 1.05, .22), wd, .02); box((0, -.55, .42), (2.05, 1.0, .22), wh, .06); box((1.10, -.55, .55), (.06, 1.05, 1.0), wd, .02); box((-1.10, -.55, .35), (.06, 1.05, .6), wd, .02)
    def pil(X, Y): u, v = (X - .74) / .30, (Y + .55) / .36; return .50 + .17 * np.clip(1 - np.abs(u) ** 3, 0, 1) ** .5 * np.clip(1 - np.abs(v) ** 3.5, 0, 1) ** .5 - .05 * np.exp(-((X - .78) ** 2 + (Y + .55) ** 2) / .016) + folds(X, Y, 3, 14, .005)
    noise_sheet(.43, 1.05, -.92, -.18, pil, wh, .008)
    def duv(X, Y):
        z = .545 + folds(X, Y, 2, 46, .020); k = np.clip((X + 1.0) / .25, 0, 1)
        if body: y = Y + .56; z += .40 * k * np.exp(-(np.abs(y) / .25) ** 3.4) * (.55 + .45 * np.clip((X + .5) / .8, 0, 1) ** .8) + .05 * np.exp(-((X + .35) ** 2 + (y + .12) ** 2) / .03)
        else: z += .05 * np.exp(-((X - .2) ** 2 + y_(Y) ** 2) / .1)
        e = np.clip((-1.03 - Y) / .10, 0, 1); z = z - e ** 1.3 * .36; e2 = np.clip((Y + .06) / .10, 0, 1); return z - e2 * .3
    y_ = lambda Y: Y + .5; o = noise_sheet(-1.06, .52, -1.13, .04, duv, m, .010); s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = .035; return o
def HID():
    m = bpy.data.materials.new('hid'); m.use_nodes = True; N = m.node_tree; N.links.new(N.nodes.new('ShaderNodeBsdfTransparent').outputs[0], N.nodes['Material Output'].inputs[0]); return m
def lie(face, head=(0, 0, 0)):
    E = toon('teen', (0, 0, 0), 0, at=10, face=face, head=head, top='#39404e'); bpy.context.view_layer.update(); E.rotation_euler = (0, math.radians(90), 0); bpy.context.view_layer.update(); 
    for o in bpy.data.objects:
        if ('shoes' in o.name or 'suit' not in o.name) and o.type == 'MESH' and o.name.startswith('real_teen'): o.hide_render = True
        if 'suit' in o.name and o.name.startswith('real_teen') and o.type == 'MESH': o.data.materials[1] = HID()
    G = bpy.data.objects[E['head']]; p = G.matrix_world.translation; E.location = E.location + V((.70, -.60, .735)) - p; bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get()
    for o in bpy.data.objects:      # under the blanket nothing may poke out
        if 'suit' in o.name and o.name.startswith('real_teen') and o.type == 'MESH':
            e = o.evaluated_get(dg); me = e.to_mesh(); P = [e.matrix_world @ p.center for p in me.polygons]; o.data.polygons.foreach_set('material_index', [1 if q.x < .40 else 0 for q in P]); e.to_mesh_clear()
    return E
def strip_light():
    box((-1.325, 2.625, .012), (.80, .02, .022), flat((1, .62, .28), .5, 7)); area((-1.325, 2.55, .05), (-1.325, 1.2, 0), 7, .8, (1, .66, .34), .03)
# ------------------------------------------------ shots
def K1():
    """3 AM: you are in, soaked, and somebody is on the stairs"""
    bedroom(0, 1.5); outside(); bed(); strip_light(); R = random.Random(2)
    toon('teen', (.30, 1.15, 0), -48, 'sneak', 30, face=dict(brow=.5, look=(-4, 0), wide=1, mouth='line'), head=(-30, 6, 0), hood=True)
    water = flat((.02, .03, .04), .03)
    for x, y, r in ((.9, 2.2, .16), (.72, 1.95, .12), (.55, 1.75, .17), (.3, 1.5, .2), (.1, 1.62, .07), (.98, 1.98, .07)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=.004, location=(x, y, .003), vertices=40); o = bpy.context.object; o.scale = (1, .55, 1); o.data.materials.append(water)
    area((-1.9, -.2, 2.2), (.3, 1.15, 1.2), 62, .5, (.55, .70, 1)); area((1.9, 2.3, 2.0), (.3, 1.15, 1.2), 110, .7, (.50, .68, 1)); area((-.3, -2.4, 2.5), (-.3, 2.4, 1), 30, 2.5, (.35, .5, .9)); cam((-.50, -1.45, 1.30), (-.20, 1.8, 1.16), 30, 7, focus=(.3, 1.1, 1.4)); return (3, 30), 'night'
def K2():
    """she looks at you for a long time"""
    bedroom(68, 1.15); outside(.8); bed(True); lie(dict(brow=.3, look=(-5, 1), mouth='line'), (4, 0, 0))
    toon('mom', (-1.02, 1.75, 0), 20, 'q_Idle_Talking_Loop', 20, face=dict(brow=.8, mouth='sad', look=(3, 2)), head=(-2, 10, 0)); area((-.9, -2.0, 1.5), (.75, -.7, .75), 24, .6, (.55, .70, 1)); area((-2.0, .6, 1.5), (-1.02, 1.7, 1.4), 5, .5, (.6, .75, 1))
    cam((.30, -2.35, 1.04), (-.02, .6, 1.02), 34, 7, focus=(.3, .1, .8)); return (3, 30), 'night'
def kitchen(chair=1):
    dark(.5, (.8, .75, .7)); pl = tex('painted_plaster_wall', 2.2, tint=(.72, .68, .56)); fl = tex('wood_floor_deck', 1.9, rough=.35, tint=(.7, .55, .42)); wd = flat((.62, .58, .5), .45); gr = flat((.10, .17, .15), .45); wt = tex('wood_table_001', 1.4, tint=(.8, .7, .6)); WN = (-.95, .55, 1.15, 2.2)
    box((0, 1, -.05), (8, 8, .1), fl); wall_y(3.2, -3, 3, 2.7, [WN], pl); box((-3.07, 1, 1.35), (.14, 6, 2.7), pl); box((3.07, 1, 1.35), (.14, 6, 2.7), pl); box((0, 1, 2.77), (8, 6, .14), flat((.6, .58, .52), .9)); frame(*WN, 3.2, wd); box((-.2, 3.26, 1.67), (.035, .04, 1.05), wd)
    box((-.9, 2.9, .44), (4.0, .6, .84), gr, .01); box((-.9, 2.88, .885), (4.1, .68, .05), wt, .01)
    for i in range(6): box((-2.55 + i * .66, 2.59, .46), (.60, .02, .70), gr, .012); box((-2.35 + i * .66, 2.57, .70), (.12, .02, .015), flat((.6, .45, .2), .3, metal=1))
    for x in (-2.35, 1.55): box((x, 3.0, 1.95), (1.25, .36, .8), gr, .01); box((x, 2.81, 1.95), (.02, .02, .7), flat((.04, .07, .06)))
    put(proto('stove', ph('electric_stove')), (1.55, 2.86, 0), 0, 1.06); put(proto('ket', ph('vintage_electric_kettle')), (-1.35, 2.85, .91), 30); put(proto('pl', ph('potted_plant_04')), (-.75, 3.05, .91), 0, 1.2); put(proto('pl', ph('potted_plant_04')), (.35, 3.05, .91), 80, 1.0); put(proto('clk', ph('wall_clock')), (-1.28, 3.17, 2.15), 0, 1.2); put(proto('cab', ph('painted_wooden_cabinet')), (2.75, .9, 0), -90); pass
    outlook(); put(proto('dt', ph('dining_table'), fix=None), (0, -.15, 0), 0, .88); put(proto('ch', ph('dining_chair_02')), (-1.35, .2, 0), 80); put(proto('ch', ph('dining_chair_02')), (0, .62, 0), 0) if chair else None
    sp = spot((-3.2, 8.5, 5.2), (.4, .2, .7), 5200, 24, (1, .80, .55), .12); return sp
def rest(key, path, x, y, yaw=0, s=1.0):
    """put a thing exactly on what is under it"""
    bpy.context.view_layer.update(); h = w.S.ray_cast(bpy.context.evaluated_depsgraph_get(), V((x, y, 1.3)), V((0, 0, -1))); return put(proto(key, path), (x, y, (h[1].z if h[0] else .76) - .002), yaw, s)
def outlook(rot=0, st=.9):
    """real garden photo seen through the glass only"""
    bpy.ops.mesh.primitive_plane_add(size=1, location=(-.2, 9, 2.0), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object; o.scale = (12, 6, 1); im = cv2_garden(rot); m = bpy.data.materials.new('g'); m.use_nodes = True; N = m.node_tree; i = N.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(im, check_existing=True); b = N.nodes['Principled BSDF']; N.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = st; b.inputs['Base Color'].default_value = (0, 0, 0, 1); o.data.materials.append(m); o.visible_shadow = False
def cv2_garden(rot):
    import cv2; p = f'{TMP}/garden{rot}.png'
    if not os.path.exists(p): h = cv2.imread(f'{ROOT}/ph/rooitou_park.hdr', -1); W = h.shape[1]; h = np.roll(h, int(rot / 360 * W), 1); c = h[int(W * .15):int(W * .30), int(W * .35):int(W * .65)]; c = np.clip(c / (1 + c) * 1.5, 0, 1) ** (1 / 2.2); cv2.imwrite(p, cv2.GaussianBlur(cv2.resize(c, (1200, 600)), (0, 0), 3) * 255)
    return p
MC, DC = ('q_Idle_Talking_Loop', 20), ('look_corner', 30)
def K3():
    """breakfast with the two targets"""
    kitchen(); tz = .76; toon('teen', (0, .50, .02), 0, 'q_Sitting_Idle_Loop', 20, face=dict(brow=.4, look=(0, 4), mouth='line'), head=(6, 0, 0), top='#39404e')
    toon('mom', (-.92, 1.55, 0), 24, MC[0], MC[1], face=dict(brow=.1, mouth='line', look=(4, 1)), head=(-2, 8, 0)); toon('dad', (.92, 1.65, 0), -22, DC[0], DC[1], face=dict(brow=-.5, look=(-4, 1)), head=(-16, -4, 0))
    rest('tea', ph('tea_set_01'), -.34, .02, 10, .78); B = rest('bowl', ph('wooden_bowl_01'), .58, .02, 0, 1.0)
    for x, y in ((.54, .0), (.63, .06), (.58, -.06)): put(proto('ap', ph('food_apple_01')), (x, y, B.location.z + .03), x * 900)
    rest('cro', ph('croissant'), .16, -.14, 30); area((-1.6, -2.2, 2.4), (0, .8, 1.1), 130, 1.1, (1, .88, .72)); area((2.4, 1.2, 2.4), (.6, 1.9, 1.3), 30, .8, (1, .9, .75)); cam((-.06, -1.72, 1.36), (0, .9, 1.13), 31, 9, focus=(0, .6, 1.2)); return (4, 60), 'warm'
if __name__ == '__main__':
    start(); mist, lk = globals()[sys.argv[1]](); passes(); render(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), mist, threads=int(sys.argv[5]) if len(sys.argv) > 5 else 0); print('LOOK', lk)
