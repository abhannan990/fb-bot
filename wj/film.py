"""Moving shots of the opening. python film.py OUT PART PARTS [scale spp [step [shots]]] -> OUT/<shot>_<frame>.jpg (30 fps). Each shot builds one world, then a camera path and walking animals as functions of time."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from world import *; import world as w, still as st, subprocess
FPS = 30; ease = lambda u: (lambda q: q * q * (3 - 2 * q))(min(1, max(0, u))); mix = lambda a, b, u: V(a) + (V(b) - V(a)) * u
def go(E, v, yaw, n):
    """walk straight on: v metres a second along the way it faces (yaw 0 = -Y)"""
    p = E.location.copy(); d = V((math.sin(math.radians(yaw)), -math.cos(math.radians(yaw)), 0)) * v / FPS
    for f in (0, n): E.location = p + d * f; E.keyframe_insert('location', frame=f)
    for c in E.animation_data.action.layers[0].strips[0].channelbags[0].fcurves:
        for k in c.keyframe_points: k.interpolation = 'LINEAR'
def path(c, n, a, b, hand=.012, fo=None, ez=True, seed=1):
    """camera from a=(place, target) to b, with a little hand movement"""
    for f in range(n + 1):
        u = ease(f / n) if ez else f / n; t = f / FPS; j = V((math.sin(t * 2.1 + seed), math.cos(t * 1.7 + seed), math.sin(t * 2.9 + seed * 2))) * hand
        aim(c, mix(a[0], b[0], u) + j, mix(a[1], b[1], u) + j * 2.5); c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
        if fo is not None: c.data.dof.focus_distance = ((fo(t) if callable(fo) else V(fo)) - c.location).length; c.data.dof.keyframe_insert('focus_distance', frame=f)
DAY = lambda sun=(-.9, -1.0, .95): sky('kloofendal_48d_partly_cloudy_puresky', 200, .9, sun=sun, sune=5)
def lights(red, green_at=None):
    """the hanging light: red, turning green at a frame"""
    tlight(.9, 4.2, 3.25); R_ = []
    for z, c, on in ((4.28, (1, .03, .01), 1), (3.49, (.02, 1, .12), 0)):
        st.glow(.9, 4.0, z, c, 30, .13); m = bpy.context.object.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength']
        for f in ((0, green_at - 1, green_at) if green_at else (0,)): m.default_value = 30 if ((f < (green_at or 1e9)) == bool(on)) else .002; m.keyframe_insert('default_value', frame=f)
def crowd(n):
    e = animal('eleB', (2.7, 17, 0), 6, speed=1.1); go(e, 1.25, 6, n); g = animal('girA', (-5.0, 24, 0), 8, speed=.9); go(g, 1.5, 8, n); r = animal('rhiB', (-3.0, 38, 0), 0, 'walking', 5); go(r, 1.3, 0, n); animal('zebA', (5.6, 6.6, 0), -25, at=10); b = animal('beaB', (9.4, 22, .15), 0); go(b, 1.2, 0, n); taxi(-4.6, 12, 0)
def A1(n): street(cross=(3,)); lamps(range(12, 150, 26)); DAY(); animal('tigA', (-1.25, -1.2, 0), 20, at=40); crowd(n); lights(1); c = cam((.55, -6, .95), (.1, 6, 1.95), 27, 4); path(c, n, ((.9, -7.0, .8), (.1, 6, 2.1)), ((.35, -5.0, 1.0), (-.1, 6, 1.9)), fo=(-1.2, -1.6, .9)); return (40, 320), 'city'
def A2(n): street(cross=(3,)); lamps(range(12, 150, 26)); DAY((-.3, -1.0, .8)); animal('tigA', (-1.25, -1.2, 0), 20, at=170); crowd(n); lights(1, 64); c = cam((-.1, -3.8, .8), (-.9, 2, 1.6), 30, 2.8); path(c, n, ((-.15, -3.7, .62), (-.55, 2, 1.75)), ((-.3, -3.45, .66), (-.6, 2, 1.72)), fo=(-1.05, -1.9, .85)); return (40, 320), 'city'
def B1(n): street(cross=(-14,)); lamps(range(12, 150, 26)); DAY((-.3, -1, .42)); e = animal('eleB', (.1, 11, 0), 4, speed=1.1); go(e, 1.3, 4, n); taxi(-4.9, 9, 0); taxi(4.9, 16, 180); z = animal('zebA', (6, 20, 0), 0); r = animal('rhiB', (-4.5, 30, 0), 0, 'walking'); go(r, 1.3, 0, n); c = cam((1.3, 0, .5), (0, 9, 2), 24, 5); path(c, n, ((1.7, .2, .45), (.1, 9, 2.1)), ((1.2, -.6, .5), (.1, 7, 2.2)), fo=lambda t: V((.2, 9.5 - 1.3 * t, 1.8))); return (40, 320), 'city'
def B2(n):
    street(cross=(-14,)); lamps(range(12, 150, 26)); DAY((.9, -1.0, .8)); animal('girA', (-9.3, 6, .15), -62, at=12, h=5.9, speed=.3); e = animal('eleB', (1, 30, 0), 4); go(e, 1.3, 4, n); taxi(-3.6, 22, 0)
    c = cam((-5.6, -.9, 4.3), (-10.1, 8, 5.1), 30, 3.5); path(c, n, ((-5.2, -1.2, 3.4), (-10.0, 8, 4.7)), ((-6.0, -.5, 4.7), (-10.3, 8, 5.0)), fo=(-9.9, 5.6, 4.9)); return (40, 320), 'city'
def C1(n):
    street(cross=(3,)); lamps(range(12, 150, 26)); DAY()
    for nm, x, y, yw, v, act in (('beaB', -7.5, 2.4, 90, 1.2, None), ('rhiB', 6.5, 3.9, -90, 1.3, 'walking'), ('eleB', -10, 12, 60, 1.2, None), ('girA', -1.8, 24, 0, 1.5, None)): e = animal(nm, (x, y, 0), yw, act); go(e, v, yw, n)
    animal('zebA', (-.6, 3.1, 0), 15, at=20); animal('tigA', (2.2, -2.2, 0), 10, at=300); animal('hipA', (-4.2, -1.9, 0), 25, 'Iddle1'); animal('kanA', (5.2, -2.6, 0), -30); taxi(5, 24, 0); taxi(-4.6, 20, 0); lights(1)
    c = cam((0, -13, 9), (0, 6, 1), 26); path(c, n, ((1.6, -14, 8.5), (0, 6, .9)), ((.3, -11.0, 4.6), (0, 8, 1.3))); return (45, 330), 'city'
def D1(n):
    import random as r_; R = r_.Random(11); P = forest_path(R); fr = range(0, n + 1)
    for who, x, y, yw, at, h in (('real_mom', -.75, 5.2, 8, 6, 1.68), ('real_dad', .6, 6.4, -3, 14, 1.8), ('real_teen', 1.7, 8.2, -8, 24, 1.72)): e = man(who, (x, y, 0), yw, 'q_Walk_Loop', at, fr, h=h); go(e, 1.15, yw, n)
    c = cam((.25, -.4, 1.05), (.1, 7, 2), 27, 4); path(c, n, ((.35, -.3, .8), (.1, 7, 2.1)), ((.2, -1.3, 1.1), (.1, 7, 1.8)), fo=lambda t: V((0, 5.4 - 1.15 * t, 1.3))); return (7, 80), 'jungle'
def forest_path(R):
    P = st.forest(R, 54, 11, 90, 40); sky('kloofendal_48d_partly_cloudy_puresky', 0, .75, sun=(.7, 1.1, 1.1), sune=8, sunc=(1, .88, .62))
    for i in range(90): x = R.choice((-1, 1)) * R.uniform(1.3, 9); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr'))], (x, R.uniform(1.6, 16), -.25), R.uniform(0, 360), R.uniform(.7, 1.4))
    return P
def D2(n): R = random.Random(11); forest_path(R); man('real_dad', (.15, 4.4, 0), float(os.environ.get('YW', -12)), os.environ.get('CL', 'q_Idle_Loop'), int(os.environ.get('AT', 10)), range(0, n + 1), h=1.8, face=dict(browInnerUp=.5, eyeWideLeft=.25, eyeWideRight=.25)); c = cam((.5, 1.6, 1.6), (.1, 4.4, 1.5), 42, 2.8); path(c, n, ((.75, 1.5, 1.62), (.1, 4.4, 1.48)), ((.45, 2.1, 1.66), (.12, 4.4, 1.56)), fo=(.15, 4.25, 1.6)); return (5, 70), 'jungle'
def E1(n): st.s3(frames=range(0, n + 1)); c = w.S.camera; path(c, n, ((-2.3, -2.2, 2.3), (1.2, 2.5, -.6)), ((-1.6, -2.5, 3.6), (1.6, 2.4, -1.25)), fo=(.3, .2, .9)); return (5, 40), 'deep'
def E2(n): st.s3(frames=range(0, n + 1)); c = w.S.camera; c.data.lens = 40; path(c, n, ((1.3, 2.9, -1.5), (4.1, 4.5, -2.5)), ((1.9, 3.1, -1.75), (3.9, 4.5, -2.4)), fo=(3.6, 4.4, -2.3)); return (3, 30), 'deep'
def F1(n):      # the edge of the jungle: their city far away
    R = random.Random(21); P = st.forest(R, 40, 12, 60, 46, gap=9); sky('kloofendal_48d_partly_cloudy_puresky', 0, .8, sun=(.9, 1.1, .5), sune=7, sunc=(1, .8, .5))
    for i in range(150): y = R.uniform(1.5, 50); x = R.choice((-1, 1)) * R.uniform(1.0 + y * .12, 7 + y * .5); put(P[R.choice(('fern', 'fern', 'cal', 'ant', 'shr', 'fern'))], (x, y, -.25), R.uniform(0, 360), R.uniform(.7, 1.7))
    for i, (x, y, k, s_) in enumerate(((-52, 215, 'bMid1', 1.5), (-20, 240, 'bMid1', 2.1), (4, 225, 'bLow2', 1.7), (24, 260, 'bMid1', 2.6), (52, 230, 'bLow4', 2.2), (74, 245, 'bMid1', 1.8), (-78, 240, 'bLow3', 2.0), (-38, 270, 'bLow2', 2.6))): put(proto(k, f'{ROOT}/glb/{k}.glb', .01), (x * 2.0, y * 2.3, -2), 0, s_)
    box((0, 620, -3), (1500, 900, 1), flat((.10, .13, .05), 1))
    go(man('real_dad', (.25, 4.6, .0), 176, 'q_Walk_Loop', 6, range(0, n + 1), h=1.8), .9, 176, n); c = cam((0, 0, 2), (0, 9, 3), 30, 5); path(c, n, ((-.5, 1.0, 1.35), (.6, 40, 7)), ((-.9, .2, 2.5), (1.2, 40, 9)), fo=lambda t: V((.2, 4.6 + .9 * t, 1.3))); return (14, 900), 'jungle'
def G1(n): m = st.s5(walk=n); path(w.S.camera, n, ((1.3, -6.4, .6), (.1, 5, 2.1)), ((.7, -3.9, .8), (.05, 5, 2.15)), fo=(0, 3.4, 2)); return m, 'dusk'
def C2(n):      # a zebra on the zebra crossing
    street(cross=(3,)); lamps(range(12, 150, 26)); DAY((-.5, -1.0, .7)); z = animal('zebA', (-.5, 3.0, 0), 62, at=6); e = animal('eleB', (3.2, 17, 0), 4); go(e, 1.25, 4, n); animal('hipA', (-4.4, 8.5, 0), 20, 'Iddle1'); taxi(4.6, 30, 0); taxi(-4.6, 22, 0); lights(1)
    c = cam((0, 0, 1), (0, 5, 1), 30, 3.5); path(c, n, ((1.5, -1.2, .55), (-.2, 5, 1.3)), ((1.0, -.7, .7), (-.3, 5, 1.25)), fo=(-.4, 2.8, 1)); return (40, 320), 'city'
def E0(n): st.s3(frames=range(0, n + 1)); c = w.S.camera; c.data.lens = 32; path(c, n, ((1.9, 2.5, .9), (0, .1, .55)), ((1.3, 2.3, 1.05), (.05, .1, .62)), fo=(0, .3, .8)); return (4, 30), 'deep'
def G0(n):      # the same street in the evening: they own it
    street(cross=(-3,)); lamps(range(6, 150, 20)); st.dusk()
    for nm, x, y, yw, v, act in (('eleB', -2.2, 12, 4, 1.25, None), ('rhiB', 2.6, 8.5, -4, 1.3, 'walking'), ('beaB', -5.6, 7.5, 6, 1.2, None), ('girA', 5.4, 22, 0, 1.5, None)): e = animal(nm, (x, y, 0), yw, act); go(e, v, yw, n)
    c = cam((0, 0, 1), (0, 9, 2), 26, 5); path(c, n, ((-1.9, -.6, .4), (.1, 9, 2.0)), ((1.1, -1.0, .5), (0, 9, 1.9)), fo=lambda t: V((0, 9 - 1.25 * t, 1.5))); return (25, 200), 'dusk'
LEN = dict(A1=57, A2=93, B1=58, B2=91, C1=91, C2=54, D1=39, D2=52, E0=81, E1=64, E2=49, F1=104, G0=72, G1=132)
def main(table):
    OUT, PART, N = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]); SC, SP, STEP = [int(x) for x in (sys.argv[4:7] + ['100', '16', '1'][len(sys.argv[4:7]):])]; only = sys.argv[7].split(',') if len(sys.argv) > 7 else list(LEN); os.makedirs(OUT, exist_ok=True)
    F = [(s, f) for s in only for f in range(0, LEN[s], STEP)]; F = F[len(F) * PART // N:len(F) * (PART + 1) // N]; sys.path.insert(0, os.path.dirname(__file__)); from look import look; import cv2
    cur = None
    for s, f in F:
        if s != cur: w.LIB.clear(); st.S = w.S = start(FPS); S = w.S; mist, lk = table[s](LEN[s]); cur = s; globals()['S'] = w.S; table['S'] = w.S
        t0 = time.time(); w.S.frame_set(f); render('/tmp/fr%d.exr' % os.getpid(), SC, SP, mist, mb=True); cv2.imwrite(f'{OUT}/{s}_{f:04d}.jpg', look('/tmp/fr%d.exr' % os.getpid(), lk, seed=f), [1, 95]); print('FRAME', s, f, round(time.time() - t0, 1), flush=True)
if __name__ == '__main__': main(globals())
