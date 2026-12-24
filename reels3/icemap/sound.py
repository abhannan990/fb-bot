"""Sound for the tank-that-became-a-bridge Short -> reels3/warmap/audio/mix.wav  (24 Dec 2026, real recordings)
python3 reels3/warmap/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "Battle in the winter" by Johan Brodd and cynicmusic, CC BY 3.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/fortitude/shots.json')))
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
TL = json.load(open(os.path.join(REPO, 'previews/witness/fortitude/v31/timeline.json')))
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
taps = [0.1, W('why', 0, .75), W('day', 1, .72) - .2, W('army', 2, .5), W('concrete', 2, .85) - .3, W('normandy', 3, .25) - .3, W('fewer', 3, .8) - .2, W('guessed', 4, .35) - .3, W('push', 4, .78) - .1, W('exist', 5, .3) - .6, W('here', 6, .18), W('patton', 6, .92) - .35, W('garbo', 7, .45) - .5, B[8] + .1, W('hundred', 8, .55) - .3, W('message', 9, .35) - .2, W('week', 10, .35) - .2, W('wrong', 10, .85) - .4, W('late', 11, .35) - .3, W('shortest', 11, .45) + .3]
for q in taps: put(fx, flap(), q, 0.26); put(fx, thud(), q + 0.05, 0.26)
# 0-1 sea and gulls-free wind over the strait
loop(fx, wind, 0, B[2], 0.08, 0.3); put(fx, surf(B[2]), 0, 0.09, fade=0.4)
# 2 blocks dropped one by one, concrete laid along the coast
for q in range(7): put(fx, wh(q % 5), W('army', 2, .5) - 0.1 + q * 0.18, 0.22)
for q in range(9): put(fx, thud(), W('concrete', 2, .85) - 0.95 + q * 0.14, 0.26); put(fx, slam, W('concrete', 2, .85) - 0.95 + q * 0.14, 0.05)
# 3-4 arrows, then the army rushes and the landing breaks
put(fx, slide(1.1), W('sea', 3, .6) - 0.9, 0.12); put(fx, slide(1.2), W('rush', 4, .55) - 0.2, 0.2); loop(fx, eng, W('rush', 4, .55) - 0.2, B[5] - 0.1, 0.10, 0.4); put(fx, expl, W('push', 4, .78), 0.40, length=2.0, fade=0.8)
# 5 the fake army: air into rubber, hammering and water, morse
r_ = W('rubber', 5, .36); put(fx, air(1.1), r_ - 0.1, 0.20); put(fx, squeak, r_ + 0.7, 0.10); o_ = W('boats', 5, .5); put(fx, surf(max(0.8, W('radio', 5, .76) - o_)), o_ - 0.1, 0.10, fade=0.2)
for q in range(4): put(fx, wh(q), o_ + 0.1 + q * 0.22, 0.20)
morse(W('radio', 5, .76), B[6] - 0.1, 0.055)
# 6 stars, 7 the message to Berlin, 8 D-Day: sea, engines, guns
put(fx, bing, W('general', 6, .5) - 0.1, 0.10); morse(W('garbo', 7, .45), B[8] - 0.2, 0.05)
put(fx, surf(DU[8]), B[8], 0.13, fade=0.3); loop(fx, eng, B[8], B[9], 0.10, 0.5)
for q in (0.2, 0.75, 1.2, 1.9, 2.3): put(fx, dexp, W('landed', 8, .8) - 0.6 + q, 0.26, length=2.2, fade=0.8)
# 9 the typed telegram, 10 calendar leaves, 11 too late
keys(W('message', 9, .35), W('coming', 9, .85) - 0.6, 0.12); morse(W('message', 9, .35) - 0.6, W('message', 9, .35), 0.04)
u_ = (W('wrong', 10, .85) + 0.8 - B[10] - 0.3) / 2.4
for q in (1, 2): put(fx, flap(), B[10] + 0.3 + u_ * q, 0.30)
loop(fx, wind, B[10], B[11], 0.10, 0.4); put(fx, deep(1.5), W('late', 11, .35) - 0.3, 0.36); put(fx, slam, W('never', 11, .85), 0.24); put(fx, thud(), W('never', 11, .85), 0.4)
ns = load(os.path.join(OGA, 'winter.ogg'), 0.0, END + 1)   # Battle in the winter, Johan Brodd + cynicmusic, CC BY 3.0
ns = ns[:int(END * SR)].copy(); fo = int(2.4 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; fi = int(0.3 * SR); ns[:fi] *= np.linspace(0, 1, fi)[:, None]
put(mus, ns, 0, 0.24, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/fortitude/v31/voice.flac')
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
