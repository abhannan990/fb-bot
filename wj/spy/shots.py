"""WHAT IF YOU WERE A SPY: the opening, 14 moving shots. python shots.py OUT PART PARTS [scale spp step shots]. People move on twos (drawn look), the camera moves every frame."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import house as hs; from house import *; import film as fm; from film import path, ease, mix, FPS
CB = []
two = lambda f: f - f % 2
def rig(E, hold=True):
    """hold every recorded pose for two frames"""
    a = bpy.data.objects[E['arm']]
    for c in a.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation = 'CONSTANT'
    return E
def who(n, name, loc, yaw=0, clip='q_Idle_Loop', at=0, **k): return rig(toon(name, loc, yaw, clip, at, range(0, n + 1, 2), **k))
def face(E, name, fn):
    """fn(seconds) -> face dict; the drawing is swapped frame by frame"""
    nd = next(x for x in bpy.data.materials[E['facemat']].node_tree.nodes if x.type == 'TEX_IMAGE')
    def g(f): nd.image = face_img(name, fn(two(f) / FPS))
    CB.append(g)
def blink(t, *at):
    for a in at:
        if a <= t < a + .07 or a + .13 <= t < a + .2: return .5
        if a + .07 <= t < a + .13: return 1
    return 0
def turn(E, fn):
    """extra head turn over time, degrees (nod, turn, tilt)"""
    G = bpy.data.objects[E['head']]; B = G.matrix_basis.copy()
    def g(f): a = fn(two(f) / FPS); G.matrix_basis = B @ mu.Euler([math.radians(v) for v in (a[0], a[2], a[1])]).to_matrix().to_4x4()
    CB.append(g)
def slide(o, fn): CB.append(lambda f: setattr(o, 'location', fn(f / FPS)))
def svgplane(W, H, svg, loc, rot=(0, 0, 0), rough=.6):
    o = poster(0, 0, 0, W, H, svg, (0, 0, 0)); o.location = loc; o.rotation_euler = rot; o.active_material.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = rough; return o
SV = lambda w_, h_, b: f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w_} {h_}" width="{w_}" height="{h_}">{b}</svg>'
TX = lambda x, y, s, t, c='#222', a='middle', e='': f'<text x="{x}" y="{y}" font-family="DejaVu Sans" font-size="{s}" fill="{c}" text-anchor="{a}" {e}>{t}</text>'
def wet():
    m = flat((.02, .03, .04), .03)
    for x, y, r in ((.9, 2.2, .16), (.72, 1.95, .12), (.55, 1.75, .17), (.3, 1.5, .2), (.1, 1.62, .07), (.98, 1.98, .07)): bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=.004, location=(x, y, .003), vertices=40); o = bpy.context.object; o.scale = (1, .55, 1); o.data.materials.append(m)
def rim(e=1.0): area((-1.9, -.2, 2.2), (.3, 1.15, 1.2), 62 * e, .5, (.55, .70, 1)); area((1.9, 2.3, 2.0), (.3, 1.15, 1.2), 110 * e, .7, (.50, .68, 1)); area((-.3, -2.4, 2.5), (-.3, 2.4, 1), 30 * e, 2.5, (.35, .5, .9))
def raincb():
    """rain falls: every drop object named by outside() moves down and wraps"""
    D = [(o, o.location.copy()) for o in w.S.objects if o.get('drop')]
    def g(f):
        k = w.S.camera.location if w.S.camera else V((0, -9, 0))
        for o, p in D: o.location.z = (p.z - f / FPS * 7.5) % 4.2; o.hide_render = (o.location.xy - k.xy).length < 1.5
    CB.append(g)
# ---------------------------------------------------------------- shots
def S1(n):      # you are in
    bedroom(0, 1.5); outside(); raincb(); bed(); strip_light(); wet(); rim(); E = who(n, 'teen', (.42, 1.25, 0), -48, 'sneak', 24, face=dict(brow=.5), head=(-30, 6, 0), hood=True); face(E, 'teen', lambda t: dict(brow=.5, wide=1, look=(-4, 0), lid=blink(t, .55))); p0 = E.location.copy(); CB.append(lambda f: setattr(E, 'location', p0 + V((-.30, -.18, 0)) * two(f) / FPS * .5))
    c = cam((0, 0, 1), (0, 1, 1), 30, 7); path(c, n, ((-.62, -1.60, 1.34), (-.15, 1.8, 1.18)), ((-.42, -1.15, 1.32), (-.15, 1.8, 1.2)), fo=(.3, 1.15, 1.4)); return (3, 30), 'night'
def S1b(n):     # his eyes: nine seconds
    bedroom(0, 1.5); outside(); raincb(); strip_light(); rim(.8); E = who(n, 'teen', (.05, 1.15, 0), -14, 'q_Idle_Loop', 10, face=dict(brow=.5), hood=True, head=(-4, 0, 0)); face(E, 'teen', lambda t: dict(brow=.7 if t > .5 else .2, wide=1 if t > .5 else 0, look=((-5 if t > .5 else 3), 0), lid=blink(t, .36))); turn(E, lambda t: (0, -16 * ease((t - .4) / .25), 0))
    c = cam((0, 0, 1), (0, 1, 1), 62, 4); path(c, n, ((-.28, -.85, 1.54), (.02, 1.1, 1.50)), ((-.22, -.52, 1.55), (.02, 1.1, 1.50)), fo=(0, 1.0, 1.55)); return (3, 30), 'night'
def S2(n):      # the wet jacket goes under the bed
    dark(.03); fl = tex('wood_floor_deck', 1.9, rough=.3, tint=(.62, .5, .42)); box((0, 0, -.05), (8, 8, .1), fl); wd = tex('brown_planks_03', 1.2, tint=(.5, .42, .34)); box((0, -.4, .56), (4, 1.3, .3), wd); box((0, 3.2, 1.3), (8, .1, 3), tex('painted_plaster_wall', 2.2, tint=(.34, .42, .50))); box((1.05, .12, .2), (.09, .09, .42), wd)
    noise_sheet(-2, 2, .22, .50, lambda X, Y: .74 - np.clip((Y - .24) / .05, 0, 1) * .36 + folds(X, Y, 2, 40, .02), plaid(), .012)
    E = who(n, 'teen', (-.05, 1.28, 0), 4, 'q_Fixing_Kneeling', 12, face=dict(brow=.4, look=(0, 4)), top='#39404e', head=(10, 0, 0)); P, lo, st = grid((-.34, -.24, -.02), (.34, .24, .24), .008); d = ell(P, (0, 0, .07), (.28, .17, .085)); d = su(d, cap(P, (-.2, .05, .05), (.02, -.18, .06), .05, .045), .03); d = su(d, cap(P, (.22, .0, .05), (.06, -.17, .05), .05, .04), .03); d += .016 * np.sin(P[..., 0] * 38 + P[..., 1] * 25) * np.cos(P[..., 1] * 34); J = tomesh(d, lo, st, 'jacket'); J.data.materials.append(ink_mat('jk', '#2b3342')); d2 = ell(P, (-.04, -.05, .125), (.15, .10, .055)); H = tomesh(d2, lo, st, 'hd'); H.data.materials.append(ink_mat('jh', '#b8432c')); H.parent = J
    pos = lambda t: V((-.02, .78 - 1.02 * ease(t / .75), 0)); slide(J, pos); CB.append(lambda f: [reach(E, s, pos(min(f / FPS, .5)) + V((x, .20, .16)), (x, 0, .6)) for s, x in (('Left', .16), ('Right', -.16))])
    area((1.6, 2.6, 2.1), (0, .9, .2), 260, .6, (.5, .68, 1)); area((-1.3, -.3, .36), (0, .6, .1), 16, .3, (.66, .78, 1)); area((1.5, .9, 1.2), (0, .8, .2), 30, .4, (1, .74, .5)); c = cam((0, 0, 1), (0, 1, 1), 24, 5); path(c, n, ((-.28, -1.15, .17), (.02, .9, .27)), ((-.18, -.95, .15), (.02, .9, .25)), fo=(0, .4, .2)); return (3, 30), 'night'
def S3(n):      # the second phone lives behind the poster
    bedroom(0, 1.2); px, pz = -2.18, 1.55; P0 = [o for o in w.S.objects if o.name.startswith('Plane') and abs(o.location.x - px) < .01][0]; P0.hide_render = True; box((px, 2.582, 1.52), (.26, .012, .36), flat((.008, .008, .01), .9)); k = flat((.02, .02, .025), .3); ph_ = box((px, 2.565, 1.50), (.085, .016, .17), k, .006); scr = SV(300, 620, '<rect width="300" height="620" fill="#0b2a33"/>' + TX(150, 190, 34, 'NEW', '#9ff0e6') + TX(150, 240, 34, 'MISSION', '#9ff0e6') + '<rect x="40" y="330" width="220" height="70" rx="10" fill="#9ff0e6"/>' + TX(150, 378, 30, 'OPEN', '#0b2a33')); hole = [o for o in w.S.objects if o.type == 'MESH' and abs(o.location.x - px) < .001 and 2.56 < o.location.y < 2.584]; s = svgplane(.074, .153, scr, (px, 2.5565, 1.50), (math.pi / 2, 0, 0)); b = s.active_material.node_tree; i = next(x for x in b.nodes if x.type == 'TEX_IMAGE'); q = b.nodes['Principled BSDF']; b.links.new(i.outputs[0], q.inputs['Emission Color']); q.inputs['Emission Strength'].default_value = 2.2
    gl = area((px, 2.50, 1.5), (px, 1.0, 1.5), .5, .14, (.45, .95, 1)); H = bpy.data.objects.new('hinge', None); w.S.collection.objects.link(H); H.location = (px, 2.572, pz + .35); Q = P0.copy(); w.S.collection.objects.link(Q); Q.hide_render = False; Q.parent = H; Q.location = (0, 0, -.35); CB.append(lambda f: setattr(H, 'rotation_euler', (-math.radians(78 * (1 - ease((f / FPS - .75) / .30)) + 3.5 * math.sin(max(0, f / FPS - 1.05) * 22) * math.exp(-max(0, f / FPS - 1.05) * 7) * (f / FPS > 1.05)), 0, 0)))
    CB.append(lambda f: [setattr(o, 'hide_render', f / FPS > 1.0) for o in hole + [s, gl]]); area((-.9, .8, 2.3), (px, 2.5, 1.5), 15, .7, (.5, .66, 1)); c = cam((0, 0, 1), (0, 1, 1), 42, 5); path(c, n, ((-1.95, 1.55, 1.46), (px, 2.58, 1.51)), ((-2.05, 1.45, 1.48), (px, 2.58, 1.55)), fo=(px, 2.56, 1.5)); return (3, 30), 'night'
def S4(n):      # asleep, apparently
    bedroom(0, 1.2); outside(.8); raincb(); bed(True); E = lie_(n, dict(brow=.3, lid=0)); face(E, 'teen', lambda t: dict(brow=.3 if t < .8 else 0, look=(-4, 0), lid=0 if t < .62 else .5 if t < .72 else 1)); area((-.5, -2.0, 1.5), (.75, -.7, .75), 20, .5, (.55, .70, 1)); strip_light()
    c = cam((0, 0, 1), (0, 1, 1), 50, 4); path(c, n, ((.52, -2.3, .92), (.52, -.4, .80)), ((.58, -2.0, .90), (.58, -.4, .79)), fo=(.66, -.75, .78)); return (3, 30), 'night'
def lie_(n, fc): E = lie(fc, (4, 0, 0)); a = bpy.data.objects[E['arm']]; return E
def S5(n):      # two feet stop at the door
    bedroom(0, 1.8); strip_light(); k = flat((0, 0, 0), 1); X = [box((0, 2.52, .03), (.115, .05, .06), k) for _ in range(2)]
    for i, o in enumerate(X):
        o.visible_camera = False
        def g(f, o=o, i=i): t = f / FPS; u = [ease((t - .15) / .28), ease((t - .42) / .28)][i]; o.location = (-.55 - .62 * u + (-.23 if i == 0 else 0) * u - .0, 2.52, .03); o.hide_render = o.location.x > -.86
        CB.append(g)
    area((.8, .2, 1.6), (-1.3, 2.4, .4), 9, .6, (.5, .66, 1)); c = cam((0, 0, 1), (0, 1, 1), 35, 6); path(c, n, ((-.95, .55, .28), (-1.3, 2.6, .42)), ((-1.05, .85, .22), (-1.3, 2.6, .36)), fo=(-1.3, 2.5, .1)); return (3, 30), 'night'
def doorlight(D, a, b): pass
def S6(n):      # she looks at you
    D = bedroom(68, 1.15); outside(.8); raincb(); bed(True); E = lie_(n, dict(brow=.3)); face(E, 'teen', lambda t: dict(brow=.25, lid=1 if t < 1.25 else .5 if t < 1.35 else 0, look=(-5, 1))); M = who(n, 'mom', (-1.33, 2.92, 0), 22, 'q_Idle_Loop', 20, face=dict(brow=.8), head=(-2, 6, 0)); face(M, 'mom', lambda t: dict(brow=.8, mouth='sad', look=(3, 2), lid=blink(t, 1.5))); CB.append(lambda f: setattr(D, 'rotation_euler', (0, 0, math.radians(-68 * ease((f / FPS + .25) / .7)))))
    area((-.9, -2.0, 1.5), (.75, -.7, .75), 24, .6, (.55, .70, 1)); spot((-.55, .5, 1.75), (-1.33, 2.9, 1.3), 90, 30, (.66, .79, 1), .15, .8); area((-2.0, .6, 1.5), (-1.02, 1.9, 1.4), 14, .6, (.5, .68, 1)); c = cam((0, 0, 1), (0, 1, 1), 34, 7); path(c, n, ((.38, -2.6, 1.06), (.0, .6, 1.04)), ((.24, -2.25, 1.02), (-.04, .6, 1.0)), fo=(.3, .1, .8)); return (3, 30), 'night'
def S7(n):      # her face, and the light goes
    D = bedroom(68, 1.3); M = who(n, 'mom', (-1.27, 2.92, 0), 14, 'q_Idle_Loop', 30, face=dict(brow=.8), head=(-4, 8, 0)); face(M, 'mom', lambda t: dict(brow=.9 if t > .5 else .5, mouth='sad' if t > .4 else 'line', look=(3, 2) if t < 1.0 else (0, 5), lid=blink(t, .85))); turn(M, lambda t: (10 * ease((t - .95) / .35), 0, 0)); CB.append(lambda f: setattr(D, 'rotation_euler', (0, 0, math.radians(-68 + 62 * ease((f / FPS - 1.15) / .55)))))
    spot((-.7, .5, 1.75), (-1.27, 2.9, 1.5), 80, 30, (.66, .79, 1), .15, .8); c = cam((0, 0, 1), (0, 1, 1), 66, 6); path(c, n, ((-.72, .05, 1.47), (-1.28, 2.9, 1.31)), ((-.80, .40, 1.48), (-1.28, 2.9, 1.34)), fo=(-1.27, 2.8, 1.5)); return (3, 30), 'night'
def desk():
    dark(.02); box((0, 0, -.05), (3, 2, .1), tex('wood_table_001', 1.1, tint=(.7, .6, .5))); box((0, 1.4, 1), (6, .1, 3), tex('painted_plaster_wall', 2.2, tint=(.34, .42, .50))); rest('lamp', ph('desk_lamp_arm_01'), -.55, .42, 0, .75); rest('enc', ph('book_encyclopedia_set_01'), .25, .58, 0, .8); spot((-.42, .1, .85), (.0, 0, 0), 26, 75, (1, .80, .55), .05, .6); area((1.4, -.6, 1.2), (0, 0, 0), 7, .8, (.45, .62, 1))
def S8(n):      # the boy they think they have
    desk(); R = random.Random(4); L = ''.join(f'<path d="M90 {330 + i * 62} h{R.randint(330, 560)}" stroke="#3a4a78" stroke-width="5" opacity=".75"/><path d="M{690 + R.randint(-20, 20)} {306 + i * 62} l34 34 m0 -34 l-34 34" stroke="#c8281e" stroke-width="9" fill="none"/>' for i in range(10))
    for k, (g, x, y, a) in enumerate(((31, .19, .10, -16), (18, -.20, .08, 14), (23, .0, -.02, 3))): svgplane(.30, .40, SV(800, 1060, '<rect width="800" height="1060" fill="#98928a"/>' + TX(90, 130, 54, 'FINAL EXAM', '#2a2a30', 'start', 'font-weight="bold"') + '<path d="M90 190 h420" stroke="#888" stroke-width="3"/>' + L + f'<ellipse cx="640" cy="150" rx="120" ry="92" fill="none" stroke="#d0261c" stroke-width="12" transform="rotate(-8 640 150)"/>' + TX(640, 185, 96, g, '#d0261c', e='font-weight="bold" transform="rotate(-8 640 150)"')), (x, y, .003 + k * .003), (0, 0, math.radians(a)), .8)
    c = cam((0, 0, 1), (0, 1, 1), 38, 5); path(c, n, ((-.12, -.62, .52), (.0, .03, 0)), ((.02, -.50, .44), (.03, .05, 0)), fo=(0, 0, 0)); return (2, 20), 'night'
def S9(n):      # five languages
    desk(); D = [('PASSPORT', '#1d2f52'), ('PASSEPORT', '#5e1f2a'), ('REISEPASS', '#23402f'), ('PASAPORTE', '#4a2a52'), ('ПАСПОРТ', '#5a3a1e')]; X = [(-.24, .07, 12), (-.11, -.03, -7), (.02, .06, 5), (.14, -.04, -10), (.25, .07, 9)]
    for i, ((t, col), (x, y, a)) in enumerate(zip(D, X)):
        G = bpy.data.objects.new('g', None); w.S.collection.objects.link(G); b = box((0, 0, 0), (.125, .176, .008), flat(hx(col), .55), .002); b.parent = G; s = svgplane(.125, .176, SV(500, 704, f'<rect width="500" height="704" fill="{col}"/>' + TX(250, 130, 50, t, '#e2b95c', e='font-weight="bold"') + '<circle cx="250" cy="360" r="105" fill="none" stroke="#e2b95c" stroke-width="10"/><path d="M145 360 h210 M250 255 v210 M175 290 q75 50 150 0 M175 430 q75 -50 150 0" stroke="#e2b95c" stroke-width="7" fill="none"/><rect x="200" y="570" width="100" height="58" rx="10" fill="none" stroke="#e2b95c" stroke-width="8"/>'), (0, 0, .0045), (0, 0, 0), .5); s.parent = G; t0 = .05 + i * .26
        def g(f, G=G, x=x, y=y, a=a, t0=t0, i=i): u = min(1, max(0, (f / FPS - t0) / .2)); G.location = (x + (1 - u) * .15, y - (1 - u) * .5, .006 + i * .002 + .28 * (1 - u) ** 1.0 * (u < 1)); G.rotation_euler = ((1 - u) * .9, 0, math.radians(a + (1 - u) * 60)); [setattr(q, 'hide_render', f / FPS < t0 - .02) for q in G.children]
        CB.append(g)
    c = cam((0, 0, 1), (0, 1, 1), 36, 6); path(c, n, ((.05, -.62, .50), (.0, .02, 0)), ((.0, -.50, .46), (.0, .03, 0)), fo=(0, 0, 0)); return (2, 20), 'night'
def alley():
    dark(.05, (.10, .16, .28)); br = tex('red_brick_03', 2.4, tint=(.42, .44, .52)); box((0, 5, -.05), (14, 24, .1), tex('asphalt_02', 3, wet=1, tint=(.5, .55, .65)))
    for s in (-1, 1): fix(box((s * 3.1, 7, 4), (.4, 22, 8.2), br))
    fix(box((0, 19, 3), (8, .4, 7), br)); put(proto('lp', ph('street_lamp_01'), h=4.6), (1.9, 5.2, 0), 180); bpy.ops.mesh.primitive_uv_sphere_add(radius=.11, location=(1.9, 4.95, 4.15)); bpy.context.object.data.materials.append(flat((1, .68, .36), .4, 25)); spot((1.9, 4.9, 4.2), (.1, 2.4, .6), 1500, 80, (1, .70, .42), .12, .8); area((-2.4, 6.5, 3.2), (0, 2.4, 1.3), 260, .8, (.45, .62, 1)); rain(560, -2.6, 2.6, .2, 9, 0, 4.2)
    for o in w.S.objects:
        if o.name.startswith('Cube') and o.dimensions.x < .004: o['drop'] = 1
    for x, z in ((-1.2, 3.2), (.9, 4.6), (-.2, 5.9)): box((x, 18.75, z), (.7, .05, .9), flat((1, .62, .3), .5, 3))
    raincb()
def card(W=.21, H=.15, face_=None, back=None):
    G = bpy.data.objects.new('card', None); w.S.collection.objects.link(G); a = svgplane(W, H, back or SV(700, 500, '<rect width="700" height="500" fill="#d9d0bd"/>' + TX(350, 235, 74, 'TARGETS', '#8f1d18', e='font-weight="bold"') + '<rect x="130" y="150" width="440" height="120" fill="none" stroke="#8f1d18" stroke-width="9"/>' + TX(350, 370, 40, '3 DAYS', '#2b2b30')), (0, 0, .0006)); a.parent = G
    p = face_ or f'{os.path.dirname(os.path.abspath(__file__))}/parents.jpg'; bpy.ops.mesh.primitive_plane_add(size=1, location=(0, 0, -.0006), rotation=(0, math.pi, 0)); o = bpy.context.object; o.scale = (W, H, 1); m = bpy.data.materials.new('ph'); m.use_nodes = True; N = m.node_tree; i = N.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(p, check_existing=True); N.links.new(i.outputs[0], N.nodes['Principled BSDF'].inputs['Base Color']); N.nodes['Principled BSDF'].inputs['Roughness'].default_value = .35; o.data.materials.append(m); o.parent = G; return G
def S10(n):     # the man in the grey coat
    alley(); M = who(n, 'grey', (-.50, 2.5, 0), 62, 'q_Idle_Loop', 10, face=dict(brow=-.5), hood=True, head=(-6, 0, 0)); B = who(n, 'teen', (.48, 2.35, 0), -60, 'q_Idle_Loop', 60, face=dict(brow=.2), hood=True, head=(-10, 0, 0)); face(M, 'grey', lambda t: dict(brow=-.5, lid=max(.15, blink(t, 1.5)))); face(B, 'teen', lambda t: dict(brow=.3, look=(0, 5 if t > 1.3 else 0), lid=blink(t, 1.2))); G = card()
    def g(f):
        u = ease((two(f) / FPS - .55) / .6); p = V((-.22, 2.34, 1.02)) + V((.24, .0, .13)) * u; reach(M, 'Left' if 0 else 'Right', p + V((-.09, 0, 0)), (-.3, -.3, -1)); G.location = p; G.rotation_euler = (math.radians(68), math.radians(-8), math.radians(8)); v = ease((two(f) / FPS - 1.15) / .45)
        if v > 0: reach(B, 'Left', V((.40, 2.2, .95)).lerp(p + V((.10, 0, -.01)), v), (.3, -.3, -1))
    CB.append(g); area((-.2, .2, 2.4), (0, 2.4, 1.3), 30, .9, (.55, .68, 1)); c = cam((0, 0, 1), (0, 1, 1), 36, 6); path(c, n, ((-.35, -.35, 1.32), (.02, 2.4, 1.28)), ((.16, .05, 1.36), (.0, 2.4, 1.32)), fo=(0, 2.4, 1.3)); return (4, 40), 'night'
def S11(n):     # TARGETS
    alley(); B = who(n, 'teen', (.1, 2.6, 0), 0, 'q_Idle_Loop', 60, face=dict(brow=.3), hood=True); G = card(.24, .17); G.rotation_euler = (math.radians(72), 0, math.radians(-4)); CB.append(lambda f: (setattr(G, 'location', V((.08, 2.06, 1.30)) + V((0, 0, .004 * math.sin(two(f) * .4)))), reach(B, 'Right', (-.05, 2.10, 1.25), (-.4, 0, -1)), reach(B, 'Left', (.21, 2.10, 1.25), (.4, 0, -1)))); area((-.5, .9, 2.0), (.1, 2.1, 1.3), 16, .5, (1, .82, .62)); c = cam((0, 0, 1), (0, 1, 1), 50, 5); path(c, n, ((.0, 1.18, 1.44), (.08, 2.1, 1.33)), ((.05, 1.34, 1.42), (.08, 2.1, 1.32)), fo=(.08, 2.06, 1.3)); return (3, 30), 'night'
def S12(n):     # her steps are gone
    bedroom(0, .0); outside(); raincb(); noise_sheet(-1.0, 1.0, .9, 1.9, lambda X, Y: .47 + folds(X, Y - 1.3, 2, 46, .018), plaid(), .012); box((0, 1.4, .24), (2.0, 1.0, .44), tex('brown_planks_03', 1.2, tint=(.5, .42, .34)), .02); E = who(n, 'teen', (.0, 1.02, .02), 0, 'q_Sitting_Idle_Loop', 20, face=dict(brow=.3), top='#39404e', head=(14, 0, 0)); face(E, 'teen', lambda t: dict(brow=.5, look=(-5, -2) if t < .8 else (0, 6), lid=blink(t, .7))); turn(E, lambda t: (-16 * (1 - ease((t - .7) / .35)), -20 * (1 - ease((t - .7) / .35)), 0)); G = card(.27, .193, f'{os.path.dirname(os.path.abspath(__file__))}/blank.png'); G.rotation_euler = (math.radians(112), 0, math.pi)
    CB.append(lambda f: (setattr(G, 'location', (-.07, .64, .93)), reach(E, 'Right', (-.18, .78, .96), (-1, .2, -.5)), reach(E, 'Left', (.04, .78, .96), (1, .2, -.5)))); spot((1.15, .2, 1.5), (0, .9, 1.0), 48, 70, (1, .76, .48), .06, .7); area((1.6, 2.2, 2.0), (0, 1.0, 1.2), 90, .6, (.5, .68, 1)); area((-1.9, .2, 1.8), (0, 1, 1), 14, .6, (.5, .66, 1)); c = cam((0, 0, 1), (0, 1, 1), 40, 6); path(c, n, ((-.55, -1.15, 1.20), (.0, 1.0, 1.05)), ((-.30, -.85, 1.22), (.0, 1.0, 1.08)), fo=(0, .85, 1.15)); return (3, 30), 'night'
def S13(n):     # the photograph turns over
    bedroom(0, .0); outside(); raincb(); G = card(.34, .243); G.location = (.55, .3, 1.35); spot((.0, -.9, 2.0), (.55, .3, 1.35), 30, 40, (1, .80, .56), .05, .8); area((1.6, -.6, 1.6), (.55, .3, 1.35), 2.5, .4, (.5, .68, 1)); CB.append(lambda f: setattr(G, 'rotation_euler', (math.radians(90), 0, math.pi * ease((f / FPS - .55) / .55)))); c = cam((0, 0, 1), (0, 1, 1), 44, 3.2); path(c, n, ((.50, -.42, 1.37), (.55, .3, 1.35)), ((.55, -.36, 1.355), (.55, .3, 1.35)), fo=(.55, .3, 1.35)); return (3, 30), 'night'
def S14(n):     # every day of your life
    kitchen(0); M = who(n, 'mom', (-.34, 1.35, 0), 10, 'q_Idle_Loop', 30, face={}, head=(-2, 0, 0)); D = who(n, 'dad', (.30, 1.50, 0), -9, 'q_Idle_Loop', 30, face={}, head=(-5, 0, 0)); face(M, 'mom', lambda t: dict(brow=.0, mouth='smile' if t > 1.5 else 'line', look=(0, 1), lid=blink(t, .9, 3.2))); face(D, 'dad', lambda t: dict(brow=-.2, mouth='smile' if t > 1.5 else 'line', look=(0, 2), lid=blink(t, .9, 3.3)))
    rest('tea', ph('tea_set_01'), -.34, .02, 10, .78); B = rest('bowl', ph('wooden_bowl_01'), .58, .02, 0, 1.0); [put(proto('ap', ph('food_apple_01')), (x, y, B.location.z + .03), x * 900) for x, y in ((.54, .0), (.63, .06), (.58, -.06))]; rest('cro', ph('croissant'), .16, -.14, 30); area((-1.6, -2.2, 2.4), (0, .8, 1.1), 130, 1.1, (1, .88, .72)); area((2.4, 1.2, 2.4), (.6, 1.9, 1.3), 30, .8, (1, .9, .75)); c = cam((0, 0, 1), (0, 1, 1), 40, 8); path(c, n, ((0, -1.55, 1.34), (0, .9, 1.34)), ((0, -.66, 1.46), (0, .9, 1.43)), fo=(0, 1.35, 1.4)); return (4, 60), 'warm'
PORTRAIT = 0
def S0(n):      # the picture on the photograph
    kitchen(); toon('mom', (-.26, 1.35, 0), 8, 'q_Idle_Loop', 30, face=dict(mouth='smile', brow=.1), head=(-4, 0, 4)); toon('dad', (.27, 1.5, 0), -8, 'q_Idle_Loop', 55, face=dict(mouth='smile', brow=.1), head=(-4, 0, 0)); area((-1.6, -2.2, 2.4), (0, .8, 1.3), 130, 1.1, (1, .9, .78)); cam((0, -.75, 1.46), (0, 1.4, 1.40), 46, 9); return (4, 60), 'warm'
T = [(0, 'S1'), (1.60, 'S1b'), (4.55, 'S2'), (6.15, 'S3'), (8.25, 'S4'), (9.65, 'S5'), (11.35, 'S6'), (13.45, 'S7'), (15.25, 'S8'), (18.30, 'S9'), (20.95, 'S10'), (25.50, 'S11'), (27.35, 'S12'), (29.70, 'S13'), (31.55, 'S14'), (36.3, None)]
LEN = {s: round(T[i + 1][0] * FPS) - round(t * FPS) for i, (t, s) in enumerate(T[:-1])}; LEN['S0'] = 1
def main():
    import cv2, comp; OUT, PART, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); a = sys.argv[4:] + ['100', '14', '1', ''][len(sys.argv[4:]):]; SC, SP, STEP = int(a[0]), int(a[1]), int(a[2]); only = a[3].split(',') if a[3] else [s for _, s in T[:-1]]; os.makedirs(OUT, exist_ok=True); TH = int(os.environ.get('THREADS', 0))
    F = [(s, f) for s in only for f in (range(0, LEN[s], STEP) if STEP > 0 else [int(LEN[s] * q) for q in (.12, .55, .92)])]; F = F[len(F) * PART // N:len(F) * (PART + 1) // N]; cur = None; x = f'/tmp/sp{os.getpid()}.exr'
    for s, f in F:
        if s != cur: w.LIB.clear(); CB.clear(); w.S = start(FPS); hs.S = w.S; mist, lk = globals()[s](LEN[s]); passes(); cur = s
        t0 = time.time(); w.S.frame_set(f); [g(f) for g in CB]; bpy.context.view_layer.update(); render(x, SC, SP, mist, threads=TH); cv2.imwrite(f'{OUT}/{s}_{f:04d}.jpg', comp.look(x, lk, EX.get(s, 1), seed=f), [1, 95]); print('FRAME', s, f, round(time.time() - t0, 1), flush=True)
EX = dict(S1=.85, S1b=.95, S6=1.1)
if __name__ == '__main__': main()
