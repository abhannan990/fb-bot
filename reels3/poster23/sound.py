"""Sound for Rich or Broke reel 23 (Germany 1923, 1920s poster) -> reels3/poster23/audio/mix.wav  (25 Dec 2026)
python3 reels3/poster23/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/weimar/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/weimar/v31/timeline.json')))['lines']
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
tMon, tSav, tPri, tBre, tSix, tTwo, tDay, tRan, tTow, tFou, tZer, tPap = T(0, 'money'), T(0, 'saving'), T(1, 'printing'), T(2, 'bread'), T(2, 'sixty'), T(3, 'two'), T(4, 'day'), T(4, 'ran'), T(5, 'towers'), T(6, 'four'), T(7, 'zeros'), T(7, 'paper')
def string(f, sec=1.6, damp=0.996, bright=0.5):
    """a plucked steel string (Karplus-Strong), made here: no licence needed"""
    n = int(sec * SR); P = int(SR / f - 0.5); x = np.zeros(n); x[:P] = rng.uniform(-1, 1, P); x = lfilter([bright, 1 - bright], [1], x)
    den = np.zeros(P + 2); den[0] = 1; den[P] = -damp / 2; den[P + 1] = -damp / 2; y = lfilter([1], den, x); y *= np.minimum(1, (n - np.arange(n)) / (0.1 * SR)); y = (y / (np.abs(y).max() or 1)).astype(np.float32); return np.stack([y, y], 1)
MID = lambda m: 440 * 2 ** ((m - 69) / 12)
CACHE = {}
def pluck(buf, m, t, g, sec=1.4, damp=0.996):
    if (m, sec, damp) not in CACHE: CACHE[(m, sec, damp)] = string(MID(m), sec, damp)
    put(buf, CACHE[(m, sec, damp)], t, g)
# music made here: a small 1920s street band, plucked banjo chops, low brass notes, brush drum, minor key, it speeds up as prices do
def brass(m, sec=0.32):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = sum(np.sin(2 * np.pi * f * k * x) / k * np.exp(-0.25 * k) for k in range(1, 9)); w = w * np.minimum(1, x / 0.02) * np.minimum(1, (sec - x) / 0.06); w = (w / np.abs(w).max()).astype(np.float32); return np.stack([w, w], 1)
BC = {}
def horn(m, t, g):
    if m not in BC: BC[m] = brass(m)
    put(mus, BC[m], t, g)
CH = [(45, [57, 60, 64]), (40, [56, 59, 62]), (38, [57, 62, 65]), (40, [56, 59, 64])]; MEL = [69, 72, 76, 74, 71, 68, 71, 74, 74, 77, 81, 77, 76, 74, 71, 68]; t, k = 0.0, 0
while t < END - 1.0:
    slow = t >= tPap - 0.6; bt = 60 / (112 + 46 * np.clip(t / B[7], 0, 1)) if not slow else 60 / 84; root, ch = CH[(k // 4) % 4]
    if not (tPap - 0.55 < t < tPap - 0.05):
        if k % 2 == 0: horn(root - (5 if k % 4 else 0), t, 0.30 if not slow else 0.18); put(mus, noise(0.12, 50, 200, lambda x: np.exp(-x * 7)), t, 0.28)
        else:
            for m in ch: pluck(mus, m, t, 0.17, 0.35, 0.972)
            put(mus, noise(0.07, 2500, 9000, lambda x: np.exp(-x * 5)), t, 0.07)
        pluck(mus, MEL[k % 16], t + bt / 2, 0.13, 0.5, 0.982)
    t += bt; k += 1
for m in (33, 45, 57, 60, 64): pluck(mus, m, END - 0.95, 0.3, 1.0)
paper = lambda s=0.3: noise(s, 1800, 9000, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 50)))
def firel(t0, t1, g=0.12): n = int((t1 - t0) * SR); a = np.tile(fire, (n // len(fire) + 2, 1))[:n]; put(fx, a, t0, g, fade=0.2)
def slapw(t, g=0.36): thump(t, g); put(fx, paper(0.16), t, g * 0.4)   # a poster line is slapped on the wall
firel(0, B[1], 0.20)
for q in np.arange(0.1, B[1], 0.45): put(fx, paper(), float(q), 0.12)
put(fx, wh(3.4, 0.3), 0, 0.3)
for q in np.arange(B[1], B[2] - 0.1, 0.21): put(fx, wh(2.31, 0.12), float(q), 0.16); put(fx, slam, float(q) + 0.1, 0.05, length=0.16); put(fx, paper(0.12), float(q) + 0.05, 0.10)   # the press
thump(B[2] + 0.1, 0.3); ticks(tBre - 0.2, tSix + 0.1, 0.16); put(fx, chime(1320, 0.8), tSix + 0.12, 0.16)
for i in range(4): slapw(B[3] + i * (tTwo + 0.35 - B[3]) / 4 + 0.05, 0.5)
for q in np.arange(B[4], tRan - 0.3, 0.25): put(fx, TK, float(q), 0.22)
for q in np.arange(tRan - 0.2, B[5] - 0.1, 0.145): put(fx, wh(3.4, 0.14), float(q), 0.16)
put(fx, noise(B[5] - tRan, 300, 1800, lambda x: 0.4 + 0.6 * x), tRan, 0.06)
for i in range(13): put(fx, paper(0.10), B[5] + i * (tTow + 0.7 - B[5]) / 13, 0.18); put(fx, wh(2.31, 0.08), B[5] + i * (tTow + 0.7 - B[5]) / 13, 0.10)
put(fx, chime(2300, 0.9), B[6] + 0.08, 0.16)
for i in range(22): put(fx, wh(2.31, 0.07), B[6] + 0.2 + i * max(0.02, (tFou + 0.3 - B[6]) / 22), 0.10)
for i in range(6): put(fx, noise(0.09, 3000, 11000, lambda x: np.exp(-x * 4)), tZer - 0.5 + i * 0.16, 0.24); put(fx, chime(3400, 0.1), tZer - 0.46 + i * 0.16, 0.06)
for i in range(12): put(fx, wh(3.4, 0.12), tZer + 0.25 + i * 0.06, 0.09)
put(fx, noise(max(1, END - tPap + 0.5), 900, 5200, lambda x: 0.4 + 0.4 * np.sin(x * 34) ** 2), tPap - 0.5, 0.07)
for t0 in (0.05, tSav - 0.5, B[1], tPri - 0.35, B[2], tSix - 0.3, B[3], tTwo - 0.25, B[4], tRan - 0.25, B[5], B[6], tFou - 0.25, B[7], tZer - 0.3, tPap - 0.55): slapw(max(0, t0) + 0.2, 0.24); slapw(max(0, t0) + 0.3, 0.2)
for q in B[1:]: put(fx, sweep(0.35), q - 0.05, 0.16)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/weimar/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
