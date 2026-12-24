"""Sound for the umbrella officer Short -> reels3/umbrella/audio/mix.wav  (24 Dec 2026, real recordings)
python3 reels3/umbrella/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "Solemn March"). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/planter/shots.json')))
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
TL = json.load(open(os.path.join(REPO, 'previews/witness/planter/timeline_t.json')))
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
def T(key, f): return WT.get(key, f)
hat1 = T("captain's@l1", 2.86) - .55; y18 = T('eighteen@l2', 5.94) - .2; conf = T('confederate@l2', 8.36) - .25; sig = T('signal@l3', 12.64) - .55; put2 = T('straw@l4', 19.42) - .45; quiet = T('quiet@l5', 22.18) - .45; five = T('five@l6', 27.55) - .3
wr = T('wrong@l7', 33.77) - .45; blow = T('blow@l7', 35.05) - .15; gave = T('gave@l8', 39.01) - .25; toot = T('whistle@l8', 40.09) - .3; en = T('enemy@l10', 45.0) - .5; took = T('took@l10', 46.24) - .2; up = T('put@l10', 47.19); ev = T('everyone@l11', 50.6) - .2; bought = T('bought@l12', 54.1) - .25
for q in B[1:] + [hat1, y18, conf, sig, quiet, wr, gave, toot, en, bought]: put(fx, whoosh, q - 0.12, 0.15); put(fx, thud(), q + 0.06, 0.30)   # each panel slams onto the page
def boots(t0, t1, g=0.16, gap=0.52):
    t = t0
    while t < t1: put(fx, thud(), t, g); put(fx, step, t, g * 0.5, length=0.3); t += gap
def blast(t, g=0.3): put(fx, expl, t, g, length=2.6, fade=1.2)
fwump = lambda: noise(0.38, 120, 3200, lambda x: np.minimum(1, x * 22) * np.exp(-x * 6) * (0.7 + 0.3 * np.sin(x * 90)))
def steam(t0, t1, g=0.12, gap=0.62):   # paddle steamer: a slow chuff and water thrown by the wheel, made here
    t = t0
    while t < t1 - 0.2: put(fx, noise(0.34, 90, 1300, lambda x: np.minimum(1, x * 12) * np.exp(-x * 5)), t, g); put(fx, noise(0.4, 500, 5000, lambda x: np.sin(np.pi * x) ** 2), t + 0.22, g * 0.45); t += gap
def whistle(t, sec, g):   # steam whistle: three pipes and breath
    n = int(sec * SR); x = np.arange(n) / SR; e = np.minimum(1, x / 0.07) * np.minimum(1, (sec - x) / 0.18); f = 1 - 0.05 * np.exp(-x * 14); w = sum(np.sin(2 * np.pi * np.cumsum(h * f * np.ones(n)) / SR + 0.02 * np.sin(2 * np.pi * 6 * x)) for h in (392, 494, 587, 1175)) * e / 4; w = (w + rng.standard_normal(n) * 0.10 * e).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
sea_ = lambda t0, t1, g=0.07: put(fx, surf(t1 - t0), t0, g, fade=0.2)
sea_(0, B[2]); sea_(B[2], B[4], 0.05); sea_(B[4], B[8], 0.08); sea_(B[8], B[11], 0.06); sea_(B[11], B[12], 0.06)
steam(0.05, hat1, 0.22); put(fx, whoosh, hat1, 0.2); put(fx, fwump(), hat1 + 0.40, 0.5)
put(fx, creak(0.6), B[1] + 0.4, 0.16); boots(y18 + 0.1, y18 + 0.7, 0.2, 0.4); steam(conf, B[2], 0.22)
for q in (0.2, 1.1, 2.1, 3.0): put(fx, creak(0.7), B[2] + q, 0.18)
for k in range(3): boots(B[3] + 0.1 + 0.17 * k, B[4] - 0.15, 0.10, 0.52)
t = B[4] + 0.1
while t < B[5] - 0.4: beat_(t, 0.34); t += 0.85
put(fx, fwump(), put2 + 0.25, 0.4)
steam(B[5], quiet, 0.24); steam(quiet, B[6], 0.10); boots(quiet + 0.5, quiet + 1.4, 0.12, 0.4); steam(B[6], B[7], 0.20)
for k in range(5): put(fx, pop(), five + 0.2 * k, 0.4); put(fx, thud(), five + 0.2 * k, 0.4)
t = B[7] + 0.1
while t < wr: beat_(t, 0.42); t += 0.75
steam(B[7], wr, 0.10); put(fx, grind(1.1), wr + 0.05, 0.22); put(fx, mh[2], wr + 0.1, 0.2); put(fx, can, blow, 0.45, length=2.0, fade=1.0); blast(blow + 0.05, 0.34)
t = B[8] + 0.1
while t < toot - 0.3: beat_(t, 0.42); t += 0.65
put(fx, creak(0.4), toot - 0.4, 0.2); whistle(toot + 0.02, 1.05, 0.30); steam(B[9], B[10], 0.2)
steam(B[10], en, 0.16); put(fx, slam, B[10] + 0.4, 0.14)
t = took
while t < up + 0.8: put(fx, creak(0.3), t, 0.16); t += 0.34   # the rope runs through the block
loop(fx, wind, en, B[12], 0.10, 0.3)
for q in (0.1, 0.55, 1.0): put(fx, fwump(), up + q, 0.26)
for q in range(5): put(fx, thud(), ev + 0.1 + 0.24 * q, 0.22)
whistle(ev + 0.35, 0.5, 0.10); boots(B[12] + 0.1, bought - 0.1, 0.18); put(fx, clink, bought + 0.15, 0.3); put(fx, bing, bought + 0.2, 0.12); put(fx, clink, bought + 0.7, 0.16)
ns = load(os.path.join(OGA, 'november_snow.ogg'), 0.0, END + 1)
ns = np.tile(ns, (int(END * SR) // len(ns) + 1, 1))[:int(END * SR)].copy(); fo = int(2.4 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; fi = int(0.3 * SR); ns[:fi] *= np.linspace(0, 1, fi)[:, None]
put(mus, ns, 0, 0.24, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/planter/voice_t.flac')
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
