"""Sound for Rich or Broke reel 24 (paperclip for a house, sticker album) -> reels3/swap/audio/mix.wav  (25 Dec 2026)
python3 reels3/swap/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/clipswap/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/clipswap/v31/timeline.json')))['lines']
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
# times: the same as TS in src/main.js
def W(i, w, f=0): v = T(i, w); return v
lerp = lambda a, b, k: a + (b - a) * k
t6, t8, t11 = W(3, 'snowmobile'), W(3, 'truck'), W(3, 'star'); t12, tBad, tAct, tGl, t13 = W(4, 'globe'), W(4, 'terrible'), W(5, 'actor'), W(5, 'snow'), W(5, 'part')
tTown, t14, tSw = W(6, 'town'), W(6, 'house'), W(7, 'trades'); tH, tClip, tAsk = W(0, 'house'), W(1, 'paperclip'), W(1, 'swap')
TS = [W(2, 'pen'), W(2, 'doorknob'), W(2, 'stove'), W(2, 'generator'), B[3], t6, t6 + 0.55, t8, lerp(t8, t11, 0.40), lerp(t8, t11, 0.70), t11, t12, t13, t14]
# music made here: a sunny ukulele shuffle with whistle and hand claps; the key climbs one step at each big swap, and it stops for "terrible deal"
def whistle(m, sec):
    x = np.arange(int(sec * SR)) / SR; f = MID(m) * (1 + 0.006 * np.sin(2 * np.pi * 5.5 * x) * np.minimum(1, x / 0.15)); w = np.sin(2 * np.pi * np.cumsum(f) / SR) + 0.08 * rng.standard_normal(len(x)) * 0.3
    w = (w * np.minimum(1, x / 0.03) * np.minimum(1, (sec - x) / 0.06)).astype(np.float32); return np.stack([w, w], 1)
CH = [[60, 64, 67, 72], [57, 60, 64, 69], [65, 69, 72, 77], [67, 71, 74, 79]]; BASS = [48, 45, 41, 43]; MEL = [76, 79, 84, None, 81, 79, 76, None, 77, 81, 84, 81, 79, None, 83, None]; bt = 60 / 126; t, k = 0.0, 0
while t < END - 1.0:
    up = 0 if t < B[3] else 2 if t < B[5] else 4 if t < B[7] else 5
    if not (tBad - 0.55 < t < B[5] - 0.05):
        c = (k // 4) % 4
        for n, dt, g in ((0, 0, 0.20), (1, bt * 0.62, 0.13)):      # down, up strum (shuffle)
            for j, m in enumerate(CH[c] if n == 0 else CH[c][::-1]): pluck(mus, m + up, t + dt + j * 0.012, g, 0.45, 0.985)
        if k % 2 == 0: pluck(mus, BASS[c] + up, t, 0.34, 0.6, 0.99); put(mus, noise(0.1, 45, 160, lambda x: np.exp(-x * 7)), t, 0.30)
        else: put(mus, noise(0.06, 1100, 6000, lambda x: np.exp(-x * 6)), t, 0.13)
        if (k // 8) % 2 == 1 or t > B[7]:
            m = MEL[k % 16]
            if m: put(mus, whistle(m + up, bt * 0.85), t, 0.11)
    t += bt; k += 1
for m in (53, 65, 69, 72, 77): pluck(mus, m, END - 0.9, 0.3, 0.9)
paper = lambda s=0.3: noise(s, 1800, 9000, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 50)))
def slapw(t, g=0.42): thump(t, g); put(fx, paper(0.16), max(0, t - 0.1), g * 0.45); put(fx, wh(2.31, 0.12), t, g * 0.4)     # a sticker is pressed on the page
def pop(t, f=620, g=0.16):
    x = np.arange(int(0.09 * SR)) / SR; w = (np.sin(2 * np.pi * (f * x + 2600 * x * x)) * np.exp(-x * 34)).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
slapw(0.02, 0.4); slapw(tH + 0.05, 0.62); put(fx, chime(1568, 0.8), tH + 0.1, 0.12)
slapw(B[1] + 0.2, 0.4); put(fx, noise(0.6, 900, 3200, lambda x: 0.4 + 0.4 * np.sign(np.sin(x * 70))), B[1] + 0.35, 0.05); slapw(tClip); pop(tAsk - 0.7); put(fx, wh(2.31, 0.06), tAsk - 0.05, 0.4); put(fx, TK, tAsk - 0.05, 0.4)     # modem chatter, mouse click
for i, q in enumerate(TS): put(fx, sweep(0.4), max(0, q - 0.45), 0.17); slapw(q + 0.12, 0.62 if i in (11, 13) else 0.46); pop(q + 0.16, 520 + 45 * i)
for i in range(7): put(fx, chime(2100 + 260 * (i % 4), 0.5), t12 + 0.2 + i * 0.11, 0.05)     # snow globe glitter
put(fx, noise(0.5, 80, 500, lambda x: (1 - x)), tBad, 0.15); thump(tBad, 0.6)
slapw(B[5] + 0.27, 0.4)
for i in range(14): put(fx, chime(1900 + 1100 * rng.random(), 0.2), B[5] + 0.15 + i * 0.08, 0.045)
for d in range(5): slapw(B[6] + 0.2 + d * 0.1, 0.22)
thump(tTown - 0.2, 0.55); put(fx, chime(1318, 1.0), t14 + 0.2, 0.18); put(fx, chime(1976, 1.0), t14 + 0.32, 0.14)
put(fx, sweep(0.9), B[7], 0.24); slapw(tSw - 0.2, 0.4); put(fx, sweep(0.7), END - 0.85, 0.16)
for q in B[1:]: put(fx, sweep(0.35), q - 0.05, 0.14)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/clipswap/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
