"""Shared parts of the story reels: the one-take narration and its timeline, the sound mix, captions and encoding.

A story is a JSON file (story/samples/*.json) with "beats": each beat is one sentence or two of narration plus what
each look shows while it is said. The narration is read in ONE take, and every beat starts when its first word does.
"""
import json
import os
import subprocess
import tempfile

import numpy as np
from PIL import Image, ImageDraw

from explainer import make, sound, voice
from explainer.render import YELLOW, WHITE, font, ease_out, put

SR = voice.SR
W, H, FPS = 1080, 1920, 30
CAP_Y = 1420


def load(path):
    return json.load(open(path))


def narrate(story, speed=None):
    """-> (voice pcm, timeline [{beat..., start, dur, words:[(w, s, e)]}], total seconds).
    Default pace 1.3x (the person's choice, 9 Dec 2026); a story can set its own "speed", or env STORY_SPEED."""
    if speed is None:
        speed = float(story.get("speed") or os.environ.get("STORY_SPEED") or 1.3)
    sc = {"scenes": [dict(b, type=("outro" if i == len(story["beats"]) - 1 else "beat")) for i, b in enumerate(story["beats"])]}
    vo, scene_words, starts, total = make.narrate_scenes(sc, speed)
    lead = 0.3
    total += lead
    tl = []
    for i, b in enumerate(story["beats"]):
        st = 0.0 if not tl else starts[i] + lead
        tl.append(dict(b, i=i, start=st, words=[(w, s + lead, e + lead) for w, s, e in scene_words[i]]))
    for i, x in enumerate(tl):
        x["dur"] = (tl[i + 1]["start"] if i + 1 < len(tl) else total) - x["start"]
    return vo, tl, total, lead


def mix(vo, tl, total, lead, mood="tense"):
    n = int(total * SR) + SR
    out = np.zeros((n, 2), np.float32)
    i0 = int(lead * SR)
    out[i0:i0 + len(vo)] += vo[:n - i0]
    bed = sound.music(total + 1, bpm=96 if mood == "tense" else 112, key=50)
    bed = bed[:n] if len(bed) >= n else np.pad(bed, ((0, n - len(bed)), (0, 0)))
    env = (np.abs(out).max(1) > 0.02).astype(np.float32)
    env = np.convolve(env, np.ones(SR // 5) / (SR // 5), mode="same")
    out += bed * (1 - 0.65 * np.clip(env * 3, 0, 1))[:, None] * 0.8
    fx = np.zeros(n, np.float32)

    def add(sig, at, g):
        i = int(max(0, at) * SR)
        if i < n:
            fx[i:i + len(sig)] += sig[:n - i] * g

    for x in tl[1:]:
        add(sound.whoosh(), x["start"] - 0.18, 0.7)
    for x in tl:
        if x.get("big") or x.get("crack"):
            add(sound.impact(0.8), x["start"] + 0.2, 0.45)
    try:                                     # story4 reels: per-beat sound effects ("sfx" cues, story4/sfx.py)
        from story4 import sfx as SFX
        if any(x.get("sfx") for x in tl):
            SFX.apply(add, tl, total)
            fx = np.tanh(fx * 1.1) / 1.1     # soft limit so a gun blast never squashes the whole mix
    except Exception as e:
        print("sfx skipped", e)
    out += fx[:, None]
    f = int(SR * 0.6)
    out[-f:] *= np.linspace(1, 0, f)[:, None]
    pk = np.abs(out).max()
    if pk > 0.98:
        out *= 0.98 / pk
    return out


def chunks(tl):
    out = []
    for sc in tl:
        cur = []
        for w in sc["words"]:
            cur.append(w)
            mx = int(os.environ.get("STORY_CAP_WORDS", "3"))
            if len(cur) >= mx or len(" ".join(x[0] for x in cur)) >= 14 or w[0][-1:] in ".,!?;:":
                out.append(cur)
                cur = []
        if cur:
            out.append(cur)
    return out


def captions(img, t, chs, y=CAP_Y, size=96):
    """1-3 words at a time; the spoken word lights up yellow; a quick pop on each new chunk."""
    cur = None
    for i, ch in enumerate(chs):
        end = chs[i + 1][0][1] if i + 1 < len(chs) else ch[-1][2] + 0.6
        if ch[0][1] - 0.02 <= t < end:
            cur = ch
            break
    if not cur:
        return
    f = font("Anton-Regular.ttf", size)
    words = [w.upper().strip("\"") for w, _, _ in cur]
    widths = [f.getlength(w) for w in words]
    space = 24
    total = sum(widths) + space * (len(words) - 1)
    if total > 980:
        size = int(size * 980 / total)
        f = font("Anton-Regular.ttf", size)
        widths = [f.getlength(w) for w in words]
        space = 24 * size / 96
        total = sum(widths) + space * (len(words) - 1)
    layer = Image.new("RGBA", (int(total) + 60, size + 80), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    x = 30
    for (w, s, e), word, wd in zip(cur, words, widths):
        active = s <= t < max(e, s + 0.12)
        col = YELLOW if active else WHITE
        d.text((x + 3, 22), word, font=f, fill=(0, 0, 0, 160), stroke_width=10, stroke_fill=(0, 0, 0, 160))
        d.text((x, 16), word, font=f, fill=col, stroke_width=8, stroke_fill=(0, 0, 0))
        x += wd + space
    put(img, layer, W / 2, y, scale=1 + 0.16 * (1 - ease_out((t - cur[0][1]) / 0.12)))


def encode(frames_iter, audio, total, out, fps=FPS, workers=None):
    with tempfile.TemporaryDirectory() as d:
        wav = os.path.join(d, "a.f32")
        audio.astype("<f4").tofile(wav)
        p = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                              "-r", str(fps), "-i", "-", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", wav,
                              "-c:v", "libx264", "-preset", "medium", "-crf", "19", "-pix_fmt", "yuv420p", "-c:a", "aac",
                              "-b:a", "192k", "-movflags", "+faststart", "-shortest", out], stdin=subprocess.PIPE)
        for buf in frames_iter:
            p.stdin.write(buf)
        p.stdin.close()
        if p.wait():
            raise SystemExit("ffmpeg failed")
