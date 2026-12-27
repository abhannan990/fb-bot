"""Sound for Rich or Broke reel 34 (the shrinking money of Woergl, stained glass) -> reels3/schilling/audio/mix.wav  (26 Dec 2026)
python3 reels3/schilling/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/worgl/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/worgl/v31/timeline.json')))['lines']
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
def T2(i, w, n=1):
    k = 0
    for q in TLD[i]['words']:
        if ''.join(c for c in q['w'].lower() if c.isalnum()) == w:
            k += 1
            if k == n: return q['s']
    print('NO WORD', i, w); return TLD[i]['start']
W = T2
tTh, tHun, tPeo, tPri, tWith, tRul = W(0, 'that'), W(1, 'hundreds'), W(1, 'people'), W(2, 'printed'), W(2, 'with'), W(2, 'strange')
tBuy, tNoS, tGood, tSpe, tBri, tRoa, tSki, tJmp = W(3, 'stamp'), W(3, 'no'), W(3, 'good'), W(4, 'spent'), W(5, 'bridge'), W(5, 'repaired'), W(5, 'even'), W(5, 'jump')
tVil, tThe, tStp, tOve, tJob, tShr = W(6, 'villages'), W(6, 'then'), W(6, 'stopped'), W(7, 'over'), W(7, 'jobs'), W(8, 'shrinks')
def st(w): w = (w / (np.abs(w).max() or 1)).astype(np.float32); return np.stack([w, w], 1)
# music made here: an Alpine village band in three-four time (tuba, accordion, zither)
def tuba(m, sec=0.30):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st(sum(np.sin(2 * np.pi * f * k * x) / k ** 1.2 for k in range(1, 6)) * np.minimum(1, x / 0.015) * np.exp(-x * 4) * np.minimum(1, (sec - x) / 0.05))
def accord(m, sec=0.5):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); o = 0
    for det in (.996, 1.0, 1.0045): o = o + sum(np.sin(2 * np.pi * f * det * k * x + k) / k ** .9 for k in range(1, 9) if k != 4)
    return st(o * np.minimum(1, x / 0.03) * np.minimum(1, (sec - x) / 0.07))
CC = {}
def play(kind, m, t, g, sec=None):
    key = (kind, m, sec)
    if key not in CC: CC[key] = kind(m, sec) if sec else kind(m)
    put(mus, CC[key], t, g)
CH = [(36, [64, 67, 72]), (31, [62, 67, 71]), (31, [65, 67, 71]), (36, [64, 67, 72])]
TUNE = [(0, 76, 2), (2, 79, 1), (3, 77, 2), (5, 74, 1), (6, 74, 2), (8, 77, 1), (9, 76, 3)]
bt = 60 / 176; n = 0; t = 0.0
sad = lambda t: B[1] + 1.2 <= t < B[2] - .1 or tThe <= t < B[8] - .1
while t < END - 0.2:
    r, c = CH[(n // 3) % 4]; s = sad(t)
    if s: r, c = [(33, [64, 69, 72]), (38, [65, 69, 74]), (40, [64, 68, 71]), (33, [64, 69, 72])][(n // 3) % 4]
    if n % 3 == 0: play(tuba, r, t, .46)
    else:
        for q in c: play(accord, q - 0, t, .045 if s else .06, .16)
    if n % 12 == 0:
        for o, m, l in TUNE:
            if t + o * bt < END - .3:
                m2 = m - (3 if m in (76, 79) else 2) if s else m
                pluck(mus, m2 + 12 if not s else m2, t + o * bt, .20, .5, .98); play(accord, m2, t + o * bt, .040, l * bt * .95)
    t += bt; n += 1
def pop(t, g=0.12): put(fx, chime(1760, 0.35), max(0, t), g * 0.6); put(fx, wh(2.31, 0.15), max(0, t), g * 1.3)
def cash(t, g=0.10): put(fx, chime(2637, 0.7), t, g); put(fx, chime(3520, 0.6), t + 0.05, g * 0.8); put(fx, wh(2.31, 0.2), t, g * 1.6)
def stamp(t, g=.4): thump(t, g); put(fx, noise(.07, 800, 5000, lambda x: np.exp(-x * 7)), t, g * .5)
def clink(t, g=.07): put(fx, chime(2100 + 1500 * rng.random(), .16), max(0, t), g); put(fx, noise(.04, 2500, 9000, lambda x: np.exp(-x * 6)), max(0, t), g)
def rattle(t0, t1, g=.05, dt=.09):      # wire basket and small wheels
    t = t0
    while t < t1: clink(t, g * (.6 + .6 * rng.random())); t += dt * (.7 + .6 * rng.random())
    put(fx, noise(max(.2, t1 - t0), 250, 1200, lambda x: np.minimum(1, x * 9) * np.minimum(1, (1 - x) * 9) * (.7 + .3 * np.sin(x * (t1 - t0) * 60))), t0, g * 1.5)
def squeak(t, g=.05):
    x = np.arange(int(.16 * SR)) / SR; put(fx, st(np.sin(2 * np.pi * (1500 * x + 1900 * x * x)) * np.sin(np.pi * x / .16) ** .7), max(0, t), g)
def paper(t, g=.14): put(fx, noise(.20, 1500, 9000, lambda x: np.abs(np.sin(np.pi * x))), max(0, t), g)
def glass(t, g=.06):      # a light touch on a glass pane
    for f in (2217, 3322, 4435): put(fx, chime(f, .9), max(0, t), g)
def bell(t, g=.10):
    for f, k in ((523, 1), (627, .6), (1046, .7), (1570, .4)): put(fx, chime(f, 2.2), max(0, t), g * k)
stamp(.03); [clink(.1 + i * .11, .06) for i in range(int((tTh - .3) / .11))]; [put(fx, TK, .1 + i / 9, .25) for i in range(int((tTh - .2) * 9))]
cash(tTh - .05); glass(tTh)
bell(B[1] + .05); thump(tHun - .1, .5); put(fx, noise(.6, 150, 700, lambda x: np.sin(np.pi * x)), tHun - .1, .16); clink(tPeo + .3, .08); clink(tPeo + .7, .06)
q = B[2] + .1
while q < tWith - .15: stamp(q, .42); paper(q + .12, .10); q += .449
glass(tWith - .1, .07); stamp(tRul + .15, .5)
n0, n1 = tBuy - .1, tNoS - .35
for i in range(12): stamp(n0 + (n1 - n0) * (i + 1) / 12, .34)
cash(tBuy - .1, .07); stamp(tNoS - .1, .5); stamp(tGood - .25, .8); thump(tGood - .2, .5)
for i in range(int((B[5] - B[4]) / .185)): thump(B[4] + i * .185, .16); [paper(tSpe + i * .13, .13) for i in range(6)]; cash(tSpe, .08); cash(tSpe + .5, .06)
for i in range(9): thump(tBri - .45 + i * .066, .30); clink(tBri - .45 + i * .066, .05)
glass(tBri + .15, .06); [put(fx, noise(.12, 600, 4000, lambda x: np.sin(np.pi * x)), tRoa + i * .285, .16) for i in range(4)]
put(fx, noise(.75, 1200, 7000, lambda x: x ** .6 * np.minimum(1, (1 - x) * 8)), tJmp - .75, .16); put(fx, sweep(.7), tJmp - .1, .14)
for i in range(6): pop(tVil - .45 + i * .13, .10)
bell(tThe, .06); stamp(tStp - .12, .95); thump(tStp - .08, .7)
for i in range(13): paper(B[7] + .1 + (tOve - .3 - B[7]) * i / 13, .10)
stamp(tOve - .1, .7); thump(tJob - .3, .5); put(fx, noise(1.4, 150, 700, lambda x: np.sin(np.pi * x)), tJob - .3, .14)
glass(B[8] + .02, .07); [clink(B[8] + .1 + i * .11, .045) for i in range(int((END - B[8] - .4) / .11))]
for z in B[1:] + [tTh - .1, tHun - .1, tPeo - .1, tWith - .05, tNoS - .1, tRoa - .1, tSki - .1, tThe - .1, tJob - .35]: put(fx, sweep(.32), z - .16, .11)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
mus *= 0.78; fx *= 0.85
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/worgl/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
