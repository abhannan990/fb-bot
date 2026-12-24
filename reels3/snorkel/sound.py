"""Sound for the Tiger snorkel Short -> reels3/snorkel/audio/mix.wav  (24 Dec 2026, real recordings)
python3 reels3/snorkel/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "The Tread of War" by Jonathan Shaw, CC BY 3.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/snorkel/shots.json')))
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
TL = json.load(open(os.path.join(REPO, 'previews/witness/snorkel/timeline_t.json')))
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
t5, t3, tb = wd('fifty@l2', 1, 0.28) - 0.1, wd('small@l2', 1, 0.55) - 0.1, wd('thirty@l2', 1, 0.85) - 0.1
ts, tr_ = wd('sealed@l3', 2, 0.32) - 0.15, wd('pumped@l3', 2, 0.62) - 0.15
tu, te = wd('went@l4', 3, 0.3) - 0.2, wd('engine@l4', 3, 0.65) - 0.1
tf, tp, tc = wd('river@l5', 4, 0.22) - 0.35, wd('purpose@l5', 4, 0.42) - 0.15, wd('engine@l5', 4, 0.8) - 0.3
tk, td = wd('break@l6', 5, 0.52) - 0.12, wd('drown@l6', 5, 0.88) - 0.55
tco, t4, trs = wd('but@l7', 6, 0.18) - 0.05, wd('four@l7', 6, 0.42) - 0.12, wd('rest@l7', 6, 0.72) - 0.15
# 0 on the river bed: muffled water, engine through the hull, bubbles
put(fx, deep(DU[0] + 0.1), 0, 0.40, fade=0.15); loop(fx, eng, 0, B[1], 0.11, 0.2); bubs(0, B[1], 0.06, 18); put(fx, slam, 0.0, 0.16)
# 1 the bridge: engine, timber complaining, then it goes
loop(fx, eng, B[1], tb + 0.5, 0.15, 0.15); put(fx, surf(DU[1], rate=0.4), B[1], 0.07, fade=0.2); put(fx, slam, t5, 0.14); put(fx, slam, t3, 0.14)
for q, g in ((0.3, 0.12), (1.3, 0.16), (2.3, 0.2)): put(fx, creak(0.9), B[1] + q, g)
for q in range(6): put(fx, wh(q % 5), tb + 0.02 + q * 0.10, 0.34 - q * 0.04)
put(fx, thud(), tb + 0.1, 0.4); put(fx, splash(1.6), tb + 0.45, 0.40)
# 2 sealing: turret motor stops with a clank, four rubber thumps, air hiss into the ring
loop(fx, eng, B[2], B[3], 0.05, 0.2); put(fx, grind(max(0.5, ts - B[2] - 0.3)), B[2] + 0.1, 0.07); put(fx, slam, ts - 0.25, 0.20)
for q in range(4): put(fx, thud(), ts + 0.05 + q * 0.16, 0.30); put(fx, mh[q % 3], ts + 0.05 + q * 0.16, 0.05)
put(fx, hiss(1.1), tr_, 0.10)
# 3 the tube: three steel sections click up, then a deep breath in
loop(fx, eng, B[3], B[4], 0.08, 0.2); put(fx, grind(1.1), tu, 0.05)
for q in range(3): put(fx, mh[q], tu + 0.35 + q * 0.38, 0.17)
put(fx, noise(1.0, 200, 3200, lambda x: np.abs(np.sin(np.pi * x)) ** 1.4), te, 0.13)
# 4 water rushes into the rooms, hot metal hisses, the engine calms
put(fx, deep(DU[4]), B[4], 0.32, fade=0.15); put(fx, noise(max(0.9, tp + 0.7 - tf), 150, 3400, lambda x: np.minimum(1, x * 5) * np.minimum(1, (1 - x) * 4)), tf, 0.26); bubs(tf, B[5], 0.08, 28); put(fx, slam, tp, 0.12); put(fx, hiss(1.0), tc, 0.07); loop(fx, eng, B[4], B[5], 0.09, 0.2)
# 5 quiet river, only the tube; then the engine coughs and stops, hull groans in the dark
put(fx, surf(max(0.6, tk - B[5]), rate=0.4), B[5], 0.13, fade=0.05); loop(fx, eng, B[5], tk, 0.05, 0.2); put(fx, slam, tk, 0.20); put(fx, deep(B[6] - tk), tk, 0.42, fade=0.1); bubs(tk, B[6], 0.07, 20); put(fx, creak(1.2), tk + 0.3, 0.26); put(fx, creak(0.9), td + 0.15, 0.24); put(fx, thud(), td, 0.4)
# 6 out of the river, water pouring off; then a Tiger waits at the bridge
loop(fx, eng, B[6], END, 0.18, 0.2); put(fx, splash(1.8), B[6] + 0.05, 0.34); put(fx, grind(max(0.8, trs - B[6])), B[6], 0.04); put(fx, slam, tco, 0.12); put(fx, slam, t4, 0.16); put(fx, slam, trs, 0.14); put(fx, creak(0.8), trs + 0.6, 0.12)
ns = load(os.path.join(OGA, 'tread_of_war.mp3'), 0.0, END + 1)   # The Tread of War, Jonathan Shaw, CC BY 3.0
ns = ns[:int(END * SR)].copy(); fo = int(2.4 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5; fi = int(0.3 * SR); ns[:fi] *= np.linspace(0, 1, fi)[:, None]
put(mus, ns, 0, 0.24, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/snorkel/voice_t.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.42,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.48,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
