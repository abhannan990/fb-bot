"""Sound for Military Short (James Ward, wing fire) -> reels3/wingfire/audio/mix.wav  (26 Dec 2026)
python3 reels3/wingfire/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/ward/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/ward/v31/timeline.json')))['lines']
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
tShell, tFire, tCloth, tExt, tCof, tJump, tCanv, tRope, tClimb = W(3, 'shells'), W(4, 'fire'), W(5, 'cloth'), W(6, 'extinguishers'), W(6, 'coffee'), W(7, 'jump'), W(8, 'canvas'), W(8, 'rope'), W(8, 'climbs')
tTear, tPun, tStep, tHand, tMore, tPush, tOut, tRip, tHome, tAl, tMed, tF2, tJ2, tStay = W(9, 'tears'), W(10, 'punches'), W(10, 'step'), W(10, 'handhold'), W(11, 'more'), W(12, 'pushes'), W(13, 'out'), W(13, 'rips'), W(14, 'home'), W(14, 'alive'), W(15, 'medal'), W(16, 'fire'), W(16, 'jump'), W(16, 'stayed')
def lvl(sec, pts):   # a level curve over the whole reel
    return np.interp(np.arange(int(sec * SR)) / SR, [p[0] for p in pts], [p[1] for p in pts]).astype(np.float32)[:, None]
Z = END + 0.4
# two Pegasus engines: low beating drone; loud outside, muffled inside, idle on the ground
x = np.arange(int(Z * SR)) / SR; eng = sum(a * np.sin(2 * np.pi * f * x + 0.5 * np.sin(2 * np.pi * 0.9 * x)) for f, a in [(58, 1), (59.3, .9), (116, .6), (118.7, .5), (174, .35), (232, .2)]); eng = (eng / np.abs(eng).max()).astype(np.float32); eng = np.stack([eng, eng * 0.95], 1) + noise(Z, 60, 420, lambda q: np.ones_like(q)) * 0.35
hC = tHome - 1.15
OUTS = [(0, 1), (B[1] - .1, 1), (B[1] + .1, .12), (B[2] - .1, .12), (B[2] + .2, .8), (B[6] - .05, .9), (B[6] + .1, .45), (tClimb - .4, .45), (tClimb - .3, 1), (hC, 1), (hC + .3, .55), (tAl - .7, .5), (tAl - .5, .08), (B[16] - .1, .04), (B[16] + .3, .7), (tStay - .8, .7), (tStay - .6, .35), (Z, .28)]
put(fx, eng * lvl(Z, OUTS)[:len(eng)], 0, 0.16)
wind = noise(Z, 350, 3800, lambda q: 0.75 + 0.25 * np.sin(q * 260)); put(fx, wind * lvl(Z, [(0, 1), (B[1] - .1, 1), (B[1], .1), (B[2], .25), (B[4], .7), (B[6] - .05, .7), (B[6], .12), (tClimb - .4, .12), (tClimb - .3, 1.1), (tTear, 1.8), (B[10], 1), (tRip, 1.4), (hC, .9), (hC + .2, .15), (tAl - .5, .05), (Z, .08)])[:len(wind)], 0, 0.12)
def burn(t0, t1, g): loop(fx, fire, t0, t1, g, 0.25)
burn(0, B[1], 0.5); burn(tFire - .6, B[6], 0.6); burn(B[6], tClimb - .35, 0.32); burn(tClimb - .35, tOut, 0.5); burn(tF2 - .3, END, 0.42)
def boom(t, g=0.6): put(fx, noise(0.5, 35, 220, lambda q: np.exp(-q * 5)), max(0, t), g)
def cloth(t, g=0.4): put(fx, noise(0.16, 700, 6500, lambda q: np.exp(-q * 4) * (0.6 + 0.4 * np.sign(np.sin(q * 160)))), t, g); put(fx, noise(0.10, 70, 420, lambda q: np.exp(-q * 6)), t, g * 0.9)
def gust(t, g=0.5): put(fx, noise(0.7, 250, 3000, lambda q: np.abs(np.sin(np.pi * q)) ** 1.5), max(0, t - 0.3), g)
gust(0.3, 0.4); gust(tTear, 0.8); gust(tRip, 0.7); gust(tClimb, 0.5); boom(tFire - .65, 0.7); gust(tFire - .4, 0.5)
for i in range(16): put(fx, noise(0.07, 80, 3200, lambda q: np.exp(-q * 7)), tShell - .1 + i * 0.09, 0.42)       # cannon
for i in range(5): boom(tShell + .2 + i * .22, 0.4); put(fx, wh(2.31, 0.2), tShell + .2 + i * .22, 0.35)
gust(B[3] + .9, 0.35)
for i in range(7): cloth(B[5] + .1 + i * .3, 0.12)
put(fx, noise(max(.5, tCof - .6 - B[6]), 1800, 9000, lambda q: np.minimum(1, q * 12) * (1 - q * .3)), B[6] + .1, 0.20, fade=0.15)      # extinguisher
put(fx, noise(0.3, 400, 3000, lambda q: np.sin(np.pi * q)), tCof - .1, 0.25); put(fx, noise(1.0, 3000, 10000, lambda q: np.exp(-q * 3)), tCof + .25, 0.22)     # splash, sizzle
put(fx, wh(3.4, 0.3), tJump - .4, 0.4)
for a in (tRope - .1, tRope + .1): put(fx, noise(0.22, 900, 4200, lambda q: np.sin(np.pi * q)), a, 0.16)
put(fx, wh(2.31, 0.3), tClimb - .3, 0.45)
for a in (tPun, tPun + .95, tStep - .1, tHand - .05): cloth(a, 0.75)
for a in np.arange(B[11] + .1, B[12] - .3, 0.52): cloth(float(a), 0.28)
put(fx, noise(0.8, 900, 6000, lambda q: np.exp(-q * 3)), tPush, 0.4); boom(tPush, 0.4); put(fx, noise(1.1, 2500, 9000, lambda q: np.exp(-q * 3)), tOut - .2, 0.25)
for i in range(6): cloth(tRip + i * .10, 0.36 * (1 - i * .13))
for a in np.arange(B[14] + .15, hC, 0.4): cloth(float(a), 0.2)
for i, f in enumerate((784, 988, 1175)): put(fx, chime(f, 1.4), tMed - .3 + i * .1, 0.09)
for i in range(9): boom(B[16] + .2 + i * .42 + .15 * rng.random(), 0.28)
for a in (tJ2 - .45, tJ2 - .15): gust(a, 0.3); cloth(a + .5, 0.2)
# music made here: a low heartbeat and a tight string figure in D minor; warm chords when they are home; one slow line at the end
def pad(ms, sec, g0=1.0):
    q = np.arange(int(sec * SR)) / SR; w = 0
    for m in ms:
        f = MID(m)
        for dt in (-0.35, 0, 0.35): w = w + sum(np.sin(2 * np.pi * (f + dt) * k * q + k * dt) / k ** 1.5 for k in range(1, 7))
    w = w * np.minimum(1, q / 0.5) * np.minimum(1, (sec - q) / 0.5); w = (w / np.abs(w).max()).astype(np.float32) * g0; return np.stack([w, w * 0.93], 1)
DM = [[38, 50, 57, 62, 65], [34, 46, 53, 58, 62], [41, 53, 57, 60, 65], [45, 52, 57, 61, 64]]; DJ = [[41, 53, 57, 60, 65], [36, 48, 55, 60, 64], [38, 50, 57, 62, 65], [34, 46, 53, 58, 62]]; FIG = [2, 3, 4, 3, 2, 3, 4, 3]
bt = 60 / 126 / 2; k, t = 0, 0.0
while t < END - .4:
    calm = B[1] <= t < B[3] - .2; home = hC <= t < B[16] - .1; last = t >= tStay - .75; hush = B[9] - .1 <= t < tPun - .1 or tJump - .1 < t < B[8]; c = (DJ if home or calm else DM)[(k // 16) % 4]
    if k % 16 == 0 and not last: put(mus, pad(c[1:4], min(bt * 16 + .5, END - t)), t, 0.20 if home else 0.13)
    if last:
        pass
    elif home or calm:
        if k % 2 == 0: pluck(mus, c[1 + (k // 2) % 4], t, 0.22, 1.6, 0.997)
    elif not hush:
        pluck(mus, c[FIG[k % 8]], t, 0.20 if k % 4 else 0.30, 0.35, 0.97)
        if k % 4 == 0: put(mus, noise(0.22, 35, 120, lambda q: np.exp(-q * 5)), t, 0.55); pluck(mus, c[0], t, 0.38, 0.6, 0.985)
    t += bt; k += 1
L0 = tStay - .75; put(mus, pad([38, 45, 53], END - L0), L0, 0.20)
for i, m in enumerate((74, 72, 69, 65, 67, 62)):
    if L0 + .2 + i * .62 < END - .5: pluck(mus, m, L0 + .2 + i * .62, 0.42, 2.4, 0.998)

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/ward/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.34,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.52,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
