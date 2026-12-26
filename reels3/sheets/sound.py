"""Sound for Rich or Broke reel 32 (Madam C. J. Walker, sheets) -> reels3/sheets/audio/mix.wav  (26 Dec 2026)
python3 reels3/sheets/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/walker/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/walker/v31/timeline.json')))['lines']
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
t150, tMan, tOrp, tWid, tGirl = W(0, 'dollar'), W(0, 'mansion'), W(1, 'orphan'), W(1, 'widow'), W(1, 'little')
tHair, tFall, tCream, tAno, tDen, tOwn, tSt, tQ = W(2, 'hair'), W(2, 'fall'), W(3, 'cream'), W(3, 'another'), W(4, 'denver'), W(4, 'own'), W(4, 'started'), W(4, 'twenty-five')
tName, tMad, tAl, t40, tHalf, tQ2 = W(5, 'name'), W(5, 'madam'), W(6, 'alone'), W(6, 'forty'), W(7, 'half'), W(8, 'dollar')
# music made here: porch strings in G with a walking bass; slow and minor for the hard years, claps and full tune once she has her own tin
def organ(m, sec):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = sum(a * np.sin(2 * np.pi * f * k * x + 0.15 * np.sin(2 * np.pi * 5.6 * x)) for k, a in [(1, 1), (2, .5), (3, .3), (4, .16)]); w *= np.minimum(1, x / 0.08) * np.minimum(1, (sec - x) / 0.15); w = (w / np.abs(w).max()).astype(np.float32); return np.stack([w, w * 0.93], 1)
def clap(t, g=0.2):
    for o in (0, 0.011, 0.021): put(mus, noise(0.09, 900, 5200, lambda x: np.exp(-x * 9)), t + o, g)
MAJ = [[43, 59, 62, 67, 71], [48, 60, 64, 67, 72], [43, 59, 62, 67, 71], [50, 57, 62, 66, 72]]; MIN = [[40, 55, 59, 64, 67], [45, 57, 60, 64, 69], [40, 55, 59, 64, 67], [47, 57, 59, 63, 66]]
TUNE = [74, None, 76, 79, None, 76, 74, None, 76, None, 79, 81, None, 79, 76, 74]; SAD = [71, None, None, None, 67, None, None, None, 69, None, None, 67, 64, None, None, None]
bt = 60 / 116 / 2; k, t = 0, 0.0
while t < END - 0.12:
    sad = B[1] - 0.05 <= t < B[3] - 0.05; big = t >= tMad - 0.1; c = (MIN if sad else MAJ)[(k // 8) % 4]; stop = tMad - 0.55 < t < tMad - 0.12
    if not stop:
        if sad:
            if k % 2 == 0: pluck(mus, c[1 + (k // 2) % 4], t, 0.24, 1.8, 0.997)
            if k % 8 == 0: put(mus, organ(c[0] + 12, bt * 8), t, 0.10); pluck(mus, c[0], t, 0.34, 1.6)
            m = SAD[k % 16]
        else:
            if k % 4 == 0: pluck(mus, c[0], t, 0.42, 0.7, 0.99)
            if k % 4 == 2: pluck(mus, c[0] + (7 if (k // 4) % 2 else 12), t, 0.32, 0.6, 0.99); [pluck(mus, q, t, 0.13, 0.5, 0.985) for q in c[1:4]]
            if k % 2 == 1: pluck(mus, c[1 + (k // 2) % 4], t, 0.18, 0.8, 0.992)
            if big and k % 4 == 2: clap(t)
            if big and k % 8 == 0: put(mus, organ(c[1], bt * 8), t, 0.07); put(mus, organ(c[3], bt * 8), t, 0.05)
            m = TUNE[k % 16]
        if m: pluck(mus, m, t, 0.26, 1.3, 0.995)
    t += bt; k += 1
def gust(t, g=0.34): put(fx, noise(0.55, 180, 2400, lambda x: np.abs(np.sin(np.pi * x)) ** 1.4), max(0, t - 0.28), g * 0.8); [put(fx, noise(0.07, 90, 1500, lambda x: np.exp(-x * 5)), max(0, t - 0.10 + i * 0.085), g * (1 - 0.2 * i)) for i in range(4)]     # wind, then the sheet cracking
def stamp(t, g=0.3): put(fx, noise(0.12, 60, 700, lambda x: np.exp(-x * 7)), max(0, t), g); put(fx, wh(3.4, 0.12), max(0, t), g * 0.5)     # carved block pressed on cloth
def slosh(t, g=0.12): put(fx, noise(0.16, 500, 3600, lambda x: np.sin(np.pi * x) * (0.7 + 0.3 * np.sin(x * 60))), t, g)
put(fx, noise(END + 0.4, 200, 1100, lambda x: 0.6 + 0.4 * np.sin(x * 40)), 0, 0.03)     # soft wind all through
for b0 in B[1:]: gust(b0)
gust(0.25, 0.3); gust(END - 0.1)
for q in np.arange(0.05, tMan - 0.35, 0.242): slosh(float(q), 0.13)
for i, f in enumerate((784, 988, 1175, 1568)): put(fx, chime(f, 1.0), tMan - 0.25 + i * 0.07, 0.10)
for q in np.arange(B[2] + 0.1, tHair - 0.4, 0.242): slosh(float(q), 0.12)
for i in range(6): put(fx, noise(0.09, 100, 900, lambda x: np.exp(-x * 6)), B[2] + 0.12 + i * 0.17, 0.14)      # another bundle lands
for i in range(4): put(fx, noise(0.2, 2600, 8000, lambda x: np.sin(np.pi * x) * (0.5 + 0.5 * np.sign(np.sin(x * 90)))), tHair + i * 0.45, 0.07)      # comb
for i in range(3): put(fx, wh(2.31, 0.15), B[3] + 0.12 + i * 0.15, 0.24)      # knock
put(fx, chime(1568, 0.7), tCream, 0.09)
for i in range(int((tOwn - 0.4 - B[4]) / 0.15)): put(fx, noise(0.11, 200, 2600, lambda x: np.exp(-x * 4)), B[4] + 0.1 + i * 0.15, 0.15 if i % 4 == 0 else 0.08)     # steam engine
x0 = np.arange(int(0.7 * SR)) / SR; wv = sum(np.sin(2 * np.pi * f * x0) for f in (466, 554, 698)) * np.sin(np.pi * x0 / 0.7) ** 0.5; wv = (wv / np.abs(wv).max()).astype(np.float32); put(fx, np.stack([wv, wv], 1), B[4] + 0.1, 0.05)      # whistle
for q in np.arange(tOwn - 0.1, B[5] - 0.3, 0.09): put(fx, noise(0.05, 250, 900, lambda x: np.sin(np.pi * x)), float(q), 0.05)       # bubbling pot
for a in (tSt - 0.2, tQ - 0.3, tQ2 - 0.25, tQ2 + 0.2): put(fx, chime(2500, 0.6), a, 0.12); put(fx, chime(3100, 0.4), a + 0.08, 0.07)
put(fx, noise(0.35, 40, 260, lambda x: np.exp(-x * 5)), tMad - 0.12, 0.8); put(fx, wh(3.4, 0.3), tMad - 0.12, 0.6)
for i, f in enumerate((1175, 1568, 1976)): put(fx, chime(f, 1.0), tMad + 0.05 + i * 0.06, 0.09)
for i in range(16): put(fx, noise(0.06, 150, 1200, lambda x: np.exp(-x * 6)), tAl - 0.25 + i * 0.06, 0.10)
ticks(t40 - 0.2, t40 + 0.55, 0.08); ticks(tHalf - 0.25, tHalf + 0.6, 0.08); coins(tHalf, tHalf + 0.9, 0.05)
put(fx, noise(1.2, 60, 420, lambda x: np.minimum(1, x * 6) * (1 - x) * (0.6 + 0.4 * np.sin(x * 130))), B[7], 0.14)     # motor car
for a in (t150 - 0.2, tMan - 0.28, B[1] + 0.12, tWid - 0.15, tGirl - 0.3, B[2] + 0.1, tHair - 0.2, B[3] + 0.12, tAno - 0.35, B[4] + 0.12, tOwn - 0.2, tSt - 0.25, tQ - 0.42, tName - 0.25, tAl - 0.45, t40 - 0.2, t40 + 0.3, B[7] + 0.1, tHalf - 0.25, tHalf + 0.45, B[8] + 0.06, tQ2 - 0.1): stamp(a)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/walker/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
