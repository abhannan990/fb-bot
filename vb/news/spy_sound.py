"""Spy-by-post mix: narration + per-set ambience (rain, room tone, CCTV hum, woods wind, station hall), music per part (3 CC-BY tracks,
see CREDITS), sfx on cuts/overlays/numbers, ducking, -14 LUFS. python3 spy_sound.py OUT.wav"""
import os, sys, math
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *
import spy_render as R
SEGS, END = R.SEGS, R.END
nar, _ = librosa.load("/tmp/spy/narr.wav", sr=SR, mono=True)
N = int(END * SR) + SR; nar = np.pad(nar, (0, max(0, N - len(nar))))[:N]
fx = np.zeros(N, np.float32); amb = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
def put(buf, t, x, g=1.0):
    i = int(t * SR); x = np.asarray(x, np.float32) * g
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if i < N: buf[i:j] += x[: j - i]
rng2 = np.random.default_rng(3)
def rain(d):
    n = int(d * SR); x = bp(rng2.normal(0, 1, n), 900, 7000) * 0.22 + lp(rng2.normal(0, 1, n), 400) * 0.25
    drops = np.zeros(n); idx = rng2.integers(0, n, int(d * 60)); drops[idx] = rng2.uniform(.2, .8, len(idx)); x += hp(drops, 2000) * 0.6
    return x
def room(d): n = int(d * SR); return lp(rng2.normal(0, 1, n), 220) * 0.35 + np.sin(2 * math.pi * 50 * np.arange(n) / SR) * 0.012
def hum(d): n = int(d * SR); t = np.arange(n) / SR; return (np.sin(2 * math.pi * 60 * t) * .05 + np.sin(2 * math.pi * 120 * t) * .03 + bp(rng2.normal(0, 1, n), 3000, 9000) * .05)
def woodsamb(d):
    n = int(d * SR); x = wind(d, 0.7)[:n].copy(); t = np.arange(n) / SR
    for c in rng2.uniform(0, d, int(d / 3)):   # sparse crickets/bird chirps
        i = int(c * SR); m = min(n - i, int(.25 * SR)); tt = np.arange(m) / SR; x[i:i + m] += np.sin(2 * math.pi * (3800 + 600 * np.sin(tt * 40)) * tt) * np.exp(-tt * 14) * 0.05
    return x
def hall(d):
    n = int(d * SR); x = bp(rng2.normal(0, 1, n), 200, 1800) * 0.12
    for c in rng2.uniform(0, d, int(d * 1.5)):   # footsteps with long tail
        i = int(c * SR); m = min(n - i, int(.4 * SR)); tt = np.arange(m) / SR; x[i:i + m] += lp(rng2.normal(0, 1, m), 900) * np.exp(-tt * 9) * 0.25
    return x
def siren(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 700 + 250 * np.sign(np.sin(2 * math.pi * 0.8 * t)); ph = np.cumsum(2 * math.pi * f / SR)
    return lp(np.sin(ph), 1500) * 0.06
def tram(d):
    n = int(d * SR); t = np.arange(n) / SR; k = np.clip(t / d, 0, 1); return lp(rng2.normal(0, 1, n), 300) * 0.5 * k + np.sin(2 * math.pi * 2200 * t) * 0.03 * (np.sin(t * 9) > .7)
AMB = {"street": rain, "sorting": lambda d: room(d) * 1.4 + lp(rng2.normal(0, 1, int(d * SR)), 120) * .3, "base": lambda d: wind(d, 0.5)[:int(d * SR)],
       "desk": room, "kiosk": hum, "tram": lambda d: rain(d) * .35 + room(d) * .5, "woods": woodsamb, "station": hall}
for k, s in enumerate(SEGS):
    d = s["b"] - s["a"] + 0.25
    if s["kind"] == "3d":
        st = s["p"]["set"]; x = AMB[st](d); n = len(x); e = np.ones(n); f = min(n // 2, int(.12 * SR)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        put(amb, s["a"] - 0.05, x * e, 0.55)
        o = s["p"].get("o", {}); b = s["p"].get("build", {})
        if b.get("police"): put(amb, s["a"], siren(d), 0.8)
        if o.get("post"): put(fx, s["a"] + o["post"][1] - 0.1, hit(0.35, 180), 0.35); put(fx, s["a"] + o["post"][1] - 0.15, crunch(), 0.25)
        if o.get("phone"): put(fx, s["a"] + o["phone"][0] + 0.6, beep(1320, 0.08), 0.4)
        if o.get("tram"): put(amb, s["a"], tram(d), 0.6)
        if o.get("agents"): put(fx, s["a"] + o["agents"][0], hit(0.9, 55), 0.6)
        if o.get("upload"): [put(fx, s["a"] + o["upload"][0] + j * 0.12, tick(), 0.25) for j in range(int((o["upload"][1] - o["upload"][0]) / 0.12))]
        if o.get("rec"): [put(fx, s["a"] + j * 1.0, beep(2400, 0.03), 0.15) for j in range(int(d))]
    else:
        put(amb, s["a"], room(d), 0.4)
        if s["kind"] == "s_bignum":
            for j in range(int(min(d * 0.5, 2.0) / 0.07)): put(fx, s["a"] + 0.2 + j * 0.07, tick(), 0.45)
            put(fx, s["a"] + 0.2 + max(0.6, d * 0.5), hit(0.6, 90), 0.5)
        if s["kind"] == "s_quote": put(fx, s["a"] + .05, hit(0.8, 70), 0.45)
    if k: put(fx, s["a"] - 0.12, whoosh(0.3, k % 2 == 0), 0.22)
for key, ov in R.OV.items():
    e = R.LINE.get(key)
    if not e: continue
    if ov[0] == "big": put(fx, e["t0"] + 0.15, hit(1.2, 55), 0.7)
    elif ov[0] == "tag": put(fx, e["t0"] + 0.2, beep(1000, 0.05), 0.3)
    elif ov[0] == "words":
        n = len(ov[1]); dd = e["t1"] - e["t0"]
        for j in range(n): put(fx, e["t0"] + j * dd / n, hit(0.4, 120), 0.45)
# music: one track per part
M = "/tmp/news/mus"; TR = {k: librosa.load(f"{M}/{k}.mp3", sr=SR, mono=True)[0] for k in ("tension", "pursuit", "decision")}
MUSIC = {"a": ("tension", 0, 1.0), "b": ("tension", 95, 1.0), "c": ("pursuit", 0, .8), "d": ("tension", 170, 1.0), "g": ("decision", 0, 1.0), "e": ("pursuit", 60, .8), "f": ("decision", 100, 1.0)}
parts = []
for s in SEGS:
    if not parts or parts[-1][0] != s["part"]: parts.append([s["part"], s["a"], s["b"]])
    else: parts[-1][2] = s["b"]
XF = 1.5
for k, (p, a, b) in enumerate(parts):
    tr, off, g = MUSIC[p]; x = TR[tr]; a0 = max(0, a - XF / 2); b0 = min(END, b + XF / 2); n = int((b0 - a0) * SR)
    seg = np.resize(x[int(off * SR):], n); e = np.ones(n); f = int(XF * SR); e[:f] = np.linspace(0, 1, f) if k else 1; e[-f:] *= np.linspace(1, 0, f)
    put(mus, a0, seg * e, g)
    if k: put(fx, a - 0.8, riser(0.8), 0.35); put(fx, a, hit(1.6, 50), 0.55)
ev = librosa.feature.rms(y=nar, frame_length=2048, hop_length=480)[0]; ev = np.interp(np.arange(N) / 480, np.arange(len(ev)), ev)
from scipy.ndimage import uniform_filter1d, maximum_filter1d
v = uniform_filter1d(maximum_filter1d((ev > 0.01).astype(np.float32), int(0.35 * SR)), int(0.25 * SR))
mix = nar + mus * (0.30 - 0.19 * v) * 0.55 + amb * (0.5 - 0.25 * v) + fx * 0.8
ft = int(2.0 * SR); mix[-ft:] *= np.linspace(1, 0, ft)
mix = np.tanh(mix * 0.95) / 0.95
sf.write("/tmp/spy/mix_pre.wav", mix.astype(np.float32), SR)
os.system(f"ffmpeg -loglevel error -y -i /tmp/spy/mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 {sys.argv[1]}")
print("mix", END)
