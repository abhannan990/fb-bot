"""Sound for the tank-that-became-a-bridge Short -> reels3/icemap/audio/mix.wav  (24 Dec 2026, real recordings)
python3 reels3/icemap/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "Battle in the winter" by Johan Brodd and cynicmusic, CC BY 3.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/belts/shots.json')))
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
# swim (7 beats): at sea / air tubes + canvas / propellers underwater / rough launch / canvas folds, sinking / the captain / onto the sand
TL = json.load(open(os.path.join(REPO, 'previews/witness/belts/v31/timeline.json')))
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
slide = lambda sec=0.6: noise(sec, 250, 3200, lambda x: np.minimum(1, x * 6) * np.minimum(1, (1 - x) * 5) * (0.8 + 0.2 * np.sin(x * 60)))   # a wooden block pushed over paper
flap = lambda: noise(0.16, 500, 6500, lambda x: np.exp(-x * 9))   # label tape / card
air = lambda sec: noise(sec, 700, 5200, lambda x: np.minimum(1, x * 8) * np.minimum(1, (1 - x) * 5) * (0.55 + 0.45 * np.sin(x * sec * 13) ** 2))
def morse(t0, t1, g=0.05, f0=720):
    t, k = t0, 0; pat = [1, 3, 1, 1, 3, 3, 1, 1, 1, 3, 1, 3]
    while t < t1: n = int(0.055 * pat[k % 12] * SR); x = np.arange(n) / SR; w = (np.sin(2 * np.pi * f0 * x) * np.minimum(1, np.minimum(x, x[-1] - x) * 300)).astype(np.float32); put(fx, np.stack([w, w], 1), t, g); t += n / SR + (0.14 if k % 4 == 3 else 0.055); k += 1
def keys(t0, t1, g=0.12):
    t = t0
    while t < t1: put(fx, mh[int(rng.integers(3))], t, g * (0.7 + 0.5 * rng.random()), length=0.06, fade=0.03); t += 0.065 + 0.05 * rng.random()
# camera moves and headline tapes
for i in range(1, len(B)): put(fx, whoosh, B[i] - 0.05, 0.10)
foot, froze, stuck2, king = W('foot', 0, .75), W('froze', 3, .9), W('stuck', 4, .3), W('king', 4, .55); test, hold = W('test', 5, .5), W('hold', 5, .9); thou = W('thousands', 6, .4); crack_, broke, sled, out = W('cracked', 7, .1), W('broke', 7, .35), W('sledge', 7, .65), W('out', 7, .97); wide, same, peace, lost, wint = W('wider', 9, .3), W('same', 9, .75), W('peace', 10, .55), W('lost', 10, .7), W('winter', 11, .6)
taps = [0.1, foot - .1, W('stuck', 1, .2) - .4, W('capital', 1, .6) - .25, B[2] + .1, W('no', 2, .85) - .3, W('winter', 3, .4) - .4, froze - .5, stuck2 - .3, king - .15, B[5] + .1, hold - .2, B[6] + .1, thou - .3, crack_ - .15, sled - .4, W('kept', 8, .3) - .2, wide - .4, same - .4, peace - .6, lost - .2, W('trusted', 11, .15) - .3, wint - .3]
for q in taps: put(fx, flap(), max(q, 0.02), 0.26); put(fx, thud(), max(q, 0.02) + 0.05, 0.26)
def ice(t, g=0.3):   # ice giving way: sharp ticks with a falling ring, made here
    for q in range(6):
        n = int(0.35 * SR); x = np.arange(n) / SR; f = 2600 * np.exp(-x * 9) + 260; w = (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 16)).astype(np.float32); put(fx, np.stack([w, w * .8], 1), t + 0.10 * q * rng.random() + 0.05 * q, g * (1 - 0.1 * q)); put(fx, noise(0.09, 900, 9000, lambda x: np.exp(-x * 12)), t + 0.05 * q, g * 0.8)
def march(t0, t1, g=0.2, gap=0.5):   # boots on snow, men and horses
    t = t0
    while t < t1:
        for k in range(3): put(fx, step, t + 0.05 * k + 0.05 * rng.random(), g * (0.5 + 0.4 * rng.random()), length=0.32)
        put(fx, thud(), t + 0.02, g * 0.5); t += gap
def hoofs(t0, t1, g=0.12):
    t = t0
    while t < t1:
        for k in range(4): put(fx, thud(), t + 0.13 * k, g * (0.7 + 0.5 * rng.random()))
        t += 0.62
put(fx, surf(B[3] - B[1] + 1.0), B[1], 0.08, fade=0.6); put(fx, surf(foot), 0, 0.09, fade=0.3); march(foot, B[1], 0.26)
loop(fx, wind, B[3], END, 0.20, 0.6); ice(froze - 0.3, 0.16); ice(stuck2 - 0.1, 0.14); put(fx, creak(1.2), stuck2, 0.26); put(fx, bing, king - 0.1, 0.10)
for q in np.arange(B[5] + 0.2, B[6] - 0.3, 0.55): put(fx, step, float(q), 0.22, length=0.32)
for q in (0, 0.45, 0.9): put(fx, wh(1), test - 0.2 + q, 0.22)
march(B[6], crack_ - 0.05, 0.26); hoofs(thou, crack_, 0.13)
ice(crack_, 0.42); put(fx, creak(1.6), crack_ + 0.3, 0.34); put(fx, slam, broke, 0.2); ice(broke, 0.36)
for q in (0.1, 0.24, 0.4, 0.55): put(fx, splash(1.2), broke + q, 0.26)
put(fx, slide(1.0), sled - 0.5, 0.16); ice(out - 0.8, 0.34); put(fx, splash(1.4), out - 0.62, 0.36)
march(B[8], same, 0.20); march(B[10], peace - 0.5, 0.16); put(fx, thud(), lost - .15, 0.5); put(fx, slam, lost - .15, 0.16); march(wint, END - 1.2, 0.18)
ns = load(os.path.join(OGA, 'winter.ogg'), 0.0, END + 1)   # Battle in the winter, Johan Brodd + cynicmusic, CC BY 3.0
ns = ns[:int(END * SR)].copy(); fo = int(2.4 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; fi = int(0.3 * SR); ns[:fi] *= np.linspace(0, 1, fi)[:, None]
put(mus, ns, 0, 0.24, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/belts/v31/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.39,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.44,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
