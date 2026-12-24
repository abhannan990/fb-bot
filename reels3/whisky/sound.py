"""Sound for the whisky-war Short -> reels3/whisky/audio/mix.wav  (25 Dec 2026, real recordings)
python3 reels3/whisky/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "The Tread of War" by Jonathan Shaw, CC BY 3.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/hansisland/shots.json')))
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
TL = json.load(open(os.path.join(REPO, 'previews/witness/hansisland/v31/timeline.json')))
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
alc, hans, no, betw, drew, but, left = W('alcohol', 0, .8), W('hans', 1, .1), W('no', 1, .3), W('between', 1, .75), W('drew', 2, .35), W('but', 2, .55), W('left', 2, .9)
land, flg, wsk, mini, flew, own, sch = W('landed', 3, .4), W('flag', 3, .58), W('whisky', 3, .92), W('minister', 4, .12), W('flew', 4, .37), W('own', 4, .57), W('schnapps', 4, .87)
ship, put_, other, theirs, shot, cut, bord, here, won = W('ship', 6, .47), W('put', 6, .53), W('other', 6, .72), W('theirs', 6, .9), W('fired', 7, .8), W('cut', 8, .7), W('border', 9, .27), W('right', 9, .45), W('won', 9, .6)
taps = [0.1, alc - .3, hans - .1, no - .45, W('houses', 1, .45) - .45, W('people', 1, .6) - .45, betw - .3, B[2] + .05, but - .2, left - .3, B[3] + .05, flg - .4, wsk - 1.2, mini - .5, own - .4, sch - .7, B[5] + .1, B[6] + .05, ship - 1.0, other - .35, B[7] + .05, shot - .6, B[8] + .05, cut - .3, B[9] + .1, here - .1, won - .3]
for q in taps: put(fx, flap(), max(q, 0.02), 0.26); put(fx, thud(), max(q, 0.02) + 0.05, 0.26)
def cloth(t, g=0.2):   # a flag snapping in the wind, made here
    for k in range(4): put(fx, flap(), t + 0.17 * k, g * (1 - 0.18 * k))
def glass(t, g=0.3): put(fx, clink, t, g); put(fx, clink, t + 0.07, g * 0.5)
def rotor(t0, t1, g=0.3):   # helicopter blades, made here
    sec = t1 - t0; put(fx, noise(sec, 40, 900, lambda x: (0.25 + 0.75 * np.clip(np.sin(x * sec * 6.283 * 11), 0, 1) ** 2) * np.minimum(1, x * 3) * np.minimum(1, (1 - x) * 3)), t0, g)
put(fx, surf(END), 0, 0.10, fade=0.6); loop(fx, wind, 0, END, 0.14, 0.4)
cloth(0.05); cloth(0.9, 0.12); glass(alc, 0.5)
put(fx, grind(max(0.4, but - drew - 0.3)), drew - 0.2, 0.09)
for q in np.arange(land - 0.9, flg - 0.3, 0.38): put(fx, step, float(q), 0.24, length=0.32)
cloth(flg - 0.4, 0.26); put(fx, wh(1), flg - 0.5, 0.3); put(fx, thud(), wsk - 1.0, 0.4); glass(wsk - 0.98, 0.3)
rotor(max(B[4], mini - 0.4), own + 0.9, 0.42); cloth(own - 0.2, 0.26); put(fx, wh(2), own - 0.35, 0.28); put(fx, thud(), sch - 0.45, 0.4); glass(sch - 0.43, 0.34)
put(fx, slide(0.4), B[5] + 0.05, 0.2); put(fx, bing, W('island', 5, .8), 0.08)
for k in range(int((ship - 1.0 - B[6]) / 0.62)): cloth(B[6] + 0.62 * k + 0.03, 0.18); glass(B[6] + 0.62 * k + 0.3, 0.16)
for q in (ship - 1.0, other - 0.35):   # ship's horn, made here
    n = int(1.1 * SR); x = np.arange(n) / SR; w = (sum(np.sin(2 * np.pi * f * x) / (k + 1.5) for k, f in enumerate((147, 220, 294, 441))) * np.minimum(1, x * 9) * np.minimum(1, (1.1 - x) * 4)).astype(np.float32); put(fx, np.stack([w, w], 1), q + 0.1, 0.10)
cloth(put_ - 0.2, 0.24); cloth(theirs - 0.45, 0.24); glass(shot - 0.4, 0.2)
put(fx, ring(), cut - 0.3, 0.13); put(fx, creak(0.9), cut, 0.3); put(fx, thud(), cut + 0.75, 0.5); put(fx, bing, here, 0.10); glass(won + 0.62, 0.55)
ns = load(os.path.join(OGA, 'tread_of_war.mp3'), 0.0, END + 1)   # The Tread of War, Jonathan Shaw, CC BY 3.0
if len(ns) < END * SR: ns = np.concatenate([ns, ns])
ns = ns[:int(END * SR)].copy(); fo = int(2.4 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
put(mus, ns, 0, 0.24, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/hansisland/v31/voice.flac')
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
