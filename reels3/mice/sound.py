"""Sound for the mice Short -> reels3/mice/audio/mix.wav  (25 Dec 2026, real recordings)
python3 reels3/mice/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music: solemnmarch.ogg). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/mice/shots.json')))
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
TL = json.load(open(os.path.join(REPO, 'previews/witness/mice/v31/timeline.json')))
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
T0 = W('stop', 0, .5) - .02; F1 = W('running', 1, .65) - .35; S1 = W('straw', 2, .7) - .6; I1 = W('inside', 3, .45) - .2; C1, M1 = W('crews', 4, .35) - .25, W('many', 4, .68) - .3; O1 = W('only', 5, .5) - .8; V1 = W('never', 6, .55) - .35   # same times as src/shots.js
def tanks(t0, t1, g=0.2): loop(fx, eng, t0, t1, g, 0.2)
def ting(t, g=0.12): put(fx, clink, t, g)
rustle = lambda sec: noise(sec, 1800, 9500, lambda x: np.abs(np.sin(np.pi * x)) * (0.3 + 0.7 * (np.sin(x * sec * 61) * np.sin(x * sec * 23) > 0.1)))   # straw, made here
def eek(t, g=0.10):   # a mouse squeak: a short falling whistle, made here
    n = int(0.09 * SR); x = np.arange(n) / SR; w = (np.sin(2 * np.pi * (3900 * x - 9000 * x * x)) * np.sin(np.pi * x / 0.09) ** 0.8).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
def gnaw(t0, t1, g=0.14):   # teeth on rubber: quick dry ticks
    t = t0
    while t < t1: put(fx, noise(0.045, 900, 5200, lambda x: np.exp(-x * 6)), t, g * (0.7 + 0.5 * rng.random())); t += 0.185 * (0.9 + 0.2 * rng.random())
def scurry(t0, t1, g=0.06):
    t = t0
    while t < t1: put(fx, noise(0.03, 1200, 6000, lambda x: np.exp(-x * 7)), t, g * (0.6 + 0.6 * rng.random())); t += 0.06
starter = lambda: noise(0.34, 90, 900, lambda x: (0.4 + 0.6 * (np.sin(x * 75) > 0)) * np.exp(-x * 2.2))   # a starter that only groans
loop(fx, wind, 0, B[3] + 0.3, 0.13, 0.05); scurry(0, 0.35, 0.12); eek(0.42, 0.13); eek(0.6, 0.10); put(fx, whoosh, T0 - 0.1, 0.22); put(fx, thud(), T0 + 0.25, 0.4)
put(fx, whoosh, B[1] - 0.12, 0.14); put(fx, squeak, F1 + 0.3, 0.12); put(fx, slam, F1 + 0.98, 0.22)
t = B[2]
while t < S1 - 0.2: put(fx, rustle(0.5), t, 0.12); t += 0.62
while t < B[3] - 0.3: put(fx, rustle(0.6), t, 0.20); t += 0.38
scurry(B[3], I1, 0.12); put(fx, rustle(1.4), B[3] + 0.5, 0.16); eek(B[3] + 0.35); eek(B[3] + 1.0, 0.08)
gnaw(I1, B[4], 0.20); t = I1 + 0.40
while t < B[4]: put(fx, weld(0.3), t, 0.13); t += 0.9
tanks(B[4], C1, 0.34); put(fx, can, B[4] + 0.55, 0.42, length=1.6, fade=0.7); put(fx, dexp, B[4] + 1.2, 0.28, length=1.6, fade=0.5)
t = C1
while t < M1 - 0.1: put(fx, thud(), t, 0.20); put(fx, noise(0.1, 500, 4000, lambda x: np.exp(-x * 6)), t, 0.07); t += 0.17
put(fx, dexp, C1 + 0.3, 0.26, length=1.6, fade=0.5)
for k in range(12):   # the button goes in at the times drawn in s_attack
    q = (k + 0.35 - 0.25) / 1.55
    if M1 + q < B[5] - 0.1: ting(M1 + q, 0.12); put(fx, starter(), M1 + q + 0.03, 0.34); put(fx, weld(0.16), M1 + q, 0.08)
scurry(B[5], O1, 0.05); put(fx, whoosh, B[5] - 0.12, 0.16)
for i in range(14): put(fx, bing if i % 4 == 0 else pop(), O1 + i * 0.1, 0.10)
put(fx, slam, O1 + 1.4, 0.24); put(fx, brush(0.4), B[6] - 0.05, 0.16); put(fx, wh(3), B[6] + 0.5, 0.26)
scurry(V1 - 0.1, V1 + 0.7, 0.12); eek(V1 + 0.95, 0.12); gnaw(V1 + 1.05, END - 0.9, 0.12); eek(END - 0.7, 0.10)
def music(p, st, t0, t1, g, fi=0.25, fo=0.6):
    a = load(os.path.join(OGA, p), st, t1 - t0); n = int(fi * SR); a[:n] *= np.linspace(0, 1, n)[:, None]; n = int(fo * SR); a[-n:] *= np.linspace(1, 0, n)[:, None]; put(mus, a, t0, g)
music('solemnmarch.ogg', 0, 0, END, 0.24, fo=2.2)   # Solemn March, yubatake, CC BY 4.0
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/mice/v31/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.25,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.28,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
