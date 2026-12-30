"""The Tiger that shot flames at night: scenes. Moonlit snow, one Tiger seen mostly from behind. Forward is -y, the exhausts are at y = +3.1."""
import math, os, json
S = math.sin; clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ss = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
_p = os.path.dirname(os.path.abspath(__file__)) + '/tigerflame/'; _T, _W = json.load(open(_p + 'timeline.json')), json.load(open(_p + 'words.json'))
def word(i, k, n=0): r = [a for a, b, x in _W[i] if x.lower().strip('.,!?') == k]; return r[min(n, len(r) - 1)] - _T[i][0]
EX = ((-.36, 3.06), (.36, 3.06)); drop = lambda u: 0 if u < 0 else ss(u / .28) if u < .28 else 1 - .05 * abs(S((u - .28) * 14)) * math.exp(-(u - .28) * 9)
PIPE = word(5, 'long') - .1; COVER = word(6, 'steel') - .1; PLATE = word(7, 'plate') - .1
def setup(E):
    np, V, bpy = E['np'], E['V'], E['bpy']; G = E['G'] = E['Tank'](E['TIGER']); body = [o for o in G.parts if o.data.materials[0].name.startswith('body')][0]
    c = E['co'](body); lb = E['islands'](body, c); ids, iv = np.unique(lb, return_inverse=True); lo = np.full((len(ids), 3), 9e9); hi = -lo; np.minimum.at(lo, iv, c); np.maximum.at(hi, iv, c)
    def box_(a, b): return (np.abs(lo - (np.array(a) + (0, 0, .055 * 0))).max(1) < .09) & (np.abs(hi - np.array(b)).max(1) < .09)
    best = {}
    for n, a, b in (('cov', (-.59, 2.83, .80), (-.12, 3.36, 2.05)), ('cov', (.13, 2.83, .80), (.60, 3.35, 1.98)), ('plate', (-.51, 2.99, 2.03), (-.21, 3.29, 2.09)), ('plate', (.21, 2.98, 1.96), (.52, 3.28, 2.02))): best.setdefault(n, np.zeros(len(ids), bool)); best[n] |= box_(a, b)
    for n in best: print(n, int(best[n].sum()), 'parts', flush=True)
    mk = [best['cov'][iv], best['plate'][iv]]; cl = mk[1]; E['PL'] = E['split'](body, cl, 'plate'); E['CV'] = E['split'](body, mk[0][~cl], 'cov'); G.root.name = 'TIGER'
    st = E['wet_steel'] = E['pbr']('pipe', (.16, .10, .065), .55, .7); r, v, f = .062, [], []
    for sx, (x, y) in enumerate(EX):   # the crews' own fix: a long pipe on each exhaust, bent back at the end
        path = [(0, 1.90), (0, 2.3), (0, 2.75), (.02, 2.98), (.10, 3.13), (.24, 3.19), (.36, 3.20)]; k0 = len(v)
        for i, (dy, z) in enumerate(path):
            a, b = path[max(0, i - 1)], path[min(len(path) - 1, i + 1)]; ty, tz = b[0] - a[0], b[1] - a[1]; q = math.hypot(ty, tz); ny, nz = tz / q, -ty / q
            for j in range(20): an = j / 20 * 2 * math.pi; v.append((x + r * math.cos(an), y + dy + r * S(an) * ny, z + r * S(an) * nz))
        f += [(k0 + i * 20 + j, k0 + i * 20 + (j + 1) % 20, k0 + i * 20 + 20 + (j + 1) % 20, k0 + i * 20 + 20 + j) for i in range(len(path) - 1) for j in range(20)]
    E['PP'] = E['obj']('pipes', E['mesh']('pipes', v, f), st, G.root); E['PP'].modifiers.new('t', 'SOLIDIFY').thickness = .008
    E['FL'] = [E['lamp'](f'fl{i}', 'POINT', (1, .45, .12), 0, shadow_soft_size=.12) for i in (0, 1)]; E['KEY'] = E['lamp']('key', 'SPOT', (.80, .88, 1), 0, spot_size=.9, spot_blend=.8, shadow_soft_size=.6)
def frame(E, s, t):
    V, G, look = E['V'], E['G'], E['look']; fog, base, moon, fl, top, side = .016, .30, .95, 1., 1.98, 0.; cov = pip = 0.; pl = 0.; G.tur.rotation_euler = (0, 0, 0); sp = 1.6; y = -sp * t; G.recoil(0); jit = (.006 * S(t * 23), .004 * S(t * 31)); key = 0; E['CV'].location = E['PL'].location = (0, 0, 0)
    if s == 0: look((2.4 - .12 * t, 9.5 - 1.35 * t, 1.9), (-.05, 2.7 - sp * t, 1.95), 46); sp_ = 1
    elif s == 1: G.tur.rotation_euler = (0, 0, .25 - .06 * t); look((-3.6, -13.2, 1.5), (.1, -1.5 - sp * t * .8, 1.75), 42); y = 1 - sp * t; fl = .7
    elif s == 2: k = ss(t / 3.5); look((-1.35 + .5 * k, 6.2 - sp * t - .5 * k, 2.55), (0, 3.0 - sp * t, 2.05), 30, 0, 3.2, 5.6)
    elif s == 3: y = -24 - 1.2 * t; look((2.6, 13.5 - .25 * t, 1.75), (-.05, -22, 2.0), 17); fog = .022
    elif s == 4: y = 3.2 - 2.0 * t; look((-4.4, 11.4 - 1.7 * t, 2.4), (-.3, 3.6 - 1.9 * t, 1.75), 48); fog = .02
    elif s == 5: y = 0; pip = drop(t - PIPE); look((2.5 - .12 * t, 7.3, 2.1), (0, 2.9, 2.45), 42); key = 260; top = 1.98 if pip < .9 else 3.20
    elif s == 6: y = 0; cov = drop(t - COVER); look((-2.2 + .14 * t, 7.4 - .10 * t, 2.1), (0, 3.0, 1.75), 38); key = 320; fl = 1 - .85 * ss((t - COVER) / .3)
    elif s == 7:   # one cover stands off to the side so you can see inside
        y = 0; pl = drop(t - PLATE); cov = 0; k = ss((t - word(7, 'inside', 0) + .5) / .5) if t > word(7, 'stay') - .4 else 0; cov = k; look((1.15 - .05 * t, 4.9, 2.35), (0.02, 3.05, 1.92), 32, 0, 2.2, 8); key = 260; side = pl; fl = 1 - .9 * k
    elif s == 8: y = -2.4 * t - .3 * t * t; cov = pl = 1; fl = 0; look((1.9, 9.2, 1.55), (-.1, 1.5 - 1.8 * t, 1.55), 38); fog = .030 + .006 * t
    move = 0 if s in (5, 6, 7) else 1; G.at(jit[0], y, 0, jit[1] * .5, 0); G.drive(-y if move else 0)
    for n, k in (('CV', cov), ('PL', max(pl, cov))): E[n].location = (0, 0, 1.6 * (1 - k)); E[n].hide_render = k <= .001
    E['PP'].hide_render = pip <= .001; E['PP'].location = (0, 0, 1.7 * (1 - pip)); pz = .30 if top > 3 else 0
    P = [(x + jit[0], yy + y + (pz + .06 if pz else 0), top - .085) for x, yy in EX]; pts = dict(a=P[0], b=P[1], a1=(P[0][0], P[0][1], P[0][2] + 1), b1=(P[1][0], P[1][1], P[1][2] + 1))
    for i, l in enumerate(E['FL']): l.location = (P[i][0], P[i][1] + .10, P[i][2] + (.32 if side < .5 else .1)); l.data.energy = 95 * fl * (.75 + .25 * S(t * 19 + i * 2) * S(t * 7.1 + i)) * (.5 + .5 * abs(S(t * 5.3 + i * 1.3)) ** .5)
    E['KEY'].data.energy = key; E['KEY'].location = (4.2, 7.5, 5.5); E['KEY'].rotation_euler = (V((0, 3, 1.8)) - V((4.2, 7.5, 5.5))).to_track_quat('-Z', 'Y').to_euler()
    E['setv'](flash=base, time=t + s * 7.3, fog=fog, fire=0); E['FIRE'].data.energy = 0; E['MOON'].data.energy = moon; E['sun'](E['MOON'], (-.55, .35, .62)); E['BOLT'].data.energy = .25; E['sun'](E['BOLT'], (.6, .5, .5)); return dict(fl=round(fl, 3), side=round(side, 3), pts=pts)
