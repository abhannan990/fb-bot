"""Sound for Rich or Broke reel 21 (the $2 bill, engraved banknote) -> reels3/engrave/audio/mix.wav  (24 Dec 2026)
python3 reels3/engrave/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/twobill/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/twobill/v31/timeline.json')))['lines']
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
MID = lambda m: 440 * 2 ** ((m - 69) / 12)
def pluck(f, sec=1.1, soft=0.5, seed=1):
    """plucked string (Karplus-Strong), made here: no licence needed"""
    n = int(sec * SR); p = max(2, int(SR / f)); r = np.random.default_rng(seed); buf = r.uniform(-1, 1, p); buf = (1 - soft) * buf + soft * np.convolve(np.r_[buf, buf[:4]], np.ones(5) / 5, 'valid')[:p]; o = np.empty(n)
    for i in range(0, n, p):
        m = min(p, n - i); o[i:i + m] = buf[:m]; buf = 0.996 * 0.5 * (buf + np.roll(buf, 1))
    o *= np.minimum(1, (sec - np.arange(n) / SR) / 0.06); o = (o / (np.abs(o).max() or 1)).astype(np.float32); return np.stack([o, o], 1)
def low(f, sec):
    x = np.arange(int(sec * SR)) / SR; w = (np.sin(2 * np.pi * f * x) + 0.35 * np.sin(4 * np.pi * f * x)) * np.minimum(1, x / 0.01) * np.exp(-x * 2.6); return np.stack([w, w], 1).astype(np.float32) / 1.3
# music: a small curious tune in A minor on plucked strings, 104 bpm; thins out when she is in trouble, major when the bill is real, one bare line at the end
tPol, tFake, tPen, tWork, tTrb, tGma, tThen, tReal, tNine, tSo, tRet, tBut, tNev = T(0, 'ended') + 0.5, T(1, 'was') + 0.05, T(2, 'counterfeit'), T(2, 'work'), T(3, 'big'), T(4, 'grandmother'), T(4, 'then'), T(5, 'real'), T(5, 'nineteen'), T(6, 'so'), T(7, 'returned'), T(7, 'but'), T(7, 'never')
BT = 60 / 104; MIN = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (38, [57, 62, 65, 69]), (40, [56, 59, 64, 68])]; MAJ = [(48, [60, 64, 67, 72]), (43, [59, 62, 67, 71]), (45, [60, 64, 69, 72]), (41, [60, 65, 69, 72])]
t, k = 0.0, 0
while t < END - 1.2:
    bar = k // 8; mj = tReal - 0.1 <= t < tBut; root, ch = (MAJ if mj else MIN)[bar % 4]; dark = B[3] <= t < B[4]; bare = t >= tBut
    if not (tReal - 0.7 < t < tReal - 0.05):
        if k % 4 == 0: put(mus, low(MID(root), 0.9), t, 0.34)
        if not dark or k % 2 == 0: put(mus, pluck(MID(ch[[0, 2, 1, 3, 2, 1, 3, 2][k % 8]] + (0 if not dark else -12)), 0.9, 0.6, k + 1), t, 0.12 if bare else 0.20)
        if not dark and not bare and k % 16 in (0, 3, 6, 10, 12): put(mus, pluck(MID(ch[{0: 3, 3: 2, 6: 3, 10: 1, 12: 2}[k % 16]] + 12), 1.0, 0.3, k + 50), t, 0.16)
    t += BT / 2; k += 1
for q in (57, 60, 64): put(mus, pluck(MID(q), 1.6, 0.5, q), END - 1.7, 0.2)
paper = lambda s=0.35: noise(s, 1200, 7500, lambda x: np.abs(np.sin(np.pi * x)) ** 0.7 * (0.6 + 0.4 * np.sin(x * 70)))
def plate(t): put(fx, noise(0.20, 500, 5200, lambda x: (1 - x) ** 1.2 * np.minimum(1, x * 12)), t - 0.02, 0.16); put(fx, wh(2.31, 0.2), t + 0.12, 0.10)     # a new plate slides in
def siren(t, s, g=0.05):
    x = np.arange(int(s * SR)) / SR; f = 760 + 210 * np.sign(np.sin(2 * np.pi * 1.6 * x)); w = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.minimum(1, x / 0.1) * np.minimum(1, (s - x) / 0.25); put(fx, np.stack([w, w], 1).astype(np.float32), t, g)
put(fx, sweep(0.28), 0.0, 0.3); put(fx, wh(3.4, 0.3), 0.26, 0.55); put(fx, paper(0.3), 0.24, 0.3)            # the bill slaps on the tray
for q in B[1:] + [T(0, 'ended') - 0.08, tGma - 0.5, tThen - 0.06, tSo - 0.06, tBut - 0.06]: plate(q)
siren(T(0, 'ended') - 0.05, B[1] - T(0, 'ended') + 0.1, 0.055)
put(fx, noise(1.2, 200, 1800, lambda x: (1 - x) ** 0.8), B[1], 0.14); thump(tFake, 0.6)                       # tray slides, stamp
put(fx, pen(max(0.4, tPen + 0.6 - B[2])), B[2] + 0.12, 0.34)
put(fx, wh(3.4, 0.4), tTrb, 0.35); siren(B[3], 1.0, 0.03)
put(fx, paper(0.7), B[4] + 0.1, 0.2); put(fx, bing, B[4] + 0.75, 0.10); put(fx, bing, B[4] + 0.95, 0.07)      # shop door bell
put(fx, paper(0.3), tGma - 0.4, 0.2); put(fx, paper(0.7), tThen, 0.2)
put(fx, sweep(0.5), B[5], 0.12); thump(tReal, 0.6); put(fx, chime(1760, 1.0), tReal + 0.05, 0.12); put(fx, sweep(0.8), tNine - 0.5, 0.14)
q = B[6]
while q < tSo - 0.15: put(fx, wh(3.4, 0.16), q, 0.26); put(fx, noise(0.12, 300, 3000, lambda x: (1 - x) ** 2), q + 0.09, 0.14); q += 0.2    # the press
put(fx, wh(2.31, 0.3), tSo, 0.4); put(fx, bing, tSo + 0.02, 0.12); put(fx, paper(0.5), tSo + 0.3, 0.24)       # till opens
put(fx, paper(0.5), T(7, 'charges') + 0.1, 0.26); put(fx, noise(0.5, 200, 1800, lambda x: np.sin(np.pi * x)), tNev - 0.1, 0.22); put(fx, wh(3.4, 0.3), tNev + 0.3, 0.25)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/twobill/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
