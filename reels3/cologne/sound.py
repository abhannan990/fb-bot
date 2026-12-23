"""Sound for the Cologne Short (1945 tank duel at the cathedral, the 2013 reunion) -> reels3/cologne/audio/mix.wav  (23 Dec 2026, real recordings)
python3 reels3/cologne/sound.py
Recordings: vb/sfx_rec (engine, explosions, fire, clinks, bing) + reels3/sfx_oga (MG, metal hits, wood hits, wind, steps, forest,
music "Tread of War" by J. Shaw, CC BY 3.0). Credits in CREDITS.txt there.
"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/cologne/shots.json')))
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
# cologne (7 beats): hook (welding) / drive / plate cut off a Panther / welded on / 1-ton box / the shot / scrap yard
TL = json.load(open(os.path.join(REPO, 'previews/witness/cologne/timeline.json')))
WT = {}
for ln in TL['lines']:
    for w in ln['words']: WT.setdefault(w['w'].lower().strip('.,!?') + '@' + ln['id'], w['s'])
def wd(key, i, f): return WT.get(key, B[i] + DU[i] * f)
creak = lambda sec: noise(sec, 60, 420, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 23)))   # deep steel groan, made here
ring = lambda: noise(1.2, 2500, 7000, lambda x: np.exp(-x * 5) * (0.7 + 0.3 * np.sin(x * 400)))   # metal ring
def sizzle(sec):   # arc-weld crackle: hiss with random pops, made here
    n = int(sec * SR); pops = np.zeros(n, np.float32); idx = rng.integers(0, n, int(sec * 140)); pops[idx] = rng.uniform(0.4, 1.0, len(idx)).astype(np.float32)
    k = np.exp(-np.arange(int(0.004 * SR)) / (0.0008 * SR)).astype(np.float32); env = np.convolve(pops, k)[:n]
    h = noise(sec, 2500, 10000, lambda x: np.minimum(1, x * sec * 6) * np.minimum(1, (1 - x) * sec * 6))
    return h * (0.25 + 1.2 * env)[:, None]
torch = lambda sec: noise(sec, 200, 4000, lambda x: np.minimum(1, x * sec * 4) * np.minimum(1, (1 - x) * sec * 4) * (0.85 + 0.15 * np.sin(x * 90)))   # cutting torch roar
fireloop = lambda sec: noise(sec, 200, 5000, lambda x: 0.5 + 0.5 * np.abs(np.sin(x * sec * 23)) * np.abs(np.sin(x * sec * 7.3)))   # crackle, made here
proj = lambda sec: noise(sec, 800, 5000, lambda x: (np.sin(x * sec * 2 * np.pi * 24) > 0.6).astype(np.float32) * 0.8 + 0.2)   # film projector clatter, made here
loop(fx, wind, 0, B[5], 0.06, 0.8); put(fx, fireloop(B[5]), 0, 0.03)
tf0 = B[0] + 0.55; put(fx, can, tf0, 0.5); put(fx, hit, tf0 + 0.32, 0.3); put(fx, mh[0], tf0 + 0.33, 0.2)
loop(fx, eng, B[2], B[3] + DU[3], 0.09, 0.4)
t1 = max(B[3] + 0.15, wd('first@l4', 3, 0.15) - 0.1); t3 = wd('three@l4', 3, 0.45)
for s_ in (t1, (t1 + t3) / 2, t3): put(fx, can, s_, 0.5); put(fx, hit, s_ + 0.3, 0.32); put(fx, mh[2], s_ + 0.31, 0.18)
tb = wd('burned@l4', 3, 0.85); put(fx, dexp, tb - 0.2, 0.25); put(fx, fireloop(3.0), tb, 0.06)
put(fx, proj(DU[4]), B[4], 0.035)
put(fx, whoosh, B[5] - 0.3, 0.05)
for k in range(int(DU[5] / 0.55)): put(fx, step, B[5] + 0.3 + k * 0.55, 0.03, length=0.25)
ns = load(os.path.join(OGA, 'tread_of_war.mp3'), 0.0, END + 1)
x5 = int(B[5] * SR); ns = ns[:x5].copy(); fo = int(0.8 * SR); ns[-fo:] *= np.linspace(1, 0, fo)[:, None]; fi = int(0.3 * SR); ns[:fi] *= np.linspace(0, 1, fi)[:, None]
put(mus, ns, 0, 0.22, fade=0.05)
pn = load(os.path.join(OGA, 'piano.mp3')); n = int((END - B[5] + 0.2) * SR); pn = np.tile(pn, (n // len(pn) + 2, 1))[:n].copy(); fi = int(0.5 * SR); pn[:fi] *= np.linspace(0, 1, fi)[:, None]; fo = int(2.4 * SR); pn[-fo:] *= np.linspace(1, 0, fo)[:, None] ** 1.5
put(mus, pn, B[5] - 0.2, 0.4, fade=0.05)
fo2 = int(2.2 * SR); fx[-fo2:] *= np.linspace(1, 0.15, fo2)[:, None]

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/cologne/voice.flac')
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.42,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.6,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
