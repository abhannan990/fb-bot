"""Ep1 mix: narration + music bed per story (3 CC-BY tracks, see CREDITS) + synth sfx on cuts/stamps/counters, ducked, -14 LUFS.
python3 sound.py OUT.wav"""
import json, os, sys, math
import numpy as np, soundfile as sf, librosa
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sfxlib import *
os.environ.setdefault("TL", "/tmp/news/timeline.json")
import render
SEGS, END = render.SEGS, render.END
nar, _ = librosa.load("/tmp/news/narr.wav", sr=SR, mono=True)
N = int(END * SR) + SR; nar = np.pad(nar, (0, max(0, N - len(nar))))[:N]
fx = np.zeros(N, np.float32); mus = np.zeros(N, np.float32)
def put(buf, t, x, g=1.0):
    i = int(t * SR); x = np.asarray(x, np.float32) * g; j = min(N, i + len(x))
    if 0 <= i < N: buf[i:j] += x[: j - i]
M = "/tmp/news/mus"; TR = {k: librosa.load(f"{M}/{k}.mp3", sr=SR, mono=True)[0] for k in ("tension", "pursuit", "decision")}
# part -> (track, start offset in track, gain)
MUSIC = {"s1": ("tension", 0, 1.0), "s2": ("pursuit", 0, 0.9), "s3": ("pursuit", 70, 0.9), "s4": ("decision", 0, 1.0),
         "s5": ("tension", 115, 1.0), "s5b": ("tension", 170, 1.0), "s6": ("pursuit", 30, 0.9), "s7": ("decision", 100, 1.0)}
parts = []
for s in SEGS:
    if not parts or parts[-1][0] != s["part"]: parts.append([s["part"], s["a"], s["b"]])
    else: parts[-1][2] = s["b"]
XF = 1.2
for k, (p, a, b) in enumerate(parts):
    tr, off, g = MUSIC[p]; x = TR[tr]; a0 = max(0, a - XF / 2); b0 = min(END, b + XF / 2); n = int((b0 - a0) * SR)
    seg = np.resize(x[int(off * SR):], n) if len(x) > int(off * SR) else np.zeros(n)
    e = np.ones(n); f = int(XF * SR); e[:f] = np.linspace(0, 1, f) if k else 1; e[-f:] *= np.linspace(1, 0, f)
    put(mus, a0, seg * e, g)
# sfx: whoosh on every cut, hit + riser on story cards, stamp thuds, counter ticks
for k, s in enumerate(SEGS):
    d = s["b"] - s["a"]
    if s["head"]:
        put(fx, s["a"] - 0.9, riser(0.9), 0.5); put(fx, s["a"], hit(1.4, 60), 0.75)
    elif k: put(fx, s["a"] - 0.12, whoosh(0.32, k % 2 == 0), 0.35)
    p = s["p"]
    if p.get("stamp_s") or s["shot"] in ("s_calendar",) and p.get("stamp_s"):
        st = {"s_letter": d * 0.45, "s_dossier": d * 0.5, "s_jet": d * 0.45}.get(s["shot"], max(0.8, p.get("flips", 3) * 0.25 + 0.2))
        put(fx, s["a"] + st, hit(0.5, 110), 0.55); put(fx, s["a"] + st, crunch(), 0.6)
    if s["shot"] == "s_bignum":
        for j in range(int(min(d * 0.5, 2.0) / 0.07)): put(fx, s["a"] + 0.2 + j * 0.07, tick(), 0.5)
        put(fx, s["a"] + 0.2 + max(0.6, d * 0.5), beep(1200, 0.12), 0.5)
    if s["shot"] == "s_words":
        n = len(p["lines"])
        for j in range(n): put(fx, s["a"] + 0.15 + j * max(0.35, (d * 0.6) / max(1, n)), hit(0.35, 140), 0.35)
    if s["shot"] == "s_wave": put(fx, s["a"], static(d), 0.35)
    if s["shot"] == "s_launcher" and p.get("mode") == "fire": put(fx, s["a"] + 0.4, hit(2.0, 45), 0.9); put(fx, s["a"] + 0.4, whoosh(1.6, True), 0.8)
    if s["shot"] == "s_feed":
        for j in range(int(d / 0.5)): put(fx, s["a"] + j * 0.5, beep(900 + 200 * (j % 3), 0.05), 0.3)
    if s["shot"] == "s_check":
        it = p["items"]; up = p.get("upto")
        if up is None:
            for j in range(len(it)): put(fx, s["a"] + 0.4 + j * 0.35, beep(1500, 0.06), 0.4)
        elif up >= 0: put(fx, s["a"] + 0.3, beep(1500 if p.get("known", True) else 600, 0.08), 0.45)
    if s["shot"] == "s_postbox": put(fx, s["a"] + (0.3 + max(0.6, d * 0.65) if p.get("mode") == "push" else 1.6), hit(0.4, 160), 0.4)
    if s["shot"] == "s_letter":
        for j in range(int(d * 0.7 / 0.09)): put(fx, s["a"] + j * 0.09, tick(), 0.25)
# duck music under voice
ev = librosa.feature.rms(y=nar, frame_length=2048, hop_length=480)[0]; ev = np.interp(np.arange(N) / 480, np.arange(len(ev)), ev)
from scipy.ndimage import uniform_filter1d, maximum_filter1d
v = uniform_filter1d(maximum_filter1d((ev > 0.01).astype(np.float32), int(0.35 * SR / 1)), int(0.25 * SR))
gm = 0.30 - 0.20 * v   # bed -10.5 dB in gaps, ~-20 dB under voice
mix = nar * 1.0 + mus * gm * 0.55 + fx * 0.8
mix = np.tanh(mix * 0.95) / 0.95
sf.write("/tmp/news/mix_pre.wav", mix.astype(np.float32), SR)
os.system(f"ffmpeg -loglevel error -y -i /tmp/news/mix_pre.wav -af loudnorm=I=-14:TP=-1.5:LRA=11 -ar 48000 {sys.argv[1]}")
print("mix", END)
