"""Sound for "If a Moose Charges You" -> reels3/wild/audio/mix.wav  (27 Dec 2026)
python3 reels3/wild/sound.py"""
import json, os, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
shots = json.load(open(os.path.join(REPO, 'witness/moose/shots.json')))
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
TLD = json.load(open(os.path.join(REPO, 'previews/witness/moose/v31/timeline.json')))['lines']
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

def T(i, w, n=1):
    k = 0
    for q in TLD[i]['words']:
        if ''.join(c for c in q['w'].lower() if c.isalnum()) == w.replace("'", ''):
            k += 1
            if k == n: return q['s']
    print('NO WORD', i, w); return TLD[i]['start']
def env(n, a, d): x = np.arange(n) / SR; return np.minimum(1, x / a) * np.exp(-x * d)
def st(w, r=1.0): w = (w / (np.abs(w).max() or 1)).astype(np.float32); return np.stack([w, w * r], 1)
snow = load(os.path.join(OGA, 'SnowWalk.ogg'))
put(fx, noise(END + .5, 180, 1100, lambda q: .55 + .45 * np.sin(q * 38) * np.sin(q * 13 + 1)), 0, .07)
def crunch(t, g=0.4, heavy=0):      # a step in snow: dry squeak plus body weight
    put(fx, noise(0.13 + .05 * heavy, 1200, 7500, lambda q: np.sin(np.pi * np.minimum(1, q * 2.2)) * np.exp(-q * 3) * (0.55 + 0.45 * np.sign(np.sin(q * 190)))), t, g * .55)
    put(fx, snow[int(.02 * SR):int(.34 * SR)], t, g * .5)
    put(fx, noise(0.16, 45 if heavy else 90, 260, lambda q: np.exp(-q * 6)), t, g * (1.5 if heavy else .6))
def steps(t0, t1, dt, g=0.4, heavy=1):
    t = t0; k = 0
    while t < t1: crunch(t + .012 * rng.random(), g * (1 if k % 2 else .8), heavy); t += dt; k += 1
def snort(t, g=0.4): put(fx, noise(0.42, 250, 3200, lambda q: np.minimum(1, q * 14) * np.exp(-q * 5) * (0.8 + 0.2 * np.sin(q * 140))), t, g); put(fx, noise(0.3, 70, 220, lambda q: np.exp(-q * 6)), t, g * .7)
def voice_like(f0, f1, sec, forms, rough=0.25, a=0.05, d=2.0):   # animal voice: buzzing cords through a throat
    n = int(sec * SR); x = np.arange(n) / SR; f = np.linspace(f0, f1, n) * (1 + rough * .10 * lfilter([.02], [1, -.98], rng.standard_normal(n))); ph = np.cumsum(f) / SR; w = 2 * (ph % 1) - 1; w = w * (1 - rough + rough * np.sin(2 * np.pi * f0 * .5 * x)) + rough * .5 * rng.standard_normal(n); out = 0
    for F, bw, amp in forms:
        r = np.exp(-np.pi * bw / SR); out = out + amp * lfilter([1 - r], [1, -2 * r * np.cos(2 * np.pi * F / SR), r * r], w)
    return st(out * env(n, a, d) * np.minimum(1, (sec - x) / .08))
grunt = voice_like(95, 62, .75, [(320, 90, 1), (820, 130, .5), (1500, 250, .2)], .35, .06, 2.2)
growl = voice_like(74, 58, 1.5, [(260, 80, 1), (640, 120, .7), (1300, 240, .3)], .75, .22, 1.0)
bark = voice_like(420, 240, .17, [(700, 160, 1), (1500, 240, .9), (2600, 400, .4)], .45, .008, 11)
def hit(t, g=.6): put(fx, noise(.45, 35, 180, lambda q: np.exp(-q * 6)), t, g); put(fx, noise(.12, 400, 4500, lambda q: np.exp(-q * 7)), t, g * .5)
def whoosh(t, g=.25): put(fx, noise(.36, 500, 5000, lambda q: np.sin(np.pi * q) ** 2), max(0, t - .18), g)
def pop(t, g=.22):
    n = int(.12 * SR); x = np.arange(n) / SR; put(fx, st(np.sin(2 * np.pi * (380 * x + 1400 * x * x)) * np.exp(-x * 32)), t, g)
# scene by scene, same word times as the picture
c = [T(0, 'slowly') - .05, T(0, 'it') - .05, T(0, 'friend') - .25]
steps(.1, c[0], .42, .5); steps(c[0], c[1], .40, .7); snort(c[1] + .1, .4); snort(.5, .25)
aE, aH, aL = T(1, 'laid') - .1, T(1, 'stands') - .15, T(1, 'licks') - .25
for t in (aE, aH, aL): pop(t)
put(fx, noise(.6, 900, 5000, lambda q: np.sin(np.pi * q) * .8), aH, .16); put(fx, grunt, aE + .2, .30)
for k in range(2): put(fx, noise(.22, 500, 2600, lambda q: np.sin(np.pi * q)), aL + .15 + k * .6, .22)
tC = T(2, 'it') - .05; u = B[2]
while u < tC: put(fx, noise(.34, 300, 5000, lambda q: np.abs(np.sin(np.pi * q)) ** 1.5), u + .25, .42); hit(u + .5, .22); u += .67
snort(B[2] + .2, .5); put(fx, grunt, tC - .15, .6); steps(tC, B[3], .155, .8); hit(tC, .5)
n3, e3 = T(3, 'never') - .1, T(3, 'everyone') - .05
steps(B[3] + .1, e3, .5, .45); put(fx, growl, B[3] + .15, .55); put(fx, growl, n3 - .3, .35); pop(n3 + .05)
r4 = T(4, 'run') - .12; steps(B[4], r4, .2, .55); hit(r4, .5); steps(r4, B[5], .15, .75); steps(r4 + .05, B[5], .19, .3, 0); put(fx, grunt, r4 + .1, .4); pop(r4 + .06)
s5a, s5b = T(5, 'it', 2), T(5, 'so') - .05
t = B[5] + .15
while t < s5a - .1: put(fx, noise(.10, 900, 6000, lambda q: np.exp(-q * 5)), t, .16); t += .24
pop(T(5, 'eat') - .15); snort(s5a + .5, .9); put(fx, grunt, s5a + .15, .5); steps(s5b, s5b + 1.1, .16, .6); steps(s5b, B[6], .19, .32, 0); steps(s5b + 1.15, s5b + 1.8, .33, .4); pop(T(5, "won't") - .1)
g6, o6 = T(6, 'get') - .05, T(6, 'or') - .1
steps(B[6], g6, .16, .55); steps(B[6], g6 + .7, .19, .32, 0); pop(T(6, 'open') - .1); pop(T(6, 'car') - .15); pop(o6 + .1); snort(g6 + .9, .4); snort(o6 + .4, .4)
steps(B[7], B[8], .17, .5); steps(B[7] + .05, B[8], .21, .32, 0); pop(T(7, 'faster') - .1); put(fx, grunt, B[7] + 1.0, .35)
d8, k8 = T(8, "don't") - .3, T(8, 'curl') - .05
steps(B[8], B[8] + .3, .12, .8); hit(B[8] + .26, 1.0); whoosh(B[8] + .3, .5); crunch(B[8] + .95, .9, 1); snort(d8 + .3, .5); snort(k8 + 1.6, .35)
for q in ('curl', 'cover', 'keep'): pop(T(8, q) - .1)
hit(T(9, 'soon') - .05, .45); at9 = T(9, 'attack') - .35; put(fx, grunt, at9 - .1, .5); w9 = T(9, 'wait') - .05; steps(at9, w9, .155, .75); steps(w9 + .1, B[10], .42, .30)
s10, a10 = T(10, 'stay') - .05, T(10, 'a', 2) - .05
put(fx, bark, B[10] + .25, .35)
steps(s10, a10, .5, .28, 0); t = a10 + .1
while t < B[11] - .1: put(fx, bark, t, .5); t += .42
snort(a10 + .5, .5); pop(T(10, 'enemy') - .15)
pop(T(11, 'more') - .15); pop(T(11, 'bears') - .15); put(fx, grunt, B[11] + .4, .25)
b12, m12 = T(12, 'bear') - .1, T(12, 'moose') - .1
put(fx, growl, b12 + .1, .45); steps(m12, END, .42, .5); snort(m12 + .3, .4); pop(T(12, "don't") - .1); hit(T(12, 'run', 2), .5)
for i in range(1, 13): whoosh(B[i], .16)
# music made here: sneaky plucked bass and marimba, drums join when it charges
def mar(m, sec=.5):
    n = int(sec * SR); x = np.arange(n) / SR; f = MID(m); return st(np.sin(2 * np.pi * f * x) * np.exp(-x * 7) + .35 * np.sin(2 * np.pi * f * 3.93 * x) * np.exp(-x * 22) + .1 * np.sin(2 * np.pi * f * 9.2 * x) * np.exp(-x * 45), .9)
MC = {}
def mm(m, t, g):
    if m not in MC: MC[m] = mar(m)
    put(mus, MC[m], t, g)
def kick(t, g): put(mus, noise(.2, 35, 110, lambda q: np.exp(-q * 6)), t, g)
def snare(t, g): put(mus, noise(.12, 900, 7000, lambda q: np.exp(-q * 7)), t, g)
FAST = [(tC, B[3]), (r4, s5a), (s5b, T(5, "won't") + .4), (B[6], g6), (B[7], B[8] + .5), (at9, w9), (T(12, 'moose') - .1, END)]
BASS = [40, 40, 43, 38]; TOP = [64, 67, 71, 70, 67, 64, 63, 59]
bt = 60 / 116 / 2; k = 0; t = 0.0
while t < END - .2:
    fast = any(a <= t < b for a, b in FAST); br = BASS[(k // 16) % 4]; calm = B[10] <= t < s10 or B[5] <= t < s5a
    if k % 4 == 0 or (fast and k % 2 == 0): pluck(mus, br + (12 if k % 8 == 4 else 0), t, .5, .5, .985)
    n = TOP[k % 8] + (br - 40)
    if fast or k % 8 in (0, 3, 5, 6): mm(n + (1 if calm and k % 8 == 6 else 0), t, .30 if not fast else .24)
    if fast:
        if k % 4 == 0: kick(t, .8)
        if k % 4 == 2: snare(t, .22)
        snare(t + bt / 2, .07)
    elif k % 8 == 4: snare(t, .08)
    t += bt; k += 1

os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
tmp = os.path.join(ROOT, 'audio')
def wav(a, p): subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', p], input=np.clip(a, -1, 1).astype(np.float32).tobytes(), check=True)
wav(fx, os.path.join(tmp, 'fx.wav')); wav(mus, os.path.join(tmp, 'mus.wav'))
voice = os.path.join(REPO, 'previews/witness/moose/v31/voice.flac')   # voice 31 (Qwen3 British narrator)
# voice compressed + lifted; music ducks hard under it; fx duck lightly; loudness -14 LUFS
# VOICE FIRST (person 21 Dec: music/fx drowned the voice): bed low + hard duck + 2.8 kHz dip; voice compressed and lifted
WTS = os.environ.get('WTS', '1 1 1'); LN = '' if os.environ.get('NOLN') else ',loudnorm=I=-14:TP=-1.5:LRA=7'
fc = ('[0:a]aformat=channel_layouts=stereo,volume=-7.6dB,apad,asplit=3[v][vk][vk2];[1:a]adelay=60:all=1,volume=0.205,equalizer=f=2800:t=q:w=1.2:g=-6[m0];[m0][vk]sidechaincompress=threshold=0.008:ratio=20:attack=5:release=450:makeup=1[md];'
      '[2:a]adelay=60:all=1,volume=0.31,equalizer=f=2800:t=q:w=1.2:g=-4[f0];[f0][vk2]sidechaincompress=threshold=0.01:ratio=8:attack=5:release=300[fd];'
      '[v]highpass=f=90,acompressor=threshold=0.06:ratio=4:attack=4:release=120:makeup=2.6,equalizer=f=3000:t=q:w=1.5:g=2[v2];'
      f'[md][fd][v2]amix=inputs=3:normalize=0:weights={WTS}{LN}[o]')
OUT = os.environ.get('OUT', os.path.join(tmp, 'mix.wav'))
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', voice, '-i', os.path.join(tmp, 'mus.wav'), '-i', os.path.join(tmp, 'fx.wav'),
                '-filter_complex', fc, '-map', '[o]', '-ar', '48000', '-t', f'{END + 0.3:.3f}', OUT], check=True)
os.remove(os.path.join(tmp, 'fx.wav')); os.remove(os.path.join(tmp, 'mus.wav'))
print('mix', round(END, 2))
