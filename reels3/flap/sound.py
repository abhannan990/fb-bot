"""Sound for Rich or Broke reel 22 (Feeney, split-flap board) -> reels3/flap/audio/mix.wav  (25 Dec 2026)
python3 reels3/flap/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/feeney/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/feeney/v31/timeline.json')))['lines']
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
tBag, tFor, tStr, tCha, tMil, tPar, tCar, tHou, tTen, tBil, tGon, tPla = T(0, 'plastic'), T(1, 'fortune'), T(2, 'strange'), T(3, 'charity'), T(3, 'million'), T(4, 'partners'), T(5, 'car'), T(5, 'house'), T(5, 'ten'), T(6, 'billion'), T(7, 'gone'), T(7, 'plan')
def string(f, sec=1.6, damp=0.996, bright=0.5):
    """a plucked steel string (Karplus-Strong), made here: no licence needed"""
    n = int(sec * SR); P = int(SR / f - 0.5); x = np.zeros(n); x[:P] = rng.uniform(-1, 1, P); x = lfilter([bright, 1 - bright], [1], x)
    den = np.zeros(P + 2); den[0] = 1; den[P] = -damp / 2; den[P + 1] = -damp / 2; y = lfilter([1], den, x); y *= np.minimum(1, (n - np.arange(n)) / (0.1 * SR)); y = (y / (np.abs(y).max() or 1)).astype(np.float32); return np.stack([y, y], 1)
MID = lambda m: 440 * 2 ** ((m - 69) / 12)
CACHE = {}
def pluck(buf, m, t, g, sec=1.4, damp=0.996):
    if (m, sec, damp) not in CACHE: CACHE[(m, sec, damp)] = string(MID(m), sec, damp)
    put(buf, CACHE[(m, sec, damp)], t, g)
# music made here: soft electric-piano chords and a walking bass, airport-lounge mood, 96 bpm
def ep(m, sec=2.2):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = (np.sin(2 * np.pi * f * x + 0.9 * np.exp(-x * 5) * np.sin(2 * np.pi * f * 2 * x)) + 0.18 * np.sin(2 * np.pi * f * 7 * x) * np.exp(-x * 14)) * np.exp(-x * 1.9) * np.minimum(1, x / 0.006); tr = 1 + 0.18 * np.sin(2 * np.pi * 4.2 * x); return np.stack([w * tr, w * (2 - tr)], 1).astype(np.float32)
EC = {}
def key(m, t, g, sec=2.2):
    if (m, sec) not in EC: EC[(m, sec)] = ep(m, sec)
    put(mus, EC[(m, sec)], t, g, fade=0.05)
BEAT = 60 / 96; CH = [(41, [57, 60, 64, 67]), (40, [55, 59, 62, 67]), (38, [57, 60, 65, 69]), (43, [55, 59, 64, 65])]; bar, t = 0, 0.0
while t < END - 1.2:
    root, ch = CH[bar % 4]; quiet = 0.7 if B[2] <= t < B[5] else 1.0
    for m in ch: key(m, t, 0.13 * quiet); key(m, t + BEAT * 2.5, 0.08 * quiet, 1.2)
    for q, s in ((0, 0), (1.5, 7), (2, 12), (3, 7)): pluck(mus, root + s, t + q * BEAT, 0.30 * quiet, 0.7, 0.990)
    for q in range(4): put(mus, noise(0.05, 5000, 12000, lambda x: (1 - x) ** 3), t + (q + 0.5) * BEAT, 0.05 * quiet)
    t += 4 * BEAT; bar += 1
for m in (41, 57, 60, 64, 67): key(m, END - 1.3, 0.16, 1.3)
# the board: every change is a rattle of small flaps
flap_ = noise(0.028, 900, 6500, lambda x: np.exp(-x * 5)); flap2 = noise(0.03, 400, 3200, lambda x: np.exp(-x * 5))
def rattle(t, sec=0.62, g=0.15, n=60):
    for i in range(n): u = i / n; put(fx, flap_ if i % 3 else flap2, t + sec * u + 0.01 * rng.random(), g * (0.5 + 0.5 * rng.random()) * (1 - 0.5 * u))
for q in (0.0, tBag - 0.35, B[1] - 0.1, tFor - 0.4, B[2] - 0.1, tStr - 0.45, B[3] - 0.1, tCha - 0.4, tMil - 1.0, B[4] - 0.1, B[5] - 0.1, B[6] - 0.1, tBil - 0.35, B[7] - 0.1, tGon - 0.35, tPla - 0.45): rattle(max(0, q))
for q in (tCar, tHou, tTen): rattle(q - 0.25, 0.35, 0.12, 26)
def gong(t, g=0.10): put(fx, chime(784, 1.4), t, g); put(fx, chime(622, 1.6), t + 0.32, g)   # airport announcement bell
hall_ = noise(END + 0.4, 120, 1500, lambda x: 0.75 + 0.25 * np.sin(x * 40)); put(fx, hall_, 0, 0.035); gong(0.05)
def jet(t, sec, g=0.12): put(fx, noise(sec, 80, 2200, lambda x: np.abs(np.sin(np.pi * x)) ** 1.5), t, g)
jet(0, 3.5, 0.08); jet(B[2], 3.2, 0.10); jet(tGon, END - tGon, 0.20); jet(B[6], 3.5, 0.10)
for i in range(8): put(fx, wh(3.4, 0.18), 0.35 + i * 0.52, 0.07)   # steps
for i in range(11): put(fx, chime(2000 + 90 * (i % 5), 0.2), B[1] + 0.1 + i * 0.04, 0.05)
coins(tFor - 0.3, tFor + 0.6, 0.06); thump(tStr - 0.05, 0.5)
def beltn(t0, t1, g=0.05): put(fx, noise(t1 - t0, 60, 500, lambda x: np.minimum(1, np.minimum(x, 1 - x) * 14) * (0.8 + 0.2 * np.sin(x * (t1 - t0) * 50))), t0, g)
beltn(B[3], B[4], 0.10); thump(tCha - 0.1, 0.3); coins(tMil - 0.8, tMil + 0.3, 0.05)
put(fx, noise(DU[4], 90, 130, lambda x: np.ones_like(x)), B[4], 0.06); put(fx, chime(1500, 0.25), tPar - 0.2, 0.12); put(fx, chime(1500, 0.25), tPar, 0.12)
for q in (tCar, tHou): put(fx, chime(196, 0.4), q + 0.05, 0.2); thump(q + 0.05, 0.3)
put(fx, chime(1760, 0.8), tTen, 0.16); beltn(B[6], B[7], 0.10); coins(tBil - 0.3, tBil + 0.5, 0.06)
thump(tGon + 0.05, 0.3); gong(tPla - 0.1, 0.13)
for q in B[1:]: put(fx, sweep(0.4), q - 0.08, 0.05)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/feeney/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.34,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.45,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
