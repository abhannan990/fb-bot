"""Sound for Rich or Broke reel 25 (Nauru, paper toy theatre) -> reels3/nauru/audio/mix.wav  (25 Dec 2026)
python3 reels3/nauru/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/nauru/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/nauru/v31/timeline.json')))['lines']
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
tDrop, tRock, tFarm, tOne, tSau, tMile = W(0, 'droppings'), W(1, 'rock'), W(1, 'farms'), W(2, 'one'), W(2, 'saudi'), W(3, 'miles')
tPl, tSh, tHo, tMus, tLeo = W(4, 'planes'), W(4, 'ships'), W(4, 'hotels'), W(4, 'musical'), W(4, 'leonardo'); tHr, tCl, tWk = W(5, 'four'), W(5, 'closed'), W(5, 'five')
tAl, tBank, tTook, tDug, tSp = W(6, 'almost'), W(6, 'bank'), W(6, 'took'), W(7, 'dug'), W(7, 'spent')
# music made here: a toy theatre march. Glockenspiel tune, plucked bass, reed chords, side drum; it swells for the musical, stops at CLOSED, then a slow minor music box
def bell(m, sec=1.0):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = sum(a * np.sin(2 * np.pi * f * r * x) * np.exp(-x * d) for r, a, d in [(1, 1, 5), (2.76, 0.35, 10), (5.4, 0.12, 18)]); w = (w * np.minimum(1, x / 0.002)); w = (w / np.abs(w).max()).astype(np.float32); return np.stack([w, w], 1)
def reed(m, sec):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = sum(np.sin(2 * np.pi * f * k * x * (1 + 0.0015 * e)) / k ** 1.3 for k in (1, 2, 3, 4, 5) for e in (-1, 1)); w = w * np.minimum(1, x / 0.015) * np.minimum(1, (sec - x) / 0.05); w = (w / np.abs(w).max()).astype(np.float32); return np.stack([w, w], 1)
CC = {}
def play(kind, m, t, g, *a):
    if (kind, m, a) not in CC: CC[(kind, m, a)] = kind(m, *a)
    put(mus, CC[(kind, m, a)], t, g)
CH = [(48, [60, 64, 67]), (43, [59, 62, 67]), (45, [60, 64, 69]), (41, [60, 65, 69])]; MEL = [84, 88, 91, 88, 86, 91, 86, 83, 84, 88, 93, 91, 89, 93, 89, 84]; bt = 60 / 132; t, k = 0.0, 0
stop = tCl - 0.12
while t < stop:
    show = t > tMus - 0.4; root, ch = CH[(k // 4) % 4]; up = 2 if B[2] < t < B[4] else 4 if t > B[4] else 0
    if k % 2 == 0: pluck(mus, root + up, t, 0.42, 0.5, 0.988); put(mus, noise(0.11, 45, 170, lambda x: np.exp(-x * 7)), t, 0.30)
    else:
        for m in ch: play(reed, m + up, t, 0.075 if not show else 0.12, 0.13)
        put(mus, noise(0.07, 1500, 8000, lambda x: np.exp(-x * 5)), t, 0.09)
        put(mus, noise(0.05, 1500, 8000, lambda x: np.exp(-x * 5)), t + bt / 2, 0.05)
    play(bell, MEL[k % 16] + up - (0 if show else 0), t, 0.16)
    if k % 4 == 3: play(bell, MEL[k % 16] + up + 3, t + bt / 2, 0.09)
    if show:
        for m in (ch[0] + 12, ch[1] + 12): play(reed, m + up, t, 0.06, bt * 0.9)
    t += bt; k += 1
SL = [81, 76, 72, 76, 80, 76, 71, 76, 77, 72, 69, 72, 76, 71, 68, 71]; t, k, bt = B[6] + 0.1, 0, 60 / 150
while t < END - 0.9:
    play(bell, SL[k % 16], t, 0.17); 
    if k % 4 == 0: pluck(mus, [45, 40, 41, 40][(k // 4) % 4], t, 0.34, 1.4, 0.995)
    t += bt * (1 + 0.012 * k); k += 1
for m, d in ((60, 0), (64, 0.05), (67, 0.1), (84, 0.16)): play(bell, m, END - 0.72 + d, 0.2)
def plop(t, g=0.3):
    x = np.arange(int(0.12 * SR)) / SR; w = (np.sin(2 * np.pi * (300 * x + 2300 * x * x)) * np.exp(-x * 24)).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
def knock(t, g=0.4): put(fx, wh(3.4, 0.22), t, g); put(fx, wh(2.31, 0.12), t + 0.27 * 0.45, g * 0.35)      # a board drops on its strings and settles
def gull(t, g=0.07):
    x = np.arange(int(0.26 * SR)) / SR; f = 1500 + 700 * np.sin(np.pi * x / 0.26) ; ph = 2 * np.pi * np.cumsum(f) / SR; w = sum(np.sin(ph * k) / k for k in (1, 2, 3)) * np.abs(np.sin(np.pi * x / 0.26)) ** 0.7; w = (w / np.abs(w).max()).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
surf = lambda a, b, g: put(fx, noise(b - a, 250, 2600, lambda x: 0.45 + 0.35 * np.sin(x * (b - a) * 2.4)), a, g)
surf(0, tMus - 0.4, 0.045); surf(B[6], END, 0.05)
put(fx, sweep(0.75), 0, 0.26)                                                    # curtains
for a in (0.12, 1.25, 2.3): plop(a + 0.36)
for i in range(12): put(fx, chime(2300 + 1000 * rng.random(), 0.22), 0.7 + i * 0.13, 0.05)
for a in (0.05, 1.7, B[1] + 0.5, B[1] + 2.1, B[6] + 0.4, B[7] + 0.6, B[7] + 0.95): gull(a); gull(a + 0.3, 0.05)
for i in range(6): put(fx, wh(3.4, 0.18), lerp(B[1] + 0.3, tRock + 0.2, i / 5), 0.3); plop(lerp(B[1] + 0.2, tRock, i / 5), 0.16)
put(fx, noise(0.9, 90, 260, lambda x: np.abs(np.sin(np.pi * x)) ** 0.4), tFarm, 0.2)
for i in range(9): put(fx, wh(3.4, 0.14), tFarm + 0.6 + i * 0.2, 0.2)
for a in (B[2] + 0.5, B[2] + 0.85, tOne + 0.3): thump(a, 0.42)
for i in range(22): put(fx, chime(2100 + 1200 * rng.random(), 0.2), B[2] + 0.3 + i * (B[3] - B[2] - 0.5) / 22, 0.035)
def engine(t0, d, g):
    x = np.arange(int(d * SR)) / SR; u = x / d; f = 95 + 150 * u ** 0.6 - 45 * (u > 0.45) + 40 * (u > 0.45) * u; ph = 2 * np.pi * np.cumsum(f) / SR; w = sum(np.sin(ph * k + k) / k ** 0.7 for k in range(1, 9)) * np.abs(np.sin(np.pi * u)) ** 0.8; w = (w / np.abs(w).max()).astype(np.float32); put(fx, np.stack([w * (1 - u), w * u], 1).astype(np.float32), t0, g)
for k in range(3): engine(B[3] + 0.02 + k * 1.35, 1.3, 0.13)
for a in (tPl, tSh, tHo): knock(a - 0.03, 0.55)
put(fx, sweep(0.5), tMus - 0.6, 0.3)
clap = noise(0.03, 900, 5000, lambda x: np.exp(-x * 5))
for i in range(60): put(fx, clap, tMus - 0.3 + rng.random() * 1.0, 0.035)
def snore(t, g=0.10): put(fx, noise(0.7, 90, 520, lambda x: np.sin(np.pi * x) * (0.55 + 0.45 * np.sign(np.sin(x * 130)))), t, g)
snore(B[5] + 0.3); snore(B[5] + 1.3, 0.08)
for i in range(8): put(fx, wh(3.4, 0.1), tHr + 0.6 + i * 0.13, 0.13)
thump(tCl + 0.12, 0.75); put(fx, slam, tCl + 0.12, 0.12, length=0.3)
for a in np.arange(B[6] + 0.1, B[7], 0.62): put(fx, noise(0.2, 200, 1500, lambda x: (1 - x) ** 2), float(a), 0.06)
put(fx, noise(1.2, 120, 900, lambda x: x), tAl + 0.2, 0.07); put(fx, slam, tBank, 0.22, length=0.5); thump(tBank, 0.4); put(fx, sweep(1.1), tTook, 0.26)
plop(tSp + 0.92)
for a in [0.15] + [b + 0.2 for b in B[1:4]] + [tRock, tFarm + 0.05, tFarm + 0.5, tOne + 0.05, tMile - 0.2, B[4] + 0.2, tMus - 0.2, B[5] + 0.3, tWk - 0.05, B[6] + 0.2, tTook + 0.05, tDug + 0.05, tSp - 0.05]: knock(a, 0.30)
for q in B[1:]: put(fx, sweep(0.4), q - 0.03, 0.2)
put(fx, sweep(0.75), END - 0.75, 0.24)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/nauru/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.28,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.45,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
