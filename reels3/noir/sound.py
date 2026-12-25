"""Sound for Rich or Broke reel 28 (1933 double eagle, noir film) -> reels3/noir/audio/mix.wav  (25 Dec 2026)
python3 reels3/noir/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/eagle33/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/eagle33/v31/timeline.json')))['lines']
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
IL, SO = W('illegal', 0, .3) - .25, W('sold', 0, .6) - .3; NO, ME = W('none', 1, .45) - .3, W('melted', 1, .8) - .75; KG = W('one', 2, .5) - .2; VA = W('vanished', 3, .3) - .1; BU = W('buyers', 4, .62) - .25; BY, PL = W('buyer', 5, .5) - .3, W('plus', 5, .78) - .2; RM = W('make', 6, .5) - .2
# music made here: a slow crime-film jazz in D minor (walking bass, brushes, vibraphone), no licence needed; it stops dead when the coin vanishes
def vibe(m, sec=1.3):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); w = (np.sin(2 * np.pi * f * x) * (1 + 0.35 * np.sin(2 * np.pi * 5.2 * x)) * np.exp(-x * 3) + 0.2 * np.sin(2 * np.pi * f * 4 * x) * np.exp(-x * 11)) * np.minimum(1, x / 0.004); w = w.astype(np.float32); return np.stack([w, w * 0.9], 1)
WALK = [38, 41, 45, 48, 43, 46, 50, 46, 38, 40, 41, 42, 43, 45, 45, 37]; CHV = [[65, 69, 72], [65, 70, 74], [65, 69, 72], [64, 67, 73]]; MEL = [None, 81, None, 80, 81, None, 77, None, 74, None, None, None, 76, 77, None, 74, None, 81, None, 84, 82, None, 81, None, 77, None, None, None, 76, None, 73, None]; bt = 60 / 104; t, k = 0.0, 0
while t < END - 0.8:
    if not (VA - 0.05 <= t < B[4] - 0.05):
        pluck(mus, WALK[k % 16], t, 0.44, 0.7, 0.993); put(mus, noise(0.16 if k % 2 else 0.28, 2500, 9000, lambda x: np.abs(np.sin(np.pi * x)) ** 1.5), t, 0.10 if k % 2 else 0.055); put(mus, noise(0.05, 5000, 11000, lambda x: np.exp(-x * 6)), t + bt * 0.66, 0.05 if k % 2 else 0)
        if k % 4 == 1:
            for m in CHV[(k // 4) % 4]: put(mus, vibe(m, 0.9), t + bt * 0.66, 0.06)
        for h in (0, 1):
            m = MEL[(k * 2 + h) % 32]
            if m: put(mus, vibe(m), t + h * bt * 0.66, 0.13)
    t += bt; k += 1
for m in (38, 57, 65, 69, 76): put(mus, vibe(m, 1.2), END - 0.75, 0.10); 
pluck(mus, 38, END - 0.75, 0.4, 0.9)
# the film: coins, steel, furnace, steps, gavel
def wood_(t, g=0.4): put(fx, wh(2.31, 0.18), t, g); put(fx, noise(0.09, 90, 700, lambda x: np.exp(-x * 8)), t, g * 0.5)
paper = lambda s=0.3: noise(s, 1800, 9000, lambda x: np.sin(np.pi * x) * (0.6 + 0.4 * np.sin(x * 50)))
def strip(t, g=0.2): put(fx, paper(0.18), t, g); put(fx, wh(3.4, 0.06), t + 0.14, g)
def ring_(t, g=0.2, f=2350): put(fx, chime(f, 1.6), t, g); put(fx, chime(f * 1.51, 1.0), t, g * 0.35)
def spin_(t0, t1, g=0.10):   # a coin spinning on wood: quick rings that speed up
    t, q = t0, 0.10
    while t < t1: put(fx, chime(2300 + 200 * rng.random(), 0.16), t, g); t += q; q = max(0.035, q * 0.94)
spin_(0, IL + 0.05); strip(IL); put(fx, slam, IL + 0.13, 0.45, length=0.8, fade=0.4); ring_(IL + 0.14, 0.12, 1900); ticks(IL + 0.02, IL + 0.22, 0.2); strip(SO); ring_(SO + 0.15, 0.24); coins(SO + 0.2, SO + 0.9, 0.05)
strip(B[1]); coins(B[1], NO - 0.1, 0.10); put(fx, noise(max(0.4, NO - B[1]), 90, 500, lambda x: 0.5 + 0.5 * np.sin(x * 60)), B[1], 0.10); strip(NO); put(fx, slam, NO + 0.2, 0.6, length=1.4, fade=0.8)
strip(ME); fl_ = B[2] - ME; loop(fx, fire, ME, B[2], 0.30, 0.15); coins(ME + 0.1, B[2] - 0.2, 0.08); put(fx, noise(fl_, 1500, 9000, lambda x: 0.4 + 0.6 * x), ME, 0.08)
strip(B[2]); t = B[2] + 0.12
while t < KG - 0.1: wood_(t, 0.36); t += 0.449
strip(KG); ring_(KG + 0.4, 0.26, 2100); put(fx, sweep(0.6), KG, 0.16)
strip(B[3], 0.12); ring_(B[3] + 0.05, 0.08); put(fx, noise(0.35, 200, 5000, lambda x: x ** 2), VA - 0.3, 0.3); thump(VA + 0.05, 0.7); put(fx, chime(196, 1.6), VA + 0.05, 0.22); ticks(VA + 0.3, B[4] - 0.3, 0.16); put(fx, load(os.path.join(OGA, 'wind_0.ogg'), 0, 4), VA + 0.1, 0.10, length=max(0.3, B[4] - VA - 0.1), fade=0.3)
strip(B[4]); put(fx, wh(2.31, 0.08), B[4] + 0.24, 0.5); put(fx, noise(0.5, 200, 1200, lambda x: np.sin(np.pi * x) * (0.5 + 0.5 * np.sin(x * 90))), B[4] + 0.3, 0.14); ring_(B[4] + 0.85, 0.12)
strip(BU); put(fx, TK, BU, 0.5); put(fx, TK, BU + 0.12, 0.5); put(fx, slam, BU + 0.03, 0.4, length=0.7, fade=0.4); ring_(BU + 0.42, 0.26, 1500)
strip(B[5]); G1 = B[5] + (BY - B[5]) * 0.55; wood_(G1, 1.0); thump(G1, 0.9); wood_(G1 + 0.35, 0.3); strip(BY); coins(BY + 0.1, PL - 0.1, 0.11); ticks(BY, PL - 0.4, 0.10); strip(PL); put(fx, paper(0.6), PL, 0.34); wood_(PL + 0.6, 0.35)
strip(B[6]); put(fx, sweep(0.6), RM - 0.3, 0.2); strip(RM); ring_(RM + 0.22, 0.34); ring_(RM + 0.36, 0.2, 3100); spin_(END - 0.8, END, 0.07)
for q in B[1:]: put(fx, sweep(0.3), q - 0.05, 0.08)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/eagle33/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
