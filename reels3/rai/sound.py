"""Sound for Rich or Broke reel 26 (Yap stone money, painted relief) -> reels3/rai/audio/mix.wav  (25 Dec 2026)
python3 reels3/rai/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/yap/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/yap/v31/timeline.json')))['lines']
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
tWork, tMon, tBig, tFour, tHome, tCan = W(0, 'still'), W(1, 'money'), W(1, 'biggest'), W(1, 'four'), W(2, 'home'), W(2, 'canoe')
tSank, tNob, tAgr, tDown, tOwn, tRich = W(3, 'sank'), W(3, 'nobody'), W(4, 'agreed'), W(4, 'down'), W(4, 'owner'), W(4, 'rich')
tRoad, tPaint, tSto, tPoor, tFix, tWash, tAg = W(5, 'roads'), W(5, 'painted'), W(5, 'stones'), W(6, 'poor'), W(6, 'fixed'), W(6, 'washed'), W(7, 'again')
# music made here: marimba, log drums and a shaker; a small brass and snare march when the Germans come; almost nothing when the island is poor
def st(w): w = (w / (np.abs(w).max() or 1)).astype(np.float32); return np.stack([w, w], 1)
def mar(m, sec=0.7):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st((np.sin(2 * np.pi * f * x) * np.exp(-x * 7) + 0.35 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x * 22) + 0.1 * np.sin(2 * np.pi * f * 9.2 * x) * np.exp(-x * 50)) * np.minimum(1, x / 0.002))
def log(f, sec=0.35):
    x = np.arange(int(sec * SR)) / SR; return st(np.sin(2 * np.pi * (f * x + 14 * (1 - np.exp(-x * 60)) / 60 * 4)) * np.exp(-x * 15) + 0.4 * np.sin(2 * np.pi * f * 2.42 * x) * np.exp(-x * 34))
def horn(m, sec=0.22):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st(sum(np.sin(2 * np.pi * f * k * x) / k * np.exp(-0.25 * k) for k in range(1, 9)) * np.minimum(1, x / 0.02) * np.minimum(1, (sec - x) / 0.05))
CC = {}
def play(kind, m, t, g, *a):
    if (kind, m, a) not in CC: CC[(kind, m, a)] = kind(m, *a)
    put(mus, CC[(kind, m, a)], t, g)
CH = [[57, 60, 64, 69], [53, 57, 60, 65], [55, 59, 62, 67], [57, 60, 64, 72]]; MEL = [76, None, 79, 81, None, 79, 76, 74, 72, None, 74, 76, None, 74, 72, 69]; bt = 60 / 116 / 2; k, t = 0, 0.0
while t < END - 0.2:
    storm = B[3] <= t < B[4]; ger = B[5] - 0.1 <= t < B[6] - 0.1; poor = B[6] - 0.1 <= t < tFix - 0.35; end = t > END - 1.1; c = CH[(k // 8) % 4]; up = 3 if t > B[7] - 0.1 else 0
    if storm:
        if k % 2 == 0: play(log, 62, t, 0.40)
        if k % 8 in (3, 6, 7): play(log, 88, t, 0.24)
        if k % 8 == 0: play(mar, 45, t, 0.34, 1.2)
    elif ger:
        if k % 4 == 0: play(horn, [45, 40][(k // 4) % 2], t, 0.30)
        if k % 4 == 2:
            for m in (57, 60, 64): play(horn, m, t, 0.10, 0.14)
        put(mus, noise(0.05, 1200, 8000, lambda x: np.exp(-x * 6)), t, 0.16 if k % 4 in (0, 2) else 0.07)
        if k % 8 in (0, 3, 4, 6): play(horn, [69, 72, 76, 74][(k // 2) % 4], t, 0.13)
    elif poor:
        if k % 8 == 0: play(mar, 57, t, 0.30, 1.4); play(mar, 60, t + 0.02, 0.2, 1.4)
        if k % 8 == 4: play(mar, 56, t, 0.24, 1.4)
    elif not end:
        play(mar, c[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + up, t, 0.20)
        if k % 8 == 0: play(mar, c[0] - 12 + up, t, 0.34, 1.1)
        if k % 8 in (0, 3, 6): play(log, 74, t, 0.34)
        if k % 8 in (2, 5, 7): play(log, 112, t, 0.18)
        put(mus, noise(0.045, 4000, 11000, lambda x: np.exp(-x * 5)), t, 0.075 if k % 2 else 0.04)
        m = MEL[k % 16]
        if m and t > B[1] - 0.1: play(mar, m + up, t, 0.24)
    t += bt; k += 1
def bub(t, g=0.1, f=420):
    x = np.arange(int(0.10 * SR)) / SR; put(fx, st(np.sin(2 * np.pi * (f * x + 2600 * x * x)) * np.exp(-x * 26) * np.minimum(1, x / 0.004)), t, g)
def under(a, b, g=0.16): put(fx, noise(b - a, 40, 420, lambda x: 0.6 + 0.4 * np.sin(x * (b - a) * 1.7)), a, g, fade=0.25); [bub(float(q), 0.05 + 0.06 * rng.random(), 320 + 380 * rng.random()) for q in np.arange(a, b, 0.21)]
def surf(a, b, g): put(fx, noise(b - a, 250, 2600, lambda x: 0.45 + 0.35 * np.sin(x * (b - a) * 2.4)), a, g, fade=0.2)
def grind(t, d=0.3, g=0.2): put(fx, noise(d, 180, 1600, lambda x: np.abs(np.sin(np.pi * x)) ** 0.6 * (0.6 + 0.4 * np.sin(x * 70))), t, g)      # stone slides on stone
def plate(t): grind(max(0, t), 0.16, 0.2); thump(t + 0.12, 0.42)
under(0, B[1]); put(fx, chime(1568, 1.0), tWork, 0.12); put(fx, chime(2093, 1.0), tWork + 0.09, 0.09)
surf(B[1], tBig - 0.2, 0.05)
for i in range(3): thump(B[1] + 0.55 + i * 0.22, 0.34)
put(fx, noise(0.5, 200, 1800, lambda x: x), tFour - 0.5, 0.10); thump(tFour, 0.95); put(fx, noise(0.6, 30, 130, lambda x: np.exp(-x * 5)), tFour, 0.75); grind(tFour + 0.05, 0.5, 0.2)
for q in np.arange(B[2] + 0.1, tHome - 0.55, np.pi / 6): put(fx, wh(2.31, 0.12), float(q), 0.32); put(fx, chime(3100, 0.12), float(q), 0.06)
surf(tHome - 0.55, B[3], 0.10)
for q in np.arange(tHome - 0.4, B[3], 0.62): put(fx, noise(0.32, 500, 3800, lambda x: np.abs(np.sin(np.pi * x))), float(q), 0.12)
surf(B[3], tNob + 0.2, 0.17); put(fx, noise(1.8, 30, 210, lambda x: np.exp(-x * 2.4) * (0.7 + 0.3 * np.sin(x * 60))), B[3] + 0.1, 0.7); put(fx, noise(tNob - B[3], 2500, 9000, lambda x: np.ones_like(x)), B[3], 0.03)
put(fx, noise(0.7, 300, 5000, lambda x: np.exp(-x * 4)), tSank + 0.25, 0.30); under(tSank + 0.7, B[4], 0.2)
surf(B[4], B[5], 0.045); put(fx, chime(1318, 0.9), tDown, 0.09); 
for i, f in enumerate((1318, 1568, 1976)): put(fx, chime(f, 0.9), tOwn + 0.05 + i * 0.09, 0.10)
for a in (tPaint - 0.05, tPaint + (tSto - tPaint) * 0.45, tSto - 0.1): put(fx, noise(0.18, 700, 4200, lambda x: np.abs(np.sin(np.pi * x))), a, 0.26); put(fx, noise(0.18, 700, 4200, lambda x: np.abs(np.sin(np.pi * x))), a + 0.21, 0.26)
put(fx, noise(0.9, 40, 200, lambda x: np.exp(-x * 4)), B[6] + 0.1, 0.5)
for q in np.arange(tFix - 0.25, B[7] - 0.05, np.pi / 8 * 1.5): put(fx, noise(0.16, 500, 3600, lambda x: np.exp(-x * 4)), float(q), 0.16); put(fx, wh(3.4, 0.1), float(q) + 0.12, 0.14)
for i in range(4): put(fx, noise(0.13, 1500, 7000, lambda x: np.abs(np.sin(np.pi * x))), tWash - 0.05 + i * 0.14, 0.17)
for i, f in enumerate((1318, 1568, 1976, 2637)): put(fx, chime(f, 1.0), tAg - 0.4 + i * 0.09, 0.10)
put(fx, noise(0.8, 300, 4500, lambda x: np.exp(-x * 3.5)), END - 1.0, 0.24); under(END - 0.9, END + 0.3, 0.16)
for a in (B[1] + 0.05, tMon - 0.1, tBig - 0.2, B[2] + 0.05, B[2] + 0.5, tHome - 0.5, tCan - 0.3, B[3] + 0.05, tNob - 0.05, B[4] + 0.05, tOwn - 0.15, tRich - 0.2, B[5] + 0.05, tRoad - 0.5, tPaint - 0.3, tSto - 0.35, B[6] + 0.05, tFix - 0.25, tWash - 0.1, B[7] + 0.05, tAg - 0.45, tWork - 0.12): plate(a)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/yap/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
