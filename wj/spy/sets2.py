"""New places of the full spy film: classroom, street with the father's car, shop, attic, railway station; small props."""
from shots import *; import shots as sh
def CC(o, fn): CB.append(lambda f: fn(f / FPS, o))
CUT = {}; ZP = [None]      # CUT: seconds where the camera jumps closer and back, ZP: (times closer, point to look at)
def go(n, a, a1, b, b1, lens=40, fst=5, fo=None, sway=True, on=None):
    hp = None
    if on:      # keep this person's face in the middle
        f = int(n * .5); w.S.frame_set(f); [g(f) for g in CB]; bpy.context.view_layer.update(); G = bpy.data.objects[on['head']]; h = sum((G.matrix_world @ V(c) for c in G.bound_box), V()) / 8; d = V((h.x - (b[0] + b1[0]) / 2, 0, h.z - .01 - (b[2] + b1[2]) / 2)); a, a1, b, b1 = [tuple(V(q) + d) for q in (a, a1, b, b1)]; hp = h
    c = cam((0, 0, 1), (0, 1, 1), lens, fst); path(c, n, (a, a1), (b, b1), fo=fo or a1); K = CUT.get('t', []); z = ZP[0] or ((1.35, hp) if hp else None)
    if K and z:
        from bpy_extras.object_utils import world_to_camera_view as wc; st = {}
        def g(f):
            k = sum(f >= q for q in K); c.data.lens = lens; c.data.shift_x = c.data.shift_y = 0
            if k % 2:
                bpy.context.view_layer.update(); p = V(z[1](f / FPS) if callable(z[1]) else z[1]); u = wc(w.S, c, p)
                if callable(z[1]) or k not in st: st[k] = (u.x, u.y)
                u_, v_ = st[k]; m = z[0] * (1 + .05 * (f - K[k - 1]) / FPS); c.data.lens = lens * m; c.data.shift_x = (u_ - .5) * m; c.data.shift_y = (v_ - .5) * m * 9 / 16; c.data.dof.focus_distance = u.z
        CB.append(g)
    return c
def key(at, e=60, side=-1, c=(.55, .70, 1), d=1.5, up=.7, size=.5): at = V(at); return area(at + V((side * d, -d * .8, up)), at, e, size, c)
def back(at, e=60, side=1, c=(.5, .68, 1), d=1.3): at = V(at); return area(at + V((side * d, d, .9)), at, e, .5, c)
def talk(a, b, seed=1):
    """mouth while a line is spoken between seconds a and b"""
    R = random.Random(seed); S = [R.choice(('open', 'small', 'line', 'open', 'small')) for _ in range(99)]
    return lambda t: S[int(t * 7.5) % 99] if a <= t < b else 'line'
def cups(x, y, z=.78): return rest('tea', ph('tea_set_01'), x, y, 10, z)
def showat(objs, a, b=1e9): CB.append(lambda f: [setattr(o, 'hide_render', not (a <= f / FPS < b)) for o in objs])
def since(before): return [o for o in w.S.objects if o not in before]
def snap(): return set(w.S.objects)
def phone(svg, loc, rot, s=1.0, glow=2.6):
    g = bpy.data.objects.new('ph', None); w.S.collection.objects.link(g); b = box((0, 0, -.005), (.080 * s, .162 * s, .010), flat((.015, .015, .02), .25), .006); q = svgplane(.074 * s, .153 * s, svg, (0, 0, .0012)); m = q.active_material.node_tree; im = next(x for x in m.nodes if x.type == 'TEX_IMAGE'); p = m.nodes['Principled BSDF']; m.links.new(im.outputs[0], p.inputs['Emission Color']); p.inputs['Emission Strength'].default_value = glow
    for o in (b, q): o.parent = g
    g.location = loc; g.rotation_euler = rot; return g
def pscreen(*L, c='#8fe8f5', sub=''): return SV(480, 990, '<rect width="480" height="990" fill="#06141b"/>' + ''.join(TX(240, 420 + i * 86, 62, t, c, e='font-weight="bold"') for i, t in enumerate(L)) + TX(240, 900, 30, sub, '#3f7f8c'))
# ---------------------------------------------------------------- handwriting that appears
def notebook(lines, t0=.4, dt=.055, W=.62, H=.44, loc=(0, 0, .004)):
    """letters appear one after another, like a pen"""
    bg = '<rect width="1240" height="880" fill="#b9b09a"/>' + ''.join(f'<path d="M60 {150 + i * 92} h1120" stroke="#7d8aa0" stroke-width="3"/>' for i in range(8)) + '<path d="M170 0 v880" stroke="#a5423a" stroke-width="3"/>'
    full = [(y, s, t, c) for y, s, t, c in lines]; N = sum(len(a[2]) for a in full); P = []
    def svg(k):
        o = bg
        for y, s, t, c in full: u = t[:max(0, k)]; k -= len(t); o += f'<text x="210" y="{y}" font-family="DejaVu Serif" font-style="italic" font-weight="bold" font-size="{s}" fill="{c}" transform="rotate(-1.5 210 {y})">{u}</text>'
        return SV(1240, 880, o)
    for k in range(N + 1): P.append(svgplane(W, H, svg(k), loc, (0, 0, math.radians(-4))))
    CB.append(lambda f: [setattr(o, 'hide_render', i != min(N, max(0, int((two(f) / FPS - t0) / dt)))) for i, o in enumerate(P)]); return P
def table2(l=26, warm=(1, .80, .55)): dark(.02); box((0, 0, -.05), (3, 2, .1), tex('wood_table_001', 1.1, tint=(.7, .6, .5))); box((0, 1.4, 1), (6, .1, 3), tex('painted_plaster_wall', 2.2, tint=(.34, .42, .50))); spot((-.42, .1, .95), (.0, 0, 0), l, 80, warm, .05, .6); area((1.4, -.6, 1.2), (0, 0, 0), 7, .8, (.45, .62, 1))
# ---------------------------------------------------------------- people
CAST['st1'] = dict(CAST['teen'], style='teen', hair='#8a6a3a', hair2='#8a6a3a', top='#5d6b4a', iris='#5a4a30', skin='#e0a67e'); CAST['st2'] = dict(CAST['mom'], style='mom', hair='#2a1c16', hair2='#2a1c16', top='#7a3f46', h=1.64, bags=0, iris='#3a2a20', skin='#b97a55'); CAST['st3'] = dict(CAST['teen'], style='teen', hair='#5a2f1c', hair2='#5a2f1c', top='#3f5a78', iris='#4a6a4a')
CAST['agent'] = dict(CAST['mom'], style='mom', top='#23262e', leg='#1b1c22', bags=0)
# ---------------------------------------------------------------- classroom (students look at the camera)
def classroom():
    dark(.45, (.75, .80, .88)); pl = tex('painted_plaster_wall', 2.2, tint=(.66, .72, .68)); fl = tex('wood_floor_deck', 1.9, rough=.4, tint=(.7, .6, .5)); wd = flat((.62, .60, .55), .45); box((0, 1, -.05), (10, 10, .1), fl)
    H = [(-3.6, -2.2, 1.0, 2.5), (-1.7, -.3, 1.0, 2.5), (.3, 1.7, 1.0, 2.5), (2.2, 3.6, 1.0, 2.5)]; wall_y(4.4, -4.5, 4.5, 3.2, H, pl); [frame(*h, 4.4, wd) for h in H]; [box(((h[0] + h[1]) / 2, 4.46, 1.75), (.035, .04, 1.5), wd) for h in H]
    for x in (-4.5, 4.5): box((x, 1, 1.6), (.14, 7, 3.2), pl)
    box((0, 1, 3.25), (10, 7, .1), flat((.7, .7, .66), .9)); outlook(40, 1.5)
    for o in w.S.objects:
        if o.name.startswith('Plane') and o.location.y > 8.9: o.scale = (26, 9, 1)
    area((-2, 5.2, 2.6), (-.5, 1.0, .8), 420, 2.4, (1, .95, .85)); area((2.5, 5.2, 2.6), (1, 1.0, .8), 300, 2.4, (1, .95, .85)); area((0, -3.2, 2.9), (0, 1.5, .9), 190, 2.5, (.9, .95, 1))
DK = [(-1.7, .9), (0, .9), (1.7, .9), (-1.7, 2.6), (0, 2.6), (1.7, 2.6)]
def desks(L=DK):
    for x, y in L: put(proto('sd', ph('SchoolDesk_01')), (x, y, 0), 0); put(proto('sc', ph('SchoolChair_01')), (x, y + .48, 0), 0)
def sit(n, name, x, y, at=20, **k): return who(n, name, (x, y + .44, .02), 0, 'q_Sitting_Idle_Loop', at, **k)
# ---------------------------------------------------------------- street at night, the father's car
CARC = '#1c3550'
def car(x, y, yaw=0, lights=0, tail=0, col=None):
    """nose points to -y at yaw 0; lights = list to switch in callbacks"""
    O = imp(f'{ROOT}/glb/car.glb'); ms = [o for o in O if o.type == 'MESH']; bpy.context.view_layer.update(); P = [o.matrix_world @ V(c) for o in ms for c in o.bound_box]; lo = V([min(p[i] for p in P) for i in range(3)]); hi = V([max(p[i] for p in P) for i in range(3)]); d = hi - lo; s = 4.7 / max(d.x, d.y); e = bpy.data.objects.new('car', None); w.S.collection.objects.link(e); r = math.pi + (0 if d.y > d.x else math.pi / 2)
    for o in O:
        if o.parent is None: o.parent = e
    for m in {q.material for o in ms for q in o.material_slots if q.material and q.material.name.startswith('Paint')}: b = next(x for x in m.node_tree.nodes if x.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*hx(col or CARC), 1); b.inputs['Roughness'].default_value = .25
    c = (lo + hi) / 2; e.matrix_world = mu.Matrix.Translation((x, y, 0)) @ mu.Matrix.Rotation(math.radians(yaw) + r, 4, 'Z') @ mu.Matrix.Scale(s, 4) @ mu.Matrix.Translation((-c.x, -c.y, -lo.z)); return e, ms
def houses(y=14, seed=5, lit=((1.0, 2.2), (4.6, 3.2), (-3.1, 2.4)), n=10):
    R = random.Random(seed); br = tex('red_brick_03', 2.4, tint=(.30, .33, .42)); rf = flat((.03, .035, .05), .8)
    for i in range(n): x = -12 + i * 2.9; h = R.uniform(4.6, 6.4); fix(box((x, y, h / 2), (2.75, 2, h), br)); box((x, y - .1, h + .1), (2.9, 2.3, .22), rf); [box((x + dx, y - 1.01, z), (.62, .05, .95), flat((.02, .03, .05), .15)) for dx in (-.65, .65) for z in (1.5, 3.7) if z + .6 < h]
    for x, z in lit: box((x, y - 1.04, z), (.66, .05, .95), flat((1, .6, .25), .5, 4))
def street(rn=420, lamps=((-3.4, 6.5), (4.2, 11)), moon=1.0):
    dark(.05, (.10, .16, .28)); box((0, 8, -.05), (34, 40, .1), tex('asphalt_02', 3, wet=1, tint=(.5, .55, .65))); box((0, 12.4, .04), (34, 1.4, .12), tex('concrete_floor_worn_001', 2, tint=(.45, .48, .55)))
    for x, y in lamps: put(proto('lp', ph('street_lamp_01'), h=4.6), (x, y, 0), 180); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(x, y - .25, 4.15)); bpy.context.object.data.materials.append(flat((1, .68, .36), .4, 25)); spot((x, y - .3, 4.2), (x * .6, y - 2, 0), 1400, 95, (1, .70, .42), .12, .8)
    area((-5, 3, 6), (0, 8, 0), 620 * moon, 3, (.45, .62, 1))
    if rn: rain(rn, -5, 5, 1.5, 12, 0, 4.2)
    for o in w.S.objects:
        if o.name.startswith('Cube') and o.dimensions.x < .004: o['drop'] = 1
    raincb()
# ---------------------------------------------------------------- attic
def attic():
    dark(.02); pk = tex('brown_planks_03', 1.2, tint=(.55, .46, .38)); box((0, 1.5, -.05), (6, 7, .1), tex('wood_floor_deck', 1.9, tint=(.5, .42, .36))); box((0, 4.2, 1.6), (6, .1, 3.4), pk)
    for s in (-1, 1): o = box((s * 1.75, 1.5, 1.35), (.08, 7, 3.9), pk); o.rotation_euler = (0, -s * math.radians(42), 0); [setattr(box((s * 1.66, y, 1.32), (.10, .09, 3.8), flat((.12, .08, .05), .8)), 'rotation_euler', (0, -s * math.radians(42), 0)) for y in (-.6, .7, 2.0, 3.3)]
    K = [('bx', 'cardboard_box_01', -1.35, 2.9, 20, 1.0), ('bx', 'cardboard_box_01', -.7, 3.5, -8, 1.15), ('bx', 'cardboard_box_01', 1.25, 3.3, 35, 1.0), ('cr', 'wooden_crate_01', 1.7, 2.4, 12, 1.0), ('su', 'vintage_suitcase', .15, 3.55, 5, 1.0), ('rk', 'Rockingchair_01', -1.75, 1.75, 130, 1.0), ('ob', 'old_military_crate', .95, 3.75, 0, .9), ('ra', 'vintage_radio_transceiver', 1.7, 1.55, -60, 1.0)]
    [put(proto(a, ph(b)), (x, y, 0), r, s) for a, b, x, y, r, s in K]; area((0, 4.0, 2.4), (0, 2.6, 0), 14, .5, (.45, .62, 1)); area((-.9, -1.6, 1.6), (0, 2.5, .8), 16, .8, (.45, .6, 1))
# ---------------------------------------------------------------- railway station: platform along X, wall y 3.2, edge y -1.2, rails in front
def station(rn=300, lamps=(-3.6, 0, 3.6)):
    dark(.035, (.10, .16, .28)); co = tex('concrete_floor_worn_001', 2.2, wet=1, tint=(.55, .58, .66)); br = tex('red_brick_03', 2.4, tint=(.42, .42, .50)); mt = flat((.05, .085, .09), .4, metal=.6); box((0, 1.2, -.05), (40, 4.8, .1), co); box((0, -1.0, .004), (40, .12, .006), flat((.55, .42, .08), .7)); box((0, -4, -1.1), (40, 7, .1), flat((.03, .032, .036), .95)); box((0, -1.2, -.55), (40, .1, 1.0), co)
    for y in (-2.2, -3.6): box((0, y, -.95), (40, .07, .14), flat((.3, .3, .32), .25, metal=1))
    [box((i * .65 - 13, -2.9, -1.03), (.24, 2.3, .1), flat((.05, .04, .03), .9)) for i in range(40)]; fix(box((0, 3.3, 1.7), (40, .2, 3.5), br)); box((0, 1.6, 3.35), (40, 3.9, .14), flat((.045, .06, .065), .7))
    for x in (-5.4, -1.8, 1.8, 5.4): box((x, -.35, 1.65), (.14, .14, 3.3), mt, .01); box((x, -.35, .1), (.3, .3, .2), mt, .02); [setattr(box((x + s * .32, -.35, 3.0), (.07, .07, .85), mt, .01), 'rotation_euler', (0, s * .8, 0)) for s in (-1, 1)]
    for x in lamps: put(proto('hl', ph('hanging_industrial_lamp')), (x, 1.5, 2.45), 0); spot((x, 1.5, 2.38), (x, 1.9, 0), 520, 125, (1, .74, .45), .08, .7); bpy.ops.mesh.primitive_uv_sphere_add(radius=.05, location=(x, 1.5, 2.56)); bpy.context.object.data.materials.append(flat((1, .72, .4), .4, 30))
    put(proto('bn', ph('painted_wooden_bench')), (0, 2.80, -.07), 0); poster(-2.6, 3.19, 2.1, 1.7, .42, SV(1700, 420, '<rect width="1700" height="420" fill="#14272c"/><rect x="16" y="16" width="1668" height="388" fill="none" stroke="#b9b39a" stroke-width="10"/>' + TX(850, 275, 190, 'NORTHGATE', '#cfc8ac', e='font-weight="bold"'))); area((0, -6, 4.5), (0, 1.5, .6), 260, 4, (.45, .62, 1)); rain(rn, -6, 6, -4.5, -1.0, -1, 4.2) if rn else None
    for o in w.S.objects:
        if o.name.startswith('Cube') and o.dimensions.x < .004: o['drop'] = 1
    raincb()
