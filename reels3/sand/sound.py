"""Sound for Rich or Broke reel 30 (John Sutter, sand) -> reels3/sand/audio/mix.wav  (26 Dec 2026)
python3 reels3/sand/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/sutter/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/sutter/v31/timeline.json')))['lines']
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
tFou, tRu, tAc, tCat, tWk, tYel = W(0, 'found'), W(0, 'ruined'), W(1, 'fifty'), W(1, 'twenty'), W(2, 'worker'), W(2, 'yellow')
tTes, tReal, tKeep, tSix, tTwo, tRan, tCook = W(2, 'tested'), W(2, 'real'), W(3, 'keep'), W(3, 'six'), W(4, 'two'), W(5, 'ran'), W(5, 'cook')
tCamp, tHer, tBan, tPay, tVote, tDays, tDied, tRu2 = W(6, 'camped'), W(6, 'herds'), W(7, 'bankrupt'), W(8, 'pay'), W(8, 'vote'), W(8, 'days'), W(8, 'died'), W(9, 'ruined')
# music made here: a lonely prairie guitar in A minor, a bowed drone under it, stomps when the crowd runs, almost nothing when he dies
def drone(m, sec, g0=1.0):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); v = 1 + 0.004 * np.sin(2 * np.pi * 5.2 * x); w = sum(np.sin(2 * np.pi * f * k * x * 1.0 + 0.8 * np.sin(2 * np.pi * 5.2 * x) * 0.1 * k) / k ** 1.2 for k in range(1, 7)); w *= np.minimum(1, x / 0.35) * np.minimum(1, (sec - x) / 0.35); w = (w / np.abs(w).max()).astype(np.float32) * g0; return np.stack([w, w * 0.94], 1)
CH = [[45, 57, 60, 64, 69], [41, 57, 60, 65, 69], [43, 55, 59, 62, 67], [40, 56, 59, 64, 68]]; PAT = [0, 2, 3, 4, 3, 2, 3, 1]; MEL = [76, None, None, 74, 72, None, 69, None, 72, None, 74, None, 76, None, 71, None]
bt = 60 / 104 / 2; k, t = 0, 0.0
while t < END - 0.15:
    c = CH[(k // 8) % 4]; run = B[5] - 0.1 <= t < tHer - 0.45; hush = B[3] <= t < B[4]; dead = tDays - 0.24 <= t < B[9]
    if k % 8 == 0 and not dead and t < END - 1: put(mus, drone(c[0] + 12, bt * 8 + 0.3), t, 0.10)
    if dead:
        if k % 4 == 0: pluck(mus, [69, 64, 60, 57][(k // 4) % 4], t, 0.24, 2.2, 0.998)
    elif hush:
        if k % 2 == 0: pluck(mus, c[0] + (12 if k % 4 else 0), t, 0.34, 0.3, 0.98)
    else:
        pluck(mus, c[PAT[k % 8]], t, 0.36 if k % 8 == 0 else 0.20, 1.2, 0.995)
        m = MEL[k % 16]
        if m and t > B[1] - 0.1: pluck(mus, m, t, 0.22, 1.4, 0.996)
    if run:
        put(mus, noise(0.10, 45, 170, lambda x: np.exp(-x * 6)), t, 0.5 if k % 2 == 0 else 0.0)
        put(mus, noise(0.05, 1800, 8000, lambda x: np.exp(-x * 6)), t, 0.12 if k % 2 else 0.05)
    t += bt; k += 1
def sand(t, d=0.34, g=0.3): put(fx, noise(d, 1800, 11000, lambda x: np.abs(np.sin(np.pi * x)) ** 1.2 * (0.8 + 0.2 * np.sin(x * 40))), max(0, t), g)     # a palm of sand swept over glass
def poursand(t, d, g): put(fx, noise(d, 2500, 12000, lambda x: np.minimum(1, x * 8) * (1 - x) ** 1.3), t, g)
def moo(t, f=150, g=0.1):
    x = np.arange(int(0.9 * SR)) / SR; q = f * (1 + 0.18 * np.sin(np.pi * x / 0.9)); ph = 2 * np.pi * np.cumsum(q) / SR; w = sum(np.sin(ph * k) * a for k, a in [(1, .5), (2, 1), (3, .8), (4, .5), (5, .25)]) * np.sin(np.pi * x / 0.9) ** 0.7; w = (w / np.abs(w).max()).astype(np.float32); put(fx, np.stack([w, w], 1), t, g)
for b0 in B[1:]: sand(b0 - 0.17)
sand(END - 0.29); sand(0, 0.3, 0.2)
for i, f in enumerate((1568, 1976, 2349)): put(fx, chime(f, 0.9), 0.05 + i * 0.09, 0.08)
put(fx, noise(0.5, 35, 160, lambda x: np.exp(-x * 4)), tRu - 0.05, 0.7); poursand(tRu, 1.0, 0.36)
moo(tCat - 0.3, 150); moo(tCat + 0.35, 190, 0.07); moo(tCat + 0.8, 130, 0.08)
put(fx, noise(max(0.5, tYel - 0.35 - B[2]), 300, 3200, lambda x: 0.7 + 0.3 * np.sin(x * 31)), B[2], 0.08, fade=0.2)
for q in np.arange(B[2] + 0.1, tYel - 0.4, 0.38): put(fx, wh(3.4, 0.14), float(q), 0.2)
coins(tYel - 0.1, tYel + 0.35, 0.07)
for i in range(5): put(fx, noise(0.16, 2500, 9000, lambda x: (1 - x) ** 2), tTes + i * 0.09, 0.09)
for i, f in enumerate((1318, 1568, 1976, 2637)): put(fx, chime(f, 1.1), tReal - 0.05 + i * 0.07, 0.11)
put(fx, noise(0.35, 2500, 8000, lambda x: np.sin(np.pi * x)), tKeep - 0.3, 0.16)      # shhh
for i in range(6): put(fx, noise(0.12, 900, 3800, lambda x: np.abs(np.sin(np.pi * x * 2))), B[4] + 0.05 + i * 0.11, 0.10)      # whispers
for i in range(int((B[6] - B[5]) / 0.12)): thump(B[5] + i * 0.12 + 0.02 * rng.random(), 0.14 + 0.08 * rng.random())
for i in range(9): put(fx, noise(0.12, 300, 2600, lambda x: np.exp(-x * 5)), B[6] + 0.2 + i * 0.16, 0.16); put(fx, wh(3.4, 0.1), B[6] + 0.24 + i * 0.16, 0.12)
moo(tHer - 0.35, 140, 0.08); poursand(tHer, 1.1, 0.24)
put(fx, noise(B[8] - B[7], 1500, 9000, lambda x: np.ones_like(x)), B[7], 0.035, fade=0.2); put(fx, noise(1.4, 30, 180, lambda x: np.exp(-x * 2.5) * (0.7 + 0.3 * np.sin(x * 50))), B[7] + 0.05, 0.6)
for i in range(3): put(fx, chime(2400 + 300 * i, 0.4), tBan + 0.35 + i * 0.12, 0.08)
thump(tPay + 0.2, 0.3); put(fx, wh(2.31, 0.3), W(8, 'without') - 0.12, 0.8); thump(W(8, 'without') - 0.12, 0.6)
put(fx, noise(max(0.6, B[9] - tDays + 0.4), 120, 700, lambda x: 0.6 + 0.4 * np.sin(x * 9)), tDays - 0.2, 0.09, fade=0.3); put(fx, chime(392, 2.0), tDied - 0.05, 0.16)
put(fx, noise(max(0.5, END - B[9]), 300, 2600, lambda x: 0.6 + 0.4 * np.sin(x * 25)), B[9], 0.06, fade=0.3); coins(B[9] + 0.1, B[9] + 0.8, 0.05); poursand(tRu2, 0.8, 0.2)
for a in (tRu - 0.35, B[1] + 0.1, tAc - 0.15, tCat - 0.2, B[2] + 0.1, tYel - 0.25, tTes - 0.12, tReal - 0.12, tKeep - 0.35, tSix - 0.15, B[4] + 0.08, tTwo - 0.3, tRan - 0.35, tCook - 0.4, tCamp - 0.4, tHer - 0.4, tHer + 0.25, B[7] + 0.05, tBan - 0.25, tPay - 0.4, tPay + 0.2, W(8, 'they'), W(8, 'without') - 0.12, tDays - 0.2, tDied - 0.1, B[9] + 0.08, tRu2 - 0.35): sand(a, 0.2, 0.22)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/sutter/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
