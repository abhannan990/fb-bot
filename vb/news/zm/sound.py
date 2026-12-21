"""Zimmerit ep2 mix: narration + per-set ambience (field wind + far guns, tank engine, gym, town, ward, hall), music per section
(opengameart CC-BY / CC0, see CREDITS), sfx from shot events (gun flashes, hits, P-38 pass, paint, map), ducking, -14 LUFS.
python3 wd/sound.py OUT.wav"""
import os, sys, math
import numpy as np, soundfile as sf, librosa
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from sfxlib import *
import render as R
SEGS, END = R.SEGS, R.END
nar, _ = librosa.load("/tmp/zm/narr.wav", sr=SR, mono=True)
N = int(END * SR) + SR; nar = np.pad(nar, (0, max(0, N - len(nar))))[:N]
fx = np.zeros(N, np.float32); amb = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
def put(buf, t, x, g=1.0):
    i = int(t * SR); x = np.asarray(x, np.float32) * g
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if i < N: buf[i:j] += x[: j - i]
r2 = np.random.default_rng(5)
def room(d): n = int(d * SR); return lp(r2.normal(0, 1, n), 220) * 0.35
def farguns(d):
    n = int(d * SR); x = np.zeros(n)
    for c in r2.uniform(0, d, max(1, int(d / 4))): b = hit(2.0, 38); i = int(c * SR); m = min(n - i, len(b)); x[i:i + m] += lp(b[:m], 300) * r2.uniform(.15, .4)
    return x
def field(d): return wind(d, 0.5)[:int(d * SR)] + farguns(d)
def engine(d):
    n = int(d * SR); t = np.arange(n) / SR; f = 38 + 4 * np.sin(t * .7); ph = 2 * math.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 9)) * (1 + .3 * np.sin(2 * math.pi * 9 * t)); x = lp(x, 500) + lp(r2.normal(0, 1, n), 200) * .4
    clank = np.zeros(n); idx = (np.arange(0, d, 0.19) * SR).astype(int); clank[idx[idx < n]] = 1; x += hp(lp(clank, 3000), 400) * .5
    return x / (np.abs(x).max() + 1e-9) * 0.5
def gym(d):
    n = int(d * SR); x = room(d) * 1.2
    for c in np.arange(0.3, d, 0.98): i = int(c * SR); m = min(n - i, int(.3 * SR)); tt = np.arange(m) / SR; x[i:i + m] += lp(r2.normal(0, 1, m), 500) * np.exp(-tt * 22) * .8
    return x
def town(d):
    n = int(d * SR); x = wind(d, .45)[:n].copy()
    for c in r2.uniform(0, d, int(d / 2.5)): i = int(c * SR); m = min(n - i, int(.4 * SR)); tt = np.arange(m) / SR; x[i:i + m] += np.sin(2 * math.pi * (300 + 80 * np.sin(tt * 6)) * tt) * np.exp(-tt * 6) * .04
    return x
def ward(d): n = int(d * SR); return room(d) + bp(r2.normal(0, 1, n), 1500, 5000) * .015
def hall(d): return room(d) * 1.4
def maptab(d):
    n = int(d * SR); x = room(d) * .8
    for c in np.arange(0, d, 1.0): put_i = int(c * SR); m = min(n - put_i, int(.02 * SR)); x[put_i:put_i + m] += hp(r2.normal(0, 1, m), 3000) * .15
    return x
def factory(d):
    n = int(d * SR); x = room(d) * 1.3; t = np.arange(n) / SR; x += np.sin(2 * math.pi * 100 * t) * 0.02 + bp(r2.normal(0, 1, n), 80, 300) * 0.1
    for c in r2.uniform(0, d, int(d / 1.5)): i = int(c * SR); m = min(n - i, int(.06 * SR)); x[i:i + m] += hp(r2.normal(0, 1, m), 2000) * np.exp(-np.arange(m) / SR * 60) * .25
    return x
def torchs(d): n = int(d * SR); x = bp(r2.normal(0, 1, n), 600, 6000) * 0.35; x *= 0.8 + 0.2 * np.sin(np.arange(n) / SR * 13); return x
def museum(d): return room(d) * 0.9
def studio(d): n = int(d * SR); t = np.arange(n) / SR; return lp(r2.normal(0, 1, n), 120) * 0.25 + np.sin(2 * math.pi * 55 * t) * 0.03
def clank(g=1.0): n = int(.5 * SR); t = np.arange(n) / SR; x = sum(np.sin(2 * math.pi * f * t) * np.exp(-t * k) for f, k in [(420, 14), (1130, 22), (2380, 30)]) * .3 + hp(r2.normal(0, 1, n), 1500) * np.exp(-t * 80) * .6; return x * g
def click(): n = int(.05 * SR); return hp(r2.normal(0, 1, n), 2500) * np.exp(-np.arange(n) / SR * 120) * .7
def slide(d=0.6): n = int(d * SR); return bp(r2.normal(0, 1, n), 300, 2500) * np.linspace(0.2, 0.6, n) * 0.5
def thud(): b = hit(0.6, 70); return lp(b, 400) * 1.2
def steps(d, rate=0.32):
    n = int(d * SR); x = np.zeros(n)
    for c in np.arange(0.05, d, rate): i = int(c * SR); m = min(n - i, int(.08 * SR)); x[i:i + m] += lp(r2.normal(0, 1, m), 700) * np.exp(-np.arange(m) / SR * 40) * .5
    return x
def boom(g=1.0): b = hit(2.4, 60); n = len(b); return (b + lp(r2.normal(0, 1, n), 1200) * np.exp(-np.arange(n) / SR * 5) * .6) * g
AMB = {"east": field, "tiger": field, "factory": factory, "museum": museum, "minehero": studio}
for k, s in enumerate(SEGS):
    d = s["b"] - s["a"] + 0.25; a = s["a"]
    if s["kind"] == "3d":
        b = s["p"]["b"]; o = s["p"]["p"]; x = AMB[b](d); n = len(x); e = np.ones(n); f = min(n // 2, int(.12 * SR)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        put(amb, a - 0.05, x * e, 0.55)
        if b == "east" and o.get("tv", 1.6) > 0.1: put(amb, a, engine(d), 0.5 if o.get("tv", 1.6) > 0.5 else 0.3)
        if o.get("drive"): put(amb, a, engine(d), 0.5)
        if o.get("man") in ("run", "flee"): put(fx, a, steps(d, 0.3), 0.5)
        if o.get("slap") is not None: put(fx, a + o["slap"], clank(1.0), 1)
        if b == "east" and o.get("mine") and o.get("glow") and k and SEGS[k - 1]["p"].get("p", {}).get("slap") is None: pass
        if o.get("knob") is not None: put(fx, a + o["knob"], click(), 0.9)
        if o.get("blast") is not None: put(fx, a + o["blast"], boom(1.1), 1); put(fx, a + o["blast"], crunch(), .7)
        if o.get("mines"): [put(fx, a + 0.38 + j * o.get("mgap", 0.36), clank(0.8), 1) for j in range(6)]
        if o.get("stick") is not None: put(fx, a + o["stick"] + 0.25, clank(1.0), 1)
        if o.get("gap") is not None and o["gap"] < d: put(fx, a + o["gap"], slide(0.5), 0.8); put(fx, a + o["gap"] + 0.55, thud(), 0.9)
        if o.get("hit") is not None: put(fx, a + o["hit"], boom(0.9), 1); put(fx, a + o["hit"], crunch(), .6)
        if o.get("torch"): put(fx, a, torchs(d), 0.35)
        if o.get("reveal") or o.get("grow"): put(fx, a + 0.1, slide(min(d, 2.5)), 0.25)
        if b == "minehero": put(fx, a + 0.1, hit(1.0, 50), 0.35)
    else:
        put(amb, a, room(d), 0.4); kd = s["kind"]; p = s["p"]
        put(fx, a + 0.05, slide(0.35), 0.35)
        if kd == "count":
            for j in range(int(min(d * 0.7, 2.0) / 0.07)): put(fx, a + j * 0.07, tick(), 0.45)
            put(fx, a + max(0.4, d * 0.7), hit(0.6, 90), 0.5)
        if kd == "words":
            n_ = len(p["w"]); [put(fx, a + j * d / (n_ + 0.6), hit(0.4, 120), 0.45) for j in range(n_)]
        if kd in ("doc",): put(fx, a + 0.9, thud(), 0.7)
        if kd == "flags": [put(fx, a + 0.4 + j * 0.6, thud(), 0.6) for j in range(2)]
        if kd == "order": [put(fx, a + 0.4 + j * 1.6, thud(), 0.7) for j in range(2)]
        if kd == "stamp": put(fx, a + 0.5, thud(), 0.9)
        if kd == "xcards": [put(fx, a + 0.6 + j * 0.35, scribble(0.25), 0.5) for j in range(2)]
        if kd == "photo": put(fx, a + 0.8, slide(0.3), 0.3)
    if k: put(fx, a - 0.12, whoosh(0.3, k % 2 == 0), 0.16)
TR = {"act": "/tmp/zm/mus/actofwar.mp3", "mil": "/tmp/zm/mus/militarism.ogg", "dark": "/tmp/zm/mus/darkamb.ogg", "coffee": "/tmp/zm/mus/coffee.ogg"}
TR = {k: librosa.load(v, sr=SR, mono=True)[0] for k, v in TR.items()}
MUSIC = {"a": ("act", 0, 1.0), "b": ("dark", 0, 1.0), "c": ("dark", 40, 1.0), "d": ("mil", 0, 0.9), "e": ("mil", 50, 0.9),
         "f": ("coffee", 0, 1.0), "g": ("coffee", 80, 1.0), "h": ("act", 40, 1.0), "i": ("coffee", 160, 1.0)}
parts = []
for s in SEGS:
    if not parts or parts[-1][0] != s["sec"]: parts.append([s["sec"], s["a"], s["b"]])
    else: parts[-1][2] = s["b"]
XF = 1.5
for k, (p, a, b) in enumerate(parts):
    tr, off, g = MUSIC[p]; x = TR[tr]; x = x / (np.sqrt(np.mean(x[int(off * SR):int(off * SR) + 60 * SR] ** 2)) + 1e-9) * 0.12
    a0 = max(0, a - XF / 2); b0 = min(END, b + XF / 2); n = int((b0 - a0) * SR)
    seg = np.resize(x[int(off * SR):], n); e = np.ones(n); f = int(XF * SR); e[:f] = np.linspace(0, 1, f) if k else 1; e[-f:] *= np.linspace(1, 0, f)
    put(mus, a0, seg * e, g)
    if k: put(fx, a - 0.8, riser(0.8), 0.25)
ev = librosa.feature.rms(y=nar, frame_length=2048, hop_length=480)[0]; ev = np.interp(np.arange(N) / 480, np.arange(len(ev)), ev)
from scipy.ndimage import uniform_filter1d, maximum_filter1d
v = uniform_filter1d(maximum_filter1d((ev > 0.01).astype(np.float32), int(0.35 * SR)), int(0.25 * SR))
mix = nar + mus * 0.7 * (1.0 - 0.5 * v) + amb * (0.5 - 0.25 * v) + fx * 0.7
ft = int(2.0 * SR); mix[-ft:] *= np.linspace(1, 0, ft)
mix = np.tanh(mix * 0.95) / 0.95
sf.write("/tmp/zm/mix_pre.wav", mix.astype(np.float32), SR)
os.system(f"ffmpeg -loglevel error -y -i /tmp/zm/mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 {sys.argv[1]}")
print("mix", END)
