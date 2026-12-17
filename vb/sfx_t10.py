"""Synthesised sound for the 10 s Villers-Bocage test (no samples, no AI). 48 kHz stereo wav.
Tiger engine (Maybach V12 rumble) that grows as it nears, track clatter at wheel rate, fire crackle, turret traverse whine,
distant MG bursts, low drone + heartbeat, hits on cuts. Usage: python3 vb/sfx_t10.py out.wav"""
import numpy as np, sys, wave
SR = 48000; D = 10.0; n = int(SR * D); t = np.arange(n) / SR; rng = np.random.default_rng(7)
CUT2, CUT3 = 86 / 24, 163 / 24
def lp(x, a):   # one-pole low-pass, a = cutoff Hz
    k = np.exp(-2 * np.pi * a / SR); y = np.empty_like(x); s = 0.0
    for i in range(len(x)): s = (1 - k) * x[i] + k * s; y[i] = s
    return y
def lpf(x, a):  # fast FFT brickwall-ish low-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / a) ** 4); return np.fft.irfft(X, len(x))
def bpf(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x))
def env(t0, a, d):  # attack/decay envelope
    e = np.zeros(n); i0 = int(t0 * SR); m = np.arange(n - i0) / SR; e[i0:] = np.minimum(m / max(a, 1e-4), 1) * np.exp(-m / d); return e
# Tiger distance -> loudness per cut (camera distance from scene)
x = 46.0 - 2.6 * t + 0.9 * (1 - np.exp(-t))
dist = np.where(t < CUT2, x - (5 + 0.75 * t), np.where(t < CUT3, 8.5, np.hypot(x - 11, 4.8)))
near = np.clip(9.0 / dist, 0.15, 1.0)
# engine: firing frequency ~ 2400 rpm V12 -> rumble 40 Hz family, slow wobble
f0 = 38 + 3 * np.sin(2 * np.pi * 0.4 * t); ph = 2 * np.pi * np.cumsum(f0) / SR
eng = sum(np.sin(k * ph + rng.uniform(0, 6)) / k ** 0.8 for k in range(1, 12))
eng *= 1 + 0.5 * np.sin(ph * 0.5)   # uneven firing
e0 = eng + 0.4 * lpf(rng.standard_normal(n), 300); eng = lpf(e0, 260) * (1 - near) + lpf(e0, 1150) * near
eng *= near ** 1.2 * 0.35
# exhaust roar band
roar = bpf(rng.standard_normal(n), 60, 400) * 0.25 * near ** 1.4 * (1 + 0.4 * np.sin(2 * np.pi * 7 * t))
# track clatter: link hits at link rate (2.6 m/s / 0.13 m pitch = 20/s), squeal
clat = np.zeros(n); rate = 20.0
for k in range(int(D * rate)):
    tk = k / rate + rng.uniform(-0.006, 0.006); i = int(tk * SR)
    if i >= n - 2000: break
    g = rng.uniform(0.5, 1.0); L = 1400; m = np.arange(L) / SR
    clat[i:i + L] += g * np.sin(2 * np.pi * rng.uniform(900, 1700) * m) * np.exp(-m / 0.006) + g * 0.6 * rng.standard_normal(L) * np.exp(-m / 0.003)
clat = bpf(clat, 300, 6000) * 0.22 * near ** 1.6
sq = np.sin(2 * np.pi * np.cumsum(2100 + 180 * np.sin(2 * np.pi * 0.7 * t)) / SR) * (0.5 + 0.5 * np.sin(2 * np.pi * 0.31 * t)) ** 4 * 0.025 * near ** 2
# fire crackle near the burning Cromwell (loud in cut 1 and cut 3)
firegain = np.where(t < CUT2, 0.55, np.where(t < CUT3, 0.25, 1.0))
fire = bpf(rng.standard_normal(n), 80, 900) * 0.18 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.9 * t))
pops = np.zeros(n)
for k in range(int(D * 26)):
    i = int(rng.uniform(0, D) * SR); L = 300; m = np.arange(min(L, n - i)) / SR
    pops[i:i + len(m)] += rng.uniform(0.2, 1.0) * rng.standard_normal(len(m)) * np.exp(-m / 0.0015)
fire = (fire + bpf(pops, 1200, 9000) * 0.5) * firegain
# turret traverse whine (cut 2 search and cut 3 swing)
mv = np.where((t > CUT2) & (t < CUT3), np.abs(np.cos((t - CUT2) / 3.2 * np.pi)), 0.0)
mv += np.where(t > 7.9, np.clip(np.sin(np.clip((t - 7.9) / 1.6, 0, 1) * np.pi), 0, 1), 0.0)
wh = (np.sin(2 * np.pi * np.cumsum(330 + 140 * mv) / SR) + 0.3 * np.sin(2 * np.pi * np.cumsum(660 + 280 * mv) / SR)) * mv * 0.06
gear = bpf(rng.standard_normal(n), 1500, 4000) * mv * 0.03
# distant MG bursts and a far gun thump (the battle elsewhere in town)
mg = np.zeros(n)
for (t0, cnt) in ((1.2, 9), (5.1, 7)):
    for k in range(cnt):
        i = int((t0 + k * 0.075) * SR); L = 4000; m = np.arange(L) / SR
        mg[i:i + L] += (rng.standard_normal(L) * np.exp(-m / 0.012) + np.sin(2 * np.pi * 140 * m) * np.exp(-m / 0.03))
mg = lpf(mg, 1800) * 0.12
far = np.zeros(n); i = int(2.6 * SR); L = SR; m = np.arange(L) / SR
far[i:i + L] = (np.sin(2 * np.pi * 45 * m) + 0.6 * lpf(rng.standard_normal(L), 200)) * np.exp(-m / 0.45) * 0.4
# music bed: low drone, minor second rub, heartbeat; build to the final gun swing
drone = (np.sin(2 * np.pi * 55 * t) + 0.5 * np.sin(2 * np.pi * 58.3 * t) + 0.25 * np.sin(2 * np.pi * 110 * t)) * (0.05 + 0.05 * t / D)
hb = np.zeros(n)
beats = [0.4]
while beats[-1] < 9.2: beats.append(beats[-1] + max(0.5, 0.85 - 0.04 * len(beats)))   # heart speeds up
for tk in beats:
    for off, g in ((0, 1.0), (0.17, 0.6)):
        i = int((tk + off) * SR); L = 6000
        if i + L < n: m = np.arange(L) / SR; hb[i:i + L] += g * np.sin(2 * np.pi * 52 * m) * np.exp(-m / 0.06)
hb *= 0.35 * (0.4 + 0.6 * t / D)
# cut hits: whoosh into each cut, deep impact when the gun stops on us
hits = np.zeros(n)
for tc in (CUT2, CUT3):
    w = bpf(rng.standard_normal(n), 200, 3000) * np.exp(-((t - tc + 0.12) / 0.12) ** 2) * 0.25; hits += w
imp = env(9.5, 0.005, 0.9) * (np.sin(2 * np.pi * 38 * t) + 0.5 * lpf(rng.standard_normal(n), 150)) * 0.9
hits += imp
mix = eng + roar + clat + sq + fire + wh + gear + mg + far + drone + hb + hits
mix *= np.minimum(1, t / 0.08) * np.minimum(1, (D - t) / 0.25)
# stereo: fire left in cut 3 is right side of frame; slight width by decorrelated noise delay
L_ = mix + 0.15 * np.roll(fire, 240); R_ = mix + 0.15 * np.roll(clat, 180)
st = np.stack([L_, R_], 1); st /= np.abs(st).max() * 1.12
with wave.open(sys.argv[1], "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", sys.argv[1])
