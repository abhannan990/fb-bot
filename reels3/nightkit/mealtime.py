"""Tiger crews and the meal-time angle: scenes. Low evening sun, muddy road. The enemy gun is always towards -y."""
import math, os, json
S = math.sin; C = math.cos; clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ss = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
_p = os.path.dirname(os.path.abspath(__file__)) + '/mealtime/'; _T, _W = json.load(open(_p + 'timeline.json')), json.load(open(_p + 'words.json'))
def word(i, k, n=0): r = [a for a, b, x in _W[i] if x.lower().strip('.,!?') == k]; return r[min(n, len(r) - 1)] - _T[i][0]
Q = math.pi / 4; L8 = _T[8][1] - _T[8][0]
HIT = {0: word(0, 'away'), 2: word(2, 'steel'), 4: word(4, 'eighteen'), 7: word(7, 'open'), 8: word(8, 'shells') + .25}   # seconds in the scene when a shell lands
MORE = [HIT[8] + .95, HIT[8] + 1.75]   # two more shells in the last scene (picture work only)
BACK = word(8, 'lunch') + .25   # the Tiger answers
def setup(E):
    V, bpy = E['V'], E['bpy']; E['G'] = E['Tank'](E['TIGER']); E['F'] = E['Tank'](E['FIREFLY'])
    for o in list(bpy.data.objects):
        if o.name.startswith('t.') or o.name == 't':
            if math.hypot(o.location.x, o.location.y) < 9.5 or abs(o.location.x) < 6.2 and o.location.y < 0: o.hide_render = True; o.location.x *= 1.7; o.hide_render = math.hypot(o.location.x, o.location.y) < 9
    E['MF'] = E['lamp']('mf', 'POINT', (1, .72, .38), 0, shadow_soft_size=.35); E['SP'] = E['lamp']('sp', 'POINT', (1, .62, .25), 0, shadow_soft_size=.12)
    m = bpy.data.materials.new('dial'); m.use_nodes = True; nt = m.node_tree; em = nt.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value = (1, .78, .30, 1); em.inputs[1].default_value = 2.2; nt.links.new(em.outputs[0], next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL').inputs['Surface'])
    v, f = [], []; z = lambda x, y: E['ground'](x, y) + .07   # a clock face lying on the ground around the tank
    def quad(a): k = len(v); v.extend((x, y, z(x, y)) for x, y in a); f.append((k, k + 1, k + 2, k + 3))
    R = 5.0
    for i in range(180): a, b = i * math.pi / 90, (i + 1) * math.pi / 90; quad([(R * S(a), R * C(a)), (R * S(b), R * C(b)), ((R + .09) * S(b), (R + .09) * C(b)), ((R + .09) * S(a), (R + .09) * C(a))])
    for i in range(60):
        a = i * math.pi / 30; r0 = R - (.75 if i % 5 == 0 else .28); w = .075 if i % 5 == 0 else .03; d, n = (S(a), C(a)), (C(a), -S(a)); k = 4
        for j in range(k): p, q = r0 + (R - r0) * j / k, r0 + (R - r0) * (j + 1) / k; quad([(d[0] * p + n[0] * w, d[1] * p + n[1] * w), (d[0] * p - n[0] * w, d[1] * p - n[1] * w), (d[0] * q - n[0] * w, d[1] * q - n[1] * w), (d[0] * q + n[0] * w, d[1] * q + n[1] * w)])
    E['DIAL'] = E['obj']('dial', E['mesh']('dial', v, f, False), m)
def frame(E, s, t):
    V, G, F, look = E['V'], E['G'], E['F'], E['look']; F.show(s == 8); E['DIAL'].hide_render = s != 6; yaw, tur, x, y, drv, rc = 0., None, 0., 0., 0., 0.; fog = {2: .013, 3: .0018, 6: .0018}.get(s, .0045); G.recoil(0); pts = {}; h = HIT.get(s); ago = t - h if h is not None else -9; jit = .004 * S(t * 27) + .003 * S(t * 41); rock = 0
    if ago > 0: rock = .022 * math.exp(-ago * 5) * S(ago * 16)
    front = lambda lx=-.35, lz=1.66: G.root.matrix_world @ V((lx, -2.62, lz))
    side = lambda: G.root.matrix_world @ V((-1.72, -.1, 1.45)); hit = front; fly = 46.; out = (V((-.75, -.25, .62)), 30.)   # where the shell goes after it bounces
    if s == 0: yaw = -Q * ss((t - .05) / 1.9); look((-.2 - .30 * t, -11.2 + .35 * t, 1.5), (-.25, -.6, 1.6), 42); hit = lambda: front(.55); out = (V((-.9, .25, .55)), 26.)
    elif s == 1: yaw = -Q + .03 * S(t); look((-3.9 + .25 * t, -5.3 + .05 * t, 1.05), (-1.05, -1.3, 1.45), 40); drv = .0
    elif s == 2: look((-8.2, -5.0 + .12 * t, 2.1), (0, -2.9 + .06 * t, 1.65), 46); hit = lambda: front(-.4, 1.62); out = None
    elif s == 3: yaw = -Q * ss((t - .15) / 1.5); look((0, 4.4, 12.2), (0, -.9, .6), 44)
    elif s == 4: yaw = -Q; look((-3.0 + .12 * t, -8.6, 1.15), (-.75, -1.5, 1.5), 38); hit = lambda: front(.55, 1.66); out = (V((-.95, .2, .50)), 26.)
    elif s == 5: yaw = 0; look((-.15 + .10 * t, -7.4 + .42 * t, 1.35), (.42, -2.6, 1.50), 30)
    elif s == 6: a, b = word(6, 'breakfast') - .15, word(6, 'lunch') - .25; yaw = Q * ss((t - a) / 1.0) - 2 * Q * ss((t - b) / 1.1); look((0, 7.3, 22.8), (0, -.75, 0), 46); pts = {f'n{i}': (-5.95 * S(i * math.pi / 6), -5.95 * C(i * math.pi / 6), .1) for i in range(12)}; pts.update(br=(6.3 * S(Q), -6.3 * C(Q), .1), lu=(-6.3 * S(Q), -6.3 * C(Q), .1), c=(0, 0, .1), en=(0, -7.6, .1))
    elif s == 7: yaw = -Q - Q * ss((t - .1) / 1.5); look((1.2 - .15 * t, -11.0 + .2 * t, 1.6), (.0, -.4, 1.5), 42); hit = lambda: G.root.matrix_world @ V((1.62, -.2, 1.45)) if yaw < 0 else side(); out = None
    elif s == 8:
        yaw = -Q; y = 0; d = t - BACK; rc = 0 if d < 0 else .5 * (clamp(d / .05) if d < .05 else 1 - ss((d - .05) / .55)); look((-2.3 + .1 * t, -11.6, 1.3), (-.35, -.8, 1.75), 40); F.show(False); hit = lambda: front(.55, 1.64); out = (V((-.9, .2, .6)), 26.)
    G.at(x, y, yaw, jit * .35 + rock, 0); tr = -yaw if tur is None else tur; lag = 0
    G.tur.rotation_euler = (0, 0, tr); G.recoil(rc); G.drive(yaw * 1.6); E['bpy'].context.view_layer.update()
    muz = lambda: G.tur.matrix_world @ G.muzzle; E['MF'].data.energy = E['SP'].data.energy = 0.
    if h is not None:   # the shell: straight in from the enemy, then off into the sky
        p = hit(); pts['hit'] = tuple(p); d = V((.05, -1, .012)); u = h - t; v = 150.
        if 0 < u < .30: pts['s0'] = tuple(p + d * v * u); pts['s1'] = tuple(p + d * v * (u + .020))
        elif u <= 0 and out and -u < .9: o = out[0].normalized(); pts['s0'] = tuple(p + o * out[1] * (-u)); pts['s1'] = tuple(p + o * out[1] * max(0, -u - .035))
        if ago >= 0: E['SP'].location = p + V((0, -.5, .2)); E['SP'].data.energy = 2600 * math.exp(-ago * 9)
    if s == 8:
        pts['muz'] = muz(); d = t - BACK
        if d >= 0: E['MF'].location = muz() + V((0, -.5, 0)); E['MF'].data.energy = 5200 * (1 if d < .05 else math.exp(-d * 16))
    if s == 3: pts['hit'] = front(.4); pts['nose'] = G.root.matrix_world @ V((0, -2.7, 1.3))
    E['setv'](flash=1., time=0, fog=fog, fire=0); E['FIRE'].data.energy = 0; E['MOON'].data.color = (1, .76, .50); E['MOON'].data.energy = {1: 3.2, 4: 4.2}.get(s, 5.2); E['sun'](E['MOON'], (-.75, -.42, .38)); E['BOLT'].data.color = (.62, .76, 1); E['BOLT'].data.energy = .9; E['sun'](E['BOLT'], (.6, -.35, .55))
    return dict(ago=round(ago, 3), yaw=round(yaw, 3), back=round(t - BACK, 3) if s == 8 else -9, pts=pts)
