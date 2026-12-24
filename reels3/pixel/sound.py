"""Sound for Rich or Broke reel 20 (Wayne, 1970s computer) -> reels3/pixel/audio/mix.wav  (24 Dec 2026)
python3 reels3/pixel/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/wayne/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/wayne/v31/timeline.json')))['lines']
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
tTen, tSold, tEight, tJobs, tFif, tDebt, tHouse, tCar, tSav, tName, tHun, tPap, tToo, tFive, tOne, tNot, tReg = T(0, 'ten'), T(1, 'sold'), T(1, 'eight'), T(2, 'steve'), T(2, 'fifteen'), T(3, 'debt'), T(3, 'house'), T(3, 'car'), T(3, 'savings'), T(4, 'name'), T(5, 'hundreds'), T(6, 'paper'), T(6, 'sold'), T(6, 'five'), T(7, 'one'), T(8, 'not'), T(8, 'regrets')
MID = lambda m: 440 * 2 ** ((m - 69) / 12)
def sq(f, sec, duty=0.5, dec=5.0, f1=None):
    """one square-wave note with rounded edges, like an early computer speaker; made here: no licence needed"""
    n = int(sec * SR); x = np.arange(n) / SR; ph = np.cumsum(np.linspace(f, f1 or f, n)) / SR; w = sum(np.sin(2 * np.pi * ph * k) * np.sin(np.pi * k * duty) / k for k in range(1, 12) if f * k < 9000)
    w = w * np.exp(-x * dec) * np.minimum(1, x / 0.003) * np.minimum(1, (sec - x) / 0.01); w = (w / (np.abs(w).max() or 1)).astype(np.float32); return np.stack([w, w], 1)
# music: soft chip tune, 112 bpm: bass, arpeggio, a small melody. Thins out for the worry, stops for the auction, warm at the end
BT = 60 / 112; CH = [(45, [57, 60, 64, 69]), (41, [57, 60, 65, 69]), (48, [60, 64, 67, 72]), (43, [59, 62, 67, 71])]; ME = [76, None, 74, 72, None, 72, 74, None, 72, None, 69, None, 67, 69, None, None]
t, k = 0.0, 0
while t < END - 0.5:
    if not (tOne - 0.45 < t < tOne + 0.05):
        bar = k // 8; root, ch = CH[bar % 4]; dark = B[2] <= t < B[5]
        if k % 2 == 0: put(mus, sq(MID(root), 0.30, 0.5, 7), t, 0.30)
        put(mus, sq(MID(ch[[0, 2, 1, 3, 2, 3, 1, 2][k % 8]] - (12 if dark else 0)), 0.2, 0.25, 12), t, 0.13)
        m = ME[k % 16]
        if m and not dark and bar % 4 != 3: put(mus, sq(MID(m), 0.34, 0.25, 5), t, 0.15)
    t += BT / 2; k += 1
put(mus, sq(MID(57), 1.0, 0.5, 3), END - 0.9, 0.25); put(mus, sq(MID(64), 1.0, 0.25, 3), END - 0.9, 0.14)
key = lambda: noise(0.03, 900, 5200, lambda x: (1 - x) ** 3)
def typing(t0, n):   # keys as the headline types in (34 letters a second on screen, every third one sounds)
    for i in range(0, n, 3): put(fx, key(), t0 + i / 34, 0.13 * (0.7 + 0.6 * rng.random())); put(fx, sq(1250, 0.018, 0.5, 40), t0 + i / 34, 0.025)
def beep(t, f=880, g=0.14, s=0.12): put(fx, sq(f, s, 0.5, 8), t, g)
def load_in(t): 
    for i in range(6): put(fx, sq(300 + 170 * i, 0.03, 0.5, 20), t + i * 0.035, 0.05)   # new picture loads
put(fx, sq(1000, 0.16, 0.5, 4), 0.0, 0.2)
for q in (0.08, 0.25, 0.42): beep(q, 196, 0.16, 0.08)      # the start-up beep
for q in B[1:]: load_in(q)
beep(tTen, 990); beep(tTen + 0.12, 1320); typing(B[1], 12)
n = 11
for i in range(n): put(fx, TK, B[1] + (tSold - 0.1 - B[1]) * (i + 1) / 12, 0.22)              # calendar days
put(fx, sq(900, 0.4, 0.5, 3, 260), tSold - 0.05, 0.12); typing(tSold - 0.15, 10); typing(tEight - 0.15, 4); coins(tEight, tEight + 0.6, 0.06)
typing(B[2] - 0.02, 4); beep(B[2] + 0.1, 330, 0.16, 0.3); typing(tJobs - 0.1, 10); typing(tFif - 0.35, 15); coins(tFif, tFif + 0.7, 0.05)
typing(B[3], 24); put(fx, sq(520, 0.42, 0.5, 2, 110), tDebt - 0.2, 0.16); thump(tDebt + 0.2, 0.45)
typing(tHouse - 0.25, 13)
for q in (tHouse, tCar, tSav): beep(q, 620, 0.15, 0.09); beep(q + 0.13, 620, 0.15, 0.09)
typing(B[4], 18); put(fx, pen(0.5), tName - 0.1, 0.30); beep(tName + 0.42, 220, 0.14, 0.25)
for i in range(9): beep(B[5] + 0.1 + (tHun + 0.2 - B[5]) * i / 9, 330 * 2 ** (i / 6), 0.10, 0.10)
beep(tHun + 0.3, 1320, 0.16, 0.3); typing(B[6], 21); typing(tToo - 0.1, 13); typing(tFive - 0.12, 4); put(fx, sweep(0.6), tToo - 0.05, 0.12); coins(tFive, tFive + 0.45, 0.06)
for i in range(6): beep(B[7] + 0.1 + (tOne - B[7] - 0.1) * i / 7, 440 * 2 ** (i / 8), 0.12, 0.08)
put(fx, wh(2.31, 0.3), tOne, 0.55); put(fx, wh(3.4, 0.3), tOne + 0.01, 0.4); beep(tOne + 0.15, 1320, 0.12, 0.3)   # the hammer
typing(B[8], 24); beep(tNot + 0.1, 240, 0.14, 0.22); typing(tReg - 0.1, 19); beep(tReg + 0.45, 880); beep(tReg + 0.57, 1320, 0.14, 0.3)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/wayne/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
