"""Sound for Rich or Broke reel 31 (the lottery buyer, neon) -> reels3/neon/audio/mix.wav  (26 Dec 2026)
python3 reels3/neon/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/mandel/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/mandel/v31/timeline.json')))['lines']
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
tEv, tSev, tJack, t27, tAus, tTon = W(0, 'every'), W(1, 'seven'), W(2, 'jackpot'), W(2, 'twenty-seven'), W(3, 'australia'), W(3, 'ton')
tDays, tPay, tStop, tOut, tMis, tWon, tM = W(4, 'days'), W(4, 'pay'), W(5, 'stopped'), W(5, 'ran'), W(6, 'missing'), W(7, 'won'), W(7, 'twenty-seven')
tInv, tSha, tThree, tBan, tBro = W(8, 'investors'), W(8, 'share'), W(8, 'three'), W(8, 'bankrupt'), W(9, 'broke')
# music made here: a small night-city synth groove (round bass, soft square arpeggio, kick, snap, hat); it loses its power when the money is gone
def st(w): w = (w / (np.abs(w).max() or 1)).astype(np.float32); return np.stack([w, w], 1)
def bass(m, sec=0.26):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st(sum(np.sin(2 * np.pi * f * k * x) / k * np.exp(-x * 3.5 * k) for k in range(1, 6)) * np.minimum(1, x / 0.004) * np.minimum(1, (sec - x) / 0.03))
def arp(m, sec=0.20):
    x = np.arange(int(sec * SR)) / SR; f = MID(m); return st(sum(np.sin(2 * np.pi * f * k * x) / k * np.exp(-x * 7 * k ** 0.6) for k in (1, 3, 5, 7)) * np.minimum(1, x / 0.003) * np.minimum(1, (sec - x) / 0.03))
def pad(m, sec):
    x = np.arange(int(sec * SR)) / SR; w = sum(np.sin(2 * np.pi * MID(m + q) * (1 + dt) * x) for q in (0, 7, 12) for dt in (-0.003, 0.003)); return st(w * np.minimum(1, x / 0.3) * np.minimum(1, (sec - x) / 0.3))
def kick():
    x = np.arange(int(0.22 * SR)) / SR; return st(np.sin(2 * np.pi * (48 * x + 90 * (1 - np.exp(-x * 34)) / 34)) * np.exp(-x * 15))
CC = {}
def play(kind, m, t, g, *a):
    if (kind, m, a) not in CC: CC[(kind, m, a)] = kind(m, *a) if m is not None else kind()
    put(mus, CC[(kind, m, a)], t, g)
CH = [[45, 69, 72, 76, 79], [41, 69, 72, 77, 81], [48, 67, 72, 76, 79], [43, 67, 71, 74, 79]]; PAT = [1, 3, 2, 4, 3, 1, 4, 2]; bt = 60 / 112 / 2; k, t = 0, 0.0
while t < END - 0.15:
    c = CH[(k // 8) % 4]; low = tOut - 0.2 <= t < tWon - 0.3 or tThree - 0.2 <= t < tBan - 0.1; dead = tBan - 0.1 <= t < B[9] or t > tBro - 0.1
    if dead:
        if k % 8 == 0: play(pad, c[0], t, 0.16, 1.6)
    else:
        if k % 8 == 0: play(pad, c[0] + 12, t, 0.10, bt * 8 + 0.2)
        if k % 8 in (0, 3, 6) or (not low and k % 8 == 5): play(bass, c[0] - 12 + (12 if k % 8 == 5 else 0), t, 0.42)
        if not low:
            play(arp, c[PAT[k % 8]], t, 0.17)
            if k % 4 == 0: play(kick, None, t, 0.55)
            if k % 4 == 2: put(mus, noise(0.09, 900, 7000, lambda x: np.exp(-x * 6)), t, 0.24)
            put(mus, noise(0.035, 6000, 12000, lambda x: np.exp(-x * 5)), t, 0.09 if k % 2 else 0.05)
        elif k % 2 == 0: put(mus, noise(0.03, 5000, 12000, lambda x: np.exp(-x * 5)), t, 0.08)
    t += bt; k += 1
def zap(t, g=0.13):      # a neon tube blinks on
    x = np.arange(int(0.22 * SR)) / SR; w = np.sign(np.sin(2 * np.pi * 120 * x)) * 0.5 + np.sin(2 * np.pi * 240 * x) * 0.4; gate = ((x < 0.05) | ((x > 0.10) & (x < 0.15)) | (x > 0.18)).astype(float); put(fx, st(w * gate * np.exp(-x * 7)), max(0, t), g); put(fx, noise(0.03, 3000, 11000, lambda x: np.exp(-x * 5)), max(0, t), g * 1.3); put(fx, noise(0.03, 3000, 11000, lambda x: np.exp(-x * 5)), max(0, t) + 0.10, g)
def off(t, g=0.5):       # power goes down
    x = np.arange(int(0.8 * SR)) / SR; f = 220 * np.exp(-x * 2.6); put(fx, st(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-x * 2.2)), t, g * 0.5); put(fx, wh(2.31, 0.3), t, g)
def paper(t, d=0.12, g=0.14): put(fx, noise(d, 1500, 9000, lambda x: np.abs(np.sin(np.pi * x))), t, g)
put(fx, noise(END, 90, 260, lambda x: np.ones_like(x)), 0, 0.02)
for i in range(8): paper(0.05 + i * 0.16, 0.14, 0.12)
ticks(tSev - 0.3, tSev + 0.7, 0.10)
for i in range(16): put(fx, wh(3.4, 0.08), tSev - 0.3 + i * 0.09 + 0.03 * rng.random(), 0.18)
put(fx, chime(1568, 0.6), B[2] + 0.05, 0.10)
for i, f in enumerate((1047, 1319, 1568, 2093)): put(fx, chime(f, 1.0), t27 - 0.1 + i * 0.07, 0.10)
coins(tJack, tJack + 0.8, 0.06)
for q in np.arange(B[3] + 0.1, tTon - 0.95, 0.11): put(fx, noise(0.07, 700, 3200, lambda x: np.abs(np.sin(np.pi * x))), float(q), 0.12)
put(fx, noise(1.3, 120, 1500, lambda x: np.abs(np.sin(np.pi * x)) ** 0.8), tTon - 0.9, 0.26); thump(tTon - 0.4, 0.8)
for q in np.arange(B[4], B[5] - 0.1, 0.15): thump(float(q), 0.16)
for i in range(int((B[5] - B[4]) / 0.25)): put(fx, TK, B[4] + i * 0.25, 0.22)
off(tStop - 0.12, 0.6)
for i in range(6): put(fx, TK, tOut + i * 0.16, 0.2)
put(fx, noise(0.8, 2500, 9000, lambda x: 1 - x), tOut - 0.1, 0.07)
for i in range(9): put(fx, TK, B[6] + 0.15 + i * (tMis - B[6]) / 9, 0.22); 
off(tMis - 0.2, 0.4)
for i in range(6): put(fx, chime([1047, 1175, 1319, 1397, 1568, 2093][i], 0.5), B[7] + i * 0.07, 0.08)
for j in range(4): put(fx, noise(0.5, 200, 5000, lambda x: np.exp(-x * 7)), tWon - 0.1 + j * 0.28, 0.24); put(fx, noise(0.5, 4000, 12000, lambda x: np.exp(-x * 4) * (rng.random(len(x)) > 0.6)), tWon + j * 0.28, 0.10)
coins(tM - 0.1, B[8] - 0.1, 0.07); coins(tInv - 0.4, tSha + 0.3, 0.05)
off(tBan - 0.1, 0.8); off(tBro - 0.1, 0.8)
for i in range(3): put(fx, chime(2400 - 300 * i, 0.3), tBan + 0.55 + i * 0.1, 0.07)
for i, f in enumerate((1047, 1319, 1568)): put(fx, chime(f, 0.7), END - 0.5 + i * 0.07, 0.07)
for a in (0.5, B[1] + 0.12, tSev - 0.3, tSev + 0.4, B[2] + 0.02, tJack - 0.28, t27 - 0.15, B[3] + 0.05, tAus - 0.3, tTon - 0.85, tDays - 0.4, tPay - 0.25, B[5] + 0.05, tStop - 0.12, tOut - 0.15, B[6] + 0.08, tMis - 0.2, tWon - 0.25, tM - 0.2, tInv - 0.7, tSha - 0.25, tThree - 0.15, tBan - 0.1, B[9] + 0.05, tBro - 0.3, END - 0.55): zap(a)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
mus *= 0.78; fx *= 0.85
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/mandel/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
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
