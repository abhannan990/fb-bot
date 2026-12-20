"""War Daddy mix: narration + per-set ambience (field wind + far guns, tank engine, gym, town, ward, hall), music per section
(opengameart CC-BY / CC0, see CREDITS), sfx from shot events (gun flashes, hits, P-38 pass, paint, map), ducking, -14 LUFS.
python3 wd/sound.py OUT.wav"""
import os, sys, math
import numpy as np, soundfile as sf, librosa
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE)); sys.path.insert(0, HERE)
from sfxlib import *
import render as R
SEGS, END = R.SEGS, R.END
nar, _ = librosa.load("/tmp/wd/narr.wav", sr=SR, mono=True)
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
AMB = {"field": field, "town": town, "gym": gym, "hosp": ward, "knox": hall, "maptable": maptab}
def boom(g=1.0): b = hit(2.4, 60); n = len(b); return (b + lp(r2.normal(0, 1, n), 1200) * np.exp(-np.arange(n) / SR * 5) * .6) * g
def flyby(d):
    x = drone_buzz(d, 95, doppler=0.18, g=1.0); n = len(x); t = np.arange(n) / SR; return lp(x, 2500) * np.exp(-((t - d * .55) / (d * .3)) ** 2) * 2.2
for k, s in enumerate(SEGS):
    d = s["b"] - s["a"] + 0.25
    if s["kind"] == "3d":
        st = s["p"]["set"]; x = AMB[st](d); n = len(x); e = np.ones(n); f = min(n // 2, int(.12 * SR)); e[:f] = np.linspace(0, 1, f); e[-f:] = np.linspace(1, 0, f)
        put(amb, s["a"] - 0.05, x * e, 0.55)
        o = s["p"].get("o", {}); a = s["a"]
        if st == "field" and (o.get("speed") or o.get("jeepIn") or o.get("back")): put(amb, a, engine(d) * e[:int(d * SR)] if len(e) >= int(d * SR) else engine(d), 0.55)
        for tt in o.get("guns", []) or []:
            if tt < d: put(fx, a + tt, boom(.55), 1)
        for tt in o.get("bl", []) or []:
            if 0 <= tt < d: put(fx, a + tt, boom(.8), 1)
        for tt in o.get("hit", []) or []:
            if 0 <= tt < d: put(fx, a + tt, boom(1.0), 1); put(fx, a + tt, crunch(), .8)
        if o.get("p38") and o["p38"][0] < d: put(fx, a + o["p38"][0], flyby(min(d, o["p38"][1] - o["p38"][0] + 1.5)), .9)
        if o.get("tip"): put(fx, a + o["tip"][0] + .4, hit(1.8, 45), .9); put(fx, a + o["tip"][1] - .2, crunch(), .9)
        if o.get("bail") is not None and 0 <= o["bail"] < d: [put(fx, a + o["bail"] + j * .35 + .6, lp(r2.normal(0, 1, int(.08 * SR)), 900) * .6, .5) for j in range(5)]
        if o.get("punch"): pass
    else:
        put(amb, s["a"], room(d), 0.4)
        if s["kind"] == "s_bignum":
            for j in range(int(min(d * 0.5, 2.0) / 0.07)): put(fx, s["a"] + 0.2 + j * 0.07, tick(), 0.45)
            put(fx, s["a"] + 0.2 + max(0.6, d * 0.5), hit(0.6, 90), 0.5)
        if s["kind"] == "s_quote": put(fx, s["a"] + .05, hit(0.8, 70), 0.45)
    if k: put(fx, s["a"] - 0.12, whoosh(0.3, k % 2 == 0), 0.16)
LN = {(e["part"], e["i"]): e for e in R.TL}
for key, ov in R.OV.items():
    e = LN.get(key)
    if not e: continue
    if ov[0] == "big": put(fx, e["t0"] + 0.15, hit(1.2, 55), 0.55)
    elif ov[0] == "tag": put(fx, e["t0"] + 0.2, beep(900, 0.05), 0.25)
    elif ov[0] == "words":
        n = len(ov[1]); dd = e["t1"] - e["t0"]
        for j in range(n): put(fx, e["t0"] + j * dd / n, hit(0.4, 120), 0.45)
# music per section
TR = {"tension": "/tmp/news/mus/tension.mp3", "pursuit": "/tmp/news/mus/pursuit.mp3", "decision": "/tmp/news/mus/decision.mp3",
      "lament": "/tmp/wd/mus/lament.mp3", "path": "/tmp/wd/mus/path.mp3", "demise": "/tmp/wd/mus/demise.mp3", "elegy": "/tmp/wd/mus/elegy.ogg"}
TR = {k: librosa.load(v, sr=SR, mono=True)[0] for k, v in TR.items()}
MUSIC = {"a": ("tension", 0, 1.0), "b": ("lament", 0, 1.0), "c": ("lament", 70, 1.0), "d": ("path", 0, 1.0), "e": ("path", 40, 1.0),
         "f": ("pursuit", 0, .8), "g": ("decision", 0, 1.0), "h": ("elegy", 0, 1.1), "i": ("elegy", 120, 1.1), "j": ("demise", 0, 1.0)}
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
sf.write("/tmp/wd/mix_pre.wav", mix.astype(np.float32), SR)
os.system(f"ffmpeg -loglevel error -y -i /tmp/wd/mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 {sys.argv[1]}")
print("mix", END)
