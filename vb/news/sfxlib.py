"""synth sfx helpers copied from vb/wtw/sound.py"""
import math
import numpy as np
from scipy import signal
SR = 48000; rng = np.random.default_rng(3)
def bp(x, lo, hi, o=2): b, a = signal.butter(o, [lo / (SR / 2), hi / (SR / 2)], "band"); return signal.lfilter(b, a, x)
def lp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2)); return signal.lfilter(b, a, x)
def hp(x, f, o=2): b, a = signal.butter(o, f / (SR / 2), "high"); return signal.lfilter(b, a, x)
def env(n, a=0.01, r=0.2):
    e = np.ones(n); na = max(1, int(a * SR)); nr = max(1, int(r * SR)); e[:na] = np.linspace(0, 1, na); e[-nr:] *= np.linspace(1, 0, nr); return e
def _put_unused(t, x, g=1.0, pan=0.0):
    i = int(t * SR); x = np.asarray(x, np.float32) * g
    if x.ndim == 1: x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
    j = min(N, i + len(x)); 
    if i < N and j > i: fx[i:j] += x[: j - i]
# ---- sound makers
def whoosh(d=0.45, up=True):
    n = int(d * SR); x = rng.normal(0, 1, n); f = np.linspace(400, 3500, n) if up else np.linspace(3500, 300, n)
    out = np.zeros(n); seg = 1024
    for k in range(0, n, seg): out[k:k + seg] = bp(x[k:k + seg], max(100, f[k] * 0.6), min(20000, f[k] * 1.4))
    return out * np.sin(np.linspace(0, math.pi, n)) ** 2 * 0.5
def hit(d=1.4, f0=70):
    n = int(d * SR); t = np.arange(n) / SR; f = f0 * np.exp(-t * 2.5) + 28
    s = np.sin(2 * math.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2); b = lp(rng.normal(0, 1, n), 900) * np.exp(-t * 16) * 0.8
    return np.tanh((s + b) * 1.6) * 0.9
def beep(f=1500, d=0.07): n = int(d * SR); t = np.arange(n) / SR; return np.sin(2 * math.pi * f * t) * env(n, 0.003, 0.02) * 0.35
def heartbeat(n_beats=4, bpm=80):
    out = np.zeros(int((n_beats * 60 / bpm + 1) * SR))
    for k in range(n_beats):
        for off, g in ((0, 1.0), (0.24, 0.7)):
            n = int(0.25 * SR); t = np.arange(n) / SR; s = np.sin(2 * math.pi * 52 * t) * np.exp(-t * 18) * g
            i = int((k * 60 / bpm + off) * SR); out[i:i + n] += s
    return np.tanh(out * 1.5) * 0.9
def drone_buzz(d, f=172, doppler=None, g=1.0):
    n = int(d * SR); t = np.arange(n) / SR; ff = np.full(n, f) if doppler is None else f * (1 + doppler * np.tanh((t - d / 2) * 2.5) * -1)
    ph = 2 * math.pi * np.cumsum(ff) / SR
    x = sum(np.sin(k * ph + rng.uniform(0, 6)) / k ** 0.9 for k in range(1, 14)) * (1 + 0.25 * np.sin(2 * math.pi * 7.3 * t))
    x += 0.15 * bp(rng.normal(0, 1, n), 2000, 7000)
    x = bp(x, 120, 6000); x /= np.abs(x).max() + 1e-9
    return x * env(n, 0.3, 0.4) * g * 0.45
def wind(d, g=1.0):
    n = int(d * SR); x = rng.normal(0, 1, n); m = lp(rng.normal(0, 1, n), 0.6) ; m = (m - m.min()) / (m.max() - m.min() + 1e-9)
    y = bp(x, 150, 900) * (0.4 + 0.6 * m); return y / (np.abs(y).max() + 1e-9) * env(n, 1.0, 1.0) * g
def crunch():
    n = int(0.16 * SR); x = rng.normal(0, 1, n) * (rng.random(n) < 0.25); return hp(bp(x, 800, 6000), 600) * env(n, 0.005, 0.1) * 0.6
def static(d):
    n = int(d * SR); x = bp(rng.normal(0, 1, n), 900, 3500) * (0.5 + 0.5 * (rng.random(n) < 0.02).astype(float).cumsum() % 2)
    return x / (np.abs(x).max() + 1e-9) * env(n, 0.05, 0.1) * 0.3
def tick(): n = int(0.03 * SR); return hp(rng.normal(0, 1, n), 2500) * np.exp(-np.arange(n) / SR * 200) * 0.4
def scribble(d):
    n = int(d * SR); t = np.arange(n) / SR; x = bp(rng.normal(0, 1, n), 1500, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * math.pi * 5.5 * t)))
    return x / (np.abs(x).max() + 1e-9) * env(n, 0.02, 0.05) * 0.35
def riser(d): n = int(d * SR); t = np.arange(n) / SR; x = whoosh(d, True) * 1.2 + np.sin(2 * math.pi * (60 + 140 * t / d) * t) * 0.3 * (t / d); return x * (t / d) ** 2
