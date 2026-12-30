"""the fight, with real speed, weight and motion blur.  python fight.py SHOT frame,frame outdir [percent] [spp]"""
import bpy, sys, os, math, random, time, bisect
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from mathutils import Vector, Matrix, Quaternion, noise
import sea, animals, still, film, thriller as T
V = Vector; FPS = 24; ease, lerp = film.ease, film.lerp
class Path:
    """smooth curve through timed points; knows speed, heading and how far the tail has beaten"""
    def __init__(s, *k, b0=.45, b1=.42, ph=0): s.t = [a for a, _ in k]; s.p = [V(p) for _, p in k]; s.b0, s.b1, s.ph = b0, b1, ph; s.tab = None
    def m(s, i): a, b = max(0, i-1), min(len(s.p)-1, i+1); return (s.p[b]-s.p[a])/(s.t[b]-s.t[a])
    def __call__(s, t):
        t0, n = s.t, len(s.t)
        if t <= t0[0]: return s.p[0]+s.m(0)*(t-t0[0])
        if t >= t0[-1]: return s.p[-1]+s.m(n-1)*(t-t0[-1])
        i = bisect.bisect_right(t0, t)-1; h = t0[i+1]-t0[i]; u = (t-t0[i])/h; return s.p[i]*(2*u**3-3*u*u+1)+s.m(i)*h*(u**3-2*u*u+u)+s.p[i+1]*(3*u*u-2*u**3)+s.m(i+1)*h*(u**3-u*u)
    def vel(s, t, e=.04): return (s(t+e)-s(t-e))/(2*e)
    def phase(s, t):
        if s.tab is None: s.tab = [0.]; [s.tab.append(s.tab[-1]+.02*(s.b0+s.b1*s.vel(s.t[0]-2+i*.02).length)) for i in range(int((s.t[-1]-s.t[0]+4)/.02))]
        x = max(0, min((t-s.t[0]+2)/.02, len(s.tab)-1.001)); i = int(x); return s.ph+s.tab[i]+(s.tab[i+1]-s.tab[i])*(x-i)
    def turn(s, t): a, b = s.vel(t-.10), s.vel(t+.10); return math.atan2(a.x*b.y-a.y*b.x, a.x*b.x+a.y*b.y)/.20   # rad/s, + = left
def actor(S, b, path, tm=lambda t: t, amp=1.3, roll=lambda t: 0, extra=lambda t: {}, scale=1, face=None, kick=lambda t: V((0, 0, 0)), bank=16, shark=False):
    """register an animal: called for two instants per frame so the shutter smears real motion"""
    def go(t):
        u = tm(t); v = path.vel(u); a = path.vel(u+.12).length-path.vel(u-.12).length; ph = path.phase(u); w = 2*math.pi*ph; d = V(face(u)) if face else v.normalized() if v.length > .02 else V((0, -1, 0)); tr = max(-3, min(3, path.turn(u))) if v.length > .3 else 0
        ex = dict(extra(u)); k = amp*(1+max(-.3, min(.6, a*.35)))
        if shark: ex.setdefault('spine02', (0, 0, 0)); ex['spine02'] = tuple(x+y for x, y in zip(ex['spine02'], (0, 0, tr*5))); ex['spine03'] = (0, 0, tr*6)
        else: d = d.copy(); d.z += .05*math.cos(w)*k*.7
        b.pose(ph, k, ex); b.place(path(u)+V((0, 0, (0 if shark else .022*math.sin(w)*k*scale)))+kick(u), d, roll(u)-tr*bank, scale)
    S.anim.append((b, go)); return b
def shot(look, t, cam, lens, floor=-6, exp=.4, fstop=None, **k):
    """cam(t) -> place, aim, roll degrees, shake"""
    def full(q):
        p, a, r, sh = cam(q); n = lambda s, f: noise.noise((q*f, s, 3.3)); p = V(p)+V((n(1, .9), n(5, .8), n(9, 1.1)))*.05+V((n(21, 9), n(25, 10), n(29, 11)))*.09*sh; a = V(a)+V((n(41, 1.2), n(45, 1.0), n(49, 1.3)))*.04+V((n(61, 13), n(65, 12), n(69, 14)))*.16*sh; m = (a-p).to_track_quat('-Z', 'Y') @ Quaternion((0, 0, 1), math.radians(r+n(81, .7)*2.2+n(85, 11)*5*sh)); return p, m, a
    p, m, a = full(t); S = still.start(look, 2+t, p, a, lens, res=(1920, 1080), floor=floor, exp=exp, **k); c = bpy.context.scene.camera; S.anim = []; c.rotation_mode = 'QUATERNION'; c.rotation_quaternion = m; S.cam = (c, full); S.dof = fstop
    if fstop: c.data.dof.use_dof = True; c.data.dof.aperture_fstop = fstop; c.data.dof.focus_distance = (a-p).length
    bpy.context.view_layer.update(); return S
def shutter(S, t, open_=.5):
    """two keyframes, half a frame apart: Cycles then blurs bodies, fins and camera like a real shutter"""
    sc = bpy.context.scene; last = {}
    for f, q in ((1, t-open_/2/FPS), (2, t+open_/2/FPS)):
        for b, go in S.anim:
            go(q); b.root.keyframe_insert('location', frame=f)
            r = b.root.rotation_quaternion; o = last.get(b.root.name)
            if o and o.dot(r) < 0: b.root.rotation_quaternion = -r
            last[b.root.name] = b.root.rotation_quaternion.copy(); b.root.keyframe_insert('rotation_quaternion', frame=f)
            for x in b.arm.pose.bones:
                if x.rotation_mode != 'QUATERNION': continue
                o = last.get((b.arm.name, x.name))
                if o and o.dot(x.rotation_quaternion) < 0: x.rotation_quaternion = -x.rotation_quaternion
                last[(b.arm.name, x.name)] = x.rotation_quaternion.copy(); x.keyframe_insert('rotation_quaternion', frame=f); x.keyframe_insert('location', frame=f)
        c, full = S.cam; p, m, a = full(q); o = last.get('c'); m = -m if o and o.dot(m) < 0 else m; last['c'] = m; c.location = p; c.rotation_quaternion = m; c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_quaternion', frame=f)
    for ob in bpy.data.actions:
        for cu in animals.fcurves(ob):
            for kp in cu.keyframe_points: kp.interpolation = 'LINEAR'
    r = sc.render; r.use_motion_blur = True; r.motion_blur_shutter = 1.0; r.motion_blur_position = 'START'; sc.frame_set(1)
def dolphin(S, **k): return animals.Dolphin(S, **k)
def tiger(S, L=4.2): return animals.Tiger(S, L)
def burst(S, c, age, n, size=.016, spread=.18, seed=1):
    """air and foam thrown out by a hit: shoots out, slows down, then rises"""
    if age < 0: return
    r = random.Random(seed); T.bubbles(S, (0, 0, -900), 1, .01, .01); src = bpy.data.objects['b'].data if 'b' in bpy.data.objects else None
    for i in range(n):
        d = V([r.gauss(0, 1) for _ in range(3)]); k = size*r.random()**2.5+.002; sp = r.uniform(.4, 1)*spread*6; q = V(c)+d*sp*(1-math.exp(-age*3.2))/3.2*1.6+V((math.sin(age*7+i)*.02, math.cos(age*6+i)*.02, age*(.22+k*9))); 
        if q.z > -.03: continue
        o = bpy.data.objects.new('b', src); o.location = q; o.scale = (k, k*r.uniform(.7, 1.1), k*r.uniform(.5, .9)); o.visible_shadow = False; bpy.context.collection.objects.link(o)
def trail(S, path, u, n, col, size, dens, every=.07, off=(0, 0, 0), seed=0, t0=-9):
    """blood that is left behind in the water and spreads"""
    for i in range(n):
        q = u-i*every
        if q < t0: break
        T.smoke(path(q)+V(off), size*(1+i*.16), col, dens*(1-i/n)**.8, seed+int(q/every)*1.3)
def lights(e=1, back=(0, 3, -.5), at=(0, 0, -2.5)): T.light(back, at, 260*e, 1.2, (.65, .95, .92))
# ---------------------------------------------------------------- shots
def F1(t):   # she listens. something crosses behind her
    P = Path((0, (0, 0, -2.6)), (3, (.05, -1.1, -2.56)), b0=.35, b1=.3); Q = Path((0, (-5.2, 2.2, -2.3)), (3, (-3.5, -3.4, -2.75)), b0=.2, b1=.2)
    S = shot('abyss', t, lambda q: (P(q)+lerp((1.62, -1.75, -.06), (1.38, -1.52, -.02), q/3), P(q)+V((.12, -.93, -.12)), -2, .05), 46, fstop=2.2)
    m = dolphin(S, scar=True, tone=.85); actor(S, m, P, amp=.7, roll=lambda u: 3*math.sin(u*2)); k = tiger(S); actor(S, k, Q, amp=1.2, shark=True); lights(.8, (-1.4, -2.6, -.8), P(t)+V((0, -.9, -.1))); lights(.35, (.6, 1.4+P(t).y, -.6), P(t)); S.rays((0, -1, 0), 16, 8, .05); film.snow(S, 1400, .0028)
def F2(t):   # it comes at the lens and the jaws open
    Q = Path((0, (-.9, -7.5, -2.5)), (.9, (-.35, -4.0, -2.65)), (1.6, (.05, .15, -2.72)), b0=.4, b1=.28); J = lambda u: 30*ease((u-.75)/.5)
    S = shot('abyss', t, lambda q: ((.15, 2.35, -2.95), lerp((-.4, -2, -2.7), (.05, 1.0, -2.74), ease(q/1.4)), 3, .25+.9*ease((q-.9)/.6)), 28)
    k = tiger(S); actor(S, k, Q, amp=1.5, shark=True, extra=lambda u: {'ORG-mouth': (-J(u), 0, 0)}, roll=lambda u: 6*math.sin(u*3)); lights(1, (-2.4, -1.4, -.9), Q(t)+V((0, 1.6, 0))); S.rays((0, -3, 0), 16, 8, .05); film.snow(S, 1500, .003)
def F3(t):   # the chase: jaws at her tail, she rolls out of the bite
    P = Path((0, (0, 0, -2.7)), (.6, (.05, -2.6, -2.75)), (1.05, (.45, -4.7, -3.15)), (1.6, (1.75, -6.6, -3.0)), (2.1, (3.4, -7.4, -2.4)), b0=.5, b1=.42, ph=.2); Q = Path((0, (-.15, 3.6, -2.5)), (.6, (-.05, .7, -2.62)), (1.05, (.12, -1.55, -2.85)), (1.6, (.2, -4.25, -3.0)), (2.1, (-.1, -6.7, -2.85)), b0=.4, b1=.26, ph=.4)
    J = lambda u: 32*ease((u-.35)/.45)*(1-ease((u-1.18)/.09)); c = lambda q: P(q)*.55+Q(q)*.45
    S = shot('abyss', t, lambda q: (V((c(q).x*.5+4.3, c(q).y-1.5+.5*q, -3.0)), c(q)+V((0, -.7, .05)), -5, .55+.9*math.exp(-abs(q-1.2)*9)), 27, floor=-4.4)
    m = dolphin(S, scar=True, tone=.9); actor(S, m, P, amp=1.55, roll=lambda u: -95*ease((u-.8)/.45)*(1-ease((u-1.5)/.5))); k = tiger(S); actor(S, k, Q, amp=1.6, shark=True, extra=lambda u: {'ORG-mouth': (-J(u), 0, 0)})
    lights(1.2, (-2.8, c(t).y+.8, -.6), c(t)); S.rays((0, -4, 0), 26, 12, .05); film.snow(S, 1600, .003); burst(S, Q(1.2)+V((0, -2.0, -.05)), t-1.2, 260, .013, .14, 3)
HIT = .95
def slow(t): return t if t < HIT else HIT+(t-HIT)*.42+.10*(1-math.exp(-(t-HIT)*6))    # after the hit time stretches
def F5(t):   # she comes up from the dark and breaks into its gills
    C = V((0, -.55, -2.25)); P = Path((0, (2.9, 1.9, -5.0)), (.5, (1.75, .95, -4.15)), (HIT, (.62, .15, -3.02)), (1.25, (.45, .02, -2.80)), (1.9, (.75, .2, -2.95)), b0=.5, b1=.45, ph=.1); Q = Path((0, (-.35, 1.6, -2.0)), (HIT, (-.38, .35, -2.0)), (1.25, (-.72, .05, -1.90)), (1.9, (-1.3, -.35, -1.92)), b0=.3, b1=.3, ph=.15); h = lambda u: max(0, u-HIT); u = slow(t)
    S = shot('abyss', t, lambda q: (lerp((3.5, -3.3, -3.1), (2.7, -2.9, -2.75), ease(q/2.6)), lerp((.35, -.2, -2.75), (-.1, -.40, -2.22), ease(q/1.0)), -4, .2+1.25*math.exp(-max(0, q-HIT)*4.5)*(q > HIT)), 31, floor=-5.4)
    m = dolphin(S, scar=True, tone=.9); D0 = V((-.52, -.52, .68)); actor(S, m, P, slow, amp=1.7, face=lambda u: P.vel(min(u, HIT-.05)).normalized().lerp(D0+V((.0, -.2, -.5))*ease(h(u)/.8), ease(h(u)/.35)), roll=lambda u: 14+25*ease(h(u)/.7), extra=lambda u: {'spine.003': (14*math.exp(-h(u)*4)*(h(u) > 0), 0, 0)}, bank=4)
    k = tiger(S); actor(S, k, Q, slow, amp=1.3, shark=True, bank=0, face=lambda u: V((.30-.9*ease(h(u)/.6), -1, .05+.30*ease(h(u)/.5))), roll=lambda u: -8-48*ease(h(u)/.55), extra=lambda u: {'ORG-mouth': (-(6+26*ease(h(u)/.10)), 0, 0), 'spine02': (0, 0, 20*ease(h(u)/.14)*(1-.5*ease((h(u)-.2)/.6)))})
    lights(1.1, (-2.4, -2.2, -.7), (0, -.5, -2.4)); lights(.6, (1.2, 2.3, -.8), (.2, 0, -2.8)); S.rays((0, 0, 0), 18, 8, .05); film.snow(S, 1600, .003); a = h(u)
    if a > 0: burst(S, C+V((.05, -.1, -.35)), a*2.0, 900, .017, .17, 5); g = min(1, a/.12); T.smoke(C+V((.0, -.1, -.3)), .25+1.3*(1-math.exp(-a*2.2)), '5a0b08', .92*g, 3+a*.5); T.smoke(C+V((-.3, -.3, -.05)), .15+.9*(1-math.exp(-a*1.8)), '6e0d09', .8*g, 9+a*.5)
def F6(t):   # the shark drops, throws up the sand and slides off bleeding
    Q = Path((0, (.6, 1.2, -2.6)), (.8, (.3, .1, -4.15)), (1.5, (-.5, -1.4, -4.1)), (2.6, (-3.4, -3.6, -3.3)), b0=.4, b1=.35); S = shot('abyss', t, lambda q: ((2.6, -3.3, -4.35), lerp((.35, .2, -3.5), (-1.6, -2.2, -3.75), ease(q/2.2)), 4, .2+1.5*math.exp(-abs(q-.78)*6)), 28, floor=-5.0)
    k = tiger(S); actor(S, k, Q, amp=1.8, shark=True, roll=lambda u: -70*(1-ease((u-.5)/.9)), extra=lambda u: {'ORG-mouth': (-(20+8*math.sin(u*9))*(1-ease((u-1.4)/.6)), 0, 0)}); lights(1.2, (-2.6, 1.0, -1.2), (0, -.6, -4)); S.rays((0, 0, 0), 18, 9, .05); film.snow(S, 1500, .003)
    trail(S, Q, t, 9, '5a0b08', .26, .7, .11, (0, -.2, 0), 4)
    if t > .7:
        a = t-.7
        for i in range(5): T.smoke((.7-i*.55, .5-i*.55, S.hgt(.7-i*.55, .5-i*.55)+.12+.25*(1-math.exp(-a*1.5))), (.45+1.2*(1-math.exp(-a*2)))*(1-.08*i), '8a917a', .95*ease((a-.10*i)/.3), 11+i+a*.4, (1.4, .75), .7)
def F7(t):   # she is hurt. and behind her, there are three more
    P = Path((0, (0, 0, -2.6)), (4, (.05, -.55, -2.66)), b0=.4, b1=.3); S = shot('abyss', t, lambda q: (P(q)+lerp((1.25, -1.72, -.02), (1.62, -2.35, .10), ease(q/3.6)), P(q)+lerp((.10, -.98, -.13), (-.25, -.6, -.02), ease((q-1.2)/2.4)), 2, .1), 42, fstop=3.2)
    m = dolphin(S, scar=True, tone=.85); actor(S, m, P, amp=.75, face=lambda u: V((.06, -1, -.03+.03*math.sin(u*1.6))), roll=lambda u: 7+4*math.sin(u*2.4), extra=lambda u: {'jaw': (-3-2*math.sin(u*2.4), 0, 0)})
    for i, (x, y, z, d) in enumerate(((-3.9, 1.9, -2.35, (.35, -1, -.05)), (-1.6, 5.2, -2.15, (.05, -1, -.05)), (-6.4, -1.0, -2.75, (.75, -.7, 0)))):
        v = V(d).normalized()*.55; o = V((x, y, z)); k = tiger(S, 4.0+.3*i); actor(S, k, Path((-1, o-v*1.6), (0, o-v*.6), (4, o+v*3.4), b0=.25, b1=.2, ph=.3*i), amp=1.2, shark=True, bank=0)
    lights(.8, (-1.5, -2.6, -.8), P(t)+V((0, -.9, -.1))); S.rays((0, 1, 0), 16, 8, .05); film.snow(S, 1500, .0028); trail(S, lambda u: P(t)+V((.10, .30+(t-u)*.42, -.10+(t-u)*.10)), t, 9, '4a0a08', .075, .85, .16, (0, 0, 0), 2)
LEN = {'F1': 3.0, 'F2': 1.5, 'F3': 2.1, 'F5': 2.7, 'F6': 2.6, 'F7': 3.8}
if __name__ == '__main__':
    n, fr, out = sys.argv[1:4]; pc = int(sys.argv[4]) if len(sys.argv) > 4 else 100; spp = int(sys.argv[5]) if len(sys.argv) > 5 else 16; os.makedirs(out, exist_ok=True)
    for f in map(int, fr.split(',')):
        t0 = time.time(); S = None; made = []; o = shot; globals()['shot'] = lambda *a, **k: made.append(o(*a, **k)) or made[-1]; globals()[n](f/FPS); globals()['shot'] = o; shutter(made[0], f/FPS); sc = bpy.context.scene; sc.render.resolution_percentage = pc; sc.cycles.samples = spp; sc.cycles.seed = f; sc.render.filepath = f'/tmp/raw_{n}_{f}.png'; bpy.ops.render.render(write_still=True); T.grade(f'/tmp/raw_{n}_{f}.png', f'{out}/{n}_{f:04d}.jpg', f); os.remove(f'/tmp/raw_{n}_{f}.png'); print('done', n, f, round(time.time()-t0), flush=True)
