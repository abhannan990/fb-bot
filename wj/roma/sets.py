"""3D Rome, without people (people are drawn in d2). Every set: f(n) builds the scene + camera, returns (mist, exposure, warm). mark(name, point) = where a drawn person stands."""
import sys, os, math, random; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(H))
from world import *; import world as w, numpy as np
TMP = os.environ.get('TOON', '/tmp/roma_tmp'); os.makedirs(TMP, exist_ok=True)
MK, CB = {}, []; FPS = 30
def mark(n, p): MK[n] = V(p)
def link(o): w.S.collection.objects.link(o); return o
_Q = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
def box(c, d, m, bev=0):      # much faster than the operator
    me = bpy.data.meshes.new('b'); me.from_pydata([(x * d[0] / 2, y * d[1] / 2, z * d[2] / 2) for x in (-1, 1) for y in (-1, 1) for z in (-1, 1)], [], _Q); me.materials.append(m); o = link(bpy.data.objects.new('b', me)); o.location = c
    if bev: q = o.modifiers.new('b', 'BEVEL'); q.width = bev; q.segments = 2
    return o
def area(loc, at, e, size=1, c=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = e; l.size = size; l.color = c; o = link(bpy.data.objects.new('a', l)); o.location = loc; o.rotation_euler = (V(at) - V(loc)).to_track_quat('-Z', 'Y').to_euler(); return o
def pt(loc, e, c=(1, .6, .28), r=.08): l = bpy.data.lights.new('p', 'POINT'); l.energy = e; l.color = c; l.shadow_soft_size = r; o = link(bpy.data.objects.new('p', l)); o.location = loc; return o
def dark(st=.03, c=(.10, .16, .30)): W = bpy.data.worlds.new('w'); w.S.world = W; W.use_nodes = True; b = W.node_tree.nodes['Background']; b.inputs[0].default_value = (*c, 1); b.inputs[1].default_value = st
def day(rot=40, st=.9, sun=(-.55, -.5, .8), e=4.6, c=(1, .88, .70)): sky('kloofendal_48d_partly_cloudy_puresky', rot, st, sun, e, c, 1.2)
def night(st=.9, moon=.55): sky('qwantani_night_puresky', 20, st * .10, (.5, -.35, .8), moon * .22, (.45, .62, 1), 2)
def par(objs, loc, yaw=0, s=1):
    E = link(bpy.data.objects.new('e', None))
    for o in objs:
        if o.parent is None: o.parent = E
    E.location = loc; E.rotation_euler = (0, 0, math.radians(yaw)); E.scale = (s, s, s); return E
def news(): return set(w.S.objects)
def since(b): return [o for o in w.S.objects if o not in b]
def mesh(v, f, m, smooth=True, name='m'):
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.materials.append(m); return link(bpy.data.objects.new(name, me))
def lathe(prof, m, loc=(0, 0, 0), seg=40, flute=0, fr=(0, 1)):
    """prof = [(r, z)]; flute = depth of the grooves between heights fr"""
    vs, fs = [], []; s = seg if not flute else 120
    for r, z in prof:
        for i in range(s):
            a = 2 * math.pi * i / s; q = r
            if flute and fr[0] < z < fr[1]: q = r - flute * abs(math.sin(a * 10)) ** .7 * 1.0
            vs.append((q * math.cos(a), q * math.sin(a), z))
    for j in range(len(prof) - 1):
        for i in range(s): k = (i + 1) % s; fs.append((j * s + i, j * s + k, (j + 1) * s + k, (j + 1) * s + i))
    fs += [tuple(range(s))[::-1], tuple((len(prof) - 1) * s + i for i in range(s))]; o = mesh(vs, fs, m); o.location = loc; md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = math.radians(40); return o
def column(x, y, h=4, r=.28, m=None, cap=None, z=0):
    """fluted column with a base and a scroll head"""
    cap = cap or m; b = [(r * 1.5, 0), (r * 1.5, .1 * r * 4), (r * 1.38, .12 * r * 4), (r * 1.42, .2 * r * 4), (r * 1.1, .28 * r * 4)]; zb = b[-1][1]; zt = h - r * 1.5
    lathe(b, cap, (x, y, z)); lathe([(r * (1.02 - .16 * (i / 8) ** 1.6), zb + (zt - zb) * i / 8) for i in range(9)], m, (x, y, z), flute=r * .09, fr=(zb + .01, zt - .01)); lathe([(r * .9, zt - .03), (r * 1.0, zt), (r * .92, zt + r * .2), (r * 1.25, zt + r * .7), (r * 1.3, zt + r * .9)], cap, (x, y, z))
    for s in (-1, 1):
        for q in (-1, 1): bpy.ops.mesh.primitive_cylinder_add(radius=r * .42, depth=r * .5, location=(x + s * r * 1.22, y + q * r * .8, z + zt + r * .72), rotation=(math.pi / 2, 0, 0), vertices=24); bpy.context.object.data.materials.append(cap)
    box((x, y, z + h - r * .28), (r * 3.0, r * 2.9, r * .56), cap, r * .06)
def facade(W, Hh, holes, m, t=.35):
    """wall in the XZ plane (front at y=0) with holes (x, z, w, h, arch 0/1); x counts from the left"""
    c = bpy.data.curves.new('f', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = t / 2
    def sp(P): s = c.splines.new('POLY'); s.points.add(len(P) - 1); [setattr(s.points[i], 'co', (*p, 0, 1)) for i, p in enumerate(P)]; s.use_cyclic_u = True
    sp([(0, 0), (W, 0), (W, Hh), (0, Hh)])
    for x, z, a, h, ar in holes:
        z = max(z, .002); P = [(x, z), (x + a, z)]; P += [(x + a / 2 + a / 2 * math.cos(q), z + h - a / 2 + a / 2 * math.sin(q)) for q in np.linspace(0, math.pi, 15)] if ar else [(x + a, z + h), (x, z + h)]; sp(P)
    o = link(bpy.data.objects.new('f', c)); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o); me.transform(mu.Matrix.Translation((0, t / 2, 0)) @ mu.Matrix.Rotation(math.pi / 2, 4, 'X')); me.materials.clear(); me.materials.append(m); return link(bpy.data.objects.new('fac', me))
WOOD = lambda c=(.55, .40, .28): tex('brown_planks_03', 1.2, tint=c)
ROOF = lambda: tex('clay_roof_tiles_02', 2.4, tint=(1.15, .85, .7))
PL = [(1.9, 1.30, .74), (1.9, 1.66, 1.30), (1.8, .98, .62), (1.95, 1.55, .98), (1.75, 1.5, 1.28)]
def house(W, floors, tint, seed=0, shop=True, lit=0, rich=False, flo=3.0):
    """one Roman block of flats, front at y=0, x 0..W; returns its objects"""
    b = news(); R = random.Random(seed); pl = tex('plastered_wall_04', 2.6, tint=tint); red = tex('plastered_wall_04', 2.6, tint=(.62, .16, .10)); wd = WOOD((.45, .30, .2)); tr = tex('painted_plaster_wall', 2.2, tint=(1.0, .93, .8)); dk = flat((.02, .016, .014), .9); Hh = floors * flo + .3; n = max(1, int(W / 2.5)); ho = []; p = W / n
    for i in range(n):
        cx = p * (i + .5); ho.append((cx - .85, 0, 1.7, 2.45, 1) if shop else (cx - .55, 0 if i == n // 2 else 1.3, 1.1, 2.5 if i == n // 2 else .9, 0))
        for f in range(1, floors): ho.append((cx - .42, f * flo + .85, .84, 1.3, 1 if R.random() < .4 else 0))
    facade(W, Hh, ho, pl); box((W / 2, 3.2, Hh / 2), (W - .05, 5.4, Hh - .02), dk) if 0 else None; box((W / 2, .62, Hh / 2), (W, .04, Hh), dk); box((W / 2, .3, .02), (W, 1.0, .3), dk)
    for i in range(n):     # inside of the openings
        cx = p * (i + .5)
        if shop: [box((cx + s * .98, -.04, 1.1), (.24, .1, 2.2), red, .01) for s in (-1, 1)]
        for f in range(1, floors):
            z = f * flo + .85; on = R.random() < lit
            if on: box((cx, .5, z + .65), (.84, .03, 1.3), flat((1, .55, .2), .5, 3.5))
            for s in (-1, 1): o = box((cx + s * .64, -.05, z + .62), (.40, .05, 1.24), wd, .008)
            box((cx, -.06, z - .06), (1.15, .22, .1), tr, .01)
            if R.random() < .35: put(proto('pp', ph('potted_plant_02')), (cx, -.1, z), R.random() * 360, .55)
    for f in range(1, floors + 1): box((W / 2, -.08, f * flo + .12), (W + .1, .3, .16), tr, .03)
    if floors > 2 and R.random() < .8:     # wooden balcony
        z = flo * 2 + .15; x = p * R.randrange(n) + p / 2; box((x, -.5, z), (2.2, 1.0, .1), wd); [box((x + q, -.97, z + .45), (.06, .06, .9), wd) for q in np.linspace(-1.05, 1.05, 7)]; box((x, -.97, z + .9), (2.2, .09, .07), wd); [setattr(box((x + s * .95, -.45, z - .38), (.09, .09, 1.0), wd), 'rotation_euler', (.8, 0, 0)) for s in (-1, 1)]
    o = box((W / 2, 1.0, Hh + .42), (W + .5, 3.6, .16), ROOF()); o.rotation_euler = (.34, 0, 0); return since(b)
def awning(x, y, z, W, D, c1=(.62, .10, .07), c2=(.85, .76, .58), yaw=0):
    b = news(); n = int(W / .32)
    for i in range(n):
        m = flat(c1 if i % 2 else c2, .9); xs = (-W / 2 + W * i / n, -W / 2 + W * (i + 1) / n); P = []
        for k in range(9): u = k / 8; P += [(xs[0], -D * u, -.55 * u - .12 * math.sin(math.pi * u)), (xs[1], -D * u, -.55 * u - .12 * math.sin(math.pi * u))]
        P += [(xs[0], -D, -.83), (xs[1], -D, -.83)]; mesh(P, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(9)], m)
    wd = WOOD(); [box((s * (W / 2 - .05), -D + .05, -1.65), (.07, .07, 2.3), wd) for s in (-1, 1)]; par(since(b), (x, y, z), yaw)
def bread(r=.16):
    """Roman loaf, 8 pieces, like the ones found in Pompeii"""
    if 'loaf' in LIB: return LIB['loaf']
    n, s = 22, 96; vs, fs = [(0, 0, r * .36)], []
    for j in range(1, n + 1):
        q = j / n
        for i in range(s): a = 2 * math.pi * i / s; g = math.exp(-(math.sin(4 * a) / .16) ** 2) * min(1, q * 2.4) * (1 - q ** 8); z = r * (.43 * (1 - q ** 3.2) ** .6 + .08 * math.sin(q * 3)) * (1 - .30 * g) + (r * .02 if q < .2 else 0) + r * .012 * math.sin(a * 13 + q * 20); rr = r * q * (1 - .05 * g); vs.append((rr * math.cos(a), rr * math.sin(a), max(0, z)))
    fs += [(0, 1 + i, 1 + (i + 1) % s) for i in range(s)]
    for j in range(n - 1): fs += [(1 + j * s + i, 1 + (j + 1) * s + i, 1 + (j + 1) * s + (i + 1) % s, 1 + j * s + (i + 1) % s) for i in range(s)]
    m = flat((.6, .3, .1), .75); N, L = m.node_tree.nodes, m.node_tree.links; nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 16; nz.inputs['Detail'].default_value = 8; cr = N.new('ShaderNodeValToRGB'); E = cr.color_ramp.elements; E[0].position = .32; E[0].color = (.20, .07, .018, 1); E[1].position = .72; E[1].color = (.62, .36, .13, 1); q = cr.color_ramp.elements.new(.52); q.color = (.42, .18, .045, 1); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], nz.inputs['Vector']); L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], N['Principled BSDF'].inputs['Base Color']); bp = N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = .35; bp.inputs['Distance'].default_value = .01; L.new(nz.outputs['Fac'], bp.inputs['Height']); L.new(bp.outputs[0], N['Principled BSDF'].inputs['Normal'])
    o = mesh(vs, fs, m); col = bpy.data.collections.new('loaf'); w.S.collection.objects.unlink(o); col.objects.link(o); LIB['loaf'] = col; return col
def loaves(pts, s=1.0, seed=4): R = random.Random(seed); [put(bread(), p, R.random() * 360, s * R.uniform(.92, 1.08), (R.uniform(-.06, .06), R.uniform(-.06, .06))) for p in pts]
def flame(x, y, z, s=1.0, e=30, L=40):
    m = flat((1, .50, .12), .5, e); lathe([(.001, 0), (.035 * s, .03 * s), (.045 * s, .07 * s), (.028 * s, .14 * s), (.010 * s, .20 * s), (.001, .235 * s)], m, (x, y, z), 16); pt((x, y, z + .12 * s), L * s, (1, .58, .25), .05)
def oven(x, y, W=2.2, glow=1.0):
    br = tex('red_brick_03', 1.5, tint=(1.0, .75, .6)); st = tex('sandstone_blocks_04', 1.6, tint=(.9, .8, .68)); f = facade(W, 2.3, [(W / 2 - .55, .95, 1.1, .78, 1)], br, .4); f.location = (x - W / 2, y, 0); box((x, y - .22, .87), (W, .5, .12), st, .02); lathe([(W / 2, 0), (W / 2 * .98, .3), (W / 2 * .8, .7), (W / 2 * .45, .95), (.01, 1.02)], tex('plastered_wall_04', 2.4, tint=(.9, .7, .5)), (x, y + .55, 2.0)); box((x, y + 1.3, 1.3), (W, .1, 1.4), flat((.10, .03, .015), .9)); box((x, y + .8, .92), (W - .1, 1.0, .06), flat((.05, .02, .015), .9))
    R = random.Random(7)
    for i in range(26): o = box((x + R.uniform(-.42, .42), y + R.uniform(.5, .9), 1.0 + R.uniform(0, .1)), (R.uniform(.06, .12),) * 3, flat((1, .22, .03), .6, R.uniform(3, 14) * glow)); o.rotation_euler = (R.random(), R.random(), 0)
    for i in range(5): lathe([(.001, 0), (.07, .05), (.085, .13), (.05, .26), (.001, .40)], flat((1, .42, .08), .5, 16 * glow), (x - .34 + i * .17, y + .8, 1.0), 12)
    pt((x, y + .25, 1.35), 60 * glow, (1, .45, .14), .2)
def sack(x, y, z=0, s=1.0, yaw=0, op=True):
    m = tex('rough_linen', .5, tint=(1.0, .86, .66)); P = [(.02, 0), (.25, .01), (.31, .12), (.32, .34), (.27, .54), (.20, .62)] + ([(.25, .69), (.27, .70), (.22, .66), (.19, .62)] if op else [(.07, .68), (.05, .72), (.11, .80), (.02, .80)]); vs, fs = [], []; S_ = 48; R = random.Random(int(x * 100 + y * 10))
    for j, (r, h) in enumerate(P):
        for i in range(S_): a = 2 * math.pi * i / S_; q = r * (1 + .05 * math.sin(a * 5 + h * 9 + x) + .03 * math.sin(a * 11 - h * 14)); vs.append((q * math.cos(a), q * math.sin(a) * .88, h))
    for j in range(len(P) - 1): fs += [(j * S_ + i, j * S_ + (i + 1) % S_, (j + 1) * S_ + (i + 1) % S_, (j + 1) * S_ + i) for i in range(S_)]
    o = mesh(vs, fs, m); o.location = (x, y, z); o.scale = (s,) * 3; o.rotation_euler = (0, 0, math.radians(yaw))
    if op: l = lathe([(.19, 0), (.15, .05), (.07, .09), (.001, .11)], flat((.95, .90, .80), 1), (x, y, z + .60 * s), 30); l.scale = (s, s * .88, s)
def svgimg(svg):
    import cairosvg, hashlib; p = f'{TMP}/{hashlib.md5(svg.encode()).hexdigest()[:10]}.png'; os.path.exists(p) or cairosvg.svg2png(bytestring=svg.encode(), write_to=p); return p
def svgm(svg, r=.8, size=None):
    m = bpy.data.materials.new('svg'); m.use_nodes = True; N = m.node_tree; i = N.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(svgimg(svg), check_existing=True); N.links.new(i.outputs[0], N.nodes['Principled BSDF'].inputs['Base Color']); N.nodes['Principled BSDF'].inputs['Roughness'].default_value = r; return m
def panel(c, W, Hh, svg, rot=(math.pi / 2, 0, 0)): bpy.ops.mesh.primitive_plane_add(size=1, location=c, rotation=rot); o = bpy.context.object; o.scale = (W, Hh, 1); o.data.materials.append(svgm(svg)); return o
def fresco(c1='#9c2a1c', c2='#1c1512', gold='#d9a83e', pic=0, W=1200, Hh=1000):
    """Pompeii-style painted wall: big colour fields, black frames, thin gold lines"""
    o = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{Hh}"><rect width="{W}" height="{Hh}" fill="{c2}"/>'; n = 3; p = W / n
    for i in range(n):
        x = i * p + 26; q = p - 52; o += f'<rect x="{x}" y="60" width="{q}" height="{Hh*.66}" fill="{c1}"/><rect x="{x+16}" y="76" width="{q-32}" height="{Hh*.66-32}" fill="none" stroke="{gold}" stroke-width="5"/><rect x="{x}" y="{Hh*.66+100}" width="{q}" height="{Hh*.22}" fill="{c1}" opacity=".55"/><path d="M{x+40},110 Q{x+q/2},210 {x+q-40},110" fill="none" stroke="#5f7a3a" stroke-width="13"/>' + ''.join(f'<circle cx="{x+40+(q-80)*k/8:.0f}" cy="{110+100*math.sin(math.pi*k/8)*1.0:.0f}" r="9" fill="{"#e9c9a0" if k%2 else "#c8452c"}"/>' for k in range(9))
        if (i == 1) ^ bool(pic): o += f'<rect x="{x+q*.24}" y="{Hh*.27}" width="{q*.52}" height="{Hh*.27}" fill="#8fb2b0" stroke="{gold}" stroke-width="10"/><path d="M{x+q*.24+8},{Hh*.50} q{q*.12},-60 {q*.24},-20 t{q*.24},-30 V{Hh*.535} H{x+q*.24+8}Z" fill="#6c7a46"/><circle cx="{x+q*.6}" cy="{Hh*.33}" r="22" fill="#f3dfa6"/><path d="M{x+q*.36},{Hh*.50} v-90 h60 v90 M{x+q*.33},{Hh*.41} l46,-34 l48,34z" fill="#efe3c8" stroke="#a98a5a" stroke-width="5"/>'
    return o + f'<rect y="{Hh*.66+70}" width="{W}" height="14" fill="{gold}"/><rect y="20" width="{W}" height="12" fill="{gold}"/></svg>'
GOLD = lambda r=.24: flat((1.0, .64, .18), r, metal=1)
# ---------------------------------------------------------------- coins
def profile_svg(s=512):
    """our own drawing of a Roman emperor's head with a laurel wreath, white = high"""
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="{s}" height="{s}" viewBox="0 0 512 512"><rect width="512" height="512" fill="#000"/><g transform="translate(-6,8)"><path d="M210,420 C214,380 210,356 196,344 C176,350 158,346 156,328 L160,310 L150,298 L158,286 L144,276 C146,262 158,246 156,228 C152,196 168,150 206,128 C262,100 340,120 356,186 C368,240 346,290 338,330 C336,370 352,400 372,418 C320,446 250,446 210,420Z" fill="#9a9a9a"/><path d="M206,128 C262,100 340,120 356,186 C366,240 350,280 338,318 C318,312 304,296 300,270 C292,246 276,236 262,222 C230,214 200,210 172,186 C178,160 190,140 206,128Z" fill="#c4c4c4"/>''' + ''.join(f'<path d="M{190+i*21},{176-34*math.sin(i*.42)+i*4} q18,-30 34,-14 q-8,24 -34,14Z" fill="#fff"/>' for i in range(8)) + '''<path d="M330,236 C350,250 372,268 380,300 M328,240 C340,270 352,290 356,320" stroke="#e0e0e0" stroke-width="10" fill="none"/><path d="M176,236 q14,-10 30,-2 q-14,14 -30,2Z" fill="#eee"/><path d="M268,262 q22,-14 24,12 q-2,26 -20,24" stroke="#eee" stroke-width="9" fill="none"/><path d="M160,310 q18,2 24,-2" stroke="#333" stroke-width="6" fill="none"/></g>''' + ''.join(f'<circle cx="{256+236*math.cos(a*math.pi/28):.1f}" cy="{256+236*math.sin(a*math.pi/28):.1f}" r="7.5" fill="#cfcfcf"/>' for a in range(56)) + ''.join(f'<text transform="rotate({d} 256 256) translate(256 62)" font-family="DejaVu Serif" font-weight="bold" font-size="46" fill="#e8e8e8" text-anchor="middle">{c}</text>' for c, d in zip('NEROCAESAR', (-118, -96, -75, -53, 20, 42, 62, 80, 98, 118))) + '</svg>'
def coinmesh(r=.0095, t=.0026, n=40, m=None, name='coin', rel=.00055):
    """n rings; the relief is real geometry"""
    import cv2; A = cv2.imread(svgimg(profile_svg()), 0).astype(np.float32) / 255; A = cv2.GaussianBlur(A, (0, 0), 3.2 if n < 90 else 2.2); s = n * 4; vs, fs = [], []
    for side in (1, -1):
        b = len(vs); vs.append((0, 0, side * (t / 2 + rel * A[256, 256])))
        for j in range(1, n + 1):
            q = j / n
            for i in range(s): a = 2 * math.pi * i / s; x, y = q * math.cos(a), q * math.sin(a); k = A[int(np.clip(256 - y * 255, 0, 511)), int(np.clip(256 + x * side * 255, 0, 511))] * rel; e = (q > .985) * -.0003; rr = r * q * (1 + .012 * math.sin(3 * a + 1) * (q > .9)); vs.append((rr * math.cos(a), rr * math.sin(a), side * (t / 2 + k + e)))
        f = [(b, b + 1 + i, b + 1 + (i + 1) % s) for i in range(s)]
        for j in range(n - 1): f += [(b + 1 + j * s + i, b + 1 + (j + 1) * s + i, b + 1 + (j + 1) * s + (i + 1) % s, b + 1 + j * s + (i + 1) % s) for i in range(s)]
        fs += f if side > 0 else [q[::-1] for q in f]
    k = 1 + (n - 1) * s; B = len(vs) // 2; fs += [(k + i, B + k + i, B + k + (i + 1) % s, k + (i + 1) % s) for i in range(s)]; o = mesh(vs, fs, m, name=name); md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = math.radians(50); return o
def coinlib(key='gc', m=None, s=1.0):
    if key in LIB: return LIB[key]
    o = coinmesh(m=m or GOLD(.27), n=30); o.scale = (s,) * 3; c = bpy.data.collections.new(key); w.S.collection.objects.unlink(o); c.objects.link(o); LIB[key] = c; return c
def pile(f, n, x0, x1, y0, y1, key='gc', m=None, s=1.0, tilt=.55, seed=2, deep=2):
    """coins lying on the height field f(x, y) (None = no coin there)"""
    R = random.Random(seed); c = coinlib(key, m); e = .01 * s
    for i in range(n):
        x, y = R.uniform(x0, x1), R.uniform(y0, y1); z = f(x, y)
        if z is None: continue
        gx = ((f(x + e, y) or z) - z) / e; gy = ((f(x, y + e) or z) - z) / e; o = put(c, (x, y, z + R.uniform(-.001, .0035) * s * deep), 0, s * R.uniform(.96, 1.05)); nrm = V((-gx + R.gauss(0, tilt * .5), -gy + R.gauss(0, tilt * .5), 1)).normalized(); q = nrm.to_track_quat('Z', 'Y') @ mu.Quaternion((0, 0, 1), R.random() * 6.28); o.rotation_euler = q.to_euler()
# ---------------------------------------------------------------- places
def temple(x, y, z=0, s=1.0, n=6):
    b = news(); m = tex('marble_01', 3, tint=(1.1, 1.05, .96)); [box((0, 1.5 + i * .18, .15 + i * .3), (11.4 - i * .1, 12 - i * .36, .3), m, .02) for i in range(5)]; [column(-4.6 + 9.2 * i / (n - 1), -2.0, 6.0, .42, m, z=1.5) for i in range(n)]; box((0, 1.4, 7.9), (10.8, 8, .8), m, .03); box((0, 2.6, 4.5), (8.6, 5, 6), tex('sandstone_blocks_04', 2.2, tint=(1, .9, .75))); mesh([(-5.6, -2.7, 8.3), (5.6, -2.7, 8.3), (0, -2.7, 10.6), (-5.6, 5, 8.3), (5.6, 5, 8.3), (0, 5, 10.6)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], m, False); [mesh([(s_ * 5.9, -3.0, 8.25), (0, -3.0, 10.75), (0, 5, 10.75), (s_ * 5.9, 5, 8.25)], [(0, 1, 2, 3)], ROOF(), False) for s_ in (-1, 1)]; box((0, -.35, 3.4), (1.9, .2, 3.8), flat((.25, .14, .05), .4, metal=.6)); par(since(b), (x, y, z), 0, s)
def roadway(W=5.2, L=70, y=20, wet=0, t=(.80, .74, .68)):
    box((0, y, -.1), (W, L, .2), tex('cobblestone_large_01', 3.2, wet=wet, tint=t)); k = tex('sandstone_blocks_04', 1.6, tint=(.85, .78, .68)); [box((s * (W / 2 + .8), y, .02), (1.6, L, .28), k, .03) for s in (-1, 1)]
def street(night_=0, lit=0):
    """street along +Y; fronts at x = +-4.2"""
    roadway(); R = random.Random(11)
    for s in (-1, 1):
        y = -6
        for i in range(8): W = R.choice((5.0, 7.5, 7.5)); par(house(W, R.choice((3, 3, 4, 2)) if i > 1 else 3, PL[(i * 2 + (s > 0)) % 5], i * 3 + (s > 0), lit=lit), (s * 4.2, y + (W if s > 0 else 0), 0), -90 if s > 0 else 90) if 0 else par(house(W, R.choice((3, 3, 4)), PL[(i * 2 + (s > 0)) % 5], i * 3 + (s > 0), lit=lit), (s * 4.2, y if s < 0 else y + W, 0), 90 if s < 0 else -90); y += W + .05
    temple(0, 54, 0, 1.15)
    for x, y, k, a, h in ((-3.3, 3.2, 'ceramic_vase_01', 0, .8), (-3.5, 4.0, 'ceramic_vase_03', 40, .7), (3.3, 5.2, 'wicker_basket_01', 10, .45), (3.45, 6.0, 'wooden_crate_01', 20, .5), (3.2, 2.2, 'ceramic_vase_02', 70, .8), (-3.2, 9.5, 'wine_barrel_01', 0, .95), (3.3, 10.5, 'ceramic_vase_01', 30, .9), (-3.35, 1.1, 'wooden_crate_01', -15, .55), (3.4, 12.5, 'wicker_basket_02', 0, .5)): put(proto(k, ph(k), h=h), (x, y, .16), a)
    awning(-4.15, 7.5, 3.0, 2.8, 1.5, yaw=90); awning(4.15, 9.0, 3.0, 3.0, 1.5, (.14, .30, .40), yaw=-90); awning(4.15, 2.2, 3.0, 2.6, 1.4, (.72, .42, .08), yaw=-90)
def rope(a, b, sag=.5, n=5, cloth=True):
    P = [V(a).lerp(V(b), i / 24) - V((0, 0, sag * math.sin(math.pi * i / 24))) for i in range(25)]; c = bpy.data.curves.new('r', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .012; s = c.splines.new('POLY'); s.points.add(24); [setattr(s.points[i], 'co', (*p, 1)) for i, p in enumerate(P)]; c.materials.append(flat((.35, .25, .15), .9)); link(bpy.data.objects.new('r', c)); R = random.Random(int(a[1] * 10))
    for i in range(n if cloth else 0):
        k = 3 + i * 4; p, q = P[k], P[k + 3]; col = R.choice(((.80, .74, .62), (.62, .16, .10), (.20, .34, .42), (.82, .60, .22))); L = R.uniform(.7, 1.1); mesh([tuple(p.lerp(q, u / 6) + V((.05 * math.sin(u * 2 + v * 1.3), .06 * math.sin(u * 1.7 + v), -L * v / 5))) for v in range(6) for u in range(7)], [(v * 7 + u, v * 7 + u + 1, v * 7 + u + 8, v * 7 + u + 7) for v in range(5) for u in range(6)], flat(col, .95))
def path(c, n, a, b, fo=None, ease=True, roll=0):
    def g(f): u = min(1, max(0, f / max(1, n - 1))); u = u * u * (3 - 2 * u) if ease else u; aim(c, V(a[0]).lerp(V(b[0]), u), V(a[1]).lerp(V(b[1]), u), roll); c.data.dof.focus_distance = (V(fo or a[1]) - V(a[0]).lerp(V(b[0]), u)).length if c.data.dof.use_dof else 1
    CB.append(g)
def ST1(n):
    day(60, 1.25, (-.30, -.72, .62), 5.0); street(); rope((-4.1, 12, 6.3), (4.1, 13, 6.6)); rope((-4.1, 21, 6.0), (4.1, 20, 6.4)); mark('me', (0, 4.2, 0)); mark('a', (-1.9, 11, 0)); mark('b', (1.8, 14, 0)); mark('c', (.7, 19, 0)); mark('dk', (1.9, 8.2, 0)); mark('d', (-1.1, 24, 0))
    c = cam((0, -4.6, 2.9), (0, 9, 2.6), 27); path(c, n, ((.0, -5.4, 4.6), (0, 9, 4.0)), ((0, -1.2, 1.75), (0, 9, 2.0))); return (25, 160), 1.0, (1.03, 1, .95)
def ST2(n):
    day(60, 1.25, (-.30, -.72, .62), 5.0); street(); rope((-4.1, 12, 6.3), (4.1, 13, 6.6)); mark('me', (0, 2.4, 0)); mark('dk', (2.0, 7.4, 0)); mark('a', (-1.8, 9, 0)); mark('b', (1.0, 15, 0)); cam((.3, -1.2, 1.55), (.25, 8, 1.75), 32); return (25, 160), 1.0, (1.03, 1, .95)
def bakery(nt=0, door=0):
    """shop room y 0..4.2, open front at y = 0 with the counter, street on the -Y side"""
    pl = tex('plastered_wall_04', 2.4, tint=(1.1, .82, .55)); red = tex('plastered_wall_04', 2.4, tint=(.62, .17, .10)); wd = WOOD((.6, .42, .28)); st = tex('marble_01', 2, tint=(1.05, 1, .92)); fl = tex('sandstone_blocks_04', 2.2, tint=(.75, .65, .52))
    box((0, 2, -.05), (7, 6.4, .1), fl); f = facade(7, 3.4, [(1.3, 0, 4.4, 2.75, 0)], pl, .3); f.location = (-3.5, 0, 0); box((-3.5, 2.2, 1.7), (.2, 4.4, 3.4), pl); box((3.5, 2.2, 1.7), (.2, 4.4, 3.4), pl); box((0, 4.35, 1.7), (7, .2, 3.4), pl); box((0, 4.23, .5), (7, .04, 1.0), red); [box((-3.2 + i * 1.07, 2.2, 3.3), (.16, 4.4, .2), wd) for i in range(7)]; box((0, 2.2, 3.46), (7, 4.6, .1), WOOD((.4, .28, .2)))
    box((-.05, .28, .48), (4.3, .55, .96), red, .02); box((-.05, .26, 1.0), (4.5, .74, .09), st, .02); oven(-.95, 3.3, 2.2, 1 if not nt else 1.2)
    for z in (1.25, 1.75, 2.25): box((1.75, 4.05, z), (2.3, .42, .05), wd); loaves([(.85 + i * .36, 4.03, z + .03) for i in range(6)], .95, int(z * 10)); [box((x, 4.1, z - .1), (.06, .3, .18), wd) for x in (.8, 2.7)]
    sack(2.9, 2.6, 0, 1.1, 20); sack(3.0, 1.9, 0, .95, 70); sack(-2.95, 2.2, 0, 1.05, 10, False); put(proto('wb', ph('wicker_basket_01'), h=.34), (-1.7, .24, 1.045), 15); loaves([(-1.75, .2, 1.22), (-1.55, .3, 1.24), (-1.66, .22, 1.33)], .85); loaves([(1.2, .2, 1.045), (1.55, .3, 1.045), (1.88, .18, 1.045), (1.38, .26, 1.14), (1.72, .24, 1.14)]); put(proto('j', ph('brass_pot_01'), h=.2), (-1.1, .34, 1.045), 40)
def BK1(n):     # the bread girl behind her counter
    day(200, .9, (.45, -.8, .75), 3.6); bakery(); awning(0, -.15, 3.15, 5, 1.1); area((0, -2.2, 2.6), (0, 2, 1.2), 330, 2, (1, .93, .82)); area((2.4, 1.4, 3.0), (1, 4, 1.6), 60, 1, (1, .8, .55)); mark('her', (.1, 1.15, 0)); box((0, -5, -.1), (30, 12, .2), tex('cobblestone_large_01', 3.2)); cam((.1, -2.25, 1.62), (.1, 2, 1.45), 35); return (12, 60), 1.05, (1.05, 1, .93)
def BK2(n):     # out of the shop: you at the counter, the street behind you
    day(60, 1.2, (-.45, .75, .75), 4.6); bakery(); roadway(5.6, 40, -3.3) if 0 else box((0, -4, -.1), (40, 7.4, .2), tex('cobblestone_large_01', 3.2, tint=(.8, .74, .68))); x = -16
    for i in range(6): par(house(5.4, 3, PL[i % 5], i + 30), (x + 5.4, -7.6, 0), 180); x += 5.4
    awning(1.8, -7.6, 3.0, 2.8, 1.3, (.14, .30, .40), yaw=180); awning(-4.2, -7.6, 3.0, 2.8, 1.3, yaw=180); [put(proto(k, ph(k), h=h), (x, -6.9, 0), a) for x, k, a, h in ((-.6, 'ceramic_vase_01', 0, .9), (.1, 'ceramic_vase_03', 40, .75), (4.6, 'wine_barrel_01', 0, .95), (-2.6, 'wicker_basket_01', 0, .45))]
    mark('me', (-.1, -.55, 0)); mark('dk', (1.7, -3.3, 0)); mark('a', (-2.6, -4.6, 0)); area((0, 2.6, 2.6), (0, -.6, 1.3), 110, 1.5, (1, .9, .78)); cam((-.1, 2.35, 1.62), (-.1, -1, 1.42), 33); return (14, 60), 1.0, (1.03, 1, .95)
def BK3(n):     # top of the counter
    day(200, .8, (.45, -.6, .9), 3.2); st = tex('marble_01', 1.0, tint=(1.05, 1, .92)); box((0, 0, -.05), (2.2, .8, .1), st, .02); box((0, 0, -.6), (6, 6, .1), tex('sandstone_blocks_04', 2.2, tint=(.7, .6, .5))); loaves([(-.52, .18, 0), (-.72, -.08, 0), (-.50, -.16, 0), (-.60, .04, .1)]); put(proto('wb', ph('wicker_basket_02'), h=.16), (.66, .2, 0), 15); cam((0, -.50, 1.0), (0, .02, 0), 42); mark('p', (0, 0, 0)); return (12, 60), 1.0, (1.05, 1, .93)
def BK4(n):     # one loaf, close
    day(200, .7, (.6, -.5, .6), 3.6); box((0, 0, -.05), (2.6, 2.4, .1), tex('wood_table_worn', 1.0, tint=(1.3, 1.05, .85))); box((0, 1.6, .5), (6, .1, 3), tex('plastered_wall_04', 2.4, tint=(1.4, .8, .45))); loaves([(0, 0, 0)], 1.25); loaves([(-.55, .5, 0), (.5, .55, 0), (.1, .7, 0)], 1.1); pt((-.5, .9, .5), 6, (1, .6, .3)); c = cam((.0, -.72, .42), (0, 0, .05), 50, 4); path(c, n, ((-.12, -.74, .42), (0, 0, .06)), ((.10, -.60, .36), (0, 0, .07)), ease=False); mark('p', (0, 0, .1)); return (12, 60), 1.0, (1.05, 1, .92)
def bag(open_=1):
    """our travel bag: soft, dark, wide open"""
    m = flat((.025, .075, .055), .8); vs, fs = [], []; S_ = 72; P = [(.0, .0), (.90, .0), (1.0, .05), (1.03, .16), (1.0, .27), (.97, .31), (1.0, .325), (.96, .31), (.92, .27), (.9, .15)]
    for r, h in P:
        for i in range(S_): a = 2 * math.pi * i / S_; c, s = math.cos(a), math.sin(a); x = .42 * r * math.copysign(abs(c) ** .55, c); y = .24 * r * math.copysign(abs(s) ** .55, s); k = .012 * math.sin(a * 9 + h * 30) * (h > .02); vs.append((x * (1 + k), y * (1 + k * 2), h + (.03 * math.cos(2 * a) + .008 * math.sin(a * 7)) * (h > .25)))
    for j in range(len(P) - 1): fs += [(j * S_ + i, j * S_ + (i + 1) % S_, (j + 1) * S_ + (i + 1) % S_, (j + 1) * S_ + i) for i in range(S_)]
    mesh(vs, fs, m); R = flat((.5, .12, .06), .6)
    for s in (-1, 1): bpy.ops.mesh.primitive_torus_add(major_radius=.13, minor_radius=.013, location=(0, s * .255, .20), rotation=(math.pi / 2 + s * .5, 0, 0)); bpy.context.object.data.materials.append(R)
def BG1(n):     # the bag is full of gold
    day(60, .8, (-.5, -.6, .8), 3.6); box((0, 0, -.1), (12, 12, .2), tex('cobblestone_large_01', 2.0, tint=(.8, .74, .68))); bag(); ins = lambda x, y: (abs(x / .385) ** 3.4 + abs(y / .215) ** 3.4) < 1; f = lambda x, y: .255 + .10 * math.exp(-(x * x / .05 + y * y / .018)) + .012 * math.sin(x * 22) * math.cos(y * 27) if ins(x, y) else None; pile(f, 1500, -.4, .4, -.23, .23, s=1.35)
    g = lambda x, y: .002 if not ins(x * .86, y * .8) else None; pile(g, 34, -.8, .8, -.55, .1, s=1.35, tilt=.04, seed=8, deep=.2); R = flat((1, .62, .2), .5, 1.0); area((-.4, -.3, .9), (0, 0, .3), 2, .5, (1, .85, .6))
    c = cam((0, -1.0, .9), (0, 0, .25), 42, 5); path(c, n, ((0, -1.15, .62), (0, 0, .24)), ((0, -.62, .92), (0, 0, .27)), fo=(0, 0, .33)); mark('p', (0, 0, .3)); return (12, 60), 1.0, (1.05, 1, .92)
def CN1(n, two=0):     # one coin, turning
    dark(.0); sky('kloofendal_48d_partly_cloudy_puresky', 200, .35); box((0, .5, -.05), (4, 4, .1), flat((.035, .012, .012), .7)); box((0, .25, .2), (4, .02, 2), flat((.06, .012, .016), .9)); m = GOLD(.25); o = coinmesh(.0095, .0026, 130, m, rel=.0006); o.location = (0, 0, .0125); 
    def g(f): u = f / max(1, n - 1); o.rotation_euler = (math.pi / 2 - .10, 0, math.radians(-62 + 66 * (1 - (1 - min(1, u * 1.5)) ** 3)))
    CB.append(g); area((-.05, -.06, .07), (0, 0, .012), .055, .03, (1, .93, .8)); area((.07, -.02, .03), (0, 0, .012), .03, .02, (1, .7, .4)); cam((0, -.075, .0145), (0, 0, .0125), 60); w.S.camera.data.clip_start = .002; mark('p', (0, 0, .0125)); return (12, 60), 1.0, (1.03, 1, .95)
def CN2(n):     # the old coin and the new, smaller one
    sky('kloofendal_48d_partly_cloudy_puresky', 200, .3); box((0, 0, -.05), (2, 2, .1), tex('wood_table_worn', .22, tint=(.55, .42, .34)))
    for x, k, c in ((-.0135, 1, (1.0, .64, .18)), (.0135, .84, (1.0, .70, .30))): o = coinmesh(.0095, .0026, 120, flat(c, .26, metal=1), rel=.0006); o.scale = (k, k, k); o.location = (x, 0, .0013 * k); mark('o' if x < 0 else 'n', (x, 0, .002))
    area((-.06, .05, .05), (0, 0, 0), .05, .03, (1, .9, .75)); area((.06, .03, .05), (0, 0, 0), .03, .03, (1, .75, .5)); cam((0, -.012, .075), (0, .0, 0), 50); w.S.camera.data.clip_start = .002; return (12, 60), 1.0, (1.03, 1, .95)
def MLT(n):     # the melting pot
    dark(.05, (.5, .25, .12)); box((0, .2, -.05), (4, 3, .1), tex('sandstone_blocks_04', 1.2, tint=(.45, .36, .3))); box((0, 1.5, .8), (5, .1, 2), tex('red_brick_03', 1.5, tint=(.5, .35, .3))); cl = tex('plastered_wall_04', .6, tint=(.34, .24, .2)); lathe([(.10, 0), (.16, .03), (.20, .14), (.215, .26), (.225, .28), (.20, .28), (.185, .24), (.17, .2), (.001, .2)], cl, seg=60); m = flat((1, .42, .06), .25, 5); N, L = m.node_tree.nodes, m.node_tree.links; nz = N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 14; nz.inputs['Detail'].default_value = 5; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .38; cr.color_ramp.elements[0].color = (.9, .22, .02, 1); cr.color_ramp.elements[1].position = .6; cr.color_ramp.elements[1].color = (1, .62, .14, 1); L.new(nz.outputs['Fac'], cr.inputs[0]); L.new(cr.outputs[0], N['Principled BSDF'].inputs['Emission Color']); tc = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'], mp.inputs[0]); L.new(mp.outputs[0], nz.inputs['Vector']); lathe([(.187, .235), (.1, .2352), (.001, .2354)], m, seg=60)
    def g(f): mp.inputs['Location'].default_value = (f * .002, f * .001, f * .003)
    CB.append(g); R = random.Random(5); [setattr(put(coinlib(), (R.uniform(-.12, .12), R.uniform(-.1, .12), .236 + R.random() * .012), R.random() * 360, 1.6), 'rotation_euler', (R.uniform(-.5, .5), R.uniform(-.5, .5), 0)) for i in range(26)]; [put(coinlib(), (.34 + R.uniform(-.09, .09), R.uniform(-.12, .1), .004 + R.random() * .02), 0, 1.6, (R.uniform(-.3, .3), R.uniform(-.3, .3))) for i in range(70)]; pt((0, 0, .5), 9, (1, .45, .12), .15); area((-.8, -.8, .9), (0, 0, .2), 8, .5, (1, .75, .5)); c = cam((0, -.75, .62), (0, 0, .2), 45, 5); path(c, n, ((-.10, -.80, .62), (0, 0, .2)), ((.08, -.66, .58), (0, 0, .2)), ease=False); mark('p', (0, 0, .25)); return (12, 60), 1.0, (1.03, 1, .95)
def BRZ(n):     # 398 small bronze coins on a white blanket
    sky('kloofendal_48d_partly_cloudy_puresky', 120, .8, (-.6, .4, .6), 3); nx = 120; v = [((i / nx - .5) * 1.4, (j / nx - .5) * 1.4, .012 * math.sin(i * .11 + j * .05) * math.cos(j * .09) + .004 * math.sin(i * .31 - j * .2)) for j in range(nx) for i in range(nx)]; mesh(v, [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nx - 1) for i in range(nx - 1)], tex('rough_linen', .5, tint=(.30, .62, .58))); base = lambda x, y: .012 * math.sin((x / 1.4 + .5) * nx * .11 + (y / 1.4 + .5) * nx * .05) * math.cos((y / 1.4 + .5) * nx * .09); f = lambda x, y: base(x, y) + .006 + .055 * math.exp(-(x * x + y * y * 1.6) / .010) if x * x + y * y * 1.5 < .030 * (1 + .12 * math.sin(math.atan2(y, x) * 5)) else None; bz = flat((.55, .24, .09), .38, metal=1); pile(f, 820, -.3, .3, -.25, .25, 'bz', bz, 1.25, .5)
    c = cam((0, -.6, .46), (0, 0, .02), 45, 5); path(c, n, ((.12, -.62, .30), (0, 0, .03)), ((-.05, -.46, .46), (0, 0, .03)), ease=False); mark('p', (0, 0, .05)); return (12, 60), 1.0, (1.02, 1, .96)
def atrium(nt=0):
    """your new house: pool in the living room, open roof above it"""
    mb = tex('marble_01', 3.2, rough=.12, tint=(1.0, .93, .84)); wh = tex('marble_01', 2.0, rough=.3, tint=(1.1, 1.06, 1.0)); wd = WOOD((.5, .34, .22)); box((0, 5, -.05), (11, 16, .1), mb); fr = fresco(); fr2 = fresco('#b8860f', '#2a1512', '#7d1f16', 1)
    for s in (-1, 1):
        for i in range(4): panel((s * 5.0, -.8 + i * 3.6, 2.1), 3.6, 4.2, fr if (i + (s > 0)) % 2 else fr2, (math.pi / 2, 0, -s * math.pi / 2))
        box((s * 5.1, 5, 2.1), (.15, 16, 4.2), wh); box((s * 4.97, 5, 4.25), (.3, 16, .22), wh, .02)
    f = facade(10.2, 4.3, [(3.1, 0, 4.0, 3.5, 0)], wh, .3); f.location = (-5.1, 12.3, 0); [panel((s * 3.5, 12.28, 2.1), 2.9, 4.2, fr2 if s > 0 else fr) for s in (-1, 1)]; column(-1.7, 12.1, 3.5, .22, wh); column(1.7, 12.1, 3.5, .22, wh)
    [column(x, y, 4.3, .30, wh) for x in (-1.9, 1.9) for y in (3.4, 7.8)]
    for c, d in (((0, .3, 4.5), (10.4, 5.4, .3)), ((0, 10.6, 4.5), (10.4, 4.6, .3)), ((-3.6, 5.6, 4.5), (3.2, 5.4, .3)), ((3.6, 5.6, 4.5), (3.2, 5.4, .3))): box(c, d, wd)
    [box((-4.5 + i * .9, 1.6, 4.30), (.14, 2.9, .16), wd) for i in range(11)]; blue = tex('old_mosaic_floor', 1.6, tint=(.35, .62, .70)); box((0, 5.6, .06), (3.1, 3.7, .14), wh, .03); box((0, 5.6, .135), (2.66, 3.26, .012), blue); wt = flat((.10, .34, .36), .03); wt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .45; box((0, 5.6, .15), (2.66, 3.26, .004), wt)
    put(proto('bust', ph('marble_bust_01'), h=.62), (-3.9, 8.9, 1.1), 20); lathe([(.22, 0), (.22, .1), (.16, .14), (.15, .98), (.21, 1.03), (.21, 1.1)], wh, (-3.9, 8.9, 0)); put(proto('hs', ph('horse_statue_01'), h=.6), (3.9, 8.9, 1.1), -30); lathe([(.22, 0), (.22, .1), (.16, .14), (.15, .98), (.21, 1.03), (.21, 1.1)], wh, (3.9, 8.9, 0)); [put(proto('cv' + k, ph('ceramic_vase_0' + k), h=.9), (x, y, 0), 0) for k, x, y in (('2', -4.3, 3.2), ('4', 4.3, 3.0))]; [put(proto('pt', ph('potted_plant_02'), h=1.2), (x, y, 0), a) for x, y, a in ((-2.6, 11.5, 0), (2.6, 11.5, 90), (-4.2, 6.0, 30), (4.2, 6.2, 200))]
    box((0, 18, -.06), (30, 12, .1), flat((.10, .20, .05), .95)); [put(proto('tr', ph('tree_small_02'), h=4.2), (x, y, 0), a) for x, y, a in ((-3, 18, 0), (2.4, 17, 120), (0, 21, 60), (5, 21, 200))]; [put(proto('sh', ph('shrub_02'), h=.9), (x, 15, 0), x * 90) for x in (-2, -1, 1.1, 2.2)]; box((0, 24, 2), (30, .3, 4), tex('plastered_wall_04', 2.6, tint=(1.1, .8, .5)))
def VL1(n):
    day(30, 1.0, (.30, .12, .9), 7.5); atrium(); area((0, -2.4, 3.4), (0, 5, 1), 420, 3, (1, .92, .82)); area((0, 11, 3.9), (0, 6, .5), 160, 2, (1, .95, .85)); mark('me', (-1.2, 2.2, 0)); mark('me2', (0, 8.4, 0)); mark('pool', (0, 5.6, .15)); c = cam((0, -2.2, 1.8), (0, 6, 1.5), 26); path(c, n, ((0, -2.6, .9), (0, 6, 2.3)), ((0, -.6, 2.1), (0, 6, 1.25))); return (20, 80), 1.05, (1.04, 1, .95)
def VL2(n):
    day(30, 1.0, (.30, .12, .9), 7.5); atrium(); area((0, .4, 3.4), (0, 8, 1.2), 320, 3, (1, .92, .82)); mark('me', (0, 4.2, 0)); cam((-.6, .2, 1.6), (.9, 9, 1.7), 34); return (20, 80), 1.05, (1.04, 1, .95)
def KIT(n):     # the toilet in the kitchen
    day(200, .6, (.45, -.8, .75), 2); pl = tex('plastered_wall_04', 2.4, tint=(.95, .78, .58)); st = tex('sandstone_blocks_04', 1.4, tint=(1, .88, .72)); wd = WOOD(); box((0, 1, -.05), (7, 5, .1), tex('sandstone_blocks_04', 2.2, tint=(.7, .6, .5))); box((0, 2.6, 1.6), (7, .2, 3.2), pl); box((-2.9, 1, 1.6), (.2, 5, 3.2), pl); box((2.9, 1, 1.6), (.2, 5, 3.2), pl); oven(-1.5, 1.9, 1.9, .9); box((-.1, 2.1, .45), (1.0, .8, .9), st, .02); [put(proto(k, ph(k), h=h), (x, y, z), a) for k, h, x, y, z, a in (('brass_pot_01', .28, -.3, 2.1, .9, 0), ('brass_pot_02', .22, .12, 2.0, .9, 60), ('ceramic_vase_01', .8, -2.6, .9, 0, 0), ('wicker_basket_01', .36, -2.3, .4, 0, 0))]
    sl = box((1.5, 1.95, .24), (1.5, 1.0, .48), st, .02); box((1.5, 1.92, .50), (1.6, 1.08, .06), tex('marble_01', 1, tint=(1.05, 1, .92)), .01); bpy.ops.mesh.primitive_cylinder_add(radius=.17, depth=.01, location=(1.5, 1.82, .534), vertices=48); bpy.context.object.data.materials.append(flat((.008, .006, .005), 1)); bpy.ops.mesh.primitive_torus_add(major_radius=.185, minor_radius=.018, location=(1.5, 1.82, .532)); bpy.context.object.data.materials.append(tex('marble_01', 1)); box((1.5, 2.42, 1.9), (1.4, .1, .05), wd); [put(proto(k, ph(k), h=.3), (x, 2.38, 1.92), 0) for k, x in (('brass_pot_02', 1.1), ('brass_vase_01', 1.5), ('ceramic_vase_03', 1.9))]; area((0, -2.4, 2.6), (.4, 1.9, .9), 190, 1.6, (1, .9, .78)); pt((2.4, 1.2, 2.3), 25); mark('me', (.55, 1.2, 0)); mark('hole', (1.5, 1.82, .54)); cam((.35, -2.3, 1.7), (.35, 2, 1.0), 30); return (12, 60), 1.05, (1.05, 1, .93)
def couch(x, y, yaw=0, W=2.6, c=(.50, .07, .06)):
    b = news(); g = GOLD(.35); wd = WOOD((.4, .24, .14)); cl = tex('rough_linen', .6, tint=(c[0] * 1.5, c[1] * 1.5, c[2] * 1.5)); box((0, 0, .34), (W, 1.0, .14), wd, .03); box((0, 0, .52), (W - .06, .98, .26), cl, .09); box((0, .50, .72), (W, .12, .62), wd, .05); [lathe([(.05, 0), (.07, .05), (.035, .1), (.06, .18), (.03, .25), (.05, .28)], g, (sx * (W / 2 - .12), sy * .4, 0), 20) for sx in (-1, 1) for sy in (-1, 1)]
    for i, cc in enumerate(((.75, .50, .12), (.16, .25, .34), (.75, .50, .12))): o = box((-W * .32 + i * W * .32, .30, .80), (.52, .2, .36), tex('rough_linen', .5, tint=cc), .1); o.rotation_euler = (-.25, 0, (i - 1) * .1); o.modifiers['b'].segments = 5
    par(since(b), (x, y, 0), yaw)
def feast(x, y, yaw=0, s=1.0, big=1):
    b = news(); mb = tex('marble_01', 1.4, tint=(1.05, 1, .94)); lathe([(.30, 0), (.28, .05), (.08, .1), (.07, .36), (.16, .44)], GOLD(.3), (0, 0, 0)); lathe([(.001, .44), (.72, .44), (.74, .46), (.72, .49), (.001, .49)], mb, (0, 0, 0), 60); R = random.Random(3); pl = proto('cwp', ph('carved_wooden_plate'), h=.04)
    for a, r, k, h in ((.3, .45, 'food_pomegranate_01', .10), (.7, .48, 'food_pomegranate_01', .10), (.5, .32, 'food_apple_01', .08), (2.2, .45, 'food_pears_asian_01', .10), (2.6, .42, 'food_apple_01', .08), (3.0, .48, 'food_pears_asian_01', .1)): put(proto(k, ph(k), h=h), (r * math.cos(a), r * math.sin(a), .49), R.random() * 360)
    put(proto('gb', ph('brass_goblets'), h=.16), (-.42, -.30, .49), 0); put(proto('bv', ph('brass_vase_01'), h=.34), (.12, .40, .49), 0); loaves([(.45, -.25, .49), (-.15, .48, .49)], .8); lathe([(.001, 0), (.2, 0), (.24, .03), (.22, .03), (.001, .012)], GOLD(.2), (0, -.18, .49), 50); par(since(b), (x, y, 0), yaw, s)
def stand(x, y, h=1.5, L=26): g = GOLD(.3); lathe([(.20, 0), (.18, .03), (.03, .07), (.022, h * .5), (.035, h * .52), (.02, h * .55), (.02, h - .08), (.11, h - .03), (.12, h), (.001, h - .02)], g, (x, y, 0), 24); flame(x, y, h, 1.1, 26, L)
def DIN(n):     # your dinner
    dark(.25, (.9, .6, .4)); fr = fresco('#8f2318', '#15100e'); box((0, 2, -.05), (9, 8, .1), tex('old_mosaic_floor', 2.6, rough=.3, tint=(1, .88, .72))); [panel((-3 + i * 3.0, 4.4, 1.9), 3.0, 3.8, fr if i % 2 else fresco('#b07a10', '#1a100c', '#7d1f16', 1)) for i in range(3)]; [panel((s * 4.4, 1.4, 1.9), 6, 3.8, fr, (math.pi / 2, 0, -s * math.pi / 2)) for s in (-1, 1)]; box((0, 2, 3.9), (9, 8, .2), WOOD((.35, .22, .14))); [box((-4 + i * 1.0, 2, 3.75), (.16, 8, .2), WOOD((.45, .28, .18))) for i in range(9)]
    couch(0, 2.9, 0, 3.4); couch(-2.55, 1.0, 90, 2.8); couch(2.55, 1.0, -90, 2.8); feast(0, .9, 0, 1.15); [stand(x, y, 1.6, 30) for x, y in ((-2.5, 3.7), (2.5, 3.7))]; area((0, -2.6, 3.0), (0, 2, .7), 210, 2.4, (1, .80, .58)); mark('me', (0, 2.95, .55)); mark('l', (-2.3, 1.5, .5)); mark('r', (2.3, 1.5, .5)); mark('dish', (0, .7, .58)); cam((0, -2.9, 1.95), (0, 2, .95), 31); return (12, 60), 1.0, (1.05, .99, .92)
def DIS(n):     # the gold plate
    dark(.25, (.9, .6, .4)); box((0, 0, -.05), (3, 3, .1), tex('marble_01', .9, tint=(1.05, 1, .94))); lathe([(.001, 0), (.17, 0), (.205, .02), (.21, .03), (.19, .028), (.16, .010), (.001, .008)], GOLD(.18), seg=80); hn = flat((.75, .30, .02), .06); hn.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .85; lathe([(.001, .0135), (.12, .0135), (.135, .011)], hn, seg=60); put(proto('gb', ph('brass_goblets'), h=.17), (-.34, .18, 0), 0); [put(proto('food_pomegranate_01', ph('food_pomegranate_01'), h=.09), p, a) for p, a in (((.32, .22, 0), 0), ((.40, .14, 0), 90))]; flame(.1, .6, .1, 1, 20, 6); flame(-.5, .55, .1, 1, 20, 6); area((-.6, -.7, .8), (0, 0, 0), 9, .5, (1, .85, .65)); cam((0, -.62, .40), (0, .0, .03), 48, 5); mark('p', (0, 0, .012)); return (12, 60), 1.0, (1.05, 1, .92)
def rich(x, seed, tint, door=(.34, .16, .07), shut=0, nt=0, lit=0):
    """front of a rich house on the hill, 8 m wide, front at y = 0"""
    b = news(); pl = tex('plastered_wall_04', 2.6, tint=tint); wh = tex('marble_01', 2, tint=(1.08, 1.03, .95)); red = tex('plastered_wall_04', 2.6, tint=(.55, .14, .09)); wd = WOOD(door); f = facade(8, 4.6, [(3.1, 0, 1.8, 3.0, 0)], pl, .35); box((1.55, -.02, .6), (3.1, .06, 1.2), red); box((6.45, -.02, .6), (3.1, .06, 1.2), red); [column(x_, -.55, 3.3, .2, wh) for x_ in (2.75, 5.25)]; box((4, -.4, 3.5), (3.4, 1.1, .36), wh, .03); mesh([(2.2, -.98, 3.68), (5.8, -.98, 3.68), (4, -.98, 4.5), (2.2, 0, 3.68), (5.8, 0, 3.68), (4, 0, 4.5)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], wh, False)
    for s in (-1, 1): box((4 + s * .45, .2, 1.5), (.88, .09, 2.98), wd, .01); [box((4 + s * .45, .14, z), (.6, .03, .9), WOOD(tuple(c * 1.35 for c in door)), .02) for z in (.85, 2.1)]; bpy.ops.mesh.primitive_torus_add(major_radius=.09, minor_radius=.014, location=(4 + s * .16, .10, 1.42), rotation=(math.pi / 2, 0, 0)); bpy.context.object.data.materials.append(GOLD(.35))
    if shut: o = box((4, -.02, 1.6), (2.3, .06, .22), WOOD((.75, .58, .4))); o.rotation_euler = (0, .42, 0); o = box((4, -.05, 1.6), (2.3, .06, .22), WOOD((.75, .58, .4))); o.rotation_euler = (0, -.42, 0)
    for x_ in (1.3, 6.7): box((x_, -.01, 3.2), (.7, .08, .8), flat((1, .55, .2), .5, 3) if lit else flat((.03, .02, .015), .8)); [box((x_ + q, -.05, 3.2), (.04, .05, .8), flat((.08, .06, .05), .5, metal=.7)) for q in (-.2, 0, .2)]
    o = box((4, 1.2, 5.1), (8.5, 3.4, .16), ROOF()); o.rotation_euler = (.34, 0, 0); box((4, -.05, 4.62), (8.2, .34, .18), wh, .03); box((4, -.75, .08), (3.2, 1.0, .16), wh, .02); par(since(b), (x, 0, 0)); return b
def hill(nt=0, shut=(1, 2)):
    T = [(1.15, .88, .6), (1.05, .95, .8), (1.1, .7, .5), (1.1, .92, .7), (1.0, .75, .5)]; [rich(-20 + i * 8.1, i, T[i % 5], door=((.34, .16, .07), (.20, .22, .20), (.30, .10, .06))[i % 3], shut=i in shut, lit=(nt and i not in shut and i != 2)) for i in range(5)]; box((0, -4, -.1), (60, 8, .2), tex('cobblestone_large_01', 3.2, tint=(.8, .74, .68))); box((0, -.9, .02), (60, 1.8, .14), tex('sandstone_blocks_04', 1.8, tint=(.9, .82, .7)), .02); [put(proto('tr', ph('tree_small_02'), h=5.0), (x, 4.5, 0), x * 40) for x in (-15, -8, 1, 8, 16)]; [put(proto('pc', ph('planter_pot_clay'), h=.5), (x, -1.2, .09), 0) for x in (-5.4, -2.0, 2.7, 6.2)]
def HL1(n):     # morning at your door: the crowd
    day(100, .9, (-.55, -.55, .6), 4.4, (1, .80, .58)); hill(shut=()); mark('me', (.2, -.35, .16)); [mark(f'c{i}', (-3.6 + i * 1.02, -2.4 - (i % 3) * .55, 0)) for i in range(8)]; cam((.2, -8.6, 1.85), (.2, 0, 1.9), 30); return (18, 80), 1.05, (1.05, 1, .93)
def HL2(n):     # along the street: empty, empty, empty
    day(100, .9, (-.55, -.55, .6), 4.0, (1, .86, .68)); hill(shut=(1, 2, 3, 4)); mark('me', (-7.4, -3.2, 0)); mark('d1', (-3.9, 0, 1.6)); mark('d2', (4.2, 0, 1.6)); c = cam((-9, -6.4, 1.7), (2, -.5, 1.8), 30); path(c, n, ((-10.4, -5.6, 1.75), (-3.2, -.2, 1.75)), ((-4.0, -6.4, 1.75), (4.6, -.2, 1.75))); return (18, 80), 1.05, (1.04, 1, .95)
def HL3(n):     # night: knocking
    night(); hill(1, ()); mark('me', (.2, -.85, .16)); mark('me2', (1.1, -1.3, .1)); pt((-.9, -1.1, 2.9), 22); pt((1.4, -1.1, 2.9), 22); [flame(x, -.95, 2.55, .9, 24, 14) for x in (-1.0, 1.4)]; area((-4, -7, 5), (0, 0, 1.4), 90, 3, (.30, .48, 1)); cam((.2, -5.4, 1.65), (.2, 0, 1.75), 36); return (18, 90), 2.0, (.95, 1, 1.08)
def HL4(n):     # night street downhill, torches come
    night(1.2); street(lit=.3); [flame(s * 3.95, y, 2.6, 1, 24, 30) for s, y in ((-1, 3), (1, 7), (-1, 13), (1, 19))]; area((3, -4, 6), (0, 8, 0), 420, 3, (.30, .48, 1)); area((-2, 22, 9), (0, 40, 2), 900, 5, (.30, .48, 1)); mark('me', (0, 2.6, 0)); [mark(f's{i}', ((-1.5, 0, 1.5, -.8, .8)[i], (16, 15, 16.5, 19, 19.6)[i], 0)) for i in range(5)]; c = cam((0, -1.6, 1.6), (0, 9, 1.9), 32); path(c, n, ((.0, -1.9, 1.5), (0, 9, 1.95)), ((0, -.7, 1.6), (0, 9, 1.9)), ease=False); return (22, 120), 2.1, (.94, 1, 1.10)
def HL5(n):     # a small door with warm light
    night(); pl = tex('plastered_wall_04', 2.4, tint=(1.0, .72, .46)); box((0, -4, -.1), (30, 9, .2), tex('cobblestone_large_01', 3.2, tint=(.8, .74, .68))); f = facade(9, 4.4, [(4.0, 0, 1.05, 2.1, 1), (1.2, 1.3, 1.0, .8, 0)], pl, .3); f.location = (-4.5, 0, 0); box((0, .62, 1), (1.6, .02, 2.4), flat((1, .42, .12), .6, 1.0)); o = box((-.98, -.30, 1.02), (.05, .74, 2.04), WOOD(), .01); o.rotation_euler = (0, 0, -.5); pt((.05, .2, 1.5), 50, (1, .55, .22), .2); pt((0, -.5, 1.0), 9, (1, .55, .22), .2); sack(1.15, -.35, 0, 1.0, 10); put(proto('wb', ph('wicker_basket_01'), h=.4), (1.8, -.4, 0), 0); loaves([(1.8, -.4, .30), (1.72, -.3, .34)]); [put(proto('ceramic_vase_01', ph('ceramic_vase_01'), h=.8), (-2.2, -.4, 0), 0)]; area((-3, -5, 4), (0, 0, 1.2), 60, 2, (.28, .46, 1)); mark('her', (.05, .05, 0)); mark('me', (1.15, -1.6, 0)); cam((.25, -4.6, 1.5), (.25, 0, 1.35), 36); return (18, 90), 1.6, (.96, 1, 1.07)
def BKN(n):     # inside the bakery at night: oven, flour, door on the right
    dark(.10, (.25, .30, .45)); pl = tex('plastered_wall_04', 2.4, tint=(1.05, .78, .52)); red = tex('plastered_wall_04', 2.4, tint=(.58, .16, .10)); wd = WOOD((.6, .42, .28)); box((0, 1, -.05), (9, 7, .1), tex('sandstone_blocks_04', 2.2, tint=(.75, .65, .52))); f = facade(8, 3.4, [(5.7, 0, 1.3, 2.3, 0)], pl, .3); f.location = (-4, 3.0, 0); [box((s * 4.0, 1, 1.7), (.2, 6, 3.4), pl) for s in (-1, 1)]; [box((-3.6 + i * 1.2, 1, 3.3), (.18, 6, .22), wd) for i in range(7)]; box((0, 1, 3.47), (9, 6.4, .1), WOOD((.35, .24, .17))); oven(-2.45, 2.6, 2.2, 1.3)
    for z in (1.35, 1.9): box((.25, 2.76, z), (2.0, .42, .05), wd); loaves([(-.5 + i * .37, 2.74, z + .03) for i in range(5)], .95, int(z * 10))
    o = box((3.05, 2.35, 1.14), (.06, 1.24, 2.26), WOOD(), .01); box((2.35, 5.5, 1.6), (4, .1, 4), flat((.02, .045, .12), .9, .22)); [sack(x, y, 0, s, a) for x, y, s, a in ((-3.5, 1.2, 1.1, 0), (-3.1, .55, 1.0, 50), (1.25, 2.4, 1.05, 20), (3.5, 1.0, 1.0, 90))]; lathe([(.36, 0), (.38, .4), (.16, .62), (.14, .7), (.34, 1.0), (.36, 1.06), (.30, 1.06), (.1, .8)], tex('sandstone_blocks_04', .8, tint=(.5, .46, .44)), (-3.3, -.2, 0), 50); wh = tex('marble_01', 2, tint=(1.08, 1.03, .95)); box((.15, 1.75, .14), (.9, .9, .28), wh, .02); pt((0, .2, 2.7), 60, (1, .68, .36), .2); area((-1, -2.6, 2.6), (0, 2, 1.2), 90, 1.8, (1, .78, .52)); area((3, 4.6, 2.2), (1.5, 1, .8), 50, .8, (.45, .62, 1)); mark('me', (.15, 1.75, .28)); mark('her', (-1.15, 1.4, 0)); mark('gd', (2.15, 1.7, 0)); mark('gd2', (2.5, 3.3, 0)); cam((.1, -2.9, 1.55), (.1, 2, 1.35), 30); return (12, 60), 1.15, (1.05, 1, .93)
def palace(night_=0):
    wh = tex('marble_01', 2.4, rough=.25, tint=(1.08, 1.02, .95)); pr = flat((.16, .03, .07), .18); g = GOLD(.28); fl = tex('marble_tiles', 2.6, rough=.07, tint=(1.0, .90, .80)); box((0, 9, -.05), (15, 30, .1), fl); box((0, 7, .006), (2.3, 24, .012), tex('rough_linen', .7, tint=(1.0, .10, .10)))
    for s in (-1, 1):
        [column(s * 4.0, y, 6.2, .40, wh, g) for y in (0, 3.4, 6.8, 10.2, 13.6)]; box((s * 4.0, 7, 6.45), (1.3, 30, .5), g, .04); box((s * 6.9, 9, 3.4), (.2, 30, 7), tex('marble_01', 3, tint=(.75, .30, .26))); [panel((s * 6.78, .2 + i * 3.4, 2.9), 2.6, 4.0, fresco('#8f2318', '#15100e', '#f0c050', i % 2), (math.pi / 2, 0, -s * math.pi / 2)) for i in range(5)]; [stand(s * 3.1, y, 1.7, 60) for y in (1.7, 8.5, 15.2)]
    for i in range(7):        # gold ceiling with open squares
        for j in range(3):
            x, y = -2.6 + j * 2.6, -.2 + i * 2.6; box((x, y + 1.3, 6.85), (2.6, .22, .34), g, .03); box((x + 1.3, y, 6.85), (.22, 2.6, .34), g, .03)
            if not ((i + j) % 3 == 1 and i < 5): box((x, y, 7.0), (2.4, 2.4, .05), flat((.10, .02, .05), .5)); lathe([(.001, 0), (.3, -.02), (.5, .06), (.001, .08)], g, (x, y, 6.9), 16)
            else: box((x, y, 8.6), (3, 3, .05), flat((1, .86, .62), .5, 1.1)); o = box((x + .95, y, 6.35), (.08, 2.2, 1.0), g, .01)
    box((0, 17.4, 3.5), (14, .3, 7), tex('marble_01', 3, tint=(.55, .16, .14))); [box((0, 15.9 - i * -.25, .12 + i * .2), (5.4 - i * .7, 2.6 - i * .5, .24), wh, .02) for i in range(4)]; lathe([(2.4, 0), (2.4, .1), (2.2, .12)], GOLD(.5), (0, 17.22, 3.9), 80).rotation_euler = (math.pi / 2, 0, 0); [box((2.1 * math.cos(a), 17.15, 3.9 + 2.1 * math.sin(a)), (.09, .05, 1.5), g) for a in ()]
    for k in range(24): a = k * math.pi / 12; o = box((1.55 * math.cos(a), 17.10, 3.9 + 1.55 * math.sin(a)), (1.1, .05, .09), g); o.rotation_euler = (0, -a, 0)
    dr = tex('rough_linen', .7, tint=(.75, .06, .09))
    for s in (-1, 1):
        n_ = 40; v = []
        for k in range(8): u = k / 7; v += [(s * (2.9 + (2.6 - .7 * math.sin(math.pi * min(1, u * 1.1))) * i / n_), 16.9 + .13 * math.sin(i * .95), 6.6 * (1 - u) + .05) for i in range(n_ + 1)]
        mesh(v, [(k * 41 + i, k * 41 + i + 1, (k + 1) * 41 + i + 1, (k + 1) * 41 + i) for k in range(7) for i in range(40)], dr)
    z = .84; rd = tex('rough_linen', .6, tint=(.8, .07, .1)); box((0, 16.5, z + .25), (1.5, .9, .5), g, .04); box((0, 16.42, z + .54), (1.25, .8, .14), rd, .06); box((0, 16.95, z + 1.15), (1.5, .14, 2.1), g, .05); box((0, 16.86, z + 1.15), (1.2, .08, 1.7), rd, .05); [box((s * .76, 16.5, z + .78), (.16, .9, .12), g, .04) for s in (-1, 1)]; [lathe([(.001, 0), (.09, .04), (.12, .12), (.09, .2), (.001, .24)], g, (s * .7, 16.95, z + 2.2), 24) for s in (-1, 1)]
def PL1(n):
    dark(.3, (1, .72, .45)); palace(); area((0, -3, 5.5), (0, 8, 1), 900, 4, (1, .84, .62)); area((0, 11, 6.2), (0, 15.5, 1.5), 260, 2, (1, .88, .66)); couch(-2.35, 4.8, 90, 2.6, (.16, .22, .34)); couch(2.35, 4.8, -90, 2.6, (.16, .22, .34)); couch(-2.35, 8.6, 90, 2.6); couch(2.35, 8.6, -90, 2.6); mark('me', (0, 3.2, 0)); mark('nero', (0, 15.4, .84)); mark('g1', (-2.2, 5.3, .5)); mark('g2', (2.2, 5.3, .5)); mark('g3', (-2.2, 9, .5)); mark('g4', (2.2, 9, .5)); mark('s1', (-1.9, 13.9, 0)); mark('s2', (1.9, 13.9, 0)); c = cam((0, -2.5, 2), (0, 12, 2.5), 26); path(c, n, ((0, -2.8, 1.7), (0, 9, 5.6)), ((0, -1.9, 1.9), (0, 12, 2.2))); return (22, 90), 1.0, (1.05, .99, .92)
def PL2(n):     # Nero
    dark(.3, (1, .72, .45)); palace(); area((-1.5, 11.5, 4.5), (0, 16, 1.8), 260, 2, (1, .86, .64)); area((3, 13, 3), (0, 16.5, 1.8), 120, 1, (1, .7, .45)); mark('nero', (0, 15.35, .60)); mark('sit', (0, 16.1, .30)); cam((0, 11.2, 1.95), (0, 16.5, 2.35), 40); return (14, 60), 1.0, (1.05, .99, .92)
def PL3(n):     # the guests, seen from the throne
    dark(.3, (1, .72, .45)); palace(); box((0, -5.6, 3.5), (14, .3, 7), tex('marble_01', 3, tint=(.55, .16, .14))); box((0, -5.3, 2.1), (2.6, .2, 4.2), flat((.5, .3, .08), .35, metal=.8)); area((0, 12, 5), (0, 5, .8), 620, 3, (1, .84, .62)); [couch(s * 2.5, y, -s * 90, 2.4, c) for s in (-1, 1) for y, c in ((2.2, (.16, .22, .34)), (5.4, (.5, .07, .06)))]; mark('me', (0, 7.0, 0)); mark('g1', (-2.3, 5.2, .45)); mark('g2', (2.3, 5.2, .45)); mark('g3', (-2.2, 2.4, .45)); mark('g4', (2.2, 2.4, .45)); mark('ex', (0, -3.4, 0)); cam((0, 10.9, 1.75), (0, 2, 1.55), 32); return (18, 80), 1.0, (1.05, .99, .92)
def MAP(n):     # a letter / map on a dark table, seen from above
    dark(.25, (.9, .7, .5)); box((0, 0, -.05), (3, 3, .1), tex('wood_table_worn', 1.1, tint=(.6, .45, .36))); pa = flat((.80, .62, .38), .9); N, L = pa.node_tree.nodes, pa.node_tree.links; wv = N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value = 42; wv.inputs['Distortion'].default_value = 2.5; cr = N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.68, .48, .26, 1); cr.color_ramp.elements[1].color = (.86, .69, .45, 1); tc = N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'], wv.inputs['Vector']); L.new(wv.outputs['Color'], cr.inputs[0]); L.new(cr.outputs[0], N['Principled BSDF'].inputs['Base Color']); nx, ny = 60, 40; v = [((i / nx - .5) * 1.18, (j / ny - .5) * .70 + .004 * math.sin(i * .8), .002 + .05 * max(0, abs(i / nx - .5) * 2 - .88) ** 1.0 * 4) for j in range(ny + 1) for i in range(nx + 1)]; mesh(v, [(j * 61 + i, j * 61 + i + 1, (j + 1) * 61 + i + 1, (j + 1) * 61 + i) for j in range(ny) for i in range(nx)], pa); flame(-.78, .36, .06, 1, 16, 5); put(proto('bv', ph('brass_goblets'), h=.15), (.74, .34, 0), 0); pile(lambda x, y: .002, 16, .62, .82, -.36, -.1, tilt=.03, s=1.3, deep=.2); area((-.8, .2, 1.1), (0, 0, 0), 12, .6, (1, .84, .62)); cam((0, -.001, 1.28), (0, 0, 0), 36); mark('p', (0, 0, 0)); return (12, 60), 1.0, (1.04, 1, .94)
def CTY(n):     # the burned city and the golden palace
    sky('qwantani_dusk_2_puresky', 150, 1.1, (-.7, .35, .28), 4.2, (1, .62, .34), 1.5); R = random.Random(4); box((0, 90, -.5), (400, 400, 1), tex('sandstone_blocks_04', 9, tint=(.28, .22, .2))); bk = [flat(c, .95) for c in ((.05, .042, .04), (.09, .07, .06), (.14, .10, .08))]; wa = [tex('plastered_wall_04', 3, tint=t) for t in ((.5, .36, .25), (.35, .27, .22), (.7, .5, .34))]; rf = ROOF()
    for i in range(430):
        x, y = R.uniform(-95, 95), R.uniform(8, 170)
        if abs(x) < 34 and 62 < y < 118 or abs(x - .1 * y) < 2.5: continue
        W, D, h = R.uniform(4, 8), R.uniform(4, 8), R.uniform(3, 10); ya = R.uniform(-.25, .25)
        if R.random() < .62:      # ruin: broken walls
            for s in (-1, 1):
                for q in range(3): o = box((x + s * W / 2, y - D / 2 + D * q / 2.6 + .8, h * (.2 + .25 * R.random())), (.4, D / 2.8, h * (.4 + .5 * R.random())), R.choice(bk))
            box((x, y + D / 2, h * .3), (W, .4, h * .6), R.choice(bk)); [setattr(box((x + R.uniform(-W / 2, W / 2), y, h * .35), (.2, .2, h * .9), bk[0]), 'rotation_euler', (R.uniform(-.5, .5), R.uniform(-.5, .5), 0)) for _ in range(2)]
        else: o = box((x, y, h / 2), (W, D, h), R.choice(wa)); o.rotation_euler = (0, 0, ya); o = box((x, y, h + .3), (W + .6, D + .6, .5), rf); o.rotation_euler = (.1, 0, ya)
    g = GOLD(.3); wh = tex('marble_01', 5, tint=(1.15, 1.02, .88)); wd = WOOD((.6, .42, .28)); [box((0, 90, 1 + i * 1.2), (62 - i * 3, 46 - i * 3, 1.2), wh) for i in range(3)]; [column(-26 + i * 4, 70.5, 12, .95, wh, g, z=4) for i in range(14)]; box((0, 84, 17), (58, 30, 2.2), g, .2); box((0, 88, 10), (50, 26, 13), tex('marble_01', 6, tint=(1.0, .72, .5))); [column(-12 + i * 4.8, 76, 9, .8, wh, g, z=18) for i in range(6)]; box((0, 84, 27.8), (30, 18, 1.6), g, .2); mesh([(-16, 74.4, 28.6), (16, 74.4, 28.6), (0, 74.4, 34.5), (-16, 94, 28.6), (16, 94, 28.6), (0, 94, 34.5)], [(0, 1, 2), (0, 2, 5, 3), (1, 4, 5, 2)], g, False); lathe([(9, 0), (8.8, 2), (7.2, 5.4), (4, 7.8), (.01, 8.6)], g, (0, 104, 30), 60)
    for s in (-1, 1):       # wooden scaffolding + crane
        for i in range(5): [box((s * (29 + k * 2.6), 69.5, 9 + 0), (.25, .25, 18), wd) for k in (0, 1)]; box((s * 30.3, 69.5, 3.5 + i * 3.6), (3.4, .9, .25), wd)
        o = box((s * 24, 72, 27), (.5, .5, 20), wd); o.rotation_euler = (0, s * .5, 0); box((s * 28.8, 72, 31), (.08, .08, 9), wd); box((s * 28.8, 72, 26), (1.6, 1.6, 1.4), wh)
    c = cam((0, -34, 30), (0, 90, 12), 38); path(c, n, ((-9, -30, 27), (0, 90, 12)), ((5, -18, 24), (0, 90, 15)), ease=False); return (70, 330), 1.15, (1.06, .98, .90)
def ROM(n):     # your own bedroom today
    sky('kloofendal_48d_partly_cloudy_puresky', 120, 1.5, (-.25, .9, .55), 5, (1, .9, .74), 1); pl = tex('painted_plaster_wall', 2.2, tint=(1.15, .98, .74)); wh = flat((.8, .8, .78), .5); wd = tex('wood_floor_deck', 1.9, rough=.4, tint=(.9, .7, .5)); box((0, 1, -.05), (7, 7, .1), wd); f = facade(6.4, 2.9, [(3.9, .95, 1.5, 1.35, 0)], pl, .2); f.location = (-3.2, 3.0, 0); [box((s * 3.2, 1, 1.45), (.15, 6, 2.9), pl) for s in (-1, 1)]; box((0, 1, 2.95), (7, 7, .1), wh)
    for c, d in (((1.45, 2.98, .93), (1.75, .2, .06)), ((1.45, 3.02, 2.32), (1.66, .1, .08)), ((.69, 3.02, 1.62), (.08, .1, 1.4)), ((2.21, 3.02, 1.62), (.08, .1, 1.4)), ((1.45, 3.05, 1.62), (.05, .06, 1.35)), ((1.45, 3.05, 1.62), (1.5, .06, .05))): box(c, d, wh, .01)
    hb = WOOD((.75, .55, .38)); bl = tex('rough_linen', .6, tint=(.30, .85, .72)); ln = tex('rough_linen', .5, tint=(1.15, 1.15, 1.2)); box((-.9, 2.86, .75), (2.1, .1, 1.5), hb, .03); box((-.9, 1.75, .25), (2.0, 2.2, .4), hb, .03); box((-.9, 1.75, .55), (1.95, 2.15, .3), ln, .1); nx, ny = 70, 60; v = [(-.9 + (i / nx - .5) * 2.16, .62 + j / ny * 1.35, .74 + .025 * math.sin(i * .27 + j * .15) * math.cos(j * .21) + .05 * math.exp(-((i - 35) / 12) ** 2) - .5 * max(0, abs(i / nx - .5) * 2 - .90) * 4 - .45 * max(0, .08 - j / ny) * 9) for j in range(ny + 1) for i in range(nx + 1)]; mesh(v, [(j * 71 + i, j * 71 + i + 1, (j + 1) * 71 + i + 1, (j + 1) * 71 + i) for j in range(ny) for i in range(nx)], bl); [setattr(box((x, 2.55, .92), (.75, .24, .46), ln, .12), 'rotation_euler', (-.3, 0, 0)) for x in (-1.38, -.42)]
    put(proto('ns', ph('painted_wooden_nightstand'), h=.6), (.55, 2.7, 0), 0); put(proto('dl', ph('desk_lamp_arm_01'), h=.5), (.55, 2.7, .6), 200); ch = '<svg xmlns="http://www.w3.org/2000/svg" width="900" height="900"><rect width="900" height="900" fill="#10241f"/>' + ''.join(f'<path d="M0 {150 * i} H900" stroke="#1f4038" stroke-width="4"/>' for i in range(6)) + '<path d="M40 760 L160 640 L250 700 L380 500 L470 560 L600 330 L700 390 L860 130" fill="none" stroke="#3fe08a" stroke-width="26" stroke-linejoin="round"/><path d="M860 130 l-90 10 l70 70z" fill="#3fe08a"/></svg>'; panel((-2.45, 2.985, 1.75), .8, .8, ch); [box((-2.45 + a, 2.97, 1.75 + b), d, flat((.03, .03, .03), .4)) for a, b, d in ((.41, 0, (.03, .04, .85)), (-.41, 0, (.03, .04, .85)), (0, .41, (.85, .04, .03)), (0, -.41, (.85, .04, .03)))]; put(proto('pt', ph('potted_plant_02'), h=1.1), (2.7, 2.5, 0), 0); area((.5, -1.8, 2.4), (-.6, 2, .9), 260, 2, (1, .95, .88)); mark('me', (-.9, 2.35, .25)); cam((-.1, -1.9, 1.55), (-.25, 2.2, 1.15), 31); return (12, 60), 1.0, (1.02, 1, .97)
