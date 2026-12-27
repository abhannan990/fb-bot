"""Rain, thunder, engine, track rattle and a dark pulse for the night tank Short -> audio/mix.wav.  python3 sound.py
Recorded: engine_heavy.wav (Nayckron, CC-BY 3.0), metal hits (rubberduck, CC0). Rain, thunder, clicks and music are made here."""
import json, os, subprocess, numpy as np
from scipy.signal import butter, sosfilt
H = os.path.dirname(os.path.abspath(__file__)); R = f'{H}/../..'; SR = 48000; rng = np.random.default_rng(9)
T = json.load(open(f'{H}/timeline.json')); W = json.load(open(f'{H}/words.json')); END = T[-1][1]; N = int(END * SR); B = [a for a, _ in T]
def load(p): a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32).copy(); return a / (np.abs(a).max() or 1)
def bp(a, lo, hi): return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), a)
def word(i, k): return next((a for a, b, x in W[i] if x.lower().strip('.,!?') == k), B[i])
fx = np.zeros((N, 2)); mus = np.zeros((N, 2))
def put(b, a, t, g, pan=0.):
    i = max(0, int(t * SR)); a = a[:N - i]
    if len(a): b[i:i + len(a), 0] += a * g * (1 - max(0, pan)); b[i:i + len(a), 1] += a * g * (1 + min(0, pan))
def nz(n): return rng.standard_normal(n)
for ch in (0, 1):   # rain: a soft wash with single drops on steel
    fx[:, ch] += bp(nz(N), 900, 9000) * .055 + bp(nz(N), 200, 900) * .030
for t in np.sort(rng.uniform(0, END, 420)): n = int(.035 * SR); x = np.arange(n) / SR; f = rng.uniform(1800, 5200); put(fx, np.sin(2 * np.pi * f * x) * np.exp(-x * 160), t, rng.uniform(.006, .03), rng.uniform(-.8, .8))
eng = load(f'{R}/vb/sfx_rec/engine_heavy.wav'); L = len(eng); xf = int(.25 * SR); e2 = eng[:-xf].copy(); e2[:xf] = e2[:xf] * np.linspace(0, 1, xf) + eng[-xf:] * np.linspace(1, 0, xf); LV = [.34, .24, .20, .12, .20, .24, .34, .16, .22]
env = np.interp(np.arange(N) / SR, [x for i in range(9) for x in (B[i] + .02, T[i][1] - .06)], [v for v in LV for _ in (0, 1)]); en = np.resize(e2, N); put(fx, en * env, 0, 1.)
rat = np.zeros(N); t = 0.
while t < END: n = int(.05 * SR); i = int(t * SR); k = min(n, N - i); rat[i:i + k] += (bp(nz(n), 700, 3800) * np.exp(-np.arange(n) / SR * 70))[:k] * rng.uniform(.4, 1); t += .125 + rng.uniform(-.012, .012)
put(fx, rat * env, 0, .55)
def thunder(t, g, d=2.6): n = int(d * SR); x = np.arange(n) / SR; a = bp(nz(n), 30, 260) * np.exp(-x * 1.5) * (1 + .6 * np.sin(x * 21) * np.exp(-x)) * 2.2 + bp(nz(n), 400, 5000) * np.exp(-x * 11) * .8; put(fx, a, t, g)
thunder(0, .42); thunder(1.55, .30); thunder(B[1] + .6, .26); thunder(B[1] + 1.85, .20); thunder(B[3] + .2, .20); thunder(B[6] + .3, .18)
hit = load(f'{R}/reels3/sfx_oga/metal_hit_02.ogg'); slam = load(f'{R}/reels3/sfx_oga/metal_slam_01.ogg')
def click(t, g=.3): n = int(.03 * SR); x = np.arange(n) / SR; put(fx, nz(n) * np.exp(-x * 260), t, g)
click(B[2] + .55, .4); n = int(1.9 * SR); x = np.arange(n) / SR; put(fx, (np.sin(2 * np.pi * 100 * x) + .5 * np.sin(2 * np.pi * 200 * x)) * np.minimum(1, x * 9) * np.minimum(1, (1.9 - x) * 5), B[2] + .56, .035)
def blip(t, f, g=.12): n = int(.42 * SR); x = np.arange(n) / SR; put(fx, (np.sin(2 * np.pi * f * x) + .35 * np.sin(4 * np.pi * f * x)) * np.exp(-x * 9) * np.minimum(1, x * 400), t, g)
blip(word(4, 'one'), 440)
for q in (0, .13): blip(word(5, 'two') + q, 587)
for q in range(4): blip(word(6, 'four') + q * .09, 880, .13)
put(fx, slam, word(6, 'brake') - .03, .34); n = int(.8 * SR); x = np.arange(n) / SR; put(fx, bp(nz(n), 1500, 4200) * np.exp(-x * 3.5) * np.sin(2 * np.pi * (31 - 9 * x) * x), word(6, 'brake'), .22)
for k, (w_, c) in enumerate((('one', 1), ('two', 2), ('four', 4))):
    for q in range(c): blip(word(7, w_) + q * .09, (440, 587, 880)[k], .10)
def pad(f, t, d, g):
    n = int(d * SR); x = np.arange(n) / SR; a = sum(np.sin(2 * np.pi * f * m * x + p) / m for m, p in ((1, 0), (1.003, 1), (2, 2), (3.01, .5))); a = a * np.minimum(1, x / .5) * np.minimum(1, (d - x) / .5); put(mus, a, t, g)
for i, f in enumerate((55, 55, 51.9, 58.3, 49, 65.4, 46.2, 49, 55)): pad(f, B[i], T[i][1] - B[i] + .3, .055); pad(f * 1.5, B[i], T[i][1] - B[i] + .3, .022)
t = 0.
while t < END - .3:   # heartbeat, faster while the tank ahead comes near
    n = int(.22 * SR); x = np.arange(n) / SR; a = np.sin(2 * np.pi * (52 + 40 * np.exp(-x * 40)) * x) * np.exp(-x * 17); put(mus, a, t, .30); put(mus, a, t + .21, .18); t += .52 if B[6] <= t < B[7] else .95
vo = load(f'{R}/previews/witness/darktank/v31/voice.flac'); vo = np.pad(vo, (0, max(0, N - len(vo))))[:N]; k = np.convolve(np.abs(vo), np.ones(4800) / 4800, 'same'); du = np.clip(k / .05, 0, 1); sm = int(.12 * SR); du = np.convolve(du, np.ones(sm) / sm, 'same')
bed = (fx * .55 + mus * .75) * (1 - .84 * du)[:, None]; out = bed * .86 + np.repeat(vo[:, None], 2, 1) * .82; f = int(.25 * SR); out[-f:] *= np.linspace(1, .15, f)[:, None]
sp = du > .95; rms = lambda a: 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9); print('voice over bed while speaking', round(rms(vo[sp] * .82) - rms(bed[sp] * .86), 1), 'dB; bed in the gaps', round(rms(bed[du < .05] * .86), 1))
out /= max(1, np.abs(out).max() / .98); subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ac', '2', '-ar', str(SR), '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.2:LRA=11', '-ar', '48000', f'{H}/audio/mix.wav'], input=out.astype(np.float32).tobytes(), check=True)
