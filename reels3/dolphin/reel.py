"""ONE MINUTE, vertical: they sleep, it comes.  python reel.py R01 frame,frame outdir [percent] [spp]"""
import bpy, sys, os, math, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import sea, animals, still, film, thriller as T, fight as F
from mathutils import Vector
V, ease, lerp, Path, FPS = Vector, film.ease, film.lerp, F.Path, 24
sea.LOOKS['moon'] = dict(deep='01080c', mid='062129', up='8ccbc6', k=.10, sun=3.3, amb=.11, ca=.62, sunc=(.80, 1, .97), sky=1.7)
sea.SANDK = .42; _st = still.start
def start(*a, **k): k['res'] = (1080, 1920); return _st(*a, **k)
still.start = start; made = []
def shot(t, cam, lens, floor=-6, exp=.45, fstop=None, look='moon', **k): S = F.shot(look, t, cam, lens, floor=floor, exp=exp, fstop=fstop, **k); made.append(S); bpy.context.scene.cycles.transparent_max_bounces = 90; return S
def dol(S, t, path, who='echo', shut=None, **k):
    """echo = scarred, dark; sis = lighter; bull = big old male.  shut = (left, right) eyelids"""
    q = dict(echo=dict(scar=True, tone=.9), sis=dict(tone=1.2), bull=dict(tone=.72, length=2.95), kid=dict(tone=1.08, length=1.72))[who]; b = animals.Dolphin(S, **q); F.actor(S, b, path, **k); S.anim[-1][1](t)
    if shut and max(shut) > .01:
        old = set(bpy.data.objects); film.lids(S, b, *shut, col='3b464c')
        for o in set(bpy.data.objects)-old: o.parent = b.root; o.matrix_parent_inverse.identity(); o.matrix_basis.identity()
    return b
def shk(S, path, L=4.2, jaw=None, **k):
    b = animals.Tiger(S, L); ex = k.pop('extra', lambda u: {}); F.actor(S, b, path, shark=True, extra=(lambda u: {**ex(u), 'ORG-mouth': (-jaw(u), 0, 0)}) if jaw else ex, **k); return b
rest = lambda p, ph=0, d=.05: (lambda: Path((-1, V(p)+V((0, d, 0))), (9, V(p)+V((0, -9*d, -.10))), b0=.16, b1=.2, ph=ph))()
breathe = lambda k: (lambda u: 2.5*math.sin(u*.9+k))
amb = lambda S, n=1100: film.snow(S, n, .0028)
def pod(S, t, wake=None):
    """three asleep, one above the other"""
    z = lambda k: (lambda u: V((-.45+.25*k, -1, .03*math.sin(u*.8+k)-.04)))
    dol(S, t, rest((.05, -.2, -2.55), .1), amp=.35, roll=breathe(0), face=z(0), shut=(1, 1)); dol(S, t, rest((-.55, .9, -1.50), .5), 'bull', amp=.35, roll=breathe(2), face=z(.6), shut=(1, 1)); dol(S, t, rest((-.02, -.75, -3.25), .3), 'kid', amp=.4, roll=breathe(4), face=z(-.2), shut=(1, 1))
def R01(t):  # they are asleep. it is not.
    S = shot(t, lambda q: (lerp((1.5, -5.9, -2.9), (1.25, -5.2, -2.8), q/4.4), (.05, 0, -2.5), 0, .03), 37); pod(S, t)
    shk(S, Path((0, (2.1, 2.9, -2.35)), (2.2, (.2, 2.45, -2.45)), (4.4, (-2.1, 1.8, -2.75)), b0=.2, b1=.22), 5.2, amp=1.3); F.lights(1.3, (-2.6, -2.4, -.5), (0, 0, -2.3)); F.lights(.9, (2.5, 1.8, -.7), (-.4, 2.4, -2.8)); S.rays((0, 1, 0), 16, 6, .05); amb(S)
def R02(t):  # her face: shut eye. and the shape behind it
    P = Path((0, (0, 0, -2.4)), (3.2, (.0, -.12, -2.43)), b0=.16, b1=.2); S = shot(t, lambda q: (lerp((1.15, -2.55, -2.32), (.98, -2.28, -2.36), q/3.2), (.0, -.86, -2.46), -2, .03), 42, fstop=2.5)
    dol(S, t, P, amp=.3, roll=breathe(0), shut=(1, 1)); shk(S, Path((0, (-3.2, 3.0, -1.85)), (3.2, (-.7, 1.55, -1.95)), b0=.2, b1=.2), 4.2, amp=1.2, face=lambda u: V((.75, -.62, -.03))); F.lights(1.0, (1.5, -2.8, -.7), P(t)+V((0, -.9, -.1))); F.lights(.6, (-1.6, -.6, -.6), (-1.6, 1.4, -1.9)); S.rays((0, 1, 0), 12, 6, .05); amb(S)
def R03(t):  # from below: three shapes against the light, and it slides between us and them
    sea.UP[:] = [.2, .5, .2]; S = shot(t, lambda q: ((.1, .75-.1*q, -6.0), (0, .15, -1.6), 0, .05), 25, floor=-9, exp=-.75)
    for w, p, h in (('echo', (.62, -.25, -1.6), .1), ('kid', (.02, -.75, -1.75), .5), ('bull', (-.45, 1.75, -1.7), .3)): dol(S, t, rest(p, h), w, amp=.35, roll=breathe(h*9))
    shk(S, Path((0, (-.9, 5.4, -3.6)), (1.5, (-.25, 1.6, -3.55)), (3.0, (.35, -2.6, -3.4)), b0=.25, b1=.25), 4.6, amp=1.5); S.rays((0, .5, 0), 10, 4, .04); amb(S, 700)
def R04(t):  # the eye opens
    P = Path((0, (0, 0, -2.4)), (1.4, (0, -.05, -2.4)), b0=.16, b1=.2); S = shot(t, lambda q: ((.70, -1.52, -2.50), (.12, -.99, -2.545), -3, .04+.5*ease((q-.55)/.2)), 50, fstop=4)
    a = 1-ease((t-.50)/.12); dol(S, t, P, amp=.3, face=lambda u: V((0, -1, 0)), shut=(a, a)); F.lights(.5, (1.7, -2.2, -1.2), (0, -.9, -2.7)); amb(S, 600)
def R05(t):  # it comes at the lens
    Q = Path((0, (-.6, -5.4, -2.3)), (.9, (-.25, -2.7, -2.55)), (1.6, (.05, .25, -2.7)), b0=.4, b1=.28); S = shot(t, lambda q: ((.12, 2.45, -2.95), Q(q)+V((0, 1.9, -.08)), 3, .25+.9*ease((q-.9)/.6)), 27)
    shk(S, Q, 4.4, jaw=lambda u: 31*ease((u-.65)/.5), amp=1.5, roll=lambda u: 6*math.sin(u*3)); F.lights(1.2, (-2.2, -1.2, -.8), Q(t)+V((0, 1.6, 0))); S.rays((0, -3, 0), 14, 6, .05); amb(S)
H6 = .55
def R06(t):  # the strike: up from the dark into the sleeping three
    h = lambda u: max(0, u-H6); C = V((0, .25, -2.35)); S = shot(t, lambda q: (lerp((3.6, -4.6, -3.2), (3.1, -4.0, -2.9), ease(q/2.4)), lerp((0, .5, -2.75), (-.05, .1, -2.2), ease(q/1.2)), -3, .15+1.3*math.exp(-h(q)*4)*(q > H6)), 33)
    Q = Path((0, (.05, 3.6, -5.3)), (H6, (.0, 1.55, -3.65)), (1.0, (-.2, .75, -2.75)), (2.4, (-1.0, -1.2, -1.75)), b0=.5, b1=.35); shk(S, Q, 4.4, jaw=lambda u: 30*ease(u/.35)*(1-.85*ease((u-H6)/.10)), amp=1.6, roll=lambda u: 24*ease(h(u)/.6))
    dol(S, t, Path((0, (0, .1, -2.25)), (H6, (0, .07, -2.25)), (1.0, (.15, -.35, -1.75)), (2.4, (.55, -.9, -1.5)), b0=.2, b1=.6), 'bull', amp=1.2, face=lambda u: V((-.35, -1, .0)).lerp(V((.5, -.8, .55)), ease(h(u)/.3)), roll=lambda u: 70*ease(h(u)/.5)); g = lambda u: max(0, u-H6-.08)
    dol(S, t, Path((0, (.75, -.66, -3.3)), (.45, (.75, -.69, -3.3)), (H6+.08, (.75, -.76, -3.3)), (.82, (.78, -1.15, -3.33)), (1.3, (1.0, -3.2, -3.75)), (2.4, (1.1, -8, -4.0)), b0=.3, b1=.5), amp=1.6); dol(S, t, Path((0, (.35, -1.35, -3.85)), (.45, (.35, -1.38, -3.85)), (H6+.08, (.35, -1.45, -3.85)), (.80, (.38, -1.95, -3.95)), (1.3, (.7, -4.6, -4.2)), (2.4, (.9, -9.6, -4.3)), b0=.4, b1=.55), 'kid', amp=1.7, face=lambda u: V((.10, -1, -.14*ease((u-.55)/.3))))
    F.lights(1.3, (-2.4, -2.4, -.6), C); F.lights(.7, (1.6, 2.4, -.8), C); S.rays((0, 0, 0), 14, 6, .05); amb(S); a = h(t)
    if a > 0: F.burst(S, C, a*1.7, 800, .017, .19, 5); k = min(1, a/.12); T.smoke(C+V((0, -.1, -.05)), .2+1.0*(1-math.exp(-a*1.8)), '5a0b08', .85*k, 3+a*.5); T.smoke(C+V((-.2, .2, -.45)), .15+.7*(1-math.exp(-a*1.5)), '6e0d09', .7*k, 9+a*.5)
def R07(t):  # out of the blood, looking for the next one
    Q = Path((0, (-.4, 4.4, -2.3)), (1.3, (-.1, 1.7, -2.45)), (2.4, (.12, .15, -2.6)), b0=.25, b1=.25); S = shot(t, lambda q: ((.40, -3.4, -2.85), Q(q)+V((.12+.30*ease((q-1.2)/1.2), -2.0, -.06)), 3, .12+.3*ease((q-1.4)/.8)), 34)
    shk(S, Q, 4.5, jaw=lambda u: 9+13*ease((u-1.2)/.8), amp=1.4, extra=lambda u: {'spine02': (0, 0, 9*math.sin(u*2.2))}); F.lights(1.2, (-2.2, -.8, -.7), Q(t)+V((0, -1.6, 0))); F.lights(.5, (2, .5, -.8), Q(t)); S.rays((0, 1, 0), 14, 6, .05); amb(S)
    T.smoke((-.1, .9+.1*t, -2.3), 1.15+.12*t, '5a0b08', .85, 3+t*.25); T.smoke((.5, 1.9, -2.9), .9+.1*t, '4a0a08', .75, 8+t*.2); T.smoke((-.45, .2, -2.9), .55+.1*t, '6e0d09', .5, 5+t*.25)
def R08(t):  # flat out towards us, the jaws right behind
    v = 5.2; P = Path(*[(i*.4, (.28*math.sin(i*.9), -v*i*.4, -2.95+.16*math.sin(i*1.3))) for i in range(10)], b0=.6, b1=.4); d = lambda u: 3.7-1.2*ease(u/2.6); Q = Path(*[(i*.4, V(P(i*.4))+V((-.62+.2*math.sin(i), d(i*.4), 1.05))) for i in range(10)], b0=.4, b1=.27, ph=.4)
    S = shot(t, lambda q: (V((.55, P(q).y-3.75+.5*ease(q/3), -3.35)), V((-.08, P(q).y+.3, -2.45)), -4, .55), 32, floor=-5.2); dol(S, t, P, amp=1.55, roll=lambda u: 10*math.sin(u*2.4)); shk(S, Q, 4.4, jaw=lambda u: 14+14*math.sin(u*3.4)**2, amp=1.7)
    F.lights(1.4, (-2.2, P(t).y-1.8, -.7), P(t)); F.lights(.8, (1.9, Q(t).y-1.2, -.8), Q(t)); S.rays((0, P(t).y+2, 0), 18, 7, .05); amb(S, 1500)
def R09(t):  # from above: it closes in, the bite shuts on water, she rolls away
    v = 4.6; P = Path((0, (.05, 0, -4.5)), (.8, (.1, -v*.8, -4.6)), (1.3, (.35, -v*1.3, -4.8)), (1.75, (1.25, -v*1.62, -4.7)), (2.5, (3.3, -v*1.85, -4.3)), b0=.5, b1=.42); Q = Path((0, (-.1, 4.3, -4.2)), (.8, (-.02, -.75, -4.35)), (1.3, (.05, -3.15, -4.45)), (1.75, (.02, -5.3, -4.4)), (2.5, (-.5, -8.9, -4.2)), b0=.4, b1=.27, ph=.3); c = lambda q: P(q).y*.5+Q(q).y*.5
    S = shot(t, lambda q: (V((.35, c(q)+.55, -.25)), V((.28, c(q)-.1, -4.5)), 4, .45+.8*math.exp(-abs(q-1.32)*9)), 25, floor=-6.2, exp=.5); dol(S, t, P, amp=1.6, roll=lambda u: -110*ease((u-1.15)/.4)*(1-ease((u-1.8)/.5))); shk(S, Q, 4.3, jaw=lambda u: 32*ease((u-.5)/.45)*(1-ease((u-1.30)/.08)), amp=1.6)
    F.lights(1.0, (-1.8, c(t)-1, -1.0), (0, c(t), -4.4)); amb(S, 1300); F.burst(S, Q(1.32)+V((.05, -2.1, -.05)), t-1.32, 260, .014, .15, 3)
def R10(t):  # along the sand, over the lens
    P = Path((0, (-.9, 6.2, -4.75)), (.7, (-.45, 2.9, -5.02)), (1.25, (.05, .3, -4.85)), (1.7, (.9, -1.9, -4.2)), (2.4, (3, -4.6, -3.4)), b0=.6, b1=.42); Q = Path((0, (-1.3, 10.4, -4.1)), (.7, (-.95, 6.9, -4.35)), (1.4, (-.35, 3.2, -4.35)), (1.9, (-.05, .5, -4.15)), (2.5, (.2, -2.8, -3.75)), b0=.4, b1=.27); S = shot(t, lambda q: ((.25, -2.6, -5.05), lerp((-.45, 2, -4.8), (-.1, 1.5, -4.35), ease(q/2)), 5, .3+1.1*math.exp(-abs(q-1.65)*4)+.7*ease((q-1.7)/.5)), 27, floor=-5.55, exp=.25)
    dol(S, t, P, amp=1.6); shk(S, Q, 4.4, jaw=lambda u: 10+20*ease((u-1.2)/.6), amp=1.6); F.lights(.7, (-2.2, .5, -1.0), P(t)); F.lights(.5, (2.0, 3.0, -1.2), Q(t)); S.rays((0, 3, 0), 16, 7, .05); amb(S, 1400)
    for i in range(6):
        ti = .30+i*.16; a = t-ti
        if a > 0: p = P(ti); T.smoke((p.x-.25+.1*i, p.y+.6, S.hgt(p.x, p.y)+S.floor*0-5.38), (.22+.75*(1-math.exp(-a*2.2))), '93997f', .62*ease(a/.18)*math.exp(-a*.5), 11+i+a*.4, (1.3, .7), .7)
H11 = .75
def slow(t, H): return t if t < H else H+(t-H)*.42+.10*(1-math.exp(-(t-H)*6))
def R11(t):  # the bite
    h = lambda u: max(0, u-H11); s = lambda q: slow(q, H11); u = s(t); C = V((.1, .45, -2.75)); S = shot(t, lambda q: (lerp((3.3, -3.6, -3.1), (2.7, -3.0, -2.95), ease(q/2.5)), lerp((0, .7, -2.7), (.0, .15, -2.72), ease(q/1.0)), 4, .2+1.4*math.exp(-max(0, q-H11)*4)*(q > H11)), 34)
    P = Path((0, (.1, 3.0, -3.1)), (H11, (.12, 0, -2.78)), (1.05, (.30, -.38, -2.86)), (1.9, (.65, -.75, -3.1)), b0=.5, b1=.45); Q = Path((0, (-1.0, 6.6, -1.5)), (H11, (-.72, 2.15, -2.15)), (1.05, (-.55, 1.72, -2.35)), (1.9, (-.75, 1.0, -2.3)), b0=.4, b1=.27)
    dol(S, t, P, tm=s, amp=1.5, face=lambda q: V((.0, -1, .1)).lerp(V((.55, -.75, -.42)), ease(h(q)/.4)), roll=lambda q: -45*ease(h(q)/.5), extra=lambda q: {'spine.003': (0, 0, 16*math.exp(-h(q)*3)*(h(q) > 0)), 'jaw': (-16*ease(h(q)/.12), 0, 0)}, bank=3)
    shk(S, Q, 4.4, jaw=lambda q: 33*ease((q-.25)/.4)*(1-.80*ease((q-H11)/.07)), tm=s, amp=1.5, face=lambda q: V((.36, -1, -.24)), roll=lambda q: 22*ease(h(q)/.4)+10*math.sin(h(q)*14)*(h(q) > 0), bank=0, extra=lambda q: {'spine02': (0, 0, 13*math.sin(h(q)*13)*(h(q) > 0))})
    F.lights(1.3, (2.2, -2.6, -.6), C); F.lights(.8, (-2.0, 1.5, -.7), C); S.rays((0, 0, 0), 14, 6, .05); amb(S); a = h(u)
    if a > 0: F.burst(S, C, a*2, 520, .015, .15, 5); k = min(1, a/.1); T.smoke(C+V((.1, -.1, .0)), .2+1.15*(1-math.exp(-a*2)), '5a0b08', .9*k, 3+a*.5); T.smoke(C+V((-.1, .3, -.3)), .15+.8*(1-math.exp(-a*1.8)), '6e0d09', .8*k, 9+a*.5)
def R12(t):  # she sinks. silence. it circles
    P = Path((0, (0, 0, -2.5)), (4, (.05, -.05, -3.25)), b0=.22, b1=.1); S = shot(t, lambda q: (V((2.7-.1*q, -3.5, P(q).z-.15)), P(q)+V((0, 0, .1)), -3+q, .05), 33, floor=-7)
    dol(S, t, P, amp=.6, face=lambda u: V((.18, -.42, .88)), roll=lambda u: -30+7*u, extra=lambda u: {'jaw': (-4, 0, 0)}); w = lambda u: 3.0-.33*u; Q = Path(*[(i*.5, (3.1*math.cos(w(i*.5))-.4, 2.7*math.sin(w(i*.5))+.1, -2.30-.06*i)) for i in range(10)], b0=.25, b1=.24); shk(S, Q, 4.3, amp=1.2)
    F.lights(1.2, (1.4, -2.6, -.5), P(t)); F.lights(.9, (-2.2, .5, -.5), P(t)); S.rays((0, 0, 0), 16, 5, .07); amb(S); F.trail(S, lambda u: P(t)+V((.12, .35, -.25+(t-u)*.42)), t, 10, '5a0b08', .10, .85, .17, (0, 0, 0), 2)
def R13(t):  # over her back: it has turned to her sister
    P = Path((0, (.55, -.1, -3.2)), (3, (.5, -.25, -3.18)), b0=.25, b1=.3); S = shot(t, lambda q: (lerp((1.15, 2.6, -2.62), (1.05, 2.35, -2.55), q/3), (-.3, -4.5, -2.45), 2, .06), 30, fstop=6)
    dol(S, t, P, amp=.6, face=lambda u: V((-.16, -1, .10)), roll=lambda u: 6*math.sin(u*2)); dol(S, t, rest((-.62, -4.1, -2.05), .2), 'kid', amp=.7, face=lambda u: V((.62, .75, -.10)), roll=lambda u: 8*math.sin(u*2.6), extra=lambda u: {'jaw': (-jw('kid', 'R13', u), 0, 0)}); Q = Path((0, (3.0, -8.6, -2.9)), (1.6, (1.75, -7.6, -2.65)), (3, (.85, -6.6, -2.35)), b0=.25, b1=.25); shk(S, Q, 5.4, amp=1.3, jaw=lambda u: 18*ease((u-1.7)/1))
    F.lights(1.2, (-2.4, -4, -.5), (-.4, -5.2, -2)); F.lights(.7, (2.0, .8, -.6), P(t)); F.lights(2.2, (1.2, -4.6, -.5), Q(t)); S.rays((0, -5, 0), 16, 6, .05); amb(S); F.trail(S, lambda u: P(t)+V((.15, .2+(t-u)*.3, .15+(t-u)*.35)), t, 7, '5a0b08', .10, .7, .18, (0, 0, 0), 2)
def R14(t):  # she could run
    P = Path((0, (0, 0, -3)), (1.75, (.0, -.10, -3)), (2.1, (-.15, -.85, -2.9)), (2.4, (-.5, -2.4, -2.7)), b0=.3, b1=.5); S = shot(t, lambda q: ((.92, -2.32+.2*ease(q/1.7), -2.98), (.0, -.92, -3.06), 3, .05+.5*ease((q-1.75)/.3)), 42, fstop=2.8, floor=-7)
    b = max(0, 1-abs(t-.75)/.13); dol(S, t, P, amp=.6, face=lambda u: V((-.2*ease((u-1.6)/.4), -1, .12*ease((u-1.6)/.4))), roll=lambda u: 5*math.sin(u*2.4)-12*ease((u-1.5)/.4), extra=lambda u: {'jaw': (-3-9*ease((u-1.2)/.4), 0, 0)}, shut=(b, b)); F.lights(1.0, (1.6, -2.7, -1.2), (0, -.9, -3)); F.lights(.8, (-1.2, .9, -1), (0, -.4, -3)); S.rays((0, 1, 0), 12, 6, .05); amb(S); F.trail(S, lambda u: P(t)+V((.1, .6+(t-u)*.4, .05+(t-u)*.2)), t, 8, '5a0b08', .09, .8, .16, (0, 0, 0), 2)
def R15(t):  # she does not: straight up out of the deep
    t += .42
    P = Path((0, (.6, 1.3, -7.6)), (1.0, (.32, .45, -5.4)), (1.6, (.08, -.05, -3.0)), (2.0, (-.05, -.4, -.6)), b0=.7, b1=.42); S = shot(t, lambda q: ((.75, -1.5, -1.15), lerp((.4, .9, -6), (.1, -.1, -3.2), ease(q/1.6)), 8, .3+.9*ease((q-1.1)/.5)), 26, floor=-30, exp=.7); dol(S, t, P, amp=1.7, roll=lambda u: 80*u-110, bank=3); F.lights(1.6, (-1.8, -1.6, -1.2), P(t)); F.lights(.8, (2, .8, -1.5), P(t)); amb(S, 1500)
    F.trail(S, P, t-.12, 10, '4a0a08', .20, .5, .05, (0, .2, -.6), 4)
HIT = .95
def R16(t):  # the ram, time stretches
    C = V((0, -.55, -2.25)); P = Path((0, (2.9, 1.9, -5.0)), (.5, (1.75, .95, -4.15)), (HIT, (.62, .15, -3.02)), (1.25, (.45, .02, -2.80)), (2.1, (.75, .2, -2.95)), b0=.5, b1=.45, ph=.1); Q = Path((0, (-.35, 1.6, -2.0)), (HIT, (-.38, .35, -2.0)), (1.25, (-.72, .05, -1.90)), (2.1, (-1.4, -.4, -1.85)), b0=.3, b1=.3, ph=.15); h = lambda u: max(0, u-HIT); u = F.slow(t)
    S = shot(t, lambda q: (lerp((4.0, -4.6, -3.3), (3.5, -4.2, -3.0), ease(q/2.8)), lerp((.55, .15, -2.85), (.15, -.15, -2.38), ease(q/1.0)), -5, .2+1.3*math.exp(-max(0, q-HIT)*4.5)*(q > HIT)), 34); D0 = V((-.52, -.52, .68))
    dol(S, t, P, tm=F.slow, amp=1.7, face=lambda u: P.vel(min(u, HIT-.05)).normalized().lerp(D0+V((.0, -.2, -.5))*ease(h(u)/.8), ease(h(u)/.35)), roll=lambda u: 14+25*ease(h(u)/.7), extra=lambda u: {'spine.003': (14*math.exp(-h(u)*4)*(h(u) > 0), 0, 0)}, bank=4)
    shk(S, Q, 4.2, jaw=lambda u: 6+26*ease(h(u)/.10), tm=F.slow, amp=1.3, bank=0, face=lambda u: V((.30-.9*ease(h(u)/.6), -1, .05+.30*ease(h(u)/.5))), roll=lambda u: -8-48*ease(h(u)/.55), extra=lambda u: {'spine02': (0, 0, 20*ease(h(u)/.14)*(1-.5*ease((h(u)-.2)/.6)))})
    F.lights(1.4, (-2.4, -2.2, -.7), (0, -.5, -2.4)); F.lights(.8, (1.2, 2.3, -.8), (.2, 0, -2.8)); S.rays((0, 0, 0), 14, 6, .05); amb(S); a = h(u)
    if a > 0: F.burst(S, C+V((.05, -.1, -.35)), a*2.0, 900, .017, .17, 5); g = min(1, a/.12); T.smoke(C+V((.0, -.1, -.3)), .25+1.3*(1-math.exp(-a*2.2)), '5a0b08', .92*g, 3+a*.5); T.smoke(C+V((-.3, -.3, -.05)), .15+.9*(1-math.exp(-a*1.8)), '6e0d09', .8*g, 9+a*.5)
def R17(t):  # it falls, hits the sand, and leaves
    Q = Path((0, (.5, 1.6, -2.3)), (.85, (.25, .5, -4.35)), (1.5, (-.15, .1, -4.4)), (3.0, (-2.3, .9, -3.7)), b0=.4, b1=.35); S = shot(t, lambda q: ((1.7, -5.2, -4.3), lerp((.2, .4, -3.6), (-.9, .5, -3.9), ease((q-.6)/2.2)), 4, .15+1.5*math.exp(-abs(q-.82)*6)), 33, floor=-5.2)
    shk(S, Q, 4.4, jaw=lambda u: (20+8*math.sin(u*9))*(1-ease((u-1.4)/.6)), amp=1.8, bank=6, face=lambda u: V((.25, -1, -.55)).lerp(V((-.5, -.75, .0)), ease((u-.7)/.5)).lerp(V((-1, .12, .18)), ease((u-1.1)/.9)), roll=lambda u: -75*(1-ease((u-.75)/.8))); F.lights(.9, (-2.4, -2.0, -.8), (0, .3, -4)); F.lights(.6, (2, 2, -.9), (0, 1, -4)); S.rays((0, 1, 0), 16, 6, .05); amb(S)
    F.trail(S, lambda u: Q(u)+V((0, 0, .1)), t, 9, '5a0b08', .24, .7, .12, (0, 0, 0), 4)
    if t > .72:
        a = t-.72
        for i in range(7): x, y = -1.1+i*.40, -1.4+.5*math.sin(i*2); T.smoke((x*(1+.5*a), y, S.hgt(x, y)-5.0+.25*(1-math.exp(-a*1.6))), .35+.95*(1-math.exp(-a*2.2)), '7d8570', .6*ease(a/.15)*math.exp(-a*.9), 11+i+a*.4, (1.3, .8), .7)
def R18(t):  # side by side to the air
    s = V((0, 0, .42)); P = Path(*[(i, V((.05, -.45*i, -2.55))+s*i) for i in range(6)], b0=.4, b1=.3); Z = Path(*[(i, V((.42, -.55-.45*i, -3.02))+s*i) for i in range(6)], b0=.6, b1=.4, ph=.4); S = shot(t, lambda q: (V((2.0, -4.1-.3*q, -3.05+.25*q)), P(q)+V((.1, -.75, -.10)), 2, .05), 36, floor=-7, exp=.6)
    f = V((-.25, -1, .42)); dol(S, t, P, amp=.9, face=lambda u: f, roll=lambda u: 4*math.sin(u*2), extra=lambda u: {'jaw': (-jw('ma', 'R18', u), 0, 0)}); dol(S, t, Z, 'kid', amp=.8, face=lambda u: f+V((-.1, 0, .06)), roll=lambda u: 5*math.sin(u*2.6), extra=lambda u: {'jaw': (-jw('kid', 'R18', u), 0, 0)})
    F.lights(1.2, (2.0, -2.8, -.3), P(t)); F.lights(1, (-2, -.5, -.25), P(t)); S.rays((0, -1, 0), 16, 5, .08); amb(S); F.trail(S, lambda u: P(t)+V((.1, .5+(t-u)*.4, -.05-(t-u)*.3)), t, 7, '5a0b08', .07, .6, .2, (0, 0, 0), 2)
# ------------------------------------------------- mother and child, flat out
import json; J = json.load(open(os.path.join(HERE, 'rjaw.json'))) if os.path.exists(os.path.join(HERE, 'rjaw.json')) else {}
def jw(who, sh, u):
    a = J.get(sh, {}).get(who); i = int(max(0, u*24)); return 0 if not a else a[min(i, len(a)-1)]*(1-(u*24-i))+a[min(i+1, len(a)-1)]*(u*24-i)
def flee(v=5.0, z=-2.9, gap=3.6, sx=-.55, sz=.95, kid=(.62, -.55, -.38)):
    """her path, the child tucked at her side, the shark behind"""
    n = range(12); P = Path(*[(i*.35, (.24*math.sin(i*.8), -v*i*.35, z+.14*math.sin(i*1.2))) for i in n], b0=.6, b1=.4); g = gap if callable(gap) else (lambda u: gap)
    return P, Path(*[(i*.35, V(P(i*.35))+V((kid[0]+.07*math.sin(i*1.7), kid[1]+.10*math.sin(i*1.1), kid[2]+.06*math.sin(i*2.1)))) for i in n], b0=.9, b1=.5, ph=.35), Path(*[(i*.35, V(P(i*.35))+V((sx+.2*math.sin(i*.9), g(i*.35), sz))) for i in n], b0=.4, b1=.27, ph=.4)
def run(S, t, sh, p, jaw=lambda u: 14+14*math.sin(u*3.4)**2, ma=True, kid=True, shark=True):
    P, K, Q = p
    if ma: dol(S, t, P, amp=1.55, roll=lambda u: 10*math.sin(u*2.4), extra=lambda u: {'jaw': (-1.5*jw('ma', sh, u), 0, 0)})
    if kid: dol(S, t, K, 'kid', amp=1.7, roll=lambda u: 12*math.sin(u*3+1), extra=lambda u: {'jaw': (-1.5*jw('kid', sh, u), 0, 0)})
    if shark: shk(S, Q, 4.6, jaw=jaw, amp=1.7)
    F.lights(1.3, (-2.2, P(t).y-1.8, -.7), P(t)); F.lights(.8, (1.9, Q(t).y-1.2, -.8), Q(t)); S.rays((0, P(t).y+2, 0), 18, 7, .05); amb(S, 1500)
def C1(t):  # both of them at the lens, the jaws behind
    p = flee(gap=lambda u: 4.4-.9*ease(u/2.4)); P = p[0]; S = shot(t, lambda q: (V((.75, P(q).y-4.2+.6*ease(q/2.4), -3.45)), V((.20, P(q).y+.1, -2.72)), -5, .6), 33, floor=-5.2); run(S, t, 'C1', p)
def C2(t):  # the child's face, running beside it
    p = flee(gap=3.4, sx=-.9, sz=.8); K = p[1]; S = shot(t, lambda q: (K(q)+lerp((1.35, -1.55, .02), (1.15, -1.75, -.10), q/2.2), K(q)+V((-.10, -.10, .16)), 5, .5), 33, floor=-5.4); run(S, t, 'C2', p, jaw=lambda u: 20)
def C3(t):  # from above, it gains on them
    p = flee(v=4.6, z=-4.5, gap=lambda u: 4.0-1.3*ease(u/1.9), sx=-.15, sz=.25, kid=(.62, .15, -.15)); P, K, Q = p; c = lambda q: P(q).y+1.4; S = shot(t, lambda q: (V((.45, c(q)+.5, -.25)), V((.25, c(q)-.1, -4.5)), 14-10*q, .55), 25, floor=-6.2, exp=.5); run(S, t, 'C3', p, jaw=lambda u: 24*ease(u/1.0))
def C4(t):  # over its nose: what it sees
    p = flee(gap=lambda u: 3.5-.7*ease(u/1.5), sx=-.45, sz=.35); P, K, Q = p; S = shot(t, lambda q: (Q(q)+V((.92, .10, .62)), P(q)+V((.30, -.3, .05)), -8+6*q, .7), 24, floor=-5.6); run(S, t, 'C4', p, jaw=lambda u: 12+12*ease(u))
def C5(t):  # her face: the plan
    p = flee(gap=3.3, sx=-1.1, sz=.7, kid=(-.15, -.75, -.62)); P = p[0]; S = shot(t, lambda q: (P(q)+lerp((1.25, -2.25, .22), (1.05, -2.45, .02), q/2.6), P(q)+V((-.05, -.65, -.12)), -5, .42), 34, floor=-5.4); run(S, t, 'C5', p, jaw=lambda u: 16)
def C6(t):  # along the sand at us, NOW: she goes right, the child left, and it follows the child
    P = Path((0, (-.55, 6.0, -4.35)), (.7, (-.35, 2.7, -4.60)), (1.05, (-.45, 1.1, -4.45)), (1.45, (-1.6, -.6, -4.0)), (2.1, (-4.2, -2.2, -3.4)), b0=.6, b1=.42); K = Path((0, (.05, 5.5, -4.75)), (.7, (.22, 2.2, -4.92)), (1.05, (.50, .7, -4.75)), (1.45, (1.25, -1.1, -4.35)), (2.1, (3.0, -3.6, -3.7)), b0=.9, b1=.5, ph=.3); Q = Path((0, (-.5, 9.6, -3.7)), (.7, (-.3, 6.2, -3.95)), (1.4, (.0, 2.7, -4.1)), (2.2, (.65, -1.5, -3.85)), b0=.4, b1=.27)
    S = shot(t, lambda q: ((-.05, -2.9, -4.95), lerp((-.15, 2, -4.6), (.12, 1.5, -4.2), ease(q/2)), 6, .35+1.0*math.exp(-abs(q-1.35)*4)), 26, floor=-5.55, exp=.25); dol(S, t, P, amp=1.6, roll=lambda u: 60*ease((u-.95)/.35), extra=lambda u: {'jaw': (-1.5*jw('ma', 'C6', u), 0, 0)}); dol(S, t, K, 'kid', amp=1.7, roll=lambda u: -60*ease((u-1.0)/.3)); shk(S, Q, 4.6, jaw=lambda u: 8+22*ease((u-1.0)/.7), amp=1.6)
    F.lights(.7, (-2.2, .5, -1.0), P(t)); F.lights(.6, (2.0, 3.0, -1.2), Q(t)); S.rays((0, 3, 0), 16, 7, .05); amb(S, 1400)
    for i in range(6):
        ti = .30+i*.15; a = t-ti
        if a > 0: p = P(ti); T.smoke((p.x-.1+.1*i, p.y+.6, S.hgt(p.x, p.y)-5.38), (.22+.75*(1-math.exp(-a*2.2))), '7d8570', .5*ease(a/.18)*math.exp(-a*.6), 11+i+a*.4, (1.3, .7), .7)
def C7(t):  # the child alone, and it has chosen
    P, K, Q = flee(v=4.7, gap=lambda u: 3.3-1.0*ease(u/1.8), sx=-.35, sz=.55); Kk = Path(*[(i*.35, V(P(i*.35))) for i in range(12)], b0=1.0, b1=.5); S = shot(t, lambda q: (V((.55, P(q).y-2.7+.35*q, -3.15)), V((-.05, P(q).y+.4, -2.72)), 9, .65), 30, floor=-5.2)
    dol(S, t, Kk, 'kid', amp=1.8, roll=lambda u: 16*math.sin(u*4), extra=lambda u: {'jaw': (-1.5*jw('kid', 'C7', u), 0, 0)}); shk(S, Q, 4.6, jaw=lambda u: 12+20*ease(u/1.4), amp=1.7); F.lights(1.2, (-2.2, P(t).y-1.8, -.7), P(t)); F.lights(1.0, (1.9, Q(t).y-1.2, -.8), Q(t)); S.rays((0, P(t).y+2, 0), 18, 7, .05); amb(S, 1500)
def R19(t):  # the first picture again. one eye stays open. and far behind it
    z = lambda k: (lambda u: V((-.45+.25*k, -1, .03*math.sin(u*.8+k)-.04))); w = ease(t/5.5); S = shot(t, lambda q: (lerp((1.5, -6.3, -2.85), (1.12, -3.35, -2.45), ease(q/6.0)), lerp((0, 0, -2.45), (-.12, -.75, -2.50), ease(q/6.0)), 0, .03), 37)
    dol(S, t, rest((.05, -.2, -2.55), .1, .02), amp=.35, roll=breathe(0), face=z(0)); dol(S, t, rest((-.55, .9, -1.50), .5, .02), 'bull', amp=.35, roll=breathe(2), face=z(.6), shut=(1, 1)); dol(S, t, rest((.04, -.75, -3.22), .3, .02), 'kid', amp=.4, roll=breathe(4), face=z(-.2), shut=(1, 1))
    if t > 3: shk(S, Path((3, (-3.9, 6.2, -2.2)), (7.4, (1.9, 4.6, -2.0)), b0=.22, b1=.22), 4.6, amp=1.2)
    F.lights(1.3, (-2.6, -2.4, -.5), (0, 0, -2.3)); F.lights(.8, (1.6, -2.8, -.7), (0, -1, -2.4)); S.rays((0, 1, 0), 16, 6, .05); amb(S)
LEN = dict(R01=4.3, R02=2.7, R03=2.3, R04=1.4, R05=1.5, R06=2.3, R07=2.0, C1=2.4, C2=2.0, C3=1.8, C4=1.4, C5=2.9, C6=2.0, C7=1.7, R11=2.4, R12=3.1, R13=2.9, R14=2.3, R15=1.35, R16=2.9, R17=2.5, R18=4.0, R19=6.8)
N = {k: round(v*FPS) for k, v in LEN.items()}
def grade(p, out, seed=1):
    """film finish for a phone: full height, deep but readable, cold shadows, light grain"""
    import numpy as np; from PIL import Image, ImageFilter
    im = Image.open(p).convert('RGB'); W, H = im.size; a = np.asarray(im, float)/255; bl = np.asarray(im.filter(ImageFilter.GaussianBlur(H/70)), float)/255; a = 1-(1-a)*(1-np.clip(bl-.45, 0, 1)*.5); l = a.mean(2, keepdims=True); a = l+(a-l)*.92
    a = np.clip((a-.02)/.95, 0, 1); a = a**1.06; a = a*(1.18-.18*a); sh = np.clip(1-l*3, 0, 1); a += sh*np.array([-.004, .004, .010]); y, x = np.mgrid[0:H, 0:W]; r = np.sqrt(((x/W-.5)*.9)**2+((y/H-.47)*.95)**2); a *= (1-np.clip(r-.32, 0, 1)*.95)[..., None]; a += np.random.default_rng(seed).normal(0, .011, (H, W, 1))*(1-.5*l); Image.fromarray((np.clip(a, 0, 1)*255).astype(np.uint8)).save(out, quality=95)
if __name__ == '__main__':
    n, fr, out = sys.argv[1:4]; pc = int(sys.argv[4]) if len(sys.argv) > 4 else 100; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 14; os.makedirs(out, exist_ok=True)
    for f in map(int, fr.split(',')):
        t0 = time.time(); made.clear(); globals()[n](f/FPS); F.shutter(made[0], f/FPS); sc = bpy.context.scene; sc.render.resolution_percentage = pc; sc.cycles.samples = spp; sc.cycles.seed = f; raw = f'/tmp/raw_{n}_{f}.png'; sc.render.filepath = raw; bpy.ops.render.render(write_still=True); grade(raw, f'{out}/{n}_{f:04d}.jpg', f); os.remove(raw); print('done', n, f, round(time.time()-t0), flush=True)
