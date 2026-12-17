"""Synth sound bed for the Villers-Bocage minute (no samples, no AI). Writes 48 kHz stereo wav of length D.
Sections follow the edit in vb/edit_minute.json. Usage: python3 vb/sfx_minute.py edit.json t10_mix.wav out.wav"""
import numpy as np, sys, wave, json
SR = 48000; E = json.load(open(sys.argv[1])); D = E["total"]; n = int(SR * D); t = np.arange(n) / SR; rng = np.random.default_rng(11)
SEG = {s["name"]: (s["t0"], s["t1"]) for s in E["segs"]}
def win(a, b, fade=0.15): return np.clip((t - a) / fade, 0, 1) * np.clip((b - t) / fade, 0, 1)
def bpf(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x))
def env(t0, a, d): u = t - t0; return np.where(u < 0, 0, np.minimum(u / max(a, 1e-4), 1) * np.exp(-np.maximum(u, 0) / d))
noise = lambda: rng.standard_normal(n)
out = np.zeros(n)
# ---- music: low drone in D minor, a pulse that builds, string swell into the attack ----
def tone(f, amp): return amp * (np.sin(2 * np.pi * f * t) + 0.35 * np.sin(4 * np.pi * f * t) + 0.12 * np.sin(6 * np.pi * f * t))
cal = win(0, SEG["pan"][0] + 1.0, 1.5)        # calm part
ten = win(SEG["pan"][0], D, 2.5)              # tension from the pan on
import os
NOM = os.environ.get("NOMUSIC") == "1"
if not NOM: out += (tone(73.4, 0.05) + tone(110, 0.03) + tone(146.8, 0.02)) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.08 * t)) * (cal * 0.8 + ten * 0.5)
if not NOM: out += (tone(77.8, 0.035) + tone(116.5, 0.02)) * ten * np.clip((t - SEG["pan"][0]) / 8, 0, 1)   # minor-second rub = dread
# map section: march-like low drum pulse
for k in (np.arange(0.5, SEG["map"][1], 0.75) if not NOM else []):
    out += 0.28 * env(k, 0.004, 0.12) * np.sin(2 * np.pi * 55 * t) * (0.5 + 0.5 * (k % 1.5 < 0.1))
# heartbeat from the hill to the attack
for k in np.arange(SEG["hill"][0], SEG["fire"][0], 0.78):
    out += 0.3 * (env(k, 0.003, 0.06) + 0.6 * env(k + 0.17, 0.003, 0.06)) * np.sin(2 * np.pi * 50 * t)
# big low hit + riser before the first shot
rise = np.clip((t - (SEG["fire"][0] - 2.0)) / 2.0, 0, 1) * (t < SEG["fire"][0] + 0.75)
out += bpf(noise(), 300, 5000) * rise ** 2 * 0.08
# ---- ambience ----
wind = bpf(noise(), 80, 900) * 0.035 * (0.7 + 0.3 * np.sin(2 * np.pi * 0.13 * t))
out += wind * (win(SEG["street"][0], D) + 1.5 * win(SEG["hill"][0], SEG["fire"][0]))
# birds in the calm town (chirps)
for k in range(26):
    t0 = rng.uniform(SEG["street"][0], SEG["pan"][1] - 1); f0 = rng.uniform(2800, 4200)
    for j in range(rng.integers(2, 5)):
        tt = t0 + j * 0.11; u = t - tt; m = (u > 0) & (u < 0.08)
        out += np.where(m, 0.03 * np.sin(2 * np.pi * (f0 + 9000 * np.maximum(u, 0)) * np.maximum(u, 0)) * np.sin(np.pi * np.clip(u / 0.08, 0, 1)), 0)
# idling Cromwell engines in the street
ph = 2 * np.pi * np.cumsum(31 + 1.5 * np.sin(2 * np.pi * 0.3 * t)) / SR
idle = sum(np.sin(k * ph) / k for k in range(1, 8)) * 0.05
out += bpf(idle, 25, 400) * win(SEG["street"][0], SEG["pan"][1], 0.4)
# distant guns during the map
for k in (2.2, 4.9, 8.4, 10.6): out += 0.25 * env(k, 0.01, 0.6) * bpf(noise(), 30, 180)
# ---- Tiger on the hill: engine coughs to life, rumble, turret whine ----
h0 = SEG["hill"][0]
for k in range(3): out += 0.25 * env(h0 + 1.0 + k * 0.18, 0.005, 0.12) * bpf(noise(), 40, 400)
ph2 = 2 * np.pi * np.cumsum(36 + 4 * np.clip((t - h0 - 1.4) / 1.5, 0, 1)) / SR
tig = sum(np.sin(k * ph2 + k) / k ** 0.8 for k in range(1, 10)) * (1 + 0.4 * np.sin(ph2 * 0.5))
out += bpf(tig, 25, 700) * 0.12 * win(h0 + 1.3, SEG["fire"][0], 0.5)
h2 = SEG["hill2"]; mv = win(h2[0] + 0.5, h2[0] + 2.7, 0.3)
out += (np.sin(2 * np.pi * np.cumsum(300 + 120 * mv) / SR) * 0.05 + bpf(noise(), 1500, 4000) * 0.02) * mv
# ---- the 88 fires ----
f0 = SEG["fire"][0] + 0.75
boom = env(f0, 0.002, 0.5) * (bpf(noise(), 30, 2500) * 1.4 + np.sin(2 * np.pi * 42 * t) * 0.9) + env(f0, 0.001, 0.05) * noise() * 0.6
out += boom + 0.25 * env(f0 + 0.35, 0.05, 1.2) * bpf(noise(), 40, 300)   # echo off the houses
# ---- the hit: crack, metal clang, explosion, fire roar ----
hi = SEG["hit"][0] + 0.35
clang = sum(np.sin(2 * np.pi * f * t) * env(hi, 0.001, d) for f, d in ((523, 0.4), (781, 0.3), (1290, 0.2), (2210, 0.12)))
out += 0.35 * clang + 0.9 * env(hi, 0.001, 0.08) * noise() + 1.1 * env(hi + 0.13, 0.01, 0.7) * bpf(noise(), 25, 1200) + 0.7 * env(hi + 0.13, 0.005, 0.4) * np.sin(2 * np.pi * 38 * t)
roar = bpf(noise(), 60, 900) * 0.12 * np.clip((t - hi - 0.2) / 0.8, 0, 1) * win(hi, SEG["bounce"][1], 0.4)
pops = np.zeros(n)
for k in range(60):
    i = int(rng.uniform(hi + 0.3, SEG["bounce"][1]) * SR); L = 300
    if i + L < n: pops[i:i + L] += rng.uniform(0.2, 1) * rng.standard_normal(L) * np.exp(-np.arange(L) / SR / 0.0015)
out += roar + bpf(pops, 1200, 9000) * 0.4
# ---- shells bounce off: distant shot, ping/ricochet whine, clang ----
b0 = SEG["bounce"][0]
for th in (0.55, 1.75, 2.95):
    tt = b0 + th
    out += 0.3 * env(tt - 0.25, 0.003, 0.25) * bpf(noise(), 50, 900)   # British gun, further away
    out += 0.45 * sum(np.sin(2 * np.pi * f * t) * env(tt, 0.001, d) for f, d in ((1650, 0.25), (2480, 0.18), (3900, 0.1))) + 0.6 * env(tt, 0.001, 0.03) * noise()
    u = np.clip(t - tt, 0, 0.5); out += 0.08 * np.sin(2 * np.pi * np.cumsum(np.where((t > tt) & (t < tt + 0.5), 3200 - 3800 * u, 0)) / SR) * env(tt, 0.002, 0.18)
tig2 = sum(np.sin(k * 2 * np.pi * np.cumsum(38 + 0 * t) / SR) / k for k in range(1, 9))
out += bpf(tig2, 25, 900) * 0.13 * win(b0, SEG["bounce"][1], 0.2)
# ---- tail: the 10 s test's own sound from its frame 125 on ----
w = wave.open(sys.argv[2]); a = np.frombuffer(w.readframes(w.getnframes()), "<i2").reshape(-1, 2).astype(np.float64) / 32768
s0 = int((124 / 24) * SR); tail = a[s0:, 0]; i0 = int(SEG["tail"][0] * SR); L = min(len(tail), n - i0)
out[i0:i0 + L] += tail[:L] * 0.55
# end: final low hit + ring out into the title
et = SEG["end"][0]; out += 0.6 * env(et, 0.003, 1.4) * (np.sin(2 * np.pi * 36 * t) + 0.4 * bpf(noise(), 30, 200))
out *= np.clip((D - t) / 1.0, 0, 1)
st = np.stack([out + 0.02 * np.roll(out, 300), out + 0.02 * np.roll(out, 170)], 1); st /= np.abs(st).max() * 1.1
with wave.open(sys.argv[3], "wb") as w2:
    w2.setnchannels(2); w2.setsampwidth(2); w2.setframerate(SR); w2.writeframes((st * 32767).astype("<i2").tobytes())
print("ok", D)
