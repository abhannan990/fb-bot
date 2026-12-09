"""Draws the vertical Short (1080x1920, 30 fps): every scene keeps moving (sliding shapes, counting numbers, growing
columns, drifting background, caption pops), because static screens lose viewers in the first seconds."""
import math
import os
import random
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from bot.util import FONTS
from explainer import facts as F

W, H, FPS = 1080, 1920, 30
BG = (9, 14, 30)
COL = {"A": (255, 184, 0), "B": (0, 200, 255)}
WHITE = (255, 255, 255)
YELLOW = (255, 214, 0)
VIS_Y = 860          # centre of the picture area
CAP_Y = 1470         # captions (kept above the Shorts buttons and description)


# ---------- helpers ----------

def ease_out(x):
    x = min(max(x, 0.0), 1.0)
    return 1 - (1 - x) ** 3


def ease_io(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def back(x, s=1.7):
    x = min(max(x, 0.0), 1.0)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


@lru_cache(64)
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


@lru_cache(512)
def text_img(text, name, size, fill=WHITE, stroke=0, stroke_fill=(0, 0, 0)):
    f = font(name, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    im = Image.new("RGBA", (r - l + 4, b - t + 4), (0, 0, 0, 0))
    ImageDraw.Draw(im).text((2 - l, 2 - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
    return im


def fit_text(text, name, size, max_w, **kw):
    while size > 20:
        im = text_img(text, name, size, **kw)
        if im.width <= max_w:
            return im
        size -= 4
    return text_img(text, name, size, **kw)


def put(img, layer, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01 or scale <= 0.01:
        return
    if abs(scale - 1) > 0.01:
        layer = layer.resize((max(1, int(layer.width * scale)), max(1, int(layer.height * scale))), Image.BILINEAR)
    if alpha < 0.99:
        layer = layer.copy()
        a = layer.getchannel("A").point(lambda v: int(v * alpha))
        layer.putalpha(a)
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def poly(arr, rings, color, alpha=1.0, outline=None, thick=4):
    pts = [np.round(r * 16).astype(np.int32) for r in rings if len(r) > 2]
    if not pts:
        return
    if alpha >= 0.99:
        cv2.fillPoly(arr, pts, color, cv2.LINE_AA, shift=4)
    elif alpha > 0.01:
        allp = np.vstack(pts) // 16
        x0, y0 = np.clip(allp.min(0) - 2, 0, [W, H])
        x1, y1 = np.clip(allp.max(0) + 3, 0, [W, H])
        if x1 > x0 and y1 > y0:
            sub = arr[y0:y1, x0:x1]
            ov = sub.copy()
            cv2.fillPoly(ov, [p - np.array([x0 * 16, y0 * 16]) for p in pts], color, cv2.LINE_AA, shift=4)
            cv2.addWeighted(ov, alpha, sub, 1 - alpha, 0, dst=sub)
    if outline is not None:
        cv2.polylines(arr, pts, True, outline, thick, cv2.LINE_AA, shift=4)


def glow_poly(arr, rings, color, fill_alpha, t):
    dim = tuple(int(c * 0.35) for c in color)
    poly(arr, rings, color, fill_alpha)
    cv2.polylines(arr, [np.round(r * 16).astype(np.int32) for r in rings if len(r) > 2], True, dim, 14, cv2.LINE_AA, shift=4)
    poly(arr, rings, color, 0, outline=tuple(min(255, int(c * 0.6 + 110)) for c in color), thick=4)


def norm_rings(shape, box_w, box_h, cx, cy, rot=0.0, k=1.0):
    s = min(box_w / shape.size[0], box_h / shape.size[1]) * k
    return shape.px(s, cx, cy, rot), s


# ---------- background ----------

def _base():
    y = np.linspace(0, 1, H)[:, None]
    top, bot = np.array([14, 22, 48]), np.array([5, 8, 18])
    g = (top * (1 - y) + bot * y)[:, None, :].repeat(W, 1)
    yy, xx = np.mgrid[0:H, 0:W]
    v = 1 - 0.35 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2
    return np.clip(g * v[..., None], 0, 255).astype(np.uint8)


_BASE = None
_DOTS = [(random.Random(i).random(), random.Random(i * 7 + 1).random(), random.Random(i * 13 + 2).random()) for i in range(70)]


def background(t):
    global _BASE
    if _BASE is None:
        _BASE = _base()
    arr = _BASE.copy()
    # slowly turning globe lines
    off = (t * 28) % 120
    for i in range(-2, 12):
        x = int(i * 120 + off)
        cv2.line(arr, (x, 0), (x - 300, H), (22, 34, 66), 1, cv2.LINE_AA)
    for j in range(0, 18):
        y = int(j * 120 + (t * 12) % 120)
        cv2.line(arr, (0, y), (W, y - 90), (20, 30, 60), 1, cv2.LINE_AA)
    for (a, b, c) in _DOTS:
        x = int((a * W + t * (8 + c * 25)) % W)
        y = int((b * H - t * (14 + c * 30)) % H)
        r = 1 + int(c * 2.5)
        cv2.circle(arr, (x, y), r, (60 + int(c * 80), 90 + int(c * 90), 140 + int(c * 100)), -1, cv2.LINE_AA)
    return arr


# ---------- the video ----------

class Video:
    def __init__(self, A, B, script, timeline, total):
        self.A, self.B, self.s = A, B, script
        self.tl, self.total = timeline, total
        self.big, self.small = ("A", "B") if A["area"] >= B["area"] else ("B", "A")
        self.c = {"A": A, "B": B}
        self.name = {k: v["name"] for k, v in self.c.items()}
        self.cover = False

    # ---- pieces used in many scenes ----
    def header(self, img, t):
        a = fit_text(self.name["A"].upper(), "Anton-Regular.ttf", 66, 430, fill=COL["A"], stroke=3)
        b = fit_text(self.name["B"].upper(), "Anton-Regular.ttf", 66, 430, fill=COL["B"], stroke=3)
        vs = text_img("VS", "BebasNeue-Regular.ttf", 54, fill=WHITE)
        y = 250 + 4 * math.sin(t * 2)
        put(img, a, 540 - 60 - a.width / 2, y)
        put(img, vs, 540, y + 2)
        put(img, b, 540 + 60 + b.width / 2, y)

    def captions(self, img, t, items):
        for (t0, t1, text) in items:
            if not t0 <= t < t1:
                continue
            for nm in self.name.values():
                text = text.replace(nm, nm.replace(" ", "\u00a0"))
            words = text.split(" ")
            chunks, cur = [], []
            for w in words:
                if cur and (len(cur) >= 3 or len(" ".join(cur + [w])) > 18):
                    chunks.append(cur)
                    cur = []
                cur.append(w)
            if cur:
                chunks.append(cur)
            lens = np.cumsum([len(" ".join(c)) + 2 for c in chunks])
            pos = (t - t0) / max(0.01, t1 - t0) * lens[-1]
            i = int(np.searchsorted(lens, pos, side="right"))
            i = min(i, len(chunks) - 1)
            start = (lens[i - 1] if i else 0) / lens[-1] * (t1 - t0) + t0
            txt = " ".join(chunks[i]).upper().replace("\u00a0", " ")
            col = YELLOW if any(ch.isdigit() for ch in txt) else WHITE
            im = fit_text(txt, "Anton-Regular.ttf", 104, 960, fill=col, stroke=9)
            k = 1 + 0.16 * (1 - ease_out((t - start) / 0.12))
            put(img, im, 540, CAP_Y, scale=k)

    def progress(self, arr, t):
        x = int(W * min(1, t / self.total))
        arr[0:10, :x] = (255, 255, 255)
        arr[0:10, x:] = (40, 50, 80)

    def wipe(self, arr, t, starts):
        for st in starts:
            p = (t - st) / 0.32
            if 0 <= p <= 1:
                x = -700 + p * (W + 1400)
                pts = np.array([[x, 0], [x + 260, 0], [x - 340, H], [x - 600, H]], np.float32)
                band = arr.copy()
                cv2.fillPoly(band, [np.round(pts).astype(np.int32)], (255, 184, 0) if int(st * 10) % 2 else (0, 170, 255), cv2.LINE_AA)
                cv2.addWeighted(band, 0.85, arr, 0.15, 0, dst=arr)

    # ---- scenes ----
    def sc_title(self, arr, s, t, d):
        for i, key in enumerate(("A", "B")):
            sh = self.c[key]["shape"]
            p = ease_out((t - 0.05 - i * 0.15) / 0.6)
            cx = (290 if key == "A" else 790) + (1 - p) * (-700 if key == "A" else 700)
            cy = VIS_Y - 30 + 14 * math.sin(t * 2.2 + i * 2)
            rings, _ = norm_rings(sh, 420, 500, cx, cy, rot=0.05 * math.sin(t * 1.3 + i))
            glow_poly(arr, rings, COL[key], 0.85, t)
        return lambda img: self._title_text(img, s, t)

    def _title_text(self, img, s, t):
        p = back((t - 0.35) / 0.4)
        put(img, text_img("VS", "Anton-Regular.ttf", 150, fill=WHITE, stroke=8), 540, VIS_Y - 30, scale=max(0.01, p))
        for key, x in (("A", 290), ("B", 790)):
            put(img, fit_text(self.name[key].upper(), "Anton-Regular.ttf", 70, 470, fill=COL[key], stroke=4), x, VIS_Y + 300,
                alpha=ease_out((t - 0.4) / 0.4))
        head = s.get("headline") or self.s.get("headline") or f"{self.name['A']} vs {self.name['B']}"
        im = fit_text(head.upper(), "Anton-Regular.ttf", 112, 980, fill=WHITE, stroke=6)
        put(img, im, 540, 300, scale=max(0.01, back((t - 0.1) / 0.45)))

    def sc_overlay(self, arr, s, t, d):
        big, small = self.c[self.big]["shape"], self.c[self.small]["shape"]
        k = 0.94 + 0.06 * ease_out(t / 0.5) + 0.015 * t / max(d, 1)       # slow push-in
        sc = min(930 / big.size[0], 860 / big.size[1]) * k
        glow_poly(arr, big.px(sc, 540, VIS_Y), COL[self.big], 0.8, t)
        p = back((t - 0.35) / 1.1, 1.2)
        tx = 540 + 60 * math.sin(t * 0.9) * ease_io((t - 1.6) / 0.8)
        ty = VIS_Y + 40 * math.sin(t * 0.7) * ease_io((t - 1.6) / 0.8)
        cy = -600 + (ty + 600) * p
        rings = small.px(sc, tx, cy, rot=0.25 * (1 - ease_out((t - 0.35) / 1.1)))
        poly(arr, rings, COL[self.small], 0.72, outline=WHITE, thick=4)

        def text(img):
            pa = ease_out((t - 0.2) / 0.4)
            dot = "●" if int(t * 2) % 2 == 0 else " "
            put(img, text_img(f"TRUE SCALE", "BebasNeue-Regular.ttf", 60, fill=WHITE), 540, 400, alpha=pa)
            put(img, text_img(dot, "Inter-Black.otf", 30, fill=(255, 70, 70)),
                540 - text_img("TRUE SCALE", "BebasNeue-Regular.ttf", 60, fill=WHITE).width / 2 - 28, 400, alpha=pa)
            for i, key in enumerate(() if self.cover else (self.big, self.small)):
                lab = f"{self.name[key].upper()}  {F.screen_value('area', self.c[key]['area'] * ease_out((t - 1.2 - i * 0.25) / 0.9))}"
                put(img, fit_text(lab, "Anton-Regular.ttf", 54, 960, fill=COL[key], stroke=4), 540, 1300 + i * 70,
                    alpha=ease_out((t - 1.2 - i * 0.25) / 0.4))
        return text

    def sc_fit(self, arr, s, t, d):
        big, small = self.c[self.big]["shape"], self.c[self.small]["shape"]
        ratio = self.c[self.big]["area"] / self.c[self.small]["area"]
        rings, sc = norm_rings(big, 620, 440, 540, 620 + 8 * math.sin(t * 2))
        glow_poly(arr, rings, COL[self.big], 0.8, t)
        n_full = int(ratio)
        frac = ratio - n_full
        n = min(12, n_full + (1 if frac > 0.05 else 0))
        cols = min(n, 4 if n > 4 else n)
        rows = math.ceil(n / cols)
        cw, ch = 980 / cols, min(260, 300 / rows)
        for i in range(n):
            r, c = divmod(i, cols)
            x = 540 + (c - (min(cols, n - r * cols) - 1) / 2) * cw
            y = 1150 + (r - (rows - 1) / 2) * ch
            p = back((t - 0.5 - i * min(0.35, 1.6 / n)) / 0.35)
            if p <= 0.01:
                continue
            mr, _ = norm_rings(small, cw * 0.8, ch * 0.85, x, y, k=p)
            last = i == n - 1 and frac > 0.05 and n_full < 12
            poly(arr, mr, COL[self.small], 0.35 if last else 0.85, outline=WHITE if not last else (120, 140, 170), thick=2)

        def text(img):
            v = 1 + (ratio - 1) * ease_out((t - 0.5) / 1.4)
            put(img, text_img(f"{v:.1f}×", "Anton-Regular.ttf", 170, fill=WHITE, stroke=8), 540, 940,
                scale=max(0.01, back((t - 0.4) / 0.4)))
            if ratio > 12:
                put(img, text_img("+ MORE", "BebasNeue-Regular.ttf", 50, fill=WHITE), 540, 1360, alpha=ease_out((t - 2.2) / 0.4))
        return text

    def sc_compare(self, arr, s, t, d):
        m = s["metric"]
        va, vb = self.A.get(m) or 0, self.B.get(m) or 0
        top = max(va, vb) or 1
        base, hmax = 1300, 700
        out = []
        for i, (key, v) in enumerate((("A", va), ("B", vb))):
            x = 330 if key == "A" else 750
            p = ease_out((t - 0.25 - i * 0.12) / 1.1)
            h = max(16, hmax * v / top) * p
            col = COL[key]
            y0 = int(base - h)
            cv2.rectangle(arr, (x - 130, y0), (x + 130, base), tuple(int(c * 0.45) for c in col), -1, cv2.LINE_AA)
            cv2.rectangle(arr, (x - 130, y0), (x + 130, min(base, y0 + 14)), col, -1, cv2.LINE_AA)
            sh = self.c[key]["shape"]
            if h > 170:
                mr, _ = norm_rings(sh, 170, 130, x, base - 90)
                poly(arr, mr, col, 0.9)
            out.append((key, x, y0, v * p))
        if va and vb and t > 1.6 and max(va, vb) == top:
            win = "A" if va >= vb else "B"
            x = 330 if win == "A" else 750
            a = 0.5 + 0.5 * math.sin(t * 6)
            cv2.rectangle(arr, (x - 136, int(base - hmax) - 6), (x + 136, base + 4), COL[win], 3, cv2.LINE_AA) if a > 0.5 else None

        def text(img):
            label = F.METRICS[m][0]
            put(img, fit_text(label, "Anton-Regular.ttf", 92, 980, fill=WHITE, stroke=5), 540, 410,
                scale=max(0.01, back(t / 0.4)))
            for key, x, y0, v in out:
                put(img, fit_text(F.screen_value(m, v), "Anton-Regular.ttf", 76, 300, fill=COL[key], stroke=5), x, y0 - 55)
                put(img, fit_text(self.name[key].upper(), "BebasNeue-Regular.ttf", 54, 300, fill=WHITE), x, 1340)
            if va and vb and t > 1.5:
                r = max(va, vb) / max(1e-9, min(va, vb))
                if r >= 1.15:
                    put(img, text_img(f"{r:.1f}×", "Anton-Regular.ttf", 84, fill=YELLOW, stroke=6), 540, 1150,
                        scale=max(0.01, back((t - 1.5) / 0.35)))
        return text

    def sc_fact(self, arr, s, t, d):
        key = "A" if s.get("country") == self.name["A"] else "B"
        m = s.get("metric")
        sh = self.c[key]["shape"]
        rings, _ = norm_rings(sh, 820, 600, 540, 760, rot=0.06 * math.sin(t * 0.8), k=0.9 + 0.1 * ease_out(t / 0.6) + 0.01 * t)
        glow_poly(arr, rings, COL[key], 0.3, t)

        def text(img):
            put(img, fit_text((s.get("headline") or F.METRICS[m][0]).upper(), "BebasNeue-Regular.ttf", 84, 980, fill=WHITE),
                540, 1110, alpha=ease_out((t - 0.2) / 0.4))
            v = self.c[key].get(m) or 0
            put(img, fit_text(F.screen_value(m, v * ease_out((t - 0.3) / 1.2)), "Anton-Regular.ttf", 170, 980, fill=COL[key], stroke=8),
                540, 1250, scale=max(0.01, back((t - 0.3) / 0.4)))
            put(img, fit_text(self.name[key].upper(), "Anton-Regular.ttf", 64, 900, fill=COL[key], stroke=4), 540, 420)
        return text

    def sc_outro(self, arr, s, t, d):
        for i, key in enumerate(("A", "B")):
            rings, _ = norm_rings(self.c[key]["shape"], 300, 300, 330 + i * 420, 560 + 18 * math.sin(t * 2 + i * 2),
                                  rot=0.1 * math.sin(t + i))
            glow_poly(arr, rings, COL[key], 0.8, t)
        q = s["say"].split("?")[0] + "?" if "?" in s["say"] else "WHICH SHOULD WE COMPARE NEXT?"

        def text(img):
            lines, cur = [], ""
            for w in q.upper().split():
                if len(cur + " " + w) > 18 and cur:
                    lines.append(cur)
                    cur = w
                else:
                    cur = (cur + " " + w).strip()
            lines.append(cur)
            for i, ln in enumerate(lines[:4]):
                put(img, fit_text(ln, "Anton-Regular.ttf", 92, 980, fill=WHITE, stroke=6), 540, 860 + i * 105,
                    alpha=ease_out((t - 0.15 - i * 0.1) / 0.35))
            yb = 1290 + 16 * abs(math.sin(t * 4))
            put(img, text_img("COMMENT BELOW  ▼", "Inter-Black.otf", 58, fill=YELLOW), 540, yb, alpha=ease_out((t - 0.6) / 0.3))
        return text

    # ---- one frame ----
    def render(self, t, cover_text=None):
        self.cover = cover_text is not None
        arr = background(t)
        sc = self.tl[0]
        for x in self.tl:
            if x["start"] <= t:
                sc = x
        lt, d = t - sc["start"], sc["dur"]
        text = getattr(self, "sc_" + sc["type"])(arr, sc, lt, d)
        if cover_text is None:
            self.wipe(arr, t, [x["start"] for x in self.tl[1:]])
            self.progress(arr, t)
        img = Image.fromarray(arr).convert("RGBA")
        if sc["type"] != "title":
            self.header(img, t)
        text(img)
        if cover_text:
            for i, ln in enumerate(cover_text):
                put(img, fit_text(ln, "Anton-Regular.ttf", 140, 1000, fill=YELLOW if i else WHITE, stroke=10), 540, 1380 + i * 150)
        else:
            self.captions(img, t, sc["caps"])
        return img.convert("RGB")
