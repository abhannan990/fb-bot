"""Sound for the propeller Short (Roland Garros) -> reels3/garros/audio/mix.wav  (24 Dec 2026, real recordings)
python3 reels3/garros/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "November Snow" by cynicmusic, CC0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/garros/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
REC, OGA = os.path.join(REPO, 'vb/sfx_rec'), os.path.join(REPO, 'reels3/sfx_oga')

def load(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(start), '-i', p] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy()
    pk = np.abs(a).max() or 1.0; return a / pk
N = int((END + 0.6) * SR); fx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
def put(buf, a, at, gain=1.0, fade=0.01, length=None):
    i = int(at * SR); a = a if length is None else a[:int(length * SR)]
    if i >= N or len(a) == 0: return
    a = a[:N - i].copy(); f = max(1, int(fade * SR)); a[-f:] *= np.linspace(1, 0, min(f, len(a)))[:, None]; buf[i:i + len(a)] += a * gain
def loop(buf, a, t0, t1, gain, fade=0.3):
    n = int((t1 - t0) * SR); rep = np.tile(a, (n // len(a) + 2, 1))[:n].copy(); f = int(fade * SR)
    if f and n > 2 * f: rep[:f] *= np.linspace(0, 1, f)[:, None]; rep[-f:] *= np.linspace(1, 0, f)[:, None]
    put(buf, rep, t0, gain, fade=0.01)

eng, can, hit, expl, dexp = (load(os.path.join(REC, f)) for f in ['engine_heavy.wav', 'cannon_fire.ogg', 'cannon_hit.ogg', 'explosion.wav', 'distant_expl.wav'])
bing = load(os.path.join(REC, 'bing.wav')); clink = load(os.path.join(REC, 'clink.wav')); fire = load(os.path.join(REC, 'fire.ogg'))
mg = load(os.path.join(OGA, 'lmg_fire01.mp3')); wind = load(os.path.join(OGA, 'wind_0.ogg')); step = load(os.path.join(OGA, 'SnowWalk.ogg'))
mh = [load(os.path.join(OGA, f'metal_hit_0{i}.ogg')) for i in (1, 2, 3, 4, 5)]; slam = load(os.path.join(OGA, 'metal_slam_01.ogg'))
wood = load(os.path.join(OGA, 'wood_hits.mp3')); WOOD = [2.31, 3.4, 5.43, 10.66, 12.32]   # single hits inside the CC0 montage
def wh(k): return wood[int((WOOD[k] - 0.02) * SR):int((WOOD[k] + 0.55) * SR)]
forest = load(os.path.join(OGA, 'forest_amb.mp3'))

rng = np.random.default_rng(11)
def noise(sec, lo, hi, env):   # band-limited noise shaped by env(x in 0..1), made here
    n = int(sec * SR); w = rng.standard_normal(n).astype(np.float32); F = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / SR)
    F[(f < lo) | (f > hi)] = 0; w = np.fft.irfft(F, n).astype(np.float32); w /= np.abs(w).max() or 1; x = np.linspace(0, 1, n, dtype=np.float32); w *= env(x); return np.stack([w, w * 0.93], 1)
brush = lambda sec=0.45: noise(sec, 900, 6000, lambda x: np.abs(np.sin(np.pi * x)) ** 1.2 * (0.6 + 0.4 * np.sin(x * 40)))   # bristles on steel
def strokes(t0, t1, g=0.09):
    t = t0
    while t < t1: put(fx, brush(0.38 + 0.1 * rng.random()), t, g * (0.8 + 0.4 * rng.random())); t += 0.42 + 0.12 * rng.random()
hiss = lambda sec: noise(sec, 1500, 9000, lambda x: np.minimum(1, x * sec * 3) * np.minimum(1, (1 - x) * sec * 3))
squeak = noise(0.35, 600, 2400, lambda x: np.sin(np.pi * x) * (0.5 + 0.5 * np.sin(x * 60)))   # rubber skin
whoosh = noise(0.7, 300, 5000, lambda x: np.sin(np.pi * x) ** 2)
def pumps(t0, t1, g=0.12):
    t = t0
    while t < t1: put(fx, noise(0.32, 400, 3000, lambda x: np.sin(np.pi * x) ** 2), t, g); put(fx, clink, t + 0.3, g * 0.8); t += 0.62
TL = json.load(open(os.path.join(REPO, 'previews/witness/garros/timeline_t.json')))
WT = {}
for ln in TL['lines']:
    for w in ln['words']: WT.setdefault(w['w'].lower().strip('.,!?') + '@' + ln['id'], w['s'])
def wd(key, i, f): return WT.get(key, B[i] + DU[i] * f)
creak = lambda sec: noise(sec, 60, 420, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 23)))
ring = lambda: noise(1.2, 2500, 7000, lambda x: np.exp(-x * 5) * (0.7 + 0.3 * np.sin(x * 400)))
grind = lambda sec: noise(sec, 300, 3000, lambda x: np.minimum(1, x * sec * 5) * np.minimum(1, (1 - x) * sec * 3) * (0.5 + 0.5 * np.abs(np.sin(x * sec * 70))))
thud = lambda: noise(0.22, 60, 700, lambda x: np.exp(-x * 9))   # a sandbag landing on steel, made here
rocket = lambda sec: noise(sec, 500, 7000, lambda x: np.minimum(1, x * 8) * (1 - x) ** 0.5)
weld = lambda sec: noise(sec, 2000, 11000, lambda x: (0.4 + 0.6 * (np.sin(x * sec * 37) > 0.2)) * np.minimum(1, x * 20) * np.minimum(1, (1 - x) * 10))   # arc crackle
def surf(sec, lo=90, hi=3800, rate=0.55):   # open sea: two noise bands that swell slowly, made here
    a = noise(sec, lo, 700, lambda x: 0.6 + 0.4 * np.sin(x * sec * rate * 6.28)); b_ = noise(sec, 700, hi, lambda x: 0.35 + 0.65 * np.clip(np.sin(x * sec * rate * 6.28 + 0.9), 0, 1) ** 2); return a * 0.7 + b_ * 0.5
splash = lambda sec=1.1: noise(sec, 250, 7000, lambda x: np.minimum(1, x * 14) * np.exp(-x * 4.5))
deep = lambda sec: noise(sec, 35, 260, lambda x: np.minimum(1, x * 8) * np.minimum(1, (1 - x) * 8) * (0.7 + 0.3 * np.sin(x * sec * 5)))   # muffled underwater
def bubs(t0, t1, g=0.05, rate=16):
    t = t0
    while t < t1:
        n = int(0.07 * SR); x = np.arange(n) / SR; f0 = 320 + 900 * rng.random(); w = (np.sin(2 * np.pi * (f0 * x + f0 * 4 * x * x)) * np.exp(-x * 55)).astype(np.float32); put(fx, np.stack([w, w], 1), t, g * (0.4 + 0.6 * rng.random())); t += rng.exponential(1 / rate)
W = lambda w, b, f: wd(f'{w}@l{b + 1}', b, f)
pop = lambda: noise(0.13, 300, 5000, lambda x: np.exp(-x * 10))
def beat_(t, g=0.5):   # heart: two low thumps
    for q, k in ((0, 1.0), (0.24, 0.7)):
        n = int(0.2 * SR); x = np.arange(n) / SR; w = (np.sin(2 * np.pi * (52 + 30 * np.exp(-x * 40)) * x) * np.exp(-x * 20)).astype(np.float32); put(fx, np.stack([w, w], 1), t + q, g * k)
C = [W('purpose', 0, .85) - .45, W('best', 1, .4) - .2, W('shoot', 2, .55) - .3, W('steel', 3, .6) - .35, W('few', 4, .55) - .25, 0, W('found', 6, .75) - .35, W('stopped', 7, .6) - .3, W('tennis', 8, .5) - .3]   # second pictures (same times as src/shots.js)
def prop(sec, hz=23, slow=False):   # rotary engine and propeller beat, made here
    n = int(sec * SR); x = np.arange(n) / SR; p = (x * hz) % 1.0; saw = np.exp(-p * 7) * np.sin(2 * np.pi * 95 * x) + 0.5 * np.exp(-p * 12) * rng.standard_normal(n); w = (saw * (0.85 + 0.15 * np.sin(x * 9))).astype(np.float32); w /= np.abs(w).max(); return np.stack([w, w * 0.92], 1)
crack = lambda: noise(0.13, 600, 6500, lambda x: np.exp(-x * 12)); body = lambda: noise(0.2, 70, 600, lambda x: np.exp(-x * 9))
def shot(t, g=0.3): put(fx, crack(), t, g * 0.8); put(fx, body(), t, g)
def ping(t, g=0.2): n = int(0.45 * SR); x = np.arange(n) / SR; w = (np.sin(2 * np.pi * (3100 * x - 1300 * x * x)) * np.exp(-x * 10)).astype(np.float32); put(fx, np.stack([w, w * 0.8], 1), t, g * 0.5); put(fx, clink, t, g)
swish = lambda sec=0.35: noise(sec, 200, 2600, lambda x: np.sin(np.pi * x) ** 2)
def fly(t0, t1, g=0.16): put(fx, prop(t1 - t0), t0, g, fade=0.12); loop(fx, wind, t0, t1, 0.10, 0.1)
fly(0, B[1], 0.13)
for i in range(int(B[1] * 9)): shot(i / 9, 0.17)
for t in np.arange(0.05, B[1], 0.19): ping(float(t), 0.16)
fly(B[1], B[2], 0.17); put(fx, whoosh, C[1] - 0.2, 0.2); put(fx, mh[1], C[1] + 0.35, 0.18)
fly(B[2], C[2], 0.17); shot(C[2] - 0.4, 0.3); put(fx, wh(3), C[2], 0.42); put(fx, wh(1), C[2] + 0.06, 0.34); put(fx, creak(1.0), C[2] + 0.1, 0.3); put(fx, noise(max(0.9, B[3] - C[2]), 150, 900, lambda x: 0.3 + 0.7 * x), C[2], 0.14)
for k in (0, 0.3): put(fx, whoosh, C[3] + k - 0.05, 0.10); put(fx, mh[2], C[3] + k + 0.33, 0.30); put(fx, clink, C[3] + k + 0.4, 0.2)
hitt = C[4] + 0.55; tt = hitt - (2.45 - 0.17 - 1.75) / 3.4
for i in range(-20, 20):
    t = tt + i * 0.3
    if B[4] + 0.02 < t < B[5] - 0.1: shot(t, 0.24)
for i in range(-4, 4):
    t = hitt + i * 1.5
    if B[4] < t + 0.1 < B[5]: put(fx, swish(0.6), max(B[4], t - 0.2), 0.16)
    if hitt - 0.1 < t < B[5]: ping(t, 0.42)
fly(B[5], B[6], 0.14); T3 = [max(0.3, x * DU[5] / 2.4) for x in (0.35, 1.0, 1.65)]
for i in range(int(T3[2] * 10)): shot(B[5] + i / 10, 0.15)
for x in T3: put(fx, expl, B[5] + x, 0.30, length=1.4, fade=0.8); put(fx, noise(1.2, 200, 1400, lambda x: 1 - x), B[5] + x + 0.1, 0.08)
put(fx, prop(1.5, 11), B[6], 0.13, fade=0.8); put(fx, creak(0.8), B[6] + 0.5, 0.24); loop(fx, wind, B[6], B[7], 0.10, 0.2)
for i in range(9): put(fx, step, B[6] + 0.5 + i * 0.21, 0.13, length=0.3, fade=0.1)
put(fx, bing, C[6] + 0.1, 0.14)
OM, DT = 2.9, 0.085; i = 0
while i * DT < DU[7] - 0.05:
    a = ((i * DT + 0.14) * OM) % np.pi
    if min(a, np.pi - a) > 0.42: shot(B[7] + i * DT, 0.19)
    i += 1
for k in range(1, 6):
    t = k * np.pi / OM
    if t < DU[7]: put(fx, swish(0.4), B[7] + t - 0.2, 0.2)
put(fx, prop(END - B[8], 23), B[8], 0.07, fade=0.4); crowd = noise(END - B[8] + 0.2, 300, 2600, lambda x: 0.5 + 0.5 * np.clip(x * 2.5 - 0.6, 0, 1)); put(fx, crowd, B[8], 0.08)
for k in range(0, 4):
    t = k / 0.9
    if t < DU[8]: put(fx, noise(0.09, 200, 2200, lambda x: np.exp(-x * 9)), B[8] + t, 0.4)
ns = load(os.path.join(OGA, 'winter.ogg'), 8.0, END + 1)   # Battle in the winter, Johan Brodd + cynicmusic, CC BY 3.0
ns = ns[:int(END * SR)].copy(); fo = int(2.4 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; fi = int(0.3 * SR); ns[:fi] *= np.linspace(0, 1, fi)[:, None]
put(mus, ns, 0, 0.24, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/garros/voice_t.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.34,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.36,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
