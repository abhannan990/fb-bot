"""Sound for the daily long videos: python3 longday/sound.py WORK STORY -> WORK/mix.wav
Every cut, word and graphic makes its own sound (from WORK/spec.json); shot 'snd' tags add the place (gas, mask, crowd, rain...). MUSIC in the story file:
(from anchor, to anchor, file or 'pulse', gain[, offset]). Voice stays ~28 dB over the bed (sidechain)."""
import json, os, subprocess, sys, importlib.util
import numpy as np
from scipy.signal import lfilter, butter, sosfilt
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(HERE); W = sys.argv[1]; SR = 48000; rng = np.random.default_rng(5)
sp = importlib.util.spec_from_file_location('story', f'{HERE}/{sys.argv[2]}.py'); story = importlib.util.module_from_spec(sp); sp.loader.exec_module(story)
SPEC = json.load(open(f'{W}/spec.json')); M = json.load(open(f'{W}/master.json')); END = SPEC['end']; LINES = {l['id']: l for l in M['lines']}
def at(a):
    if isinstance(a, (int, float)): return float(a)
    off = 0.0
    if '+' in a: a, o = a.split('+'); off = float(o)
    elif '~' in a: a, o = a.split('~'); off = -float(o)
    if a in ('', '0'): return off
    if a == 'end': return END
    i, _, w = a.partition(':'); l = LINES.get(i); e = 'e' if w.endswith('e') else 's'; w = w.rstrip('e'); return None if l is None else (l['words'][int(w)][e] if w else l['start'] - .1) + off
N = int((END + .5) * SR); fx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
def load(p, start=0., dur=None):
    p = next(q for q in (p, f'{REPO}/vb/sfx_rec/{p}', f'{REPO}/reels3/sfx_oga/{p}', f'{REPO}/vb/music/{p}') if os.path.exists(q))
    a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-ss', str(start), '-i', p] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32).reshape(-1, 2).copy(); return a / (np.abs(a).max() or 1)
def put(b, a, t, g=1., pan=0., fi=.004, fo=.03):
    if a.ndim == 1: a = np.stack([a * (1 - max(0, pan)), a * (1 + min(0, pan))], 1)
    i = int(t * SR)
    if i < 0: a = a[-i:]; i = 0
    a = a[:max(0, N - i)].copy(); n = len(a)
    if n < 10: return
    x, y = min(n // 2, int(fi * SR)) or 1, min(n // 2, int(fo * SR)) or 1; a[:x] *= np.linspace(0, 1, x)[:, None]; a[-y:] *= np.linspace(1, 0, y)[:, None]; b[i:i + n] += a * g
T = lambda d: np.arange(int(d * SR)) / SR
nz = lambda d: rng.standard_normal(int(d * SR)).astype(np.float32)
bp = lambda x, a, b: sosfilt(butter(2, [a, b], 'bandpass', fs=SR, output='sos'), x).astype(np.float32)
lp = lambda x, a: sosfilt(butter(2, a, 'lowpass', fs=SR, output='sos'), x).astype(np.float32)
nm = lambda x: x / (np.abs(x).max() or 1)
def whoosh(d=.45):
    t = T(d); e = np.sin(np.pi * (t / d) ** .7) ** 2; a, b = bp(nz(d), 300, 1100), bp(nz(d), 1200, 5200); u = t / d; return nm((a * (1 - u) * 1.6 + b * u) * e)
def boom(d=1.1, f=52): t = T(d); return nm(np.sin(2 * np.pi * (f * t + 26 * (1 - np.exp(-t * 16)) / 16 * 2)) * np.exp(-t * 4.6) + lp(nz(d), 260) * np.exp(-t * 16) * 1.2 + bp(nz(d), 1500, 5000) * np.exp(-t * 90) * .5)
def tick(f=2100): t = T(.06); return np.sin(2 * np.pi * f * t) * np.exp(-t * 95) + bp(nz(.06), 2500, 8000) * np.exp(-t * 170) * .6
def pop(f=420): t = T(.12); return np.sin(2 * np.pi * (f * t + 900 * t ** 2)) * np.exp(-t * 36)
def riser(d): t = T(d); u = t / d; return nm(bp(nz(d), 700, 6000) * u ** 2.4 + .5 * np.sin(2 * np.pi * (120 * t + 260 * t ** 2 / d)) * u ** 2) 
def thud(): return nm(load('metal_slam_01.ogg')[:, 0])
def pencil(d): t = T(d); return nm(bp(nz(d), 1800, 6500) * (.55 + .45 * np.sin(2 * np.pi * 9 * t)) * np.sin(np.pi * t / d) ** .5)
def breath(d):                       # breathing inside a mask
    t = T(d); o = np.zeros(len(t), np.float32); a = bp(nz(d), 380, 1300); b = bp(nz(d), 180, 700); c = t % 2.3; o = a * np.clip(np.sin(np.pi * c / .95), 0, 1) * (c < .95) + b * 1.7 * np.clip(np.sin(np.pi * (c - 1.1) / 1.05), 0, 1) * ((c > 1.1) & (c < 2.15)); return nm(o)
def hiss(d): t = T(d); return nm(bp(nz(d), 2600, 9000)) * (.7 + .3 * np.sin(t * 2.1))
def heart(d):
    o = np.zeros(int(d * SR), np.float32); b = nm(np.sin(2 * np.pi * 50 * T(.22)) * np.exp(-T(.22) * 22)); k = 0.
    while k < d - .6:
        for q, g in ((k, 1), (k + .24, .7)): i = int(q * SR); o[i:i + len(b)] += b[:len(o) - i] * g
        k += .78
    return o
def tape(d): t = T(d); u = t / d; return nm(np.sin(2 * np.pi * np.cumsum(500 + 1500 * np.abs(np.sin(t * 23)) + 700 * u) / SR) * .4 + bp(nz(d), 900, 4000) * (.5 + .5 * np.sin(2 * np.pi * 17 * t))) * np.minimum(1, t / .08)
def room(d): return nm(lp(nz(d), 220))
def pulse(d, bpm=112):               # our own driving bed: low pulse, kick, ticking hats; no outside music
    b = 60 / bpm; o = np.zeros(int(d * SR) + SR, np.float32); k = nm(np.sin(2 * np.pi * (46 * T(.3) + 5 * (1 - np.exp(-T(.3) * 30)))) * np.exp(-T(.3) * 13)); h = bp(nz(.05), 6000, 12000) * np.exp(-T(.05) * 90); n = 0; root = [55, 55, 65.4, 49]
    while n * b / 4 < d:
        i = int(n * b / 4 * SR); f = root[(n // 32) % 4]; t = T(b / 4 * .92); s = (np.sign(np.sin(2 * np.pi * f * t)) * .35 + np.sin(2 * np.pi * f * 2 * t) * .4) * np.exp(-t * 9) * (1 if n % 4 == 0 else .62); s = lp(s.astype(np.float32), 700); o[i:i + len(s)] += s * .55
        if n % 8 in (0, 5): o[i:i + len(k)] += k * .8
        if n % 2 == 0 and n >= 32: o[i:i + len(h)] += h * (.5 if n % 4 else .28)
        if n % 16 == 12 and n >= 32: c = bp(nz(.16), 900, 4500) * np.exp(-T(.16) * 26); o[i:i + len(c)] += c * .6
        n += 1
    p = np.zeros(len(o), np.float32); t = np.arange(len(o)) / SR
    for j, f in enumerate((110, 130.8, 164.8)): p += np.sin(2 * np.pi * f * t + 2 * np.sin(t * .3 + j)) * (.5 + .5 * np.sin(t * .21 + j * 2))
    return nm(o + lp(p, 900) * .1)[:int(d * SR)]
# cuts
for s in SPEC['shots']:
    t0, t1, d = s['t0'], s['t1'], s['t1'] - s['t0']; tr = s['tr']
    if tr.startswith('whip'): put(fx, whoosh(.42), t0 - .2, .5, rng.uniform(-.4, .4))
    if tr == 'punch': put(fx, boom(.7, 60), t0 - .01, .42); put(fx, whoosh(.25), t0 - .2, .25)
    if tr == 'flash': put(fx, boom(1.3), t0, .6); put(fx, whoosh(.5), t0 - .4, .3)
    if tr == 'glitch': put(fx, tape(.22), t0 - .02, .3)
    for k in s['snd'].split():
        k, _, v = k.partition('='); v = float(v or 1)
        if k == 'mask': put(fx, breath(d + .2), t0, .5 * v, fi=.1, fo=.2)
        elif k == 'hiss': put(fx, hiss(d + .3), t0, .16 * v, fi=.3, fo=.3)
        elif k == 'heart': put(fx, heart(d), t0, .75 * v)
        elif k == 'slam': put(fx, thud(), t0 + d * 0 + (v if v != 1 else .05), .8); put(fx, boom(1.2, 44), t0 + (v if v != 1 else .05), .55)
        elif k == 'rewind': put(fx, tape(d), t0, .3 * v)
        elif k == 'room': put(fx, room(d + .3), t0, .2 * v, fi=.2, fo=.2)
        elif k == 'riser': put(fx, riser(d), t0, .4 * v, fo=.01)
        elif k == 'tick': [put(fx, tick(1500 if i % 2 else 1900), t0 + i * .5, .3 * v) for i in range(int(d / .5) + 1)]
        elif k == 'steps': [put(fx, nm(lp(nz(.12), 700) * np.exp(-T(.12) * 40)), t0 + i * .27 + rng.uniform(-.02, .02), .35 * v, rng.uniform(-.5, .5)) for i in range(int(d / .27))]
        elif k == 'gun': [put(fx, load('lmg_fire01.mp3', 0, .28), t0 + .15 + i * .8, .4 * v, fo=.1) for i in range(max(1, int(d / .8)))]
        elif k == 'mg': [put(fx, load('lmg_fire01.mp3'), t0 + .1 + i * 1.3, .32 * v) for i in range(max(1, int(d / 1.3)))]
        elif k == 'blast': put(fx, load('explosion.wav'), t0 + .02, .9 * v); put(fx, boom(1.6, 38), t0, .7 * v)
        elif k == 'wind': w = load('wind_0.ogg'); put(fx, np.tile(w, (int(d * SR) // len(w) + 2, 1))[:int((d + .4) * SR)], t0, .22 * v, fi=.3, fo=.3)
        elif k == 'forest': put(fx, load('forest_amb.mp3', 3, d + .4), t0, .3 * v, fi=.3, fo=.3)
        elif k == 'water': put(fx, nm(bp(nz(d + .3), 180, 1400) * (.65 + .35 * np.sin(2 * np.pi * .7 * T(d + .3)) * np.sin(2 * np.pi * 1.9 * T(d + .3)))), t0, .15 * v, fi=.2, fo=.3)
        elif k == 'splash': put(fx, nm(bp(nz(1.1), 250, 6000) * np.exp(-T(1.1) * 4)), t0 + .05, .5 * v); put(fx, boom(.6, 54), t0 + .03, .5 * v)
        elif k == 'heli': q = T(d + .3); put(fx, nm(lp(nz(d + .3), 420) * np.maximum(0, np.sin(2 * np.pi * 10.5 * q)) ** 2), t0, .30 * v, fi=.2, fo=.3)
        elif k == 'rain': put(fx, bp(nz(d + .3), 1500, 9000) * .2, t0, .5 * v, fi=.3, fo=.3)
        elif k == 'fire': put(fx, load('fire.ogg', 0, d + .3), t0, .35 * v, fi=.2, fo=.3)
        elif k == 'engine': w = load('engine_heavy.wav'); put(fx, np.tile(w, (int(d * SR) // len(w) + 2, 1))[:int((d + .3) * SR)], t0, .22 * v, fi=.2, fo=.2)
        elif k == 'clip': put(fx, nm(bp(nz(d), 90, 3200) * .25 + np.sign(np.sin(2 * np.pi * 118 * T(d))) * .16 + np.sin(2 * np.pi * 236 * T(d)) * .2), t0, .22 * v, fi=.03, fo=.06)
        elif k == 'dig': [put(fx, nm(bp(nz(.32), 400, 3800) * np.sin(np.pi * T(.32) / .32) ** 2), t0 + .1 + i * .62, .3 * v) for i in range(max(1, int(d / .62)))]
        elif k == 'crawl': [put(fx, nm(bp(nz(.5), 250, 2400) * np.sin(np.pi * T(.5) / .5) ** 2), t0 + .05 + i * .72, .3 * v, rng.uniform(-.4, .4)) for i in range(max(1, int(d / .72)))]
        elif k == 'wire': [put(fx, nm(np.sin(2 * np.pi * f * T(.5)) * np.exp(-T(.5) * 9)), t0 + .1 + i * .09, .12 * v, .3) for i, f in enumerate((1870, 2440, 3110))]
        elif k == 'breath': put(fx, breath(d + .2), t0, .4 * v, fi=.1, fo=.2)
        elif k == 'velcro': put(fx, nm(bp(nz(.35), 1500, 8000) * (T(.35) / .35) * (rng.random(int(.35 * SR)) > .5)), t0 + .5, .3 * v)
        elif k == 'crowd': put(fx, nm(bp(nz(d + .3), 300, 2200) * (.6 + .4 * np.sin(2 * np.pi * 3.1 * T(d + .3)) * np.sin(2 * np.pi * 1.3 * T(d + .3)))), t0, .16 * v, fi=.3, fo=.3)
        elif k == 'tape': put(fx, tape(.4), t0 + .9, .3 * v)
        elif k == 'clink': put(fx, load('clink.wav'), t0 + .1, .45 * v)
    for i, h in enumerate(s.get('pips', [])): put(fx, whoosh(.34), h - .06, .42, .4 if i % 2 else -.4); put(fx, tick(900), h + .24, .4)
# graphics
for g in SPEC['gfx']:
    t, p, c = g['t0'], g['p'], g['c']
    if p.get('mute'): continue
    if c == 'behind': put(fx, boom(.9, 48), t, .5); put(fx, whoosh(.35), t - .15, .3)
    elif c == 'slam': [put(fx, boom(.6, 58 + 4 * i), h, .5 if i < len(p.get('hits', [0])) - 1 else .72) for i, h in enumerate(p.get('hits', [t]))]
    elif c == 'low': put(fx, whoosh(.3), t, .22); put(fx, tick(), t + .3, .25)
    elif c == 'point': put(fx, pencil(.38), t, .3); put(fx, pop(), t + .27, .4)
    elif c == 'week': [put(fx, tick(1300), t + p.get('wait', .15) + i * .07, .45) for i in range(1 + min(9, round(abs(p['to'] - p['from']) * 3)))]
    elif c == 'earn':
        [put(fx, pop(260 + 30 * i), t + i * .045, .25) for i in range(len(p['w']))]
        if p.get('strike'): put(fx, whoosh(.25), p['strike'] - .05, .5); put(fx, thud(), p['strike'] + .12, .5)
        if p.get('hit'): put(fx, boom(1.5, 46), p['hit'], .8)
    elif c == 'doors': put(fx, whoosh(.4), p['hit'] - .36, .5); put(fx, thud(), p['hit'], 1.); put(fx, boom(1.5, 40), p['hit'], .9); put(fx, load('metal_hit_02.ogg'), p['hit'] + .28, .5); put(fx, whoosh(.35), g['t1'] - .3, .4)
    elif c == 'crowd':
        [put(fx, pop(300 + 12 * i), t + i * .035, .13, rng.uniform(-.7, .7)) for i in range(20)]
        if p.get('hit'): put(fx, boom(1., 50), p['hit'], .5)
    elif c == 'road': [put(fx, pop(330 + 25 * i), t + .08 * i, .18) for i in range(len(p['st']))]; put(fx, whoosh(1.2), t + p.get('wait', .5) - .1, .3)
    elif c == 'list': put(fx, whoosh(.4), t, .4); [put(fx, tick(1500), h, .4) for h in p['show']]; [(put(fx, pencil(.22), h - .05, .45), put(fx, pop(), h + .1, .4)) for h in p['hits']]
    elif c in ('cards', 'pose'): [(put(fx, whoosh(.3), h - .1, .4, -.4 + .3 * i), put(fx, tick(700 + 120 * i), h + .16, .6)) for i, h in enumerate(p['show'])]
    elif c == 'score': [(put(fx, tick(900), h, .5), put(fx, nm(np.sin(2 * np.pi * (300 * T(.6) + 330 * T(.6) ** 2)) * np.sin(np.pi * T(.6) / .6)), h, .14)) for h in p['show']]
    elif c == 'landnav': put(fx, pencil(.38), t + .1, .3); put(fx, pencil(.6), p['go'], .3); [put(fx, pop(420 + 40 * i), p['go'] + p.get('run', 2) * (i + 1) / 4, .4) for i in range(4)]; p.get('hit') and put(fx, boom(.8, 50), p['hit'], .5)
    elif c == 'height': put(fx, whoosh(.6), t, .45); put(fx, boom(.7, 50), t + .5, .5)
    elif c == 'march':
        [put(fx, tick(700 if i % 2 else 560), p['go'] + i * .22, .3, .2 if i % 2 else -.2) for i in range(int(p['run'] / .22))]
        if p.get('fail'): put(fx, nm(np.sign(np.sin(2 * np.pi * 150 * T(.55)))) * np.exp(-T(.55) * 2), p['fail'], .16); put(fx, boom(1., 46), p['fail'], .8)
    elif c == 'fuel': put(fx, pop(330), p['hit'], .5); put(fx, whoosh(1.), p['out'], .5); put(fx, nm(bp(nz(1.6), 400, 2600)), p['out'] + .1, .12); put(fx, boom(.9, 46), p['out'] + 1., .5)
    elif c in ('fat', 'scale'): put(fx, whoosh(.4), p['hit'] - .1, .35); [put(fx, tick(1500 - 30 * i), p['drop'] + .8 * i / 16, .32) for i in range(16)]; put(fx, boom(1., 46), p['drop'] + .75, .7)
    elif c == 'pick': put(fx, whoosh(.7), p['hit'] - .7, .35); put(fx, load('metal_hit_02.ogg'), p['hit'], .4); put(fx, boom(1.1, 44), p['hit'], .8)
    elif c == 'note': put(fx, whoosh(.35), t, .35); [put(fx, pencil(.42), h, .5) for h in p['show']]; p.get('stamp') and (put(fx, thud(), p['hit'] + .05, 1.), put(fx, boom(.8, 46), p['hit'] + .05, .7))
    elif c == 'where': put(fx, whoosh(.9), t + .1, .45); put(fx, pop(360), t + 1.05, .5); put(fx, boom(.7, 52), t + 1.05, .45)
    elif c == 'climb': [put(fx, tick(600 if i % 2 else 480), p['go'] + i * .24, .28, .2 if i % 2 else -.2) for i in range(int(p['run'] / .24))]; put(fx, boom(1., 48), p['go'] + p['run'], .6)
    elif c == 'river': put(fx, nm(lp(nz(g['t1'] - t), 700)), t, .14, fi=.2, fo=.3); [(put(fx, tick(1700), h, .4), put(fx, boom(.5, 60), h, .35)) for h in p['show']]
    elif c == 'four': put(fx, nm(bp(nz(g['t1'] - t), 700, 6000)), t, .07, fi=.3, fo=.4); [put(fx, boom(1.2, 44), p['hit'] + i * .22 + .1, .5) for i in range(4)]
    elif c == 'sleep': put(fx, whoosh(.5), t, .35); put(fx, boom(1., 50), p['hit'], .7); put(fx, pop(300), p['hit'] + .15, .4)
    elif c == 'meals': [put(fx, thud(), h + .1, .55, -.3 + .4 * i) for i, h in enumerate(p['show'])]; put(fx, whoosh(.5), p['less'] - .1, .6); put(fx, boom(.8, 46), p['less'] + .25, .4)
    elif c == 'days': [put(fx, tick(900 + 14 * i), p['hit'] + p.get('run', 1.) * i / 61, .3, rng.uniform(-.5, .5)) for i in range(0, 61, 2)]; put(fx, boom(1.3, 46), p['hit'] + p.get('run', 1.), .8)
    elif c == 'drop': [put(fx, pop(300 + 12 * i), t + i * .02, .12, rng.uniform(-.7, .7)) for i in range(14)]; [put(fx, lp(thud(), 500), p['hit'] + p.get('run', 1.) * i / 22, .28, rng.uniform(-.7, .7)) for i in range(22)]; put(fx, boom(1.3, 44), p['hit'] + p.get('run', 1.) + .2, .7)
    elif c == 'num': [put(fx, tick(1500 + 25 * i), t + p.get('roll', .7) * (i / 14) ** 1.6, .32) for i in range(15)]; put(fx, boom(.7, 56), t + p.get('roll', .7), .4)
    elif c == 'usa':
        put(fx, whoosh(.7), t, .3); [put(fx, pop(380 + 9 * i), t + p.get('d0', .2) + i * .026, .16, rng.uniform(-.7, .7)) for i in range(40 if p.get('dots') else 0)]
        if p.get('zoom'): put(fx, whoosh(p.get('fly', 1.6)), t + p.get('wait', 1.2), .5); put(fx, boom(.7, 52), t + p.get('pinAt', 2.2) + .1, .5)
    elif c == 'bags':
        if p.get('pass'): [put(fx, whoosh(.24), p['pass'] + i * .16, .3, -.6 if i % 2 else .6) for i in range(max(1, int((g['t1'] - p['pass']) / .16)))]
        else: [put(fx, nm(lp(nz(.14), 400) * np.exp(-T(.14) * 30)), t + .02 + i * .045, .45, rng.uniform(-.7, .7)) for i in range(16)]
        if p.get('hit'): put(fx, boom(.8, 50), p['hit'], .5)
    elif c == 'phone':
        d = min(p.get('run', 2.6), (p.get('env') or 1e9) - p['hit']); n = int(d / .2); [put(fx, tick(1900 if i % 2 else 1400), p['hit'] + i * .2, .3 + .4 * i / max(1, n)) for i in range(n)]
        if p.get('env'): put(fx, whoosh(.45), p['env'], .5); put(fx, thud(), p['env'] + .5, .35)
    elif c == 'day': [(put(fx, whoosh(.45), h - .35, .3), put(fx, nm(np.sin(2 * np.pi * 880 * T(.5)) * np.exp(-T(.5) * 7) + np.sin(2 * np.pi * 1320 * T(.5)) * np.exp(-T(.5) * 9)), h, .28)) for h in p['hits']]
    elif c == 'tower': [put(fx, nm(lp(nz(.16), 500) * np.exp(-T(.16) * 26)), t + .1 + i * .12, .6) for i in range(4)]; put(fx, whoosh(1.3), t + 1.0, .3)
    elif c == 'targets':
        if p.get('hit'): [put(fx, load('lmg_fire01.mp3', 0, .12), p['hit'] + i * .102, .28, rng.uniform(-.6, .6), fo=.06) for i in range(max(1, min(int(p['n'] * .034 / .102), int((g['t1'] - p['hit']) / .102))))]; put(fx, boom(.8, 54), min(g['t1'] - .3, p['hit'] + p['n'] * .034), .5)
    elif c == 'crawl': [put(fx, whoosh(.2), t + .2 + i * .19, .24, rng.uniform(-.9, .9)) for i in range(int((g['t1'] - t) / .19))]
    elif c == 'four': [put(fx, tick(1200 + 90 * i), t + .2 + i * .1, .35) for i in range(int(p.get('run', 2) / .1))]; put(fx, boom(1., 48), t + .2 + p.get('run', 2), .5)
    elif c == 'route': [put(fx, pop(330 + 35 * i), t + .3 + i * p.get('run', 2) / 10, .3) for i in range(11)]
    elif c == 'temp': put(fx, nm(np.sin(2 * np.pi * np.cumsum(np.linspace(300, 300 + 5 * (p['to'] - p['from']), int(p.get('run', 1.4) * SR))) / SR)), t + p.get('wait', .3), .08, fi=.1, fo=.2)
    elif c == 'vial': put(fx, bp(nz(.9), 200, 900) * .5, t + .15, .25, fi=.1, fo=.2)
    elif c == 'measure': put(fx, pencil(.4), t, .35); put(fx, pop(), t + .4, .4)
    elif c == 'rain': put(fx, bp(nz(g['t1'] - t), 1200, 8000), t, .10, fi=.3, fo=.3)
    elif c == 'tag': put(fx, tick(1100), t, .4)
    for h in p.get('ticks', []): put(fx, pop(), at(h), .35)
for t, f, g, *o in getattr(story, 'SFX', []): put(fx, load(f, *(o[:2] or [0.])), at(t), g, fi=.05, fo=.25) if at(t) is not None else None      # own sounds of a story: (anchor, file, gain[, start, seconds])
for a, b, f, g, *off in story.MUSIC:
    a, b = at(a), at(b)
    if a is None or a >= END: continue
    b = min(END, END if b is None else b); d = b - a + 1.2; s = pulse(d) if f == 'pulse' else load(f, off[0] if off else 0, d)
    if s.ndim == 1: s = np.stack([s, np.roll(s, 300)], 1)
    if len(s) < d * SR: s = np.tile(s, (int(d * SR) // len(s) + 1, 1))[:int(d * SR)]
    put(mus, s, a - .3 if a > .3 else a, g, fi=.6 if a > .3 else .02, fo=1.2)
import soundfile as sf
sf.write(f'{W}/mus.wav', np.clip(mus * .9, -1, 1), SR); sf.write(f'{W}/fx.wav', np.clip(fx * .7, -1, 1), SR); MV, FV = os.environ.get('MUSV', '1.2'), os.environ.get('FXV', '1.0')
fc = (f'[0:a]aformat=channel_layouts=stereo,apad=pad_dur=4,asplit=3[v][vk][vk2];[1:a]volume={MV},equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.01:ratio=6:attack=5:release=420[md];'
      f'[2:a]volume={FV},equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.012:ratio=4:attack=5:release=220[fd];[v]highpass=f=80,acompressor=threshold=0.06:ratio=3:attack=4:release=120:makeup=2.4,equalizer=f=3000:t=q:w=1.5:g=1.5[v2];'
      '[md][fd]amix=inputs=2:normalize=0,asplit[bed][bo];[bed][v2]amix=inputs=2:normalize=0,loudnorm=I=-14:TP=-1.5:LRA=11[o]')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{W}/voice.wav', '-i', f'{W}/mus.wav', '-i', f'{W}/fx.wav', '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END:.3f}', f'{W}/mix.wav', '-map', '[bo]', '-ar', '48000', '-t', f'{END:.3f}', f'{W}/bed.wav'], check=True)
v, _ = sf.read(f'{W}/voice.wav'); b, _ = sf.read(f'{W}/bed.wav'); b = b.mean(1); n = min(len(v), len(b)) // 2400; r = lambda x: np.sqrt((x[:n * 2400].reshape(n, 2400) ** 2).mean(1) + 1e-12)
rv, rb = r(v * 2.4), r(b); k = rv > .02; q = 20 * np.log10(rv[k] / rb[k]); print(f'mix {END:.1f}s voice over bed median {np.median(q):.1f} dB, under 10 dB {100 * (q < 10).mean():.1f}%')
if 'where' in sys.argv: t = np.arange(n) * .05; bad = t[k][q < 10]; print('close to the voice at', ' '.join(f'{x:.2f}' for x in bad))
