"""Sound bed + voice for the night tank Shorts -> <story>/audio/mix.wav.  python3 sound.py STORY
Recorded: see vb/sfx_rec/CREDITS.txt and reels3/sfx_oga/CREDITS.txt. Rain, clicks, whistles and music are made here."""
import json, os, sys, subprocess, importlib, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H); ST = sys.argv[1]; Bm = importlib.import_module(ST); R = f'{H}/../..'; SR = 48000; rng = np.random.default_rng(9)
T = json.load(open(f'{H}/{ST}/timeline.json')); END = T[-1][1]; N = int(END * SR); B = [a for a, _ in T]; gun = ST == 'blinkgun'; lun = ST == 'mealtime'; w = lambda i, k, n=0: B[i] + Bm.word(i, k, n)
def load(p): a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy(); return a / (np.abs(a).max() or 1)
def trim(a): i = int(np.argmax(np.abs(a) > .12)); return a[max(0, i - 200):]
def bp(a, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), a)
fx = np.zeros((N, 2)); mus = np.zeros((N, 2)); hits = np.zeros((N, 2))
def put(b, a, t, g, pan=0.):
    i = max(0, int(t * SR)); a = a[:N - i]
    if len(a): b[i:i + len(a), 0] += a * g * (1 - max(0, pan)); b[i:i + len(a), 1] += a * g * (1 + min(0, pan))
def loop(a, d, xf=.3): x = int(xf * SR); b = a[:-x].copy(); b[:x] = b[:x] * np.linspace(0, 1, x) + a[-x:] * np.linspace(1, 0, x); return np.resize(b, int(d * SR))
nz = lambda n: rng.standard_normal(n); S_ = lambda n: f'{R}/vb/sfx_rec/{n}'; O_ = lambda n: f'{R}/reels3/sfx_oga/{n}'; X = lambda d: np.arange(int(d * SR)) / SR
if gun:
    for ch in (0, 1): fx[:, ch] += bp(nz(N), 900, 9000) * .045 + bp(nz(N), 200, 900) * .025
    for t in rng.uniform(0, END, 420): x = X(.035); put(fx, np.sin(2 * np.pi * rng.uniform(1800, 5200) * x) * np.exp(-x * 160), t, rng.uniform(.006, .025), rng.uniform(-.8, .8))
elif lun: [put(fx, loop(load(O_('forest_amb.mp3'))[int(c * 3 * SR):], END, 1.), 0, .30, (-.8, .8)[c]) for c in (0, 1)]; put(fx, loop(load(O_('wind_0.ogg')), END, 1.), 0, .12)
else: put(fx, loop(load(O_('wind_0.ogg')), END, 1.), 0, .34); fx[:, 1] = np.roll(fx[:, 1], 9000)
eng = loop(load(S_('engine_heavy.wav')), END); LV = [.16, .10, .14, .16, .10, .22, .10, .40, .16] if gun else [.34, .20, .20, .34, .22, .16, .34, .34, .22] if lun else [.40, .34, .40, .12, .40, .22, .22, .22, .36]
env = np.interp(np.arange(N) / SR, [x for i in range(9) for x in (B[i] + .02, T[i][1] - .06)], [v for v in LV for _ in (0, 1)])
if not gun and not lun: env = env * np.interp(np.arange(N) / SR, [B[8], END], [1, .35])
put(fx, eng * env, 0, 1.); t = 0.; rat = np.zeros(N); mv = {7} if gun else {0, 3, 6, 7} if lun else {0, 1, 2, 3, 4, 8}
while t < END - .06: n = int(.05 * SR); i = int(t * SR); si = max(k for k in range(9) if B[k] <= t); rat[i:i + n] += (bp(nz(n), 700, 3800) * np.exp(-np.arange(n) / SR * 70)) * rng.uniform(.4, 1) * (si in mv); t += .125 + rng.uniform(-.012, .012)
put(fx, rat * env, 0, .5); shot = trim(load(S_('cannon_fire.ogg'))); boom = trim(load(S_('explosion.wav'))); far = trim(load(S_('distant_expl.wav'))); fire = load(S_('fire.ogg')); slam = trim(load(O_('metal_slam_01.ogg'))); hit = trim(load(O_('metal_hit_02.ogg')))
def thump(t, g): x = X(.7); put(hits, np.sin(2 * np.pi * (38 + 60 * np.exp(-x * 22)) * x) * np.exp(-x * 6), t, g)
if gun:
    for s, hs in Bm.SHOTS.items():
        for h in hs: put(hits, shot, B[s] + h, .85); put(hits, bp(boom, 40, 900), B[s] + h, .5); thump(B[s] + h, .7); put(fx, hit, B[s] + h + .45, .16)
    x = X(2.6); put(fx, np.sin(2 * np.pi * 3150 * x) * np.exp(-x * 1.3) * np.minimum(1, x * 6), B[1] + Bm.SHOTS[1][0] + .1, .045)   # ringing ears
    a = loop(fire, T[3][1] - B[3] - 1.2); put(fx, a * np.minimum(1, X(len(a) / SR)[:len(a)] / 1.), B[3] + 1.1, .6)
    put(hits, boom, B[6] + Bm.SHOTS[6][0] + .42, .6); put(hits, boom, B[7] + Bm.HIT, .85); thump(B[7] + Bm.HIT, .7); x = X(.55); put(fx, np.sin(2 * np.pi * np.cumsum(1500 - 900 * x) / SR) * x * 2 * (.6 + .4 * np.sin(x * 160)), B[7] + Bm.HIT - .55, .10)
    x = X(1.8); put(fx, (bp(nz(len(x)), 300, 900) * .6 + np.sin(2 * np.pi * 63 * x) * .4) * np.minimum(1, x * 6) * np.minimum(1, (1.8 - x) * 6), B[5] + .05, .16)   # turret motor
    for k in range(int((T[4][1] - B[4]) / .5)): x = X(.03); put(fx, nz(len(x)) * np.exp(-x * 260), B[4] + .2 + k * .5, .16)
elif lun:
    clang = trim(load(S_('cannon_hit.ogg'))); ding = trim(load(S_('clink.wav'))); bell = trim(load(S_('bing.wav')))
    for s, h in [*Bm.HIT.items(), *((8, h) for h in Bm.MORE)]:
        t0 = B[s] + h; put(hits, far, t0 - .32, .5); put(hits, shot, t0 - .30, .22); big = s == 7; put(hits, clang, t0, .8); put(hits, slam, t0, .45); put(hits, hit, t0, .4); thump(t0, .55 if not big else .9)
        if big: put(hits, boom, t0 + .02, .9)
        elif s != 2: x = X(.8); put(hits, np.sin(2 * np.pi * np.cumsum(2600 - 2000 * (x / .8) ** .6) / SR) * np.exp(-x * 4.5) * (.7 + .3 * np.sin(x * 210)), t0 + .03, .16, .3)   # the shell whines away
    put(hits, shot, B[8] + Bm.BACK, .85); put(hits, bp(boom, 40, 900), B[8] + Bm.BACK, .5); thump(B[8] + Bm.BACK, .7); put(fx, hit, B[8] + Bm.BACK + .45, .16)
    for s, k in ((1, 'thinking'), (5, 'food'), (6, 'breakfast'), (6, 'lunch'), (8, 'lunch')): put(hits, ding, w(s, k), .30); put(hits, ding, w(s, k) + .11, .18, .4)
    for k in range(int((T[6][1] - B[6]) / .5)): x = X(.03); put(hits, nz(len(x)) * np.exp(-x * 260), B[6] + .1 + k * .5, .10)
    put(hits, bell, w(6, 'twelve'), .25)
else:
    for s, a0, a1, g in ((0, 0, 9, .85), (2, 0, 9, .85), (3, 0, 9, .18), (4, 0, 9, .5), (5, 0, 9, .55), (6, 0, Bm.COVER + .1, .55), (7, 0, 9, .45)):
        d = min(T[s][1] - B[s], a1) - a0
        if d > .3: a = loop(fire, d); r = bp(nz(len(a)), 60, 400) * .5 * (1 + .5 * np.sin(np.arange(len(a)) / SR * 40)); f = int(.08 * SR); a = a + r; a[:f] *= np.linspace(0, 1, f); a[-f:] *= np.linspace(1, 0, f); put(fx, a, B[s] + a0, g)
    for t, g in ((B[5] + Bm.PIPE + .27, .45), (B[6] + Bm.COVER + .27, .7), (B[7] + Bm.PLATE + .27, .4)): put(hits, slam, t, g); put(hits, hit, t, g * .7); thump(t, g * .5)
    put(hits, far, B[1] + .5, .30); put(hits, far, B[3] + .3, .22); put(hits, far, B[4] + 1.6, .2)
def pad(f, t, d, g): x = X(d); a = sum(np.sin(2 * np.pi * f * m * x + p) / m for m, p in ((1, 0), (1.003, 1), (2, 2), (3.01, .5))); put(mus, a * np.minimum(1, x / .5) * np.minimum(1, (d - x) / .5), t, g)
for i, f in enumerate((55, 51.9, 58.3, 49, 46.2, 43.7, 55, 49, 55) if gun else (49, 55, 49, 58.3, 65.4, 49, 55, 46.2, 65.4) if lun else (49, 43.7, 49, 46.2, 41.2, 49, 55, 58.3, 65.4)): pad(f, B[i], T[i][1] - B[i] + .3, .055); pad(f * 1.5, B[i], T[i][1] - B[i] + .3, .022)
t = 0.
while t < END - .3: x = X(.22); a = np.sin(2 * np.pi * (52 + 40 * np.exp(-x * 40)) * x) * np.exp(-x * 17); put(mus, a, t, .26); put(mus, a, t + .21, .16); t += .55 if (B[4] <= t < B[6]) == gun and gun else .62 if lun else .95
vo = load(f'{H}/{ST}/voice.flac'); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]; k = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); du = np.clip(k / .05, 0, 1); sm = int(.12 * SR); du = np.convolve(du, np.ones(sm) / sm, 'same')
bed = (fx * .55 + mus * .75) * (1 - .84 * du)[:, None] * (.75 if not lun else .52) + hits * (.53 if not lun else .39) * (1 - .84 * du)[:, None]; out = bed + np.repeat(vo[:, None], 2, 1) * .82; f = int(.25 * SR); out[-f:] *= np.linspace(1, .15, f)[:, None]
sp = du > .95; rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9); print('voice over bed while speaking', round(rms(vo[sp] * .82) - rms(bed[sp]), 1), 'dB; bed in the gaps', round(rms(bed[du < .05]), 1))
out /= max(1, np.abs(out).max() / .98); os.makedirs(f'{H}/{ST}/audio', exist_ok=True); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', f'{H}/{ST}/audio/mix.wav'], input=out.astype(np.float32).tobytes(), check=True)
