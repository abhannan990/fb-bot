"""Sound for the Eagle 7 sample: music bed (Death Is Just Another Path, Otto Halmen, CC-BY 3.0) + sound effects made here
(gun shots, armour impacts, engine rumble, track squeal, typewriter, film projector, shutter cuts, x-ray shimmer) + Lewis voice.
python3 sound.py -> audio/mix.wav"""
import json, subprocess, numpy as np, os
SR = 48000; H = os.path.dirname(os.path.abspath(__file__)); rng = np.random.default_rng(7)
TL = json.load(open(f'{H}/src/tl.json')); B = TL['beats']; END = B[-1]['start'] + B[-1]['dur']; N = int(END * SR) + SR
def load(p, ss=0.0, d=None):
    a = ['ffmpeg', '-v', 'error', '-ss', str(ss), '-i', p] + (['-t', str(d)] if d else []) + ['-ac', '1', '-ar', str(SR), '-f', 'f32le', '-']
    return np.frombuffer(subprocess.run(a, capture_output=True, check=True).stdout, np.float32).copy()
def env(n, a=0.005, r=0.3):
    t = np.arange(n) / SR; return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / r)
def lp(x, k):   # one-pole low pass, k in 0..1 (smaller = darker)
    y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s += k * (x[i] - s); y[i] = s
    return y
def lpf(x, hz):   # fast FFT low pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f > hz] *= np.exp(-(f[f > hz] - hz) / (hz * 0.3)); return np.fft.irfft(X, len(x)).astype(np.float32)
def hpf(x, hz):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X[f < hz] *= (f[f < hz] / hz) ** 2; return np.fft.irfft(X, len(x)).astype(np.float32)
fx = np.zeros(N, np.float32)
def add(t, s, g=1.0):
    i = int(t * SR); j = min(N, i + len(s)); fx[i:j] += g * s[:j - i]
noise = lambda d: rng.standard_normal(int(d * SR)).astype(np.float32)
db = lambda d: 10 ** (d / 20)

def gun():      # 90 mm tank gun: sharp crack + deep boom + long tail
    d = 2.6; n = int(d * SR); t = np.arange(n) / SR
    crack = hpf(noise(d), 1500) * env(n, 0.0005, 0.03)
    boom = lpf(noise(d), 160) * env(n, 0.003, 0.35) * 9 + np.sin(2 * np.pi * (48 - 18 * t) * t) * env(n, 0.002, 0.25) * 0.9
    tail = lpf(noise(d), 600) * env(n, 0.05, 0.9) * 0.6
    s = crack * 1.2 + boom + tail; return s / np.abs(s).max()
def clang():    # shell hitting armour: metallic ring + thud
    d = 1.2; n = int(d * SR); t = np.arange(n) / SR
    ring = sum(np.sin(2 * np.pi * f * t) * np.exp(-t / dd) for f, dd in [(612, 0.25), (947, 0.18), (1388, 0.12), (2210, 0.07)])
    s = ring * 0.35 + lpf(noise(d), 300) * env(n, 0.001, 0.12) * 5 + hpf(noise(d), 2500) * env(n, 0.0005, 0.02); return s / np.abs(s).max()
def rumble(d, f0=32):   # idling tank engine
    n = int(d * SR); t = np.arange(n) / SR; fire = (np.sin(2 * np.pi * f0 * t) > 0.6).astype(np.float32)
    s = lpf(fire * (1 + 0.3 * noise(d)), 220) + lpf(noise(d), 90) * 0.8; fade = np.minimum(1, np.minimum(t / 0.6, (d - t) / 0.8)); s = s * fade; return s / np.abs(s).max()
def tracks(d):  # moving tank: engine up + squeaky track links
    n = int(d * SR); t = np.arange(n) / SR; s = rumble(d, 44) * 0.8
    for k in np.arange(0.1, d - 0.2, 0.11): m = int(k * SR); L = int(0.05 * SR); s[m:m + L] += (hpf(noise(0.05), 2000) * env(L, 0.001, 0.012) * 0.25)[:len(s[m:m + L])]
    sq = np.sin(2 * np.pi * (1900 + 200 * np.sin(2 * np.pi * 0.7 * t)) * t) * 0.05 * (0.5 + 0.5 * np.sin(2 * np.pi * 1.3 * t)); return (s + sq) * np.minimum(1, np.minimum(t / 0.5, (d - t) / 0.6))
def tick(g=1.0):
    n = int(0.04 * SR); return hpf(noise(0.04), 3000) * env(n, 0.0005, 0.006) * g
def key():      # typewriter key
    n = int(0.09 * SR); t = np.arange(n) / SR; return (hpf(noise(0.09), 1800) * env(n, 0.0005, 0.01) + np.sin(2 * np.pi * 180 * t) * env(n, 0.001, 0.02) * 0.6) * 0.8
def whoosh(d=0.35):
    n = int(d * SR); t = np.arange(n) / SR; e = np.sin(np.pi * t / d) ** 2; return lpf(noise(d), 2500) * e * 0.5
def projector(d):
    n = int(d * SR); t = np.arange(n) / SR; clk = np.zeros(n, np.float32)
    for k in np.arange(0, d, 1 / 24): m = int(k * SR); clk[m:m + 200] += hpf(noise(200 / SR), 2500)[:len(clk[m:m + 200])] * np.exp(-np.arange(min(200, n - m)) / 40)
    s = clk * 0.5 + np.sin(2 * np.pi * 96 * t) * 0.05 + lpf(noise(d), 900) * 0.08; return s * np.minimum(1, np.minimum(t / 0.3, (d - t) / 0.5))
def shimmer(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 300 + 900 * t / d; s = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.15 + hpf(noise(d), 5000) * 0.04
    return s * np.sin(np.pi * t / d)
def thud():
    n = int(0.5 * SR); t = np.arange(n) / SR; return np.sin(2 * np.pi * 55 * t) * env(n, 0.002, 0.12) + lpf(noise(0.5), 200) * env(n, 0.001, 0.08) * 2
def crackle(d):  # fire crackle on the burning-tank photo
    n = int(d * SR); s = lpf(noise(d), 400) * 0.25
    for k in rng.uniform(0, d, int(d * 14)): m = int(k * SR); L = int(0.02 * SR); s[m:m + L] += (hpf(noise(0.02), 1200) * env(L, 0.0005, 0.004) * rng.uniform(0.3, 1.2))[:len(s[m:m + L])]
    t = np.arange(n) / SR; return s * np.minimum(1, np.minimum(t / 0.4, (d - t) / 0.6))

bs = [b['start'] for b in B]; bd = [b['dur'] for b in B]
# beat cuts: soft whoosh into each beat
for i in range(1, len(B)): add(bs[i] - 0.18, whoosh(), db(-19))
# 0 cold open: distant boom, fire crackle, typed place + date
add(0.0, gun(), db(-16)); add(0.0, crackle(bs[1] - 0.3), db(-25))
for j in range(14): add(0.15 + j * 0.75 / 14, key(), db(-24))
for j in range(12): add(0.8 + j * 0.7 / 12, key(), db(-24))
add(bs[0] + max(2.4, bd[0] - 1.6), whoosh(0.6), db(-12))
# 1 the Panther waits: engine idling under the sketch
add(bs[1] + bd[1] * 0.5 + 0.3, rumble(bd[1] * 0.5 + 0.6), db(-25))
# 2 Sherman x-ray: shimmer, station ticks, three dark tags
add(bs[2] + 1.1, shimmer(1.3), db(-18))
for j in range(5): add(bs[2] + 2.5 + j * 0.15, tick(), db(-16))
for j in range(3): add(bs[2] + bd[2] - 2.6 + (0.35 + j * 0.12 + 0.2) * 2.0, thud(), db(-19))
# 3 twenty Pershings: rapid ticks, the lit one
g0 = bs[3] + max(1.8, bd[3] * 0.52) + 0.2
for j in range(20): add(g0 + j / 14, tick(), db(-18))
# 4 roster: typewriter ding + pen
add(bs[4] + bd[4] - 1.6, thud(), db(-19))
# 5 / 8 film projector
add(bs[5], projector(bd[5] * 0.6), db(-21)); add(bs[8], projector(3.8), db(-22))
# 6 Eagle 7 drives up and turns the corner
add(bs[6] + 0.1, tracks(bd[6] * 0.7), db(-24)); add(bs[6] + bd[6] - 1.5, thud(), db(-19))
# 7 three shots + hits
for s in [0.304, 0.8, 0.915]:
    t0 = bs[7] + s * bd[7]; add(t0, gun(), db(-4)); add(t0 + 0.18, clang(), db(-9))
voice = load(f'{H}/audio_voice.wav'); voice = np.pad(voice, (0, max(0, N - len(voice))))[:N]
mus = load(f'{H}/../mus/death.ogg', 0.0, END + 0.5); mus = np.pad(mus, (0, max(0, N - len(mus))))[:N]
t = np.arange(N) / SR; mus *= np.clip((END - t) / 3.0, 0, 1) * np.clip(t / 0.4, 0, 1)
# duck music under the voice (10:1-ish), and under the shots
venv = np.convolve(np.abs(voice), np.ones(int(0.12 * SR)) / int(0.12 * SR), 'same'); duck = np.where(venv > 0.01, db(-9), 1.0)
duck = np.convolve(duck, np.ones(int(0.25 * SR)) / int(0.25 * SR), 'same')
mix = voice * (0.0 if os.environ.get('NOV') else 1.0) + mus * db(-12) * duck + fx * 0.9
mix = mix if os.environ.get('NOV') else mix / max(1e-6, np.abs(mix).max()) * 0.95
if os.environ.get('NOV'): np.save('/tmp/bed.npy', mix); np.save('/tmp/voi.npy', voice); raise SystemExit
os.makedirs(f'{H}/audio', exist_ok=True)
raw = f'{H}/audio/raw.f32'; mix.astype(np.float32).tofile(raw)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', raw, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', str(SR), '-ac', '2', f'{H}/audio/mix.wav'], check=True)
os.remove(raw); print('mix', round(END, 2), 's')
