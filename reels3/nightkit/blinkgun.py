"""Why Firefly gunners shut their eyes when they fired: scenes. Grey wet dawn, one Firefly, one Tiger, one hedge. Forward is -y."""
import math, random
S = math.sin; clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ss = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x))
import json, os
_p = os.path.dirname(os.path.abspath(__file__)) + '/blinkgun/'; _T, _W = json.load(open(_p + 'timeline.json')), json.load(open(_p + 'words.json'))
def word(i, k, n=0): r = [a for a, b, x in _W[i] if x.lower().strip('.,!?') == k]; return r[min(n, len(r) - 1)] - _T[i][0]
SHOTS = {0: (.14, word(0, 'fires')), 1: (word(1, 'gun') + .1,), 3: (.75,), 6: (word(6, 'fires'),), 8: (word(8, 'shut'),)}; HIT = word(7, 'showed')   # seconds in the scene when a gun fires
def setup(E):
    V, pbr, fogged = E['V'], E['pbr'], E['fogged']; E['F'] = E['Tank'](E['FIREFLY']); E['G'] = E['Tank'](E['TIGER'])
    r = random.Random(4); P = []   # a thick hedge beside the road
    for i in range(30000):
        y = r.uniform(-13, -3.2); a = r.uniform(0, math.pi); h = 1.75 + .25 * S(y * 2.1) + .15 * S(y * 5.3); d = r.uniform(.72, 1.02); P.append((2.9 + .95 * d * math.cos(a) + .1 * S(y * 3.7), y, max(.02, h * d * math.sin(a) ** .6)))
    LF = fogged(pbr('leaf', (.030, .050, .014), .45, 0, .35)); E['HG'] = E['cards']('hedge', P, LF, .05, .12); E['HL'] = [E['lamp'](f'hl{i}', 'POINT', (1, .42, .10), 0, shadow_soft_size=.25) for i in range(3)]
    E['MF'] = E['lamp']('mf', 'POINT', (1, .72, .38), 0, shadow_soft_size=.35)
def kick(t, hits):
    """flash 0..1, recoil in metres, time since the last shot"""
    fl = rc = 0.; ago = 99.
    for h in hits:
        d = t - h
        if d >= 0: ago = d; fl = math.exp(-d * 16) if d > .05 else 1.; rc = .55 * (clamp(d / .05) if d < .05 else 1 - ss((d - .05) / .55))
    return fl, rc, ago
def frame(E, s, t):
    V, F, G, look = E['V'], E['F'], E['G'], E['look']; fl, rc, ago = kick(t, SHOTS.get(s, ())); base = .42; fog = .020; st = dict(fl=round(fl, 3), ago=round(ago, 3)); hot = 0.; F.show(True); G.show(s in (1, 2, 4, 5, 6)); E['HG'].hide_render = s not in (3,); rock = -.018 * S(min(ago, 1) * 9) * math.exp(-ago * 4) if ago < 9 else 0
    F.tur.rotation_euler = (0, 0, 0); G.tur.rotation_euler = (0, 0, 0); G.at(0, -70, math.pi); G.drive(0); F.drive(0); F.recoil(rc); G.recoil(0); F.at(0, .22 * rc, 0, rock)
    muz = lambda: F.tur.matrix_world @ (F.muzzle + V((0, rc, 0))); pts = {}
    if s in (0, 8):    # the shot, from the front
        a = t * .10; F.tur.rotation_euler = (0, 0, -.30 if s == 0 else .34); look((-3.0 + a, -9.6 + a * 1.2, 1.15) if s == 0 else (2.9 - a, -9.6 + a, 1.15), (-.30, -1.6, 1.62) if s == 0 else (.45, -1.6, 1.62), 41); pts = dict(muz=muz)
    elif s in (1, 4, 6):   # through the gun sight: a Tiger on the road
        F.show(False); far = 62; dr = t * .9; G.at(.35, -far, math.pi - .45 + .02 * t); G.tur.rotation_euler = (0, 0, .30 - .05 * t); G.drive(0); k = .012 * math.exp(-ago * 3) * S(ago * 40) if ago < 3 else 0; look((0, 0, 2.2), (.35 + k * 60, -far, 1.05 + abs(k) * 90 + .03 * S(t * 1.7)), 11.5); pts = dict(tg=(.35, -far + 1, 1.7)); fog = .009; st['fl'] = 0; fl = fl * .3
    elif s == 2:       # along the long barrel
        k = ss(t / 3.6); F.tur.rotation_euler = (0, 0, .05); G.show(False); look((-2.1 - .3 * k, 2.2 - 8.6 * k, 2.95 - .55 * k), (.05, -2.0 + .2 * k, 2.05), 44)
    elif s == 3:       # the flash reaches the hedge
        F.tur.rotation_euler = (0, 0, .42); look((-4.6 + .12 * t, -10.6 + .1 * t, 1.55), (1.35, -3.9, 1.6), 50); hot = clamp((ago - .25) / 1.3) if ago < 9 else 0.; pts = dict(muz=muz, f0=(2.35, -5.6, 1.35), f1=(2.2, -6.5, 1.1), f2=(2.45, -4.7, 1.5), f3=(2.3, -7.3, 1.2))
    elif s == 5:       # the Tiger turns its gun on you
        F.show(False); G.at(0, -9.4, math.pi); G.tur.rotation_euler = (0, 0, -.95 * (1 - ss(t / 1.9))); look((-.55, 1.2 - .25 * t, 1.55), (-.05, -8, 1.95), 38); fog = .035
    elif s == 7:       # gone before the answer comes
        d = 3.1 * ss(t / 1.2) * max(0, t - .1); F.at(0, 1.0 + d, 0, .012 * S(t * 7), .008 * S(t * 5)); F.drive(-d); look((-4.6, -7.6, 1.15), (-.2, .2 + d * .55, 1.45), 44); pts = dict(hit=(-1.0, -.6, .1))
    E['MF'].data.energy = 5200 * fl; E['MF'].location = (muz() if s not in (1, 4, 6) else V((0, 0, 9))) + V((0, -.45, 0))
    for i, l in enumerate(E['HL']): l.location = (2.0, -5.0 - i * 1.1, 1.5 + .1 * S(t * 11 + i)); l.data.energy = 130 * hot * (.8 + .3 * S(t * 17 + i * 2) * S(t * 7.3))
    if s == 7: E['MF'].location = (-1.0, -.6, .9); h = t - HIT; E['MF'].data.energy = 4200 * (math.exp(-h * 6) if h >= 0 else 0)
    E['setv'](flash=base, time=t + s * 7.3, fog=fog, fire=0); E['FIRE'].data.energy = 0; E['MOON'].data.energy = 1.15; E['sun'](E['MOON'], (-.45, -.55, .62)); E['BOLT'].data.energy = .55; E['sun'](E['BOLT'], (.6, .5, .5)); st['hot'] = round(hot, 3); st['pts'] = pts; return st
