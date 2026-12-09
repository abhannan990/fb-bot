"""Make money-by-country Shorts for AH MARKETS (1080x1920, 30 fps, under 60 s), from official data only.

    python -m moneyshorts.make --count 3 --out-dir out/        # today's Shorts
    python -m moneyshorts.make --topic vs --a PAK --b GBR --out-dir out/
    python -m moneyshorts.make --fake --out-dir out/            # offline test: made-up data, silent voice

Each Short gets <name>.mp4 and <name>.json (title, description, tags) next to it.
"""
import argparse
import json
import os
import random
import re
import subprocess
import tempfile

import numpy as np

from bot.util import log
from moneyshorts import data as D, topics as T, voice
from moneyshorts.render import Frame, W, H

FPS = 30
SR = voice.SR
LEAD = 0.5
TAIL = 1.4


def sentences(spec):
    """[(kind, index, sentence)] in reading order."""
    out = [("intro", None, spec["intro"])]
    if spec["kind"] == "versus":
        out += [("row", i, r["say"]) for i, r in enumerate(spec["rows"])]
    else:
        out += [("item", i, it["say"]) for i, it in enumerate(spec["items"])]
    out.append(("outro", None, spec["outro"]))
    return out


def plan(spec):
    parts = sentences(spec)
    text = " ".join(" ".join(p[2].split()) for p in parts)
    pcm, times = voice.narrate(text)
    toks = text.split()
    words, timeline, k = [], [], 0
    for kind, i, s in parts:
        n = len(s.split())
        if k < len(times):
            timeline.append({"kind": kind, "i": i, "start": max(0.0, times[k][0] - 0.12) + LEAD})
        k += n
    words = [(w, s + LEAD, e + LEAD) for w, (s, e) in zip(toks, times)]
    total = LEAD + len(pcm) / SR + TAIL
    return pcm, words, timeline, total


def audio(pcm, timeline, total):
    from markets.sound import music
    n = int(total * SR)
    out = np.zeros((n, 2), np.float32)
    i0 = int(LEAD * SR)
    out[i0:i0 + len(pcm)] += pcm[:n - i0]
    m = music(bpm=100, seed=7) * 2.6
    reps = n // len(m) + 1
    bed = np.concatenate([m] * reps)[:n]
    env = (np.abs(out).max(1) > 0.02).astype(np.float32)
    env = np.convolve(env, np.ones(SR // 5) / (SR // 5), mode="same")
    out += bed * (1 - 0.55 * np.clip(env * 3, 0, 1))[:, None]
    for s in timeline:                      # a soft pop as each country lands
        if s["kind"] in ("item", "row"):
            a = int(s["start"] * SR)
            L = int(0.12 * SR)
            tt = np.arange(L) / SR
            pop = (np.sin(2 * np.pi * (900 - 2500 * tt) * tt) * np.exp(-tt * 38) * 0.35).astype(np.float32)
            out[a:a + L] += np.stack([pop, pop], 1)[:max(0, n - a)]
    fade = int(SR * 0.8)
    out[-fade:] *= np.linspace(1, 0, fade)[:, None]
    peak = np.abs(out).max() or 1
    if peak > 0.97:
        out *= 0.97 / peak
    return out


def meta(spec, d):
    names = [it["name"] for it in spec.get("items", [])] or [spec.get("name_a"), spec.get("name_b")]
    title = spec["title"]
    if spec["kind"] == "versus":
        title += ": Income, Prices & Money Compared"
    else:
        title = f"{spec['title']} ({len(spec['items'])} Countries)"
    title = (title + " #shorts")[:100]
    lines = [f"{spec['title']}: {spec['explain']}", ""]
    if spec["kind"] == "versus":
        for r in spec["rows"]:
            lines.append(f"{r['label'].title()}: {spec['name_a']} {r['show_a']} · {spec['name_b']} {r['show_b']} ({r['year']})")
    else:
        for it in sorted(spec["items"], key=lambda x: x["rank"]):
            lines.append(f"#{it['rank']} {it['name']}: {it['show']} ({it['year']})")
    lines += ["", f"Source: {spec['source']}.",
              "Facts from official data only. Nothing here is financial advice. The voice is AI-generated.",
              "", "#money #economy #countries #costofliving #shorts"]
    tags = spec["tags"] + [n for n in names if n][:8] + ["money facts", "economy", "country comparison", "ah markets"]
    seen, tg = set(), []
    for x in tags:
        if x.lower() not in seen and sum(len(y) + 3 for y in tg) + len(x) < 480:
            seen.add(x.lower())
            tg.append(x)
    return {"title": title, "description": "\n".join(lines), "tags": tg}


def build(spec, d, out):
    spec["iso2"] = {c: v["iso2"] for c, v in d["countries"].items()}
    spec["fmt"] = "pct" if spec["id"] == "infl" else "money"
    if spec["kind"] == "rank":
        spec["unit_line"] = (spec["note"] if len(spec["note"]) <= 58 else spec["note"].split(",")[0]).upper()
    pcm, words, timeline, total = plan(spec)
    if total > 59:
        log(f"Short is {total:.1f} s, over 59 s: trimming items")
        return None
    fr = Frame(spec, timeline, words, total)
    tmp = tempfile.mkdtemp()
    wav = os.path.join(tmp, "a.f32")
    audio(pcm, timeline, total).tofile(wav)
    p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                          "-r", str(FPS), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav,
                          "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
                          "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart", out],
                         stdin=subprocess.PIPE)
    nf = int(total * FPS)
    for k in range(nf):
        p.stdin.write(fr.draw(k / FPS).tobytes())
    p.stdin.close()
    if p.wait():
        raise SystemExit("ffmpeg failed")
    m = meta(spec, d)
    m.update(seconds=round(total, 1), script=[s for _, _, s in sentences(spec)], id=spec["id"])
    json.dump(m, open(re.sub(r"\.mp4$", ".json", out), "w"), indent=1, ensure_ascii=False)
    log(f"Short made: {out} ({total:.1f} s) · {m['title']}")
    return m


def fake_data():
    rnd = random.Random(3)
    cs = {c: {"name": c, "iso2": "", "region": ""} for c in D.POPULAR}
    names = {"USA": "United States", "GBR": "United Kingdom", "PAK": "Pakistan", "IND": "India", "DEU": "Germany",
             "JPN": "Japan", "BRA": "Brazil", "EGY": "Egypt", "NGA": "Nigeria", "TUR": "Turkiye", "CHE": "Switzerland"}
    for c, n in names.items():
        cs[c]["name"] = n
    ser = {k: {c: (v, 2024) for c in D.POPULAR for v in [rnd.uniform(*r)]}
           for k, r in (("plr", (0.25, 1.4)), ("gni", (900, 90000)), ("gni_ppp", (4000, 100000)), ("infl", (0.5, 40)),
                        ("salary", (150, 7000)), ("minwage", (60, 3500)))}
    ser["plr"]["USA"] = (1.0, 2024)
    return {"countries": cs, "series": ser}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--count", type=int, default=3)
    ap.add_argument("--topic")
    ap.add_argument("--a")
    ap.add_argument("--b")
    ap.add_argument("--out-dir", default="out")
    ap.add_argument("--fake", action="store_true")
    ap.add_argument("--upload", type=int, default=0, help="make and upload this many new Shorts to AH MARKETS")
    a = ap.parse_args()
    os.makedirs(a.out_dir, exist_ok=True)
    if a.fake:
        os.environ.setdefault("MONEY_TTS", "silent")
    d = fake_data() if a.fake else D.load()
    if a.upload:
        from moneyshorts import upload as U
        done = U.posted_titles()
        n = 0
        for s in T.candidates(d):
            m = meta(s, d)
            if U.norm(m["title"]) in done:
                continue
            out = os.path.join(a.out_dir, f"{s['id']}.mp4")
            if not build(s, d, out):
                continue
            U.upload(out, json.load(open(re.sub(r"\.mp4$", ".json", out))))
            done.add(U.norm(m["title"]))
            n += 1
            if n >= a.upload:
                break
        log(f"{n} Shorts uploaded")
        return
    if a.topic == "vs" and a.a:
        specs = [T.versus(d, random.Random(1), a.a.upper(), a.b.upper())]
    elif a.topic:
        specs = [T.make(d, a.topic, "manual")]
    else:
        specs = T.todays(d, a.count)
    made = []
    for i, s in enumerate(specs):
        if not s:
            continue
        out = os.path.join(a.out_dir, f"{i + 1}-{s['id']}.mp4")
        try:
            m = build(s, d, out)
            if m:
                made.append(out)
        except Exception as e:
            log(f"Short {s['id']} failed: {e}")
    log(f"{len(made)} Shorts made")


if __name__ == "__main__":
    main()
