"""Sound for Rich or Broke reel 33 (Straus, rising water) -> reels3/flood/audio/mix.wav  (26 Dec 2026)
python3 reels3/flood/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/straus/shots.json')))
MUS0 = float(os.environ.get('MUS0', 0))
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

lerp = lambda a, b, k: a + (b - a) * k
rng = np.random.default_rng(7)
def noise(sec, lo, hi, env):
    """band-limited noise shaped by env(x in 0..1): broom swish, paper rustle, room tone (made here, no licence)"""
    n = int(sec * SR); w = rng.standard_normal(n).astype(np.float32); F = np.fft.rfft(w); f = np.fft.rfftfreq(n, 1 / SR)
    F[(f < lo) | (f > hi)] = 0; w = np.fft.irfft(F, n).astype(np.float32); w /= np.abs(w).max() or 1; x = np.linspace(0, 1, n, dtype=np.float32)
    w *= env(x); return np.stack([w, w * 0.92], 1)
def chime(f=1320, sec=1.2):
    x = np.arange(int(sec * SR)) / SR; w = sum(a * np.sin(2 * np.pi * f * m * x) * np.exp(-x * d) for m, a, d in [(1, 1, 4), (2.76, 0.4, 7), (5.4, 0.15, 11)])
    w = (w * np.minimum(1, x / 0.004)).astype(np.float32); w /= np.abs(w).max(); return np.stack([w, w], 1)
bing = chime(); slam = load(os.path.join(OGA, 'metal_slam_01.ogg')); fire = load(os.path.join(REPO, 'vb/sfx_rec/fire.ogg')); wood = load(os.path.join(OGA, 'wood_hits.mp3'))
def wh(t0, l=0.5): return wood[int((t0 - 0.02) * SR):int((t0 + l) * SR)]
def tick():
    x = np.arange(int(0.025 * SR)) / SR; w = (np.sin(2 * np.pi * 3200 * x) * np.exp(-x * 260)).astype(np.float32); return np.stack([w, w], 1)
TK = tick()
def hum(sec):   # light-table ballast hum: 100 Hz and harmonics, very quiet
    x = np.arange(int(sec * SR)) / SR; w = (0.6 * np.sin(2 * np.pi * 100 * x) + 0.3 * np.sin(2 * np.pi * 200 * x) + 0.12 * np.sin(2 * np.pi * 300 * x)).astype(np.float32); return np.stack([w, w], 1)
sweep = lambda s=0.55: noise(s, 700, 6500, lambda x: np.abs(np.sin(np.pi * x)) ** 1.5)          # paper sweep on a glide
pen = lambda s=0.5: noise(s, 2200, 7000, lambda x: (0.55 + 0.45 * np.sin(x * 60)) * np.sin(np.pi * x))   # pen stroke
def clack(t, g=0.32): put(fx, wh(2.31, 0.3), t, g); put(fx, chime(2640, 0.6), t + 0.005, g * 0.25)   # loupe on glass
def ticks(t0, t1, g=0.09):
    t = t0
    while t < t1: put(fx, TK, t, g); t += 0.06 + 0.12 * ((t - t0) / max(0.01, t1 - t0)) ** 2     # counter slows as it lands
put(fx, noise(END + 0.5, 60, 900, lambda x: np.ones_like(x)), 0, 0.025)   # room tone
put(fx, hum(END + 0.5), 0, 0.012)
def thump(t, g=0.36): put(fx, wh(3.4, 0.3), t, g); put(fx, noise(0.18, 60, 400, lambda x: (1 - x) ** 3), t, g * 0.6)   # rubber stamp
def coins(t0, t1, g=0.05):
    t = t0
    while t < t1: put(fx, chime(2400 + 900 * rng.random(), 0.25), t, g); t += 0.07 + 0.05 * rng.random()
def punch(t, g=0.1): put(fx, wh(2.31, 0.2), t, g); put(fx, TK, t + 0.01, g)   # time card punched out
TLD = json.load(open(os.path.join(REPO, 'previews/witness/straus/v31/timeline.json')))['lines']
def WT(word, i, f):   # global time of a spoken word inside beat i (same rule as src/main.js)
    for L in TLD:
        if L['start'] < B[i] - 0.05 or L['start'] >= B[i] + DU[i]: continue
        ws = L['text'].split(); idx = [k for k, w in enumerate(ws) if ''.join(ch for ch in w.lower() if ch.isalnum() or ch == '-') == word]
        if idx: return L['start'] + (L['end'] - L['start']) * idx[0] / len(ws)
    return B[i] + DU[i] * f
# real word times, same as src/main.js
def T(i, w):
    for q in TLD[i]['words']:
        v = list(q.values()) if isinstance(q, dict) else q
        if ''.join(c for c in v[0].lower() if c.isalnum() or c == '-') == w: return v[1]
    return TLD[i]['start']
from scipy.signal import lfilter
def string(f, sec=1.6, damp=0.996, bright=0.5):
    """a plucked steel string (Karplus-Strong), made here: no licence needed"""
    n = int(sec * SR); P = int(SR / f - 0.5); x = np.zeros(n); x[:P] = rng.uniform(-1, 1, P); x = lfilter([bright, 1 - bright], [1], x)
    den = np.zeros(P + 2); den[0] = 1; den[P] = -damp / 2; den[P + 1] = -damp / 2; y = lfilter([1], den, x); y *= np.minimum(1, (n - np.arange(n)) / (0.1 * SR)); y = (y / (np.abs(y).max() or 1)).astype(np.float32); return np.stack([y, y], 1)
MID = lambda m: 440 * 2 ** ((m - 69) / 12)
CACHE = {}
def pluck(buf, m, t, g, sec=1.4, damp=0.996):
    if (m, sec, damp) not in CACHE: CACHE[(m, sec, damp)] = string(MID(m), sec, damp)
    put(buf, CACHE[(m, sec, damp)], t, g)
W = T
Z = END + 0.4
def lvl(sec, pts): return np.interp(np.arange(int(sec * SR)) / SR, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)[:, None]
# the sea: slow swells, lapping, a low rumble under water
swell = noise(Z, 180, 2600, lambda q: 0.55 + 0.45 * np.sin(q * Z * 1.9) * np.sin(q * Z * 0.7 + 1)); put(fx, swell, 0, 0.10)
put(fx, noise(Z, 28, 130, lambda q: 0.8 + 0.2 * np.sin(q * 70)), 0, 0.09)
def lap(t, g=0.12): put(fx, noise(0.5, 300, 2200, lambda q: np.sin(np.pi * q) ** 2 * (0.6 + 0.4 * np.sin(q * 34))), t, g)
for a in np.arange(0.8, END - 1, 1.7): lap(float(a) + 0.5 * rng.random())
def surge(t, g=0.5):     # the wave between two pictures: rises, breaks, runs off; bubbles after it
    put(fx, noise(1.5, 90, 1500, lambda q: np.where(q < .27, (q / .27) ** 2, np.exp(-(q - .27) * 4.2))), max(0, t - 0.40), g); put(fx, noise(1.7, 1500, 8000, lambda q: np.where(q < .25, (q / .25) ** 3, np.exp(-(q - .25) * 5))), max(0, t - 0.42), g * 0.45)
    for i in range(9):
        n = int(0.07 * SR); y = np.arange(n) / SR; f = 420 + 700 * rng.random(); w = (np.sin(2 * np.pi * (f * y + f * 5 * y * y)) * np.exp(-y * 45)).astype(np.float32); put(fx, np.stack([w, w * .8], 1), t + .05 + rng.random() * .8, 0.07)
surge(0.12, 0.5)
for b in B[1:]: surge(b, 0.34)
def groan(t, sec=1.6, g=0.13):    # steel under strain
    y = np.arange(int(sec * SR)) / SR; f = 71 + 9 * np.sin(y * 2.3) + 4 * np.sin(y * 7); ph = 2 * np.pi * np.cumsum(f) / SR; w = sum(np.sin(ph * k + k) / k for k in (1, 2, 3, 5, 7)) * (0.6 + 0.4 * np.sin(y * 31)) * np.sin(np.pi * y / sec) ** 1.2; w = (w / np.abs(w).max()).astype(np.float32); put(fx, np.stack([w, w * .9], 1), t, g)
groan(B[2] + .4); groan(B[4] + .8, 1.4, 0.10); groan(B[5] + .5, 2.0, 0.12)
for a in (0.55, 0.95): put(fx, chime(523, 2.2), a, 0.09)      # ship's bell
# music made here: "Nearer, My God, to Thee" (Lowell Mason, 1856, public domain), slow, soft plucked piano and strings
def pad(ms, sec):
    q = np.arange(int(sec * SR)) / SR; w = 0
    for m in ms:
        f = MID(m)
        for dt in (-0.35, 0, 0.35): w = w + sum(np.sin(2 * np.pi * (f + dt) * k * q + k * dt) / k ** 1.7 for k in range(1, 6))
    w = w * np.minimum(1, q / 0.5) * np.minimum(1, (sec - q) / 0.6); w = (w / np.abs(w).max()).astype(np.float32); return np.stack([w, w * 0.93], 1)
deg = {'1': 65, '2': 67, '3': 69, '5': 60, '6': 62, '7': 64, 'V': 72, 'VI': 74, 'III': 69, 'I': 65}
MEL = '3:2 2:1 1:1.5 1:.5 6:1 6:2 5:1 1:1 3:1 2:3 3:2 2:1 1:1.5 1:.5 6:1 6:2 5:1 1:.7 7:.7 2:.6 1:3 V:2 VI:1 V:1.5 V:.5 III:1 V:2 VI:1 V:1.5 III:.5 2:3 3:2 2:1 1:1.5 1:.5 6:1 6:2 5:1 1:.7 7:.7 2:.6 1:4'.split()
tot = sum(float(m.split(':')[1]) for m in MEL); bt = (END - 0.6) / tot; t = 0.25
HAR = {'1': [41, 53, 57], '6': [46, 50, 58], '5': [41, 53, 57], '3': [41, 53, 57], '2': [36, 52, 55], '7': [36, 52, 55], 'V': [41, 53, 60], 'VI': [46, 53, 58], 'III': [41, 57, 60]}
last = None; hs = []
for m in MEL:
    n, l = m.split(':'); l = float(l) * bt; pluck(mus, deg[n], t, 0.30, min(3.0, l + 1.6), 0.998); pluck(mus, deg[n] + 12, t + .01, 0.10, 1.6, 0.997)
    if last is None or HAR[n] != hs[-1][1]: hs.append((t, HAR[n])); pluck(mus, HAR[n][0], t, 0.23, 2.6, 0.998)
    last = n; t += l
for k, (a, c) in enumerate(hs): e = hs[k + 1][0] if k + 1 < len(hs) else END; put(mus, pad([c[0] + 12, c[1], c[2]], e - a + .6), a, 0.10 + .05 * (a / END))

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/straus/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.34,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.52,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
