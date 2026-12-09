"""Make one vertical Short comparing two countries, with free tools only.

    python -m explainer.make PAK GBR --out short.mp4 [--cover cover.jpg] [--meta meta.json] [--script script.json]

Works for YouTube Shorts, Facebook Reels and Instagram Reels (1080x1920, 30 fps, under 60 s).
The narration is read in ONE take (so it flows), and every scene and caption follows the times of its words.
"""
import argparse
import json
import multiprocessing as mp
import os
import re
import subprocess
import tempfile
import time

import numpy as np

from bot.util import log
from explainer import facts as F
from explainer import render, script as S, sound, voice

SR = voice.SR
MAX_S = float(os.environ.get("EXPLAINER_MAX_SECONDS", "58"))
LEAD = 0.45                     # the globe starts turning just before the first word
MIN_DUR = {"title": 2.4, "overlay": 4.2, "fit": 3.4, "compare": 3.2, "fact": 3.0, "locate": 3.2, "outro": 2.6}


def narrate_scenes(sc, speed=1.0):
    """One take for the whole script -> pcm, and per scene the (word, start, end) list, with pauses inserted at scene
    cuts where a visual needs more time than its words."""
    texts = [" ".join(s["say"].split()) for s in sc["scenes"]]
    full = " ".join(texts)
    pcm, times = voice.narrate(full, speed=speed)
    words = full.split()
    # which scene each word belongs to
    owner = []
    for i, tx in enumerate(texts):
        owner += [i] * len(tx.split())
    scene_words = [[] for _ in texts]
    for w, (s, e), o in zip(words, times, owner):
        scene_words[o].append([w, s, e])
    # cut points between scenes: halfway through the pause between the last word and the next scene's first word
    shift = 0.0
    pieces, last_cut = [], 0
    starts = []
    for i, ws in enumerate(scene_words):
        if not ws:
            starts.append(None)
            continue
        first = ws[0][1]
        nxt = next((scene_words[j][0][1] for j in range(i + 1, len(texts)) if scene_words[j]), None)
        cut = (ws[-1][2] + nxt) / 2 if nxt is not None else len(pcm) / SR
        start = first - 0.12 if i else 0.0
        natural = cut - max(0.0, start)
        need = max(0.0, MIN_DUR.get(sc["scenes"][i]["type"], 0) - natural)
        if sc["scenes"][i]["type"] == "outro":
            need += 1.2
        for w in ws:
            w[1] += shift
            w[2] += shift
        starts.append(start + shift)
        ci = int(cut * SR)
        pieces.append(pcm[last_cut:ci])
        if need > 0:
            pieces.append(np.zeros((int(need * SR), 2), np.float32))
        last_cut = ci
        shift += need
    pieces.append(pcm[last_cut:])
    out = np.concatenate(pieces)
    total = len(out) / SR
    return out, scene_words, starts, total


def build_audio(total, vo, timeline, video):
    n = int(total * SR) + SR
    mix = np.zeros((n, 2), np.float32)
    i0 = int(LEAD * SR)
    mix[i0:i0 + len(vo)] += vo[:n - i0]
    bed = sound.music(total + 1)
    bed = bed[:n] if len(bed) >= n else np.pad(bed, ((0, n - len(bed)), (0, 0)))
    env = (np.abs(mix).max(1) > 0.02).astype(np.float32)
    env = np.convolve(env, np.ones(SR // 5) / (SR // 5), mode="same")
    duck = 1 - 0.6 * np.clip(env * 3, 0, 1)
    out = mix + bed * duck[:, None]
    fx = np.zeros(n, np.float32)

    def add(sig, at, gain=1.0):
        i = int(max(0, at) * SR)
        if i < n:
            fx[i:i + len(sig)] += sig[:n - i] * gain

    for sc in timeline[1:]:
        add(sound.whoosh(), sc["start"] - 0.2, 0.8)
    for sc in timeline:
        if sc["type"] == "overlay":
            r = sound.riser(1.0)
            add(r, sc["start"] + video.LAND - 1.0, 0.8)
            add(sound.impact(), sc["start"] + video.LAND, 0.9)
        if sc["type"] == "fit":
            for ti in video.fit_times():
                add(sound.pop(), sc["start"] + ti, 0.8)
        if sc["type"] == "fit_tile":
            for ti in video.tile_times():
                add(sound.pop(), sc["start"] + ti, 0.9)
        if sc["type"] in ("compare", "fact", "compare_focus"):
            add(sound.impact(0.6), sc["start"] + 0.3, 0.35)
        if sc["type"] == "title":
            add(sound.riser(0.9), 0.0, 0.5)
            add(sound.impact(0.8), 0.95, 0.5)
    out += fx[:, None]
    fade = int(SR * 0.7)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = np.abs(out).max()
    if peak > 0.98:
        out *= 0.98 / peak
    return out


SPLIT_AT = 5.6
KEYS = [("gdp_per_person", r"per person|income"), ("population", r"people|population"), ("gdp", r"gdp|econom|dollars"),
        ("area", r"square kilomet"), ("life_expectancy", r"live to|years old|life expectancy"), ("density", r"per square")]


def _beat(x, words, names):
    """The second visual for a long scene, chosen from what its second half says."""
    text = " ".join(w for w, _, _ in words).lower()
    if x["type"] == "fact" and x.get("_names"):
        other = [c for c in x["_names"] if c != x.get("country")]
        if other:
            return {"type": "fact", "country": other[0], "metric": x.get("metric"), "headline": x.get("headline")}
    for metric, pat in KEYS:
        if re.search(pat, text) and names.get(metric):
            if x["type"] == "compare" and x.get("metric") == metric:
                return {"type": "compare_focus", "metric": metric}
            if x["type"] in ("compare_focus", "fact") and x.get("metric") == metric:
                break
            return {"type": "compare", "metric": metric}
    if x["type"] == "fit":
        return {"type": "fit_tile"}
    if x["type"] == "compare":
        return {"type": "compare_focus", "metric": x["metric"]}
    if x["type"] == "fact" and x.get("_names"):
        other = [c for c in x["_names"] if c != x.get("country")]
        if other:
            return {"type": "fact", "country": other[0], "metric": x.get("metric"), "headline": x.get("headline")}
    if x["type"] == "overlay":
        return {"type": "fit_tile"}
    return None


def split_long(timeline, both):
    """A long scene gets a second visual (at a clause that starts a new idea, or halfway), so the picture changes
    every few seconds and matches what is being said."""
    out = []
    for j, x in enumerate(timeline):
        ws = x["words"]
        if x["type"] in ("title", "outro") or x["dur"] < SPLIT_AT or len(ws) < 6:
            out.append(x)
            continue
        # candidate cuts: word after a comma / full stop, not too near either end
        lo, hi = x["start"] + 1.8, x["start"] + x["dur"] - 1.8
        cands = [i for i in range(2, len(ws) - 2) if ws[i - 1][0][-1:] in ",.;:!?" and lo <= ws[i][1] <= hi]
        mid = x["start"] + x["dur"] / 2
        k = min(cands, key=lambda i: abs(ws[i][1] - mid)) if cands else \
            min(range(2, len(ws) - 2), key=lambda i: abs(ws[i][1] - mid))
        beat = _beat(x, ws[k:], both)
        after = timeline[j + 1] if j + 1 < len(timeline) else {}
        if beat and beat.get("type") == "compare_focus" and after.get("type") == "fact" and after.get("metric") == beat.get("metric"):
            beat = None           # the next scene shows this number big already
        if not beat:
            out.append(x)
            continue
        cut = ws[k][1] - 0.1
        a = dict(x, dur=cut - x["start"], words=ws[:k])
        b = dict(x, start=cut, dur=x["start"] + x["dur"] - cut, words=ws[k:])
        b.update(beat)
        out += [a, b]
    return out


_V = None


def _frame(i):
    return _V.render(i / render.FPS).tobytes()


def build(a, b, out, cover=None, meta=None, script_path=None, script_in=None):
    global _V
    t0 = time.time()
    A, B, facts = F.pair(a, b)
    log(f"{A['name']} {A['area']:.0f} km² ({A['source']}), {B['name']} {B['area']:.0f} km² ({B['source']})")
    sc = json.load(open(script_in)) if script_in else S.write(facts, A, B)
    log(f"Script ({sc.get('writer')}, {sum(len(s['say'].split()) for s in sc['scenes'])} words): "
        + " | ".join(s["say"] for s in sc["scenes"]))

    speed = 1.0
    for _ in range(4):
        vo, scene_words, starts, total = narrate_scenes(sc, speed)
        total += LEAD
        if total <= MAX_S:
            break
        speed = round(min(1.35, speed * max(1.04, total / MAX_S)), 3)
        log(f"{total:.1f} s is too long: reading faster ({speed}x)")
    timeline = []
    for i, s in enumerate(sc["scenes"]):
        if starts[i] is None:
            continue
        st = 0.0 if not timeline else starts[i] + LEAD
        timeline.append(dict(s, start=st, words=[(w, ws + LEAD, we + LEAD) for w, ws, we in scene_words[i]]))
    for i, x in enumerate(timeline):
        x["dur"] = (timeline[i + 1]["start"] if i + 1 < len(timeline) else total) - x["start"]
    for x in timeline:
        x["_names"] = [A["name"], B["name"]] if (x.get("metric") and A.get(x["metric"]) and B.get(x["metric"])) else []
    both = {m: bool(A.get(m) and B.get(m)) for m, _ in KEYS}
    timeline = split_long(timeline, both)
    v = render.Video(A, B, sc, timeline, total)
    log(f"Length {total:.1f} s: " + ", ".join(f"{x['type']} {x['dur']:.1f}s" for x in v.tl))
    mix = build_audio(total, vo, timeline, v)
    _V = v
    frames = int(total * render.FPS)
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.f32")
        mix.astype("<f4").tofile(wav)
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s",
                              f"{render.W}x{render.H}", "-r", str(render.FPS), "-i", "-", "-f", "f32le", "-ar", str(SR),
                              "-ac", "2", "-i", wav, "-c:v", "libx264", "-preset", "medium", "-crf", "18", "-pix_fmt",
                              "yuv420p", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-shortest", out],
                             stdin=subprocess.PIPE)
        workers = max(1, min(int(os.environ.get("EXPLAINER_WORKERS", os.cpu_count() or 1)), 8))
        if workers > 1:
            with mp.get_context("fork").Pool(workers) as pool:
                for buf in pool.imap(_frame, range(frames), chunksize=6):
                    p.stdin.write(buf)
        else:
            for f in range(frames):
                p.stdin.write(_frame(f))
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
    log(f"Video {out}: {frames} frames, {workers} workers, {time.time() - t0:.0f} s")

    if cover:
        ov = next((x for x in timeline if x["type"] == "overlay"), timeline[0])
        lead = A["name"].removeprefix("the ")      # the planner puts the country the usual map exaggerates first
        v.render(ov["start"] + ov["dur"] - 0.3, cover=["HOW BIG IS", f"{lead.upper()} REALLY?"]).save(cover, quality=92)
    title = sc.get("title") or f"{A['name']} vs {B['name']}"
    tags = [x for x in (sc.get("tags") or []) if isinstance(x, str)][:12]
    m = {"title": (title[:88] + " #shorts").strip(),
         "description": "\n".join([
             sc["scenes"][0]["say"], "",
             f"{A['name']} vs {B['name']} compared at true scale (equal-area projection), with real numbers.",
             f"Data: Wikidata, Natural Earth. Imagery: {v.earth.credit}. Flags: flag-icons (MIT).",
             "Narration voice is AI-generated.", "",
             " ".join("#" + re.sub(r"[^A-Za-z0-9]", "", x) for x in (tags[:4] + ["shorts", "geography", "maps"]))]),
         "tags": tags + ["shorts", "geography", "country comparison", "true size map"],
         "writer": sc.get("writer"), "seconds": round(total, 1), "script": sc["scenes"], "facts": facts}
    if meta:
        json.dump(m, open(meta, "w"), indent=1, ensure_ascii=False)
    if script_path:
        json.dump(sc, open(script_path, "w"), indent=1, ensure_ascii=False)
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
