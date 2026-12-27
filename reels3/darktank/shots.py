"""Camera, light and tank moves per scene. Forward is -y. T1 is the tank ahead, T0 is ours."""
import math, os, json
S = math.sin; clamp = lambda x, a=0., b=1.: max(a, min(b, x)); ss = lambda x: clamp(x) ** 2 * (3 - 2 * clamp(x)); FPS = 24; H = os.path.dirname(os.path.abspath(__file__))
def flash(t, *hits):
    """lightning: two quick strokes and a slow fade"""
    v = 0
    for h in hits:
        d = t - h
        if d >= 0: v = max(v, math.exp(-d * 5.5) * (1 if d < .06 or d > .13 else .35))
    return v
TL = json.load(open(os.path.join(H, 'timeline.json'))) if os.path.exists(os.path.join(H, 'timeline.json')) else []
def at(f):
    t = f / FPS
    for i, (a, b) in enumerate(TL):
        if t < b or i == len(TL) - 1: return i, t - a
def frame(E, s, t):
    V, T0, T1, look, ground = E['V'], E['T0'], E['T1'], E['look'], E['ground']; fl = 0.; night = .40; lamp = 1.; fog = .026; head = 0.; fire = .5; bd = (.45, .55, .55); st = {}
    def tank(T, y, d, x=0., seedp=0.):
        T.location = (x, y, -.085 + .014 * S(d * 2.3 + seedp) + .008 * S(d * 5.1)); T.rotation_euler = (.010 * S(d * 1.9 + seedp), .008 * S(d * 2.6 + seedp), .006 * S(d * .7 + seedp))
    T0.hide_render = T1.hide_render = False; d = t * 3.2
    if s == 0:      # our tank comes out of the rain, lit by lightning
        tank(T0, 1.5 - d, d); tank(T1, 60, 0); fl = max(flash(t, 0.0, 1.45), .10); look((-1.75, -7.4 - d * .80, .62), (.15, 0.2 - d, 1.30), 40, .02); bd = (.75, .35, .55); night = .35
    elif s == 1:    # the tank ahead, close
        tank(T0, 3.4 - d, d); tank(T1, -6.6 - d, d, .1, 2); fl = max(flash(t, .5, 1.7), .07); look((4.1, 5.4 - d, 2.5), (-.35, -4.0 - d, 1.0), 42); bd = (.8, .5, .5)
    elif s == 2:    # one lamp shows everything
        tank(T0, 0 - d, d); tank(T1, 60, 0); on = 1 if t > .55 else 0; head = 1100 * on; look((3.4, -13.5 - d, 1.9 + .25 * t), (.1, -3.0 - d, 1.25), 38); fog = .028; fire = .25
    elif s == 3:    # the little box
        tank(T1, -3 - d, d); tank(T0, 60, 0); p = E['LB2'].location; k = ss(t / 3.0); y = -3 - d + 3.03; fl = max(flash(t, .15), .05); look((1.10 + .85 - .62 * k, y + 3.0 - 1.55 * k, 1.90 - .27 * k), (1.10 - .22 * (1 - k), y, 1.42), 30, 0, 3.0 - 1.55 * k, 4)
    elif s in (4, 5, 6, 8):   # the driver's view: only the lights count
        far = {4: 62 - 5 * t, 5: 34 - 9 * ss(t / 1.6), 6: 19 - 9.5 * ss(t / 1.3), 8: 24.}[s]; tank(T0, 0 - d, d); tank(T1, -far - d, d, -.35 + .25 * S(t * .8), 1)
        fire = {4: .11, 5: .11, 6: .16, 8: .13}[s]; night = .55; look((.62, .35 - d, 2.55 + .012 * S(t * 23)), (.55, -30 - d, {4: 1.2, 5: 1.0, 6: -.9, 8: 1.0}[s]), {4: 27, 5: 27, 6: 30, 8: 27}[s]); fl = .03 + (.35 * flash(t, .25) if s == 6 else 0); st = dict(far=far)
    elif s == 7:    # three distances, same lens (split picture is made in comp.py)
        far = [64, 31, 11.5][min(2, int(t))]; tank(T0, 60, 0); tank(T1, -far, 0); look((.8, 0, 1.9), (2.4, -30, 1.2), 22); fire = .12; night = .55; fl = .06
    E['setv'](fire=fire * (.85 + .15 * S(t * 9) * S(t * 5.3))); E['FIRE'].data.energy = 1.5 * fire; E['sun'](E['FIRE'], (.42, -1, .16)); E['drive'](d if s != 7 else 0); E['setv'](flash=clamp(fl), time=t + s * 7.3, lamp=lamp, fog=fog); E['MOON'].data.energy = night; E['sun'](E['MOON'], (-.5, -.6, .62)); E['BOLT'].data.energy = 5.5 * fl; E['sun'](E['BOLT'], bd)
    E['HEAD'].data.energy = head; E['HEAD'].location = (1.05, T0.location.y - 2.75, 1.45); E['HEAD'].rotation_euler = (V((.10, -1, -.10))).to_track_quat('-Z', 'Y').to_euler(); st['flash'] = round(fl, 3); return st
