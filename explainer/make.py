"""Make one vertical Short comparing two countries, with free tools only.

    python -m explainer.make PAK GBR --out short.mp4 [--cover cover.jpg] [--meta meta.json] [--script script.json]

Works for YouTube Shorts, Facebook Reels and Instagram Reels (1080x1920, 30 fps, under 60 s).
"""
import argparse
import json
import os
import re
import subprocess
import tempfile
import time

os.environ.setdefault("MARKETS_MUSIC_DB", os.environ.get("EXPLAINER_MUSIC_DB", "-25"))

import numpy as np

from bot.util import log
from explainer import facts as F
from explainer import render, script as S, voice

SR = voice.SR


def sentences(text):
    return [x.strip() for x in re.split(r"(?<=[.!?])\s+", text.strip()) if x.strip()]


def whoosh(n=int(SR * 0.45)):
    rnd = np.random.default_rng(5)
    x = rnd.standard_normal(n)
    env = np.sin(np.linspace(0, np.pi, n)) ** 2
    # sweep: smooth noise more at the start, less at the end (rising whoosh)
    out = np.zeros(n)
    for i, k in enumerate((48, 24, 12, 6)):
        seg = np.convolve(x, np.ones(k) / k, mode="same")
        w = np.clip(1 - abs(np.linspace(0, 3, n) - i), 0, 1)
        out += seg * w
    return (out * env * 0.22).astype(np.float32)


def thump(n=int(SR * 0.35)):
    t = np.arange(n) / SR
    f = 45 + 90 * np.exp(-t * 25)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 11) * 0.5).astype(np.float32)


MAX_S = float(os.environ.get("EXPLAINER_MAX_SECONDS", "58"))
MIN_DUR = {"overlay": 3.2, "fit": 2.9, "compare": 2.6, "fact": 2.6}


def timing(sc, speed):
    t = 0.25
    voice_parts, timeline = [], []
    for s in sc["scenes"]:
        start, caps = t, []
        for sent in sentences(s["say"]):
            pcm = voice.say(sent, speed)
            dur = len(pcm) / SR
            voice_parts.append((t, pcm))
            caps.append((t, t + dur + 0.06, sent))
            t += dur + 0.08
        t += 0.25
        t = max(t, start + MIN_DUR.get(s["type"], 0))   # let the motion finish
        if s["type"] == "outro":
            t += 0.7
        timeline.append(dict(s, start=start, dur=t - start, caps=caps))
    return t, voice_parts, timeline


def build(a, b, out, cover=None, meta=None, script_path=None, script_in=None):
    t0 = time.time()
    A, B, facts = F.pair(a, b)
    log(f"{A['name']} {A['area']:.0f} km² ({A['source']}), {B['name']} {B['area']:.0f} km² ({B['source']})")
    sc = json.load(open(script_in)) if script_in else S.write(facts, A, B)
    log(f"Script ({sc.get('writer')}): " + " | ".join(s["say"] for s in sc["scenes"]))

    # voice first: the voice sets the timing of every scene and caption. Kept under 60 s: if it runs long, the
    # voice is made a little faster.
    speed = voice.SPEED
    for _ in range(4):
        t, voice_parts, timeline = timing(sc, speed)
        if t <= MAX_S:
            break
        speed = round(min(1.45, speed * max(1.04, t / MAX_S)), 3)
        log(f"{t:.1f} s is too long: voice speed {speed}")
    total = t
    log(f"Length {total:.1f} s")

    # sound: music bed (ducked under the voice) + voice + whooshes + a thump when the shape lands
    from markets.sound import music
    n = int(total * SR) + SR
    bed = music(bpm=100, seed=11) / 32767.0
    bed = np.tile(bed, (n // len(bed) + 1, 1))[:n]
    vo = np.zeros((n, 2), np.float32)
    for st, pcm in voice_parts:
        i = int(st * SR)
        vo[i:i + len(pcm)] += pcm[:n - i]
    env = (np.abs(vo).max(1) > 0.01).astype(np.float32)
    env = np.convolve(env, np.ones(SR // 4) / (SR // 4), mode="same")
    duck = 1 - 0.55 * np.clip(env * 3, 0, 1)
    mix = vo + bed * duck[:, None]
    fx = np.zeros(n, np.float32)
    w = whoosh()
    for x in timeline[1:]:
        i = int(max(0, x["start"] - 0.12) * SR)
        fx[i:i + len(w)] += w[:n - i]
    for x in timeline:
        if x["type"] == "overlay":
            i = int((x["start"] + 1.35) * SR)
            th = thump()
            fx[i:i + len(th)] += th[:n - i]
    mix += fx[:, None]
    fade = int(SR * 0.6)
    mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    mix = np.clip(mix, -1, 1)

    v = render.Video(A, B, sc, timeline, total)
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.f32")
        mix.astype("<f4").tofile(wav)
        frames = int(total * render.FPS)
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{render.W}x{render.H}", "-r", str(render.FPS), "-i", "-", "-f", "f32le", "-ar", str(SR),
                              "-ac", "2", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt",
                              "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        for f in range(frames):
            p.stdin.write(v.render(f / render.FPS).tobytes())
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
    log(f"Video {out}: {frames} frames in {time.time() - t0:.0f} s")

    if cover:
        ov = next((x for x in timeline if x["type"] == "overlay"), timeline[0])
        big = A["name"] if A["area"] >= B["area"] else B["name"]
        lines = [f"HOW BIG IS", f"{big.upper()} REALLY?"]
        v.render(ov["start"] + ov["dur"] - 0.2, cover_text=lines).save(cover, quality=92)
    title = sc.get("title") or f"{A['name']} vs {B['name']}"
    tags = [x for x in (sc.get("tags") or []) if isinstance(x, str)][:12]
    m = {"title": (title[:90] + " #shorts").strip(),
         "description": "\n".join([
             sc["scenes"][0]["say"], "",
             f"{A['name']} vs {B['name']} compared at true scale (equal-area map projection), with real numbers.",
             "Data: Wikidata and Natural Earth. Narration voice is AI-generated.", "",
             " ".join("#" + re.sub(r"[^A-Za-z0-9]", "", x) for x in (tags[:4] + ["shorts", "geography", "maps"]))]),
         "tags": tags + ["shorts", "geography", "country comparison", "true size map"],
         "writer": sc.get("writer"), "seconds": round(total, 1), "script": sc["scenes"], "facts": facts}
    if meta:
        json.dump(m, open(meta, "w"), indent=1, ensure_ascii=False)
    if script_path:
        json.dump({k: sc[k] for k in sc}, open(script_path, "w"), indent=1, ensure_ascii=False)
    return m


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("a")
    ap.add_argument("b")
    ap.add_argument("--out", default="short.mp4")
    ap.add_argument("--cover")
    ap.add_argument("--meta")
    ap.add_argument("--script", help="save the script here")
    ap.add_argument("--use-script", help="render this saved script instead of writing a new one")
    a = ap.parse_args()
    build(a.a, a.b, a.out, a.cover, a.meta, a.script, a.use_script)
