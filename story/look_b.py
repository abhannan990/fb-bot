"""Look B: an illustrated story. One poster-style illustration per beat (Cloudflare's free image model, all in the same
art style), brought to life with camera moves, a soft parallax drift, light and dust, quick whip transitions, big
title words, animated diagrams (cracks, pressure arrows, stress flow) and word-by-word captions.

    python -m story.look_b story/samples/plane-windows.json --out b.mp4
"""
import argparse
import base64
import json
import math
import multiprocessing as mp
import os
import time
import urllib.parse
import urllib.request
import zlib

import cv2
import numpy as np
from PIL import Image, ImageFilter

from bot.util import log
from explainer.render import fit_text, put, text_img, back, ease_out, ease_io, clamp, YELLOW, WHITE
from story import common as C

MODELS = [("@cf/leonardo/lucid-origin", {"width": 768, "height": 1344}),
          ("@cf/black-forest-labs/flux-1-schnell", {"steps": 6})]
CACHE = os.path.expanduser("~/.cache/story")
CREAM = (255, 240, 214)
RED = (255, 77, 77)


def image(prompt, key):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, f"{key}.jpg")
    if os.path.exists(path):
        return Image.open(path).convert("RGB")
    acct, tok = os.environ.get("CF_ACCOUNT_ID", ""), os.environ.get("CF_API_TOKEN", "")
    for model, extra in (MODELS if acct and tok and not _LIMITED else []):
        for attempt in range(2):
            try:
                body = dict(extra, prompt=prompt)
                req = urllib.request.Request(f"https://api.cloudflare.com/client/v4/accounts/{acct}/ai/run/{model}",
                                             data=json.dumps(body).encode(),
                                             headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json"})
                raw = urllib.request.urlopen(req, timeout=120).read()
                try:
                    data = base64.b64decode(json.loads(raw)["result"]["image"])
                except Exception:
                    data = raw
                open(path, "wb").write(data)
                log(f"Picture {key}: {model}")
                return Image.open(path).convert("RGB")
            except Exception as e:
                log(f"Picture {key} with {model} failed: {str(e)[:150]}")
                if getattr(e, "code", 0) == 429:
                    break
                time.sleep(2)
    if acct and not os.path.exists(path):
        _LIMITED.add("cf")  # free daily Cloudflare allowance used up: don't keep asking for every picture
    # free fallback: Pollinations (no key)
    seed = zlib.crc32(key.encode()) % 100000
    url = ("https://image.pollinations.ai/prompt/" + urllib.parse.quote(prompt[:900]) +
           f"?width=768&height=1344&nologo=true&model=flux&seed={seed}")
    for attempt in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "story-reel/1.0"})
            data = urllib.request.urlopen(req, timeout=180).read()
            if len(data) < 5000:
                raise ValueError(f"tiny answer {data[:120]!r}")
            open(path, "wb").write(data)
            Image.open(path).convert("RGB")
            log(f"Picture {key}: pollinations flux")
            return Image.open(path).convert("RGB")
        except Exception as e:
            log(f"Picture {key} with pollinations failed: {str(e)[:150]}")
            if os.path.exists(path):
                os.remove(path)
            time.sleep(8 + 8 * attempt)
    raise SystemExit(f"No picture for {key}")


_LIMITED = set()


def cover_fit(im, w, h):
    s = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * s + 0.5), int(im.height * s + 0.5)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


MOVES = ["push", "pan_up", "pull", "pan_left", "push_tilt", "pan_right"]


class Reel:
    def __init__(self, story, tl, total):
        self.s, self.tl, self.total = story, tl, total
        self.chs = C.chunks(tl)
        self.pics = []
        for x in tl:
            im = image(f"{x['b']}, {story['style']}", f"{story['id']}-{x['i']}")
            big = cover_fit(im, int(C.W * 1.22), int(C.H * 1.22))
            arr = np.asarray(big).astype(np.float32)
            # gentle grade: a touch more contrast, warm highlights
            arr = np.clip((arr - 128) * 1.06 + 130, 0, 255)
            self.pics.append(arr.astype(np.uint8))
        rng = np.random.default_rng(5)
        self.dust = rng.random((70, 4))
        g = rng.normal(0, 1, (C.H // 2, C.W // 2)).astype(np.float32)
        self.grain = cv2.resize(g, (C.W, C.H))
        yy, xx = np.mgrid[0:C.H, 0:C.W]
        self.vig = (1 - 0.55 * (((xx - C.W / 2) / C.W) ** 2 + ((yy - C.H / 2) / C.H) ** 2) * 2.0).astype(np.float32)

    def beat_at(self, t):
        cur = self.tl[0]
        for x in self.tl:
            if x["start"] <= t:
                cur = x
        return cur

    # ---------- camera on one picture ----------
    def shot(self, i, lt, d):
        pic = self.pics[i]
        ph, pw = pic.shape[:2]
        p = ease_io(clamp(lt / max(d, 0.5)))
        mv = MOVES[i % len(MOVES)]
        z, dx, dy, rot = 1.0, 0.0, 0.0, 0.0
        if mv == "push":
            z = 1.0 + 0.14 * p
        elif mv == "pull":
            z = 1.16 - 0.14 * p
        elif mv == "pan_up":
            z, dy = 1.05, (0.5 - p) * 140
        elif mv == "pan_left":
            z, dx = 1.06, (p - 0.5) * 120
        elif mv == "pan_right":
            z, dx = 1.06, (0.5 - p) * 120
        else:
            z, rot = 1.04 + 0.1 * p, (p - 0.5) * 2.5
        z *= 1 + 0.10 * (1 - ease_out(lt / 0.45))           # punch-in on the cut
        cx, cy = pw / 2 + dx, ph / 2 + dy
        sc = z * C.W / (pw / 1.22)
        M = cv2.getRotationMatrix2D((cx, cy), rot, sc)
        M[0, 2] += C.W / 2 - cx
        M[1, 2] += C.H / 2 - cy
        return cv2.warpAffine(pic, M, (C.W, C.H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    # ---------- diagrams drawn on top ----------
    def crack(self, arr, lt):
        rng = np.random.default_rng(11)
        pts = [(560.0, 760.0)]
        a = math.radians(35)
        for _ in range(26):
            a += rng.normal(0, 0.45)
            L = rng.uniform(18, 34)
            pts.append((pts[-1][0] + math.cos(a) * L, pts[-1][1] + math.sin(a) * L))
        n = int(len(pts) * clamp((lt - 0.4) / 1.6))
        for i in range(max(0, n - 1)):
            p0 = tuple(int(v) for v in pts[i])
            p1 = tuple(int(v) for v in pts[i + 1])
            cv2.line(arr, p0, p1, (20, 10, 10), 9, cv2.LINE_AA)
            cv2.line(arr, p0, p1, (255, 240, 220), 3, cv2.LINE_AA)
        if n > 1:
            x, y = pts[n - 1]
            cv2.circle(arr, (int(x), int(y)), 10 + int(6 * math.sin(lt * 12)), RED, 3, cv2.LINE_AA)

    def arrows(self, arr, lt):
        cx, cy = C.W / 2, 840
        for k in range(12):
            a = k / 12 * 2 * math.pi
            ph = (lt * 0.9 + k * 0.08) % 1
            r0, r1 = 210 + ph * 120, 280 + ph * 120
            al = math.sin(ph * math.pi)
            col = tuple(int(c * al + 30 * (1 - al)) for c in CREAM)
            p0 = (int(cx + math.cos(a) * r0), int(cy + math.sin(a) * r0 * 1.25))
            p1 = (int(cx + math.cos(a) * r1), int(cy + math.sin(a) * r1 * 1.25))
            cv2.arrowedLine(arr, p0, p1, col, 7, cv2.LINE_AA, tipLength=0.4)

    def flow(self, arr, lt, kind):
        """Stress 'flow lines' bending around a hole: square = crowded at the corners, round = smooth."""
        ov = np.zeros_like(arr)
        cx, cy, hw = C.W / 2, 830, 150
        for k in range(-9, 10):
            y0 = cy + k * 34
            pts = []
            for x in np.linspace(60, C.W - 60, 120):
                dxn = (x - cx) / hw
                bump = math.exp(-dxn * dxn * (1.6 if kind == "round" else 0.9))
                off = 0.0
                if abs(k * 34) < hw * 1.6:
                    side = 1 if k >= 0 else -1
                    push = (hw * 1.05 - abs(k * 34)) if abs(k * 34) < hw * 1.05 else 0
                    off = side * (push + 12) * bump
                    if kind == "square":
                        off = side * max(0, push + 4) * (1 if abs(dxn) < 1.05 else bump ** 3)
                pts.append((x, y0 + off))
            q = (lt * 160) % 40
            pts = np.array(pts, np.int32)
            cv2.polylines(ov, [pts], False, (150, 220, 255), 3, cv2.LINE_AA)
            dots = pts[int(q) % 6::6]
            for p in dots:
                cv2.circle(ov, tuple(int(v) for v in p), 4, WHITE, -1, cv2.LINE_AA)
        if kind == "square":
            cv2.rectangle(ov, (int(cx - hw), int(cy - hw)), (int(cx + hw), int(cy + hw)), (20, 30, 40), -1)
            cv2.rectangle(ov, (int(cx - hw), int(cy - hw)), (int(cx + hw), int(cy + hw)), CREAM, 5)
            pulse = 0.5 + 0.5 * math.sin(lt * 7)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    c = (int(cx + sx * hw), int(cy + sy * hw))
                    for r, a in ((70, 0.25), (44, 0.5), (24, 1.0)):
                        cv2.circle(ov, c, int(r * (0.8 + 0.4 * pulse)), tuple(int(v * a) for v in RED), -1, cv2.LINE_AA)
        else:
            cv2.ellipse(ov, (int(cx), int(cy)), (int(hw), int(hw * 1.25)), 0, 0, 360, (20, 30, 40), -1, cv2.LINE_AA)
            cv2.ellipse(ov, (int(cx), int(cy)), (int(hw), int(hw * 1.25)), 0, 0, 360, (120, 255, 190), 5, cv2.LINE_AA)
        a = clamp((lt - 0.2) / 0.5) * 0.85
        m = (ov.max(2, keepdims=True) > 0).astype(np.float32) * a
        arr[:] = (arr * (1 - m) + ov * m).astype(np.uint8)

    # ---------- one frame ----------
    def frame(self, t):
        x = self.beat_at(t)
        i, lt, d = x["i"], t - x["start"], x["dur"]
        arr = self.shot(i, lt, d).astype(np.float32)
        # whip transition: the first 0.22 s slides in from the side with motion blur
        if lt < 0.22 and i > 0:
            k = 1 - ease_out(lt / 0.22)
            shift = int(k * 260) * (1 if i % 2 else -1)
            arr = np.roll(arr, shift, axis=1)
            ks = max(3, int(k * 60)) | 1
            arr = cv2.blur(arr, (ks, 1))
        # light: vignette, warm flicker, grain, dust
        arr *= self.vig[..., None] * (0.97 + 0.03 * math.sin(t * 9))
        arr += self.grain[..., None] * 7
        arr = np.clip(arr, 0, 255).astype(np.uint8)
        for k in range(len(self.dust)):
            px = (self.dust[k, 0] * C.W + t * 18 * (self.dust[k, 2] - 0.5)) % C.W
            py = (self.dust[k, 1] * C.H - t * 30 * (0.4 + self.dust[k, 3])) % C.H
            cv2.circle(arr, (int(px), int(py)), 1 + int(self.dust[k, 2] * 2), (255, 236, 200), -1, cv2.LINE_AA)
        if x.get("crack"):
            self.crack(arr, lt)
        if x.get("arrows"):
            self.arrows(arr, lt)
        if x.get("hot"):
            self.flow(arr, lt, x["hot"])
        img = Image.fromarray(arr).convert("RGBA")
        if i == 0:
            head = self.s.get("headline", "")
            from explainer.render import wrap
            for j, ln in enumerate(wrap(head, 14)[:3]):
                put(img, fit_text(ln, "Anton-Regular.ttf", 128, 1000, fill=CREAM if j else WHITE, stroke=8), C.W / 2,
                    300 + j * 140, scale=max(0.01, back((lt - 0.1 - j * 0.12) / 0.4)))
        if x.get("big"):
            put(img, fit_text(x["big"], "Anton-Regular.ttf", 170, 1000, fill=CREAM, stroke=9), C.W / 2, 330,
                scale=max(0.01, back((lt - 0.15) / 0.4)))
        if x.get("counter"):
            a, b, label = x["counter"]
            v = a + (b - a) * ease_io(clamp((lt - 0.3) / max(1.0, d - 0.8)))
            put(img, fit_text(f"{v:,.0f}", "Anton-Regular.ttf", 190, 1000, fill=CREAM, stroke=9), C.W / 2, 300)
            put(img, text_img(label, "Anton-Regular.ttf", 64, fill=YELLOW, stroke=4), C.W / 2, 430)
        C.captions(img, t, self.chs)
        return np.asarray(img.convert("RGB")).tobytes()


_R = None


def _frame(i):
    return _R.frame(i / C.FPS)


def main():
    global _R
    ap = argparse.ArgumentParser()
    ap.add_argument("story")
    ap.add_argument("--out", default="b.mp4")
    ap.add_argument("--timeline", help="save the timeline (for look A)")
    ap.add_argument("--timeline-only", action="store_true", help="only make the voice, sound and timeline")
    ap.add_argument("--use-timeline", help="reuse a saved timeline + sound instead of making a new voice")
    a = ap.parse_args()
    story = C.load(a.story)
    if a.use_timeline:
        saved = json.load(open(a.use_timeline))
        tl, total = saved["beats"], saved["total"]
        for x in tl:
            x["words"] = [tuple(w) for w in x["words"]]
        audio = np.fromfile(a.use_timeline.replace(".json", ".f32"), dtype="<f4").reshape(-1, 2)
    else:
        vo, tl, total, lead = C.narrate(story)
        log(f"Narration {total:.1f} s: " + ", ".join(f"{x['i']}:{x['dur']:.1f}s" for x in tl))
        audio = C.mix(vo, tl, total, lead)
    if a.timeline:
        json.dump({"total": total, "lead": lead, "beats": tl}, open(a.timeline, "w"), indent=1)
        audio.astype("<f4").tofile(a.timeline.replace(".json", ".f32"))
    if a.timeline_only:
        return
    _R = Reel(story, tl, total)
    n = int(total * C.FPS)
    with mp.get_context("fork").Pool(max(1, os.cpu_count() or 1)) as pool:
        C.encode(pool.imap(_frame, range(n), chunksize=8), audio, total, a.out)
    log(f"Look B: {a.out}, {n} frames")


if __name__ == "__main__":
    main()
