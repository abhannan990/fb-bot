"""Sound for Rich or Broke reel 19 (Hunt, one wire) -> reels3/onewire/audio/mix.wav  (24 Dec 2026)
python3 reels3/onewire/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/hunt/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/hunt/v31/timeline.json')))['lines']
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
tPiece, tInv, tFour, tOth, tBuilt, tWom, tNever, tMil, tFif, tDied, tPin, tHouse = T(0, 'piece'), T(1, 'invented'), T(2, 'four'), T(2, 'others'), T(3, 'built'), T(4, 'women'), T(4, 'never'), T(5, 'millionaire'), T(6, 'fifty'), T(6, 'died'), T(7, 'pin'), T(7, 'house')
def string(f, sec=1.6, damp=0.996, bright=0.5):
    """a plucked steel string (Karplus-Strong), made here: no licence needed"""
    n = int(sec * SR); P = int(SR / f - 0.5); x = np.zeros(n); x[:P] = rng.uniform(-1, 1, P); x = lfilter([bright, 1 - bright], [1], x)
    den = np.zeros(P + 2); den[0] = 1; den[P] = -damp / 2; den[P + 1] = -damp / 2; y = lfilter([1], den, x); y *= np.minimum(1, (n - np.arange(n)) / (0.1 * SR)); y = (y / (np.abs(y).max() or 1)).astype(np.float32); return np.stack([y, y], 1)
MID = lambda m: 440 * 2 ** ((m - 69) / 12)
CACHE = {}
def pluck(buf, m, t, g, sec=1.4, damp=0.996):
    if (m, sec, damp) not in CACHE: CACHE[(m, sec, damp)] = string(MID(m), sec, damp)
    put(buf, CACHE[(m, sec, damp)], t, g)
# music: a light plucked-wire tune, 104 bpm, two bars per chord; stops dead when he dies, comes back quiet for the end
BEAT = 60 / 104; CH = [(48, [60, 64, 67, 72]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72]), (43, [59, 62, 67, 71])]; PAT = [0, 2, 1, 3, 2, 1, 3, 2]
t, k = 0.0, 0
while t < END - 0.9:
    if not (tDied - 0.1 < t < B[7]):
        bar = k // 8; root, ch = CH[bar % 4]; soft = 0.62 if t >= B[7] or t < tPiece else 1.0
        pluck(mus, ch[PAT[k % 8]], t, 0.30 * soft, 0.9, 0.990)
        if k % 4 == 0: pluck(mus, root - (5 if k % 8 else 0), t, 0.46 * soft, 1.1, 0.994)
        if k % 8 == 6 and bar % 2: pluck(mus, ch[3] + 12, t, 0.18 * soft, 0.8, 0.988)
    t += BEAT / 2; k += 1
for m in (48, 60, 64, 67, 72): pluck(mus, m, END - 0.85, 0.3, 0.9)
# the wire: a springy twang on each bend, a stretch sound while it moves, a clean "tink" when the picture lands
def stretch(sec, f0, f1):
    n = int(sec * SR); x = np.arange(n) / SR; f = np.linspace(f0, f1, n) * (1 + 0.05 * np.sin(2 * np.pi * 23 * x)); ph = 2 * np.pi * np.cumsum(f) / SR
    w = (np.sin(ph) + 0.4 * np.sin(2.76 * ph)) * np.sin(np.pi * np.linspace(0, 1, n)) ** 0.8; w = (w / np.abs(w).max()).astype(np.float32); return np.stack([w, w], 1)
def bend(t, d, up=True, g=0.10): put(fx, stretch(d, 240 if up else 620, 620 if up else 240), t, g); put(fx, noise(d, 1500, 7000, lambda x: np.sin(np.pi * x)), t, g * 0.5); put(fx, chime(1900, 0.5), t + d - 0.03, g * 1.1); pluck(fx, 40 if up else 36, t + d - 0.03, g * 2.2, 0.8, 0.985)
bend(tPiece - 0.75, 0.75, False); bend(B[1] + 0.05, 0.55); bend(tInv - 0.55, 0.8); put(fx, wh(2.31, 0.2), tInv + 0.25, 0.34)     # the pin snaps shut
bend(tFour - 0.5, 0.75); coins(tFour, tFour + 0.4, 0.07); bend(tOth - 0.25, 0.7); bend(B[3] + 0.02, 0.8, False)
for q in range(5): put(fx, TK, B[3] + 0.85 + q * 0.25, 0.2)   # clock
coins(tOth + 0.3, tOth + 1.0, 0.05)
bend(tBuilt - 1.0, 1.0)
for q in range(14): put(fx, wh(2.31, 0.08), tBuilt + 0.05 + q * 0.085, 0.10); put(fx, TK, tBuilt + 0.09 + q * 0.085, 0.10)               # sewing machine runs
bend(tWom - 0.7, 0.9); bend(tNever - 0.35, 0.6, False); thump(tNever + 0.05, 0.42)
bend(B[5] + 0.05, 0.9); coins(tMil, tMil + 0.6, 0.07); bend(B[6] + 0.02, 0.6, False); bend(tFif - 0.7, 0.85); coins(tFif, tFif + 0.5, 0.07)
put(fx, chime(880, 0.18), tDied - 0.32, 0.14); put(fx, chime(147, 3.0), tDied, 0.24); thump(tDied, 0.4)
bend(B[7] + 0.1, 0.8); bend(tHouse - 0.75, 0.75); bend(END - 1.75, 0.8); put(fx, wh(2.31, 0.2), END - 0.95, 0.34)
bend(0.0, 0.88, True, 0.13); put(fx, wh(3.4, 0.3), 0.0, 0.4); pluck(fx, 40, 0.0, 0.4, 1.2, 0.99)   # first frame: the wire is hit
for q in B[1:]: put(fx, sweep(0.45), q - 0.08, 0.10)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/hunt/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
