"""Sound for Rich or Broke reel 32 (Betty James and the Slinky, enamel and gold wire) -> reels3/wire/audio/mix.wav  (26 Dec 2026)
python3 reels3/wire/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/slinky/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/slinky/v31/timeline.json')))['lines']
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
tLeft, tSix, tToy, tFail = W(0, 'left'), W(0, 'six'), W(0, 'toy'), W(0, 'failing')
tFall, tWalk, tDic, tSl, t400, t90, tDol = W(1, 'fall'), W(1, 'walked'), W(2, 'dictionary'), W(2, 'slinky'), W(3, 'four'), W(3, 'ninety'), W(3, 'dollar')
t60, tCr, tRic, tQuit, tSong, tOver = W(4, 'nineteen'), W(4, 'crashed'), W(4, 'richard'), W(5, 'quit'), W(5, 'song'), W(5, 'over')
tBack, tForty, tLow, tMore, tOne, tFell = W(6, 'back'), W(6, 'forty'), W(7, 'low'), W(7, 'more'), W(8, 'one'), W(8, 'fell')
def st(w): w = (w / (np.abs(w).max() or 1)).astype(np.float32); return np.stack([w, w], 1)
# music made here: a bouncy toy-shop tune (upright bass, toy piano, brushes); it slows to single notes while things are bad
def ubass(m, sec=0.34):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st(sum(np.sin(2 * np.pi * f * k * x) / k ** 1.4 * np.exp(-x * 5 * k ** 0.7) for k in range(1, 6)) * np.minimum(1, x / 0.005) * np.minimum(1, (sec - x) / 0.04))
def toy(m, sec=0.55):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st((np.sin(2 * np.pi * f * x) * np.exp(-x * 7) + 0.35 * np.sin(2 * np.pi * f * 2.99 * x) * np.exp(-x * 14) + 0.15 * np.sin(2 * np.pi * f * 5.9 * x) * np.exp(-x * 26)) * np.minimum(1, x / 0.002))
CC = {}
def play(kind, m, t, g):
    if (kind, m) not in CC: CC[(kind, m)] = kind(m)
    put(mus, CC[(kind, m)], t, g)
CH = [[48, 72, 76, 79], [45, 69, 72, 76], [41, 69, 72, 77], [43, 67, 71, 74]]; TUNE = [3, 0, 2, 1, 3, 2, 0, 0, 2, 1, 3, 1, 2, 3, 1, 0]
bt = 60 / 126 / 2; k, t = 0, 0.0
sad = lambda t: t < tFall - 0.2 or tCr - 0.3 <= t < tQuit - 0.4
while t < END - 0.2:
    c = CH[(k // 8) % 4]; s = bt * (0.12 if k % 2 else 0)      # a little swing
    if sad(t):
        if k % 4 == 0: play(toy, c[1 + (k // 4) % 3], t, 0.16)
        if k % 8 == 0: play(ubass, c[0] - 12, t, 0.24)
    else:
        if k % 4 == 0: play(ubass, c[0] - 12, t, 0.44)
        if k % 4 == 2: play(ubass, c[0] - 5, t, 0.34); put(mus, noise(0.07, 1500, 8000, lambda x: np.exp(-x * 6)), t, 0.18)
        if k % 8 != 7: play(toy, c[1 + TUNE[k % 16] % 3] + (12 if TUNE[k % 16] == 3 else 0), t + s, 0.19)
        put(mus, noise(0.03, 6000, 12000, lambda x: np.exp(-x * 5)), t + s, 0.06)
    t += bt; k += 1
def boing(t, f=300, g=0.16, up=1.5, sec=0.38):      # a spring jumps
    x = np.arange(int(sec * SR)) / SR; fr = f * (1 + (up - 1) * x / sec) * (1 + 0.10 * np.sin(2 * np.pi * 17 * x) * np.exp(-x * 5)); p = 2 * np.pi * np.cumsum(fr) / SR
    put(fx, st((np.sin(p) + 0.4 * np.sin(2 * p) + 0.2 * np.sin(3.02 * p)) * np.exp(-x * 8) * np.minimum(1, x / 0.004)), max(0, t), g)
def shing(t, d=0.4, g=0.10):      # coils sliding over each other
    n = noise(d, 2500, 9000, lambda x: np.sin(np.pi * x) * (0.5 + 0.5 * np.sign(np.sin(2 * np.pi * 26 * d * x)))); put(fx, n, max(0, t), g)
def pop(t, g=0.12): put(fx, chime(1760, 0.35), max(0, t), g * 0.6); put(fx, wh(2.31, 0.15), max(0, t), g * 1.3)
def cash(t, g=0.10): put(fx, chime(2637, 0.7), t, g); put(fx, chime(3520, 0.6), t + 0.05, g * 0.8); put(fx, wh(2.31, 0.2), t, g * 1.6)
def horn(t, f, sec, g):      # sad little slide down
    x = np.arange(int(sec * SR)) / SR; fr = f * 2 ** (-x / sec * 0.6); p = 2 * np.pi * np.cumsum(fr) / SR; put(fx, st(sum(np.sin(p * h) / h for h in range(1, 6)) * np.abs(np.sin(np.pi * np.minimum(1, x / sec))) ** 0.6), t, g)
def steps3(t0, k3):      # the spring walks down three steps
    for i in range(3): shing(t0 + i * k3, k3 * 0.8, 0.11); thump(t0 + (i + 1) * k3 - 0.04, 0.34); boing(t0 + (i + 1) * k3 - 0.02, 300 - 40 * i, 0.10)
for i in range(4): thump(0.05 + i * 0.17, 0.2)
for i in range(4): boing(tSix - 0.35 + i * 0.10, 380 + 60 * i, 0.08, sec=0.2)
thump(tToy - 0.35, 0.3); horn(tFail - 0.05, 330, 0.7, 0.05)
for q in np.arange(B[1] + 0.05, tFall - 0.2, 0.07): put(fx, TK, float(q), 0.14)
steps3(tFall - 0.15, max(0.5, tWalk + 0.5 - tFall) / 3)
put(fx, noise(0.35, 1500, 9000, lambda x: np.abs(np.sin(np.pi * x))), tDic - 0.35, 0.18); put(fx, noise(0.25, 1500, 9000, lambda x: np.abs(np.sin(np.pi * x))), tDic + 0.15, 0.14)
boing(tSl - 0.25, 260, 0.20, 2.2, 0.6); put(fx, chime(1568, 0.9), tSl - 0.2, 0.09)
t = t400 + 0.1
while t < tDol + 0.2: pop(t, 0.07); t += 0.13
cash(tDol - 0.05); coins(tDol, tDol + 0.5, 0.05)
shing(t60, 0.5, 0.07); horn(tCr - 0.45, 520, 0.8, 0.07); thump(tCr + 0.1, 0.6)
put(fx, noise(max(0.8, B[5] - tRic + 0.3), 80, 420, lambda x: np.abs(np.sin(np.pi * np.minimum(1, x * 1.1))) ** 0.7), tRic - 0.35, 0.24)
thump(tQuit - 0.45, 0.4); put(fx, wh(2.31, 0.3), tSong - 0.45, 0.35)
for i, m in enumerate((79, 76, 79, 84, 79, 76, 72)): put(fx, toy(m), tSong - 0.3 + i * 0.15, 0.10)
for i in range(4): boing(tOver - 0.1 + i * 0.28, 320, 0.08, sec=0.24)
for i in range(int((B[7] - B[6]) / 0.42)): thump(B[6] + i * 0.42, 0.14); boing(B[6] + i * 0.42 + 0.1, 300 + 30 * (i % 3), 0.05, sec=0.2)
cash(tBack - 0.15, 0.07); put(fx, chime(1320, 1.0), tForty, 0.06)
put(fx, noise(0.3, 900, 6000, lambda x: np.abs(np.sin(np.pi * x))), tLow - 0.4, 0.14); cash(tLow - 0.05, 0.08)
for i in range(3): boing(tMore - 0.1 + i * 0.13, 360 + 70 * i, 0.09, sec=0.22)
for i in range(9): pop(B[8] - 0.05 + i * 0.085, 0.07); shing(B[8] + i * 0.085, 0.12, 0.05)
steps3(tFell - 0.55, 1.7 / 3); put(fx, chime(1568, 0.8), min(END - 0.6, tFell + 1.1), 0.08)
for a in B[1:]: put(fx, sweep(0.35), a - 0.18, 0.12)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
mus *= 0.78; fx *= 0.85
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/slinky/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.24,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.38,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
