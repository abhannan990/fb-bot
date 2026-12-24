"""Sound for Rich or Broke reel 16 (Woolworth, the climb) -> reels3/climb/audio/mix.wav  (24 Dec 2026)
python3 reels3/climb/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/wool/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/wool/v31/timeline.json')))['lines']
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
tFree, tFrank, tGreen, tFive, tHit, tFail, tAgain, tLan, tSold, tTall, tThir, tCash = T(0, 'free'), T(0, 'frank'), T(1, 'green'), T(2, 'five'), T(2, 'was'), T(3, 'failed'), T(4, 'tried'), T(4, 'lancaster'), T(4, 'sold'), T(5, 'tallest'), T(6, 'thirteen'), T(6, 'cash')
OUTT = tTall - 0.55
def motor(t0, t1, g, hi=1.0):   # elevator motor: two low hums that rise and fall with the ride
    n = int((t1 - t0) * SR); x = np.linspace(0, 1, n); f = 62 * (1 + 0.8 * hi * np.sin(np.pi * x)); ph = 2 * np.pi * np.cumsum(f) / SR; a = (np.sin(ph) + 0.5 * np.sin(2.01 * ph) + 0.25 * np.sin(5.03 * ph)) * np.abs(np.sin(np.pi * x)) ** 0.6; put(fx, np.stack([a, a], 1).astype(np.float32), t0, g)
# plunge down the tower
put(fx, noise(0.5, 200, 3000, lambda x: (1 - x) ** 2), 0.0, 0.09); put(fx, noise(1.2, 150, 2600, lambda x: np.abs(np.sin(np.pi * x)) ** 1.5), 0.75, 0.30); thump(1.93, 0.5)
# wage sign drops, sweeping broom
for q in range(3): put(fx, noise(0.4, 1800, 7000, lambda x: np.sin(np.pi * x) ** 2), 2.3 + q * 0.75, 0.05)
put(fx, slam, tFree - 0.05, 0.16); thump(tFree, 0.35)
# each floor: motor + ding
for i in range(1, 5): motor(B[i] - 0.34, B[i] + 0.36, 0.10); put(fx, chime(1318, 1.0), B[i] + 0.24, 0.07)
# chalk, then the five-cent table selling out
put(fx, noise(0.9, 3000, 8000, lambda x: 0.3 + 0.7 * np.abs(np.sin(x * 26))), tGreen - 0.5, 0.09)
coins(tFive + 0.1, tHit + 0.6); put(fx, bing, tHit, 0.08, length=0.7)
# failed: power cut, shutter slams
put(fx, noise(0.35, 60, 900, lambda x: (np.sin(x * 160) > 0) * (1 - x)), tFail, 0.22); put(fx, slam, tFail + 0.36, 0.42); put(fx, noise(0.8, 40, 260, lambda x: (1 - x) ** 3), tFail + 0.38, 0.45)
# Lancaster: lights click on, register rings
put(fx, TK, tAgain, 0.3); put(fx, bing, tAgain + 0.08, 0.05, length=0.5); ticks(tSold, tSold + 0.9, 0.08); put(fx, bing, tSold + 0.9, 0.10, length=0.9); thump(tSold - 0.05, 0.3)
# 34 years of floors rush past, out into the open air
motor(B[5] - 0.3, OUTT + 0.35, 0.16, 3.0); put(fx, noise(max(0.8, OUTT - B[5] + 0.6), 150, 3200, lambda x: x ** 1.6), B[5] - 0.2, 0.24); put(fx, sweep(0.9), OUTT - 0.1, 0.16); ticks(tTall + 0.35, tTall + 0.9, 0.06)
# the windows light up, money counts, PAID IN CASH
coins(tThir, tCash - 0.1); ticks(tThir, tCash - 0.15, 0.05); thump(tCash, 0.45); put(fx, chime(660, 2.4), tCash + 0.05, 0.09)
# music: "November Snow" by cynicmusic (CC0): dies with the lights on "failed", comes back in Lancaster, opens up at the top of the tower
ns = load(os.path.join(OGA, 'november_snow.ogg')); n = int((END + 0.5) * SR); ns = np.tile(ns, (n // len(ns) + 2, 1))[:n].copy()
pts = [(0, 0.0), (0.15, 0.34), (tFail - 0.05, 0.36), (tFail + 0.15, 0.0), (tAgain, 0.0), (tLan + 0.3, 0.32), (B[5], 0.36), (OUTT + 0.2, 0.52), (B[6], 0.44), (END - 2.2, 0.48), (END, 0)]
gm = np.interp(np.arange(n) / SR, [a for a, _ in pts], [b for _, b in pts]).astype(np.float32); put(mus, ns * gm[:, None], 0, 1.0, fade=0.3)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/wool/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.42,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.6,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
