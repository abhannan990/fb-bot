"""Sound for Rich or Broke reel 27 (Lizzie Magie, 3D board game) -> reels3/board/audio/mix.wav  (25 Dec 2026)
python3 reels3/board/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/magie/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/magie/v31/timeline.json')))['lines']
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
WTT = {}
for ln in TLD:
    for w in ln['words']: WTT.setdefault(w['w'].lower().strip('.,!?') + '@' + ln['id'], w['s'])
def W(w, i, f): return WTT.get(f'{w}@l{i + 1}', B[i] + DU[i] * f)
# times: the same as in src/shots.js
HK = W('got', 0, .56) - .3; BL, RT = W('bought', 1, .6) - .35, W('charged', 1, .8) - .2; ON, EV = W('one', 2, .45) - .25, W('everyone', 2, .72) - .2; TH = W('copied', 3, .6) - .3; SD, BC = W('said', 4, .45) - .3, W('became', 4, .72) - .25; FV = W('five', 5, .6) - .35; TN = W('then', 6, .6) - .2
# music made here: a small 1900s parlour rag in A minor (plucked strings + music box), no licence needed; the tune thins out for Lizzie
def box(m, sec=0.7):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = (np.sin(2 * np.pi * f * x) * np.exp(-x * 6) + 0.35 * np.sin(2 * np.pi * f * 3.9 * x) * np.exp(-x * 14)) * np.minimum(1, x / 0.003); w = w.astype(np.float32); return np.stack([w, w * 0.9], 1)
CH = [[57, 60, 64], [57, 60, 64], [56, 59, 64], [57, 60, 64], [62, 65, 69], [57, 60, 64], [56, 59, 62], [57, 60, 64]]; BS = [(45, 40), (45, 48), (40, 47), (45, 40), (38, 45), (45, 40), (40, 44), (45, 45)]
MEL = [76, None, 81, 80, 81, None, 76, None, 74, 76, 74, 72, 71, None, None, None, 77, None, 81, 77, 76, None, 72, None, 71, 72, 74, 71, 69, None, None, None]; bt = 60 / 132; t, k = 0.0, 0
while t < END - 0.7:
    c = (k // 4) % 8; q = k % 4; thin = B[5] <= t < B[6] or t >= TN
    if q in (0, 2): pluck(mus, BS[c][q // 2], t, 0.34, 0.7, 0.992)
    elif not thin:
        for j, m in enumerate(CH[c]): pluck(mus, m, t + j * 0.008, 0.13, 0.35, 0.98)
    for h in (0, 1):
        m = MEL[(k * 2 + h) % 32] if not thin or h == 0 else None
        if m: put(mus, box(m), t + h * bt * 0.5, 0.15)
    t += bt; k += 1
for m in (45, 57, 60, 64, 69): pluck(mus, m, END - 0.65, 0.26, 0.9)
# the game: wooden pieces, coins, paper
def wood_(t, g=0.4): put(fx, wh(2.31, 0.18), t, g); put(fx, noise(0.09, 90, 700, lambda x: np.exp(-x * 8)), t, g * 0.5)
def pop(t, f=520, g=0.13):
    x = np.arange(int(0.09 * SR)) / SR; w = (np.sin(2 * np.pi * (f * x + 2600 * x * x)) * np.exp(-x * 34)).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
paper = lambda s=0.3: noise(s, 1800, 9000, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 50)))
def tiles(t, n=8, g=0.10):
    for i in range(n): put(fx, wh(3.4 if i % 2 else 2.31, 0.05), t + i * 0.022, g)
wood_(0.30, 0.8); put(fx, noise(0.22, 60, 300, lambda x: np.exp(-x * 7)), 0.30, 0.5); tiles(HK); put(fx, paper(1.0), HK - 0.15, 0.22); put(fx, paper(0.2), HK + 0.8, 0.3)
tiles(B[1], 4)
for i in range(3): wood_(B[1] + 0.15 + 0.42 * (i + 1), 0.36)
wood_(RT - 0.02, 0.4)
tiles(BL)
for i in range(4): pop(BL + i * 0.18, 480 + 70 * i, 0.2); wood_(BL + i * 0.18 + 0.12, 0.26)
tiles(RT)
for i in range(5): put(fx, chime(2400 + 300 * (i % 3), 0.35), RT + 0.45 + i * 0.13, 0.12)
tiles(B[2], 8, 0.14); put(fx, chime(311, 1.2), B[2] + 0.05, 0.12); tiles(ON); coins(ON - 0.05, ON + 1.3, 0.09)
for i in range(14): pop(ON - 0.1 + i * 0.06, 480 + 30 * i, 0.07)
tiles(EV)
for i in range(4): wood_(EV + 0.34 + i * 0.16, 0.7); wood_(EV + 0.44 + i * 0.16, 0.25)
t = B[3]; tiles(B[3])
while t < B[4] - 0.3: put(fx, paper(0.25), t, 0.16); put(fx, wh(3.4, 0.1), t + 0.18, 0.16); t += 0.17
ticks(B[3] + 0.1, TH - 0.2, 0.10); tiles(TH, 10)
tiles(B[4], 4); put(fx, sweep(0.7), B[4] + 0.1, 0.22); thump(B[4] + SD * 0 + (SD - B[4]) * 0.55, 0.5); thump(SD + 0.08, 0.8); tiles(SD, 10, 0.14); wood_(SD + 0.5, 0.8)
tiles(BC); coins(BC, BC + 1.5, 0.12)
tiles(B[5]); wood_(B[5] + 0.33, 0.4); put(fx, paper(0.7), FV - 0.65, 0.28); put(fx, paper(0.6), FV - 0.05, 0.26); tiles(FV, 4, 0.14); put(fx, wh(3.4, 0.2), FV + 0.6, 0.4)
tiles(B[6])
for i in range(24): wood_(B[6] + 0.2 + i * (TN - B[6] - 0.5) / 24, 0.22)
put(fx, sweep(0.5), TN - 0.15, 0.2); wood_(TN + 0.5, 0.7); tiles(TN, 12, 0.13)
for q in B[1:]: put(fx, sweep(0.35), q - 0.05, 0.12)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/magie/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
