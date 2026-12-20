"""Draws the vertical Short (1080x1920, 30 fps). Something moves in every frame: a spinning, lit 3D globe, real
satellite terrain inside the country shapes, a camera that punches in on every cut and keeps drifting, light
sweeps, waving flags, counting numbers, popping shapes with particles, and word-by-word captions."""
import math
import os
from functools import lru_cache

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from bot.util import FONTS
from explainer import earth as E
from explainer import facts as F
from explainer import flags as FL
from explainer import geo

W, H, FPS = 1080, 1920, 30
COL = {"A": (255, 184, 0), "B": (0, 200, 255)}
WHITE = (255, 255, 255)
YELLOW = (255, 221, 0)
HEAD_Y = 190
BADGE_Y = 300
VIS_Y = 810            # centre of the picture area (360..1260)
LABEL_Y = 1300
CAP_Y = 1440           # captions: above the Shorts / Reels buttons and description


# ---------- easing ----------

def clamp(x):
    return min(max(x, 0.0), 1.0)


def ease_out(x):
    return 1 - (1 - clamp(x)) ** 3


def ease_io(x):
    x = clamp(x)
    return x * x * (3 - 2 * x)


def back(x, s=1.7):
    x = clamp(x)
    return 1 + (s + 1) * (x - 1) ** 3 + s * (x - 1) ** 2


# ---------- text ----------

@lru_cache(64)
def font(name, size):
    return ImageFont.truetype(os.path.join(FONTS, name), size)


@lru_cache(1024)
def text_img(text, name, size, fill=WHITE, stroke=0, stroke_fill=(0, 0, 0), shadow=True):
    f = font(name, size)
    l, t, r, b = f.getbbox(text, stroke_width=stroke)
    pad = 14 if shadow else 2
    im = Image.new("RGBA", (r - l + pad * 2, b - t + pad * 2), (0, 0, 0, 0))
    if shadow:
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        ImageDraw.Draw(sh).text((pad - l + 4, pad - t + 7), text, font=f, fill=(0, 0, 0, 150), stroke_width=stroke,
                                stroke_fill=(0, 0, 0, 150))
        im = Image.alpha_composite(im, sh.filter(ImageFilter.GaussianBlur(5)))
    ImageDraw.Draw(im).text((pad - l, pad - t), text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill)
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
        layer.putalpha(layer.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(layer, (int(cx - layer.width / 2), int(cy - layer.height / 2)))


def put_np(img, rgba, cx, cy, alpha=1.0):
    put(img, Image.fromarray(rgba, "RGBA"), cx, cy, alpha)


def wrap(text, n):
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur + " " + w) > n:
            lines.append(cur)
            cur = w
        else:
            cur = (cur + " " + w).strip()
    if cur:
        lines.append(cur)
    return lines


# ---------- backgrounds ----------

def _stars(seed, n, w, h, size, bright):
    rnd = np.random.default_rng(seed)
    im = np.zeros((h, w, 3), np.uint8)
    for _ in range(n):
        x, y = int(rnd.random() * w), int(rnd.random() * h)
        b = int(bright * (0.4 + 0.6 * rnd.random()))
        cv2.circle(im, (x, y), size, (b, b, min(255, int(b * 1.1))), -1, cv2.LINE_AA)
    return im



def times(r):
    """4.4×, 12×, 24,817× (no decimals once the gap is big)."""
    return f"{r:,.0f}×" if r >= 20 else (f"{r:.1f}×" if r != int(r) else f"{int(r)}×")

class Space:
    """Deep-space background: a soft nebula and three star layers drifting at different speeds (parallax)."""

    def __init__(self):
        y = np.linspace(0, 1, H)[:, None, None]
        x = np.linspace(0, 1, W)[None, :, None]
        base = (np.array([6, 9, 22], np.float32)
                + np.array([20, 18, 50], np.float32) * np.exp(-((x - 0.2) ** 2 + (y - 0.25) ** 2) * 6)
                + np.array([0, 30, 45], np.float32) * np.exp(-((x - 0.85) ** 2 + (y - 0.8) ** 2) * 5))
        self.base = np.clip(base, 0, 255).astype(np.uint8)
        self.layers = [(_stars(1, 260, W, H * 2, 1, 120), 10), (_stars(2, 90, W, H * 2, 1, 200), 22),
                       (_stars(3, 30, W, H * 2, 2, 255), 40)]

    def frame(self, t):
        arr = self.base.copy()
        for im, speed in self.layers:
            off = int(t * speed) % H
            arr = np.maximum(arr, im[off:off + H])
        return arr


class Backdrop:
    """A dark, blurred satellite view that pans slowly (Ken Burns)."""

    def __init__(self, earth, lon, lat, dark=0.32):
        self.img = earth.backdrop(lon, lat, W, H, dark=dark)
        self.bh, self.bw = self.img.shape[:2]

    def frame(self, t, d):
        p = t / max(d, 1)
        x = int((self.bw - W) * (0.3 + 0.4 * p))
        y = int((self.bh - H) * (0.4 + 0.2 * math.sin(p * 2)))
        return self.img[y:y + H, x:x + W].copy()


# ---------- the video ----------

class Video:
    def __init__(self, A, B, script, timeline, total):
        self.A, self.B, self.s = A, B, script
        self.tl, self.total = timeline, total
        self.c = {"A": A, "B": B}
        self.name = {k: v["name"].removeprefix("the ") for k, v in self.c.items()}
        self.big, self.small = ("A", "B") if A["area"] >= B["area"] else ("B", "A")
        self.earth = E.Earth()
        self.space = Space()
        sh = {k: v["shape"] for k, v in self.c.items()}
        self.sh = sh
        # the big country fills the picture; the small one at the SAME scale (true size)
        big = sh[self.big]
        self.scale = min(900 / big.size[0], 820 / big.size[1])
        self.sp = {k: self.earth.sprite(sh[k], self.scale, COL[k], 0.2 if k == self.big else 0.34) for k in "AB"}
        # the fit scene: the big one smaller, with small copies
        self.sp_fit = self.earth.sprite(big, min(600 / big.size[0], 400 / big.size[1]), COL[self.big], 0.2, margin=30)
        self.ratio = self.c[self.big]["area"] / self.c[self.small]["area"]
        n = min(12, int(self.ratio) + (1 if self.ratio - int(self.ratio) > 0.05 else 0))
        cols = n if n <= 4 else (4 if n <= 8 else 6)
        self.fit_n, self.fit_cols = n, cols
        cw = 980 / cols
        ms = min(cw * 0.86 / sh[self.small].size[0], (240 if n <= 4 else 170) / sh[self.small].size[1])
        self.sp_mini = self.earth.sprite(sh[self.small], ms, COL[self.small], 0.34, margin=16)
        self.sp_fact = {}
        for k in "AB":
            s = min(820 / sh[k].size[0], 600 / sh[k].size[1])
            self.sp_fact[k] = self.earth.sprite(sh[k], s, COL[k], 0.22)
        self.tiles = self._tile_spots()
        self.back = {k: Backdrop(self.earth, sh[k].lon0, sh[k].lat0) for k in "AB"}
        self.back_dark = Backdrop(self.earth, sh[self.big].lon0, sh[self.big].lat0, dark=0.16)
        self.flag = {k: FL.flag(sh[k].iso2, 360) for k in "AB"}
        self.flag_small = {k: FL.flag(sh[k].iso2, 96) for k in "AB"}
        self.hl = [(sh["A"].rings_ll, COL["A"], 0.55), (sh["B"].rings_ll, COL["B"], 0.55)]
        a, b = sh["A"].center_ll, sh["B"].center_ll
        mid_lon = (a[0] + b[0]) / 2 + (180 if abs(a[0] - b[0]) > 180 else 0)
        self.mid = (mid_lon, (a[1] + b[1]) / 2)
        self.particles = np.random.default_rng(4).random((60, 4))
        self._chunks = self._make_chunks()

    # ---------- shared pieces ----------
    def header(self, img, t):
        a = fit_text(self.name["A"].upper(), "Anton-Regular.ttf", 58, 340, fill=COL["A"], stroke=3)
        b = fit_text(self.name["B"].upper(), "Anton-Regular.ttf", 58, 340, fill=COL["B"], stroke=3)
        vs = text_img("VS", "BebasNeue-Regular.ttf", 50, fill=WHITE)
        y = HEAD_Y + 3 * math.sin(t * 2)
        xa = 540 - 48 - a.width / 2
        xb = 540 + 48 + b.width / 2
        put(img, a, xa, y)
        put(img, vs, 540, y + 2)
        put(img, b, xb, y)
        for k, x in (("A", xa - a.width / 2 - 42), ("B", xb + b.width / 2 + 42)):
            f = self.flag_small.get(k)
            if f is not None:
                put_np(img, FL.wave(f, t + (0 if k == "A" else 1.3), amp=4), x, y)

    def badge(self, img, text, lt, color=WHITE):
        im = fit_text(text, "Anton-Regular.ttf", 70, 900, fill=color, stroke=4)
        put(img, im, 540, BADGE_Y, scale=max(0.01, back(lt / 0.35)))

    def chip(self, img, text, color, cx, cy, alpha):
        put(img, fit_text(text, "Anton-Regular.ttf", 56, 980, fill=color, stroke=4), cx, cy, alpha=alpha)

    def _make_chunks(self):
        out = []
        for sc in self.tl:
            cur = []
            for (w, s, e) in sc["words"]:
                cur.append((w, s, e))
                txt = " ".join(x[0] for x in cur)
                if len(cur) >= 3 or len(txt) >= 15 or w[-1:] in ".,!?;:":
                    out.append(cur)
                    cur = []
            if cur:
                out.append(cur)
        return out

    def captions(self, img, t):
        """Word-by-word captions: 1-3 words at a time, the word being spoken lights up."""
        chunks = self._chunks
        cur = None
        for i, ch in enumerate(chunks):
            end = chunks[i + 1][0][1] if i + 1 < len(chunks) else ch[-1][2] + 0.6
            if ch[0][1] - 0.02 <= t < end:
                cur = ch
                break
        if not cur:
            return
        size, space = 100, 26
        f = font("Anton-Regular.ttf", size)
        words = [w.upper() for w, _, _ in cur]
        widths = [f.getlength(w) for w in words]
        total = sum(widths) + space * (len(words) - 1)
        if total > 960:
            size = int(size * 960 / total)
            f = font("Anton-Regular.ttf", size)
            widths = [f.getlength(w) for w in words]
            space = 26 * size / 100
            total = sum(widths) + space * (len(words) - 1)
        layer = Image.new("RGBA", (int(total) + 60, size + 80), (0, 0, 0, 0))
        d = ImageDraw.Draw(layer)
        x = 30
        for (w, s, e), word, wd in zip(cur, words, widths):
            active = s <= t < max(e, s + 0.12)
            col = YELLOW if active else (WHITE if t >= s else (205, 212, 230))
            d.text((x + 3, 23), word, font=f, fill=(0, 0, 0, 150), stroke_width=10, stroke_fill=(0, 0, 0, 150))
            d.text((x, 16), word, font=f, fill=col, stroke_width=9, stroke_fill=(0, 0, 0))
            x += wd + space
        k = 1 + 0.18 * (1 - ease_out((t - cur[0][1]) / 0.12))
        put(img, layer, 540, CAP_Y, scale=k)

    def progress(self, arr, t):
        x = int(W * clamp(t / self.total))
        arr[0:8, :x] = YELLOW
        arr[0:8, x:] = (30, 40, 70)

    def burst(self, arr, x, y, lt, color, n=14, r=120):
        if not 0 <= lt <= 0.6:
            return
        p = ease_out(lt / 0.6)
        for i in range(n):
            a = i / n * 2 * math.pi + self.particles[i, 0]
            dd = r * p * (0.6 + 0.6 * self.particles[i, 1])
            cv2.circle(arr, (int(x + math.cos(a) * dd), int(y + math.sin(a) * dd)), max(1, int(7 * (1 - p))),
                       color, -1, cv2.LINE_AA)

    # ---------- scenes: each draws on arr and returns a text drawer ----------
    def sc_title(self, arr, sc, lt, d, t):
        target = self.sh[self.big]
        p = ease_io(lt / 1.8)
        lon = target.lon0 - 150 * (1 - p) ** 1.5 + 6 * clamp((lt - 1.8) / max(1, d - 1.8))
        lat = target.lat0 * p + 10 * (1 - p)
        R = 360 + 160 * ease_out(lt / 2.0) + 8 * lt
        self.earth.globe(arr, 540, VIS_Y + 60, R, lon, lat, highlights=self.hl if lt > 0.9 else (), border_alpha=0.18)

        def text(img):
            head = (sc.get("headline") or self.s.get("headline") or f"{self.name['A']} vs {self.name['B']}").upper()
            for i, ln in enumerate(wrap(head, 16)[:2]):
                im = fit_text(ln, "Anton-Regular.ttf", 120, 1000, fill=WHITE if i == 0 else YELLOW, stroke=7)
                put(img, im, 540, 230 + i * 130, scale=max(0.01, back((lt - 0.1 - i * 0.12) / 0.4)))
            for k, x in (("A", 150), ("B", 930)):
                f = self.flag.get(k)
                if f is not None and lt > 0.9:
                    fl = cv2.resize(FL.wave(f, t + (0 if k == "A" else 1.1), amp=10), (180, 150))
                    put_np(img, fl, x, 1250 + 6 * math.sin(t * 2), alpha=ease_out((lt - 0.9) / 0.4))
        return text

    LAND = 1.25

    def sc_overlay(self, arr, sc, lt, d, t):
        big, small = self.big, self.small
        k = 0.86 + 0.14 * back(lt / 0.5, 1.2)
        E.draw_sprite(arr, self.sp[big], 540, VIS_Y, k=k, glow=1.0, sweep=clamp((lt - 0.4) / 1.0) if lt < 1.4 else None)
        land = self.LAND
        fall = clamp((lt - 0.25) / (land - 0.25)) ** 2          # accelerates like it is dropped
        drift = ease_io((lt - land - 0.4) / 1.5)
        tx = 540 + 70 * math.sin((lt - land) * 0.8) * drift
        ty = VIS_Y - 20 + 50 * math.sin((lt - land) * 0.6) * drift
        cy = -650 + (ty + 650) * fall
        lift = 1 + 0.25 * (1 - fall)                             # bigger while "in the air", nearer the camera
        if lt > 0.25:
            sm = self.sp[small]
            if fall < 1:   # its shadow on the ground while it falls
                shd = np.zeros_like(sm.rgba)
                shd[..., 3] = (sm.rgba[..., 3] * 0.55).astype(np.uint8)
                E.blit(arr, shd, tx - sm.origin[0] + 40 * (1 - fall), ty - sm.origin[1] + 60 * (1 - fall), alpha=fall * 0.8)
            E.draw_sprite(arr, sm, tx, cy, k=lift, alpha=0.9, rot=0.35 * (1 - fall), glow=1.0, outline=WHITE,
                          sweep=clamp((lt - 2.2) / 1.0) if 2.2 < lt < 3.2 else None)
        if lt > land:
            self.burst(arr, tx, ty, lt - land, COL[small], n=18, r=260)

        def text(img):
            im = text_img("TRUE SCALE", "Anton-Regular.ttf", 64, fill=WHITE, stroke=4)
            put(img, im, 540, BADGE_Y, alpha=ease_out(lt / 0.3))
            if int(t * 2) % 2 == 0:
                put(img, text_img("●", "Inter-Black.otf", 34, fill=(255, 60, 60), shadow=False), 540 - im.width / 2 - 8,
                    BADGE_Y + 2, alpha=ease_out(lt / 0.3))
            for i, key in enumerate((big, small)):
                v = self.c[key]["area"] * ease_out((lt - land - i * 0.2) / 1.0)
                self.chip(img, f"{self.name[key].upper()}  {F.screen_value('area', v)}", COL[key], 540,
                          LABEL_Y - 10 + i * 66, ease_out((lt - land - i * 0.2) / 0.35))
        return text

    def _tile_spots(self):
        """Where the small-country copies go inside the big country (spread out, farthest-point sampling)."""
        sp = self.sp[self.big]
        m = sp.rgba[..., 3] > 200
        er = cv2.erode(m.astype(np.uint8), np.ones((25, 25), np.uint8)) > 0
        ys, xs = np.nonzero(er if er.sum() > 100 else m)
        if not len(xs):
            return []
        pts = np.stack([xs, ys], 1).astype(np.float32)[:: max(1, len(xs) // 4000)]
        n = min(12, math.ceil(self.ratio - 0.05))
        # k-means: split the country into n equal-ish regions and put one copy at the centre of each
        rnd = np.random.default_rng(1)
        cent = pts[rnd.choice(len(pts), n, replace=False)]
        for _ in range(15):
            lab = np.argmin(((pts[:, None, :] - cent[None]) ** 2).sum(2), 1)
            cent = np.array([pts[lab == j].mean(0) if (lab == j).any() else cent[j] for j in range(n)])
        order = np.argsort(np.arctan2(cent[:, 1] - cent[:, 1].mean(), cent[:, 0] - cent[:, 0].mean()))
        chosen = list(cent[order])
        return [(float(x - sp.origin[0]), float(y - sp.origin[1])) for x, y in chosen]

    def tile_times(self):
        return [0.35 + i * min(0.4, 2.0 / max(1, len(self.tiles))) for i in range(len(self.tiles))]

    def sc_fit_tile(self, arr, sc, lt, d, t):
        """Second beat of 'fit': copies of the small country, at true scale, dropped all over the big one."""
        big, small = self.big, self.small
        k = 1.0 + 0.03 * clamp(lt / max(d, 1))
        E.draw_sprite(arr, self.sp[big], 540, VIS_Y, k=k, glow=1.0)
        frac = self.ratio - int(self.ratio)
        shown = 0
        for i, ((dx, dy), ti) in enumerate(zip(self.tiles, self.tile_times())):
            lt_i = lt - ti
            if lt_i <= 0:
                continue
            shown = i + 1
            last = i == len(self.tiles) - 1 and frac > 0.05 and self.ratio < 12
            E.draw_sprite(arr, self.sp[small], 540 + dx * k, VIS_Y + dy * k, k=max(0.05, back(lt_i / 0.3)) * k,
                          alpha=0.3 if last else 0.62, glow=0.35, outline=(230, 240, 255), rot=0.03 * math.sin(t * 2 + i))
            self.burst(arr, 540 + dx * k, VIS_Y + dy * k, lt_i, COL[small], n=12, r=140)

        def text(img):
            self.badge(img, "TRUE SCALE", lt)
            if shown:
                v = min(self.ratio, shown if shown < len(self.tiles) or self.ratio >= 12 else self.ratio)
                put(img, text_img(f"{v:.1f}×" if v != int(v) else f"{int(v)}×", "Anton-Regular.ttf", 130, fill=YELLOW,
                                  stroke=8), 540, LABEL_Y - 10, scale=1 + 0.15 * (1 - ease_out((lt - self.tile_times()[shown - 1]) / 0.2)))
        return text

    def sc_compare_focus(self, arr, sc, lt, d, t):
        """Second beat of 'compare': the winner's satellite shape and its number, with how many times more."""
        m = sc["metric"]
        va, vb = self.A.get(m) or 0, self.B.get(m) or 0
        win = "A" if va >= vb else "B"
        lose = "B" if win == "A" else "A"
        sp = self.sp_fact[win]
        E.draw_sprite(arr, sp, 540, 720, k=0.88 + 0.12 * back(lt / 0.5) + 0.012 * lt, rot=0.035 * math.sin(t * 0.8),
                      glow=1.0, sweep=(lt * 0.5) % 1.3 - 0.15)
        r = max(va, vb) / max(1e-9, min(va, vb))

        def text(img):
            self.badge(img, F.METRICS[m][0], lt)
            put(img, fit_text(F.screen_value(m, self.c[win].get(m, 0) * ease_out((lt - 0.2) / 1.0)), "Anton-Regular.ttf",
                              150, 1000, fill=COL[win], stroke=8), 540, 1130, scale=max(0.01, back((lt - 0.2) / 0.4)))
            if r >= 1.15:
                put(img, fit_text(f"{times(r)} {self.name[lose].upper()}", "Anton-Regular.ttf", 76, 1000, fill=WHITE,
                                  stroke=5), 540, 1270, alpha=ease_out((lt - 0.8) / 0.3))
        return text

    def fit_times(self):
        step = min(0.3, 1.8 / max(1, self.fit_n))
        return [0.6 + i * step for i in range(self.fit_n)]

    def sc_fit(self, arr, sc, lt, d, t):
        E.draw_sprite(arr, self.sp_fit, 540, 600 + 8 * math.sin(t * 2), k=0.9 + 0.1 * back(lt / 0.4), glow=1.0,
                      sweep=clamp((lt - 0.3) / 1.2) if lt < 1.5 else None)
        n, cols = self.fit_n, self.fit_cols
        rows = math.ceil(n / cols)
        cw = 980 / cols
        chh = min(250, 330 / rows)
        frac = self.ratio - int(self.ratio)
        for i, ti in enumerate(self.fit_times()):
            r, c = divmod(i, cols)
            in_row = min(cols, n - r * cols)
            x = 540 + (c - (in_row - 1) / 2) * cw
            y = 1090 + (r - (rows - 1) / 2) * chh
            lt_i = lt - ti
            if lt_i <= 0:
                continue
            last = i == n - 1 and frac > 0.05 and int(self.ratio) < 12
            E.draw_sprite(arr, self.sp_mini, x, y + 4 * math.sin(t * 3 + i), k=max(0.05, back(lt_i / 0.3)),
                          alpha=0.4 if last else 1.0, glow=0.7, rot=0.04 * math.sin(t * 2 + i))
            self.burst(arr, x, y, lt_i, COL[self.small], n=10, r=90)

        def text(img):
            span = self.fit_times()[-1] - 0.6 + 0.3
            v = 1 + (self.ratio - 1) * ease_out((lt - 0.6) / max(0.5, span))
            put(img, text_img(times(v), "Anton-Regular.ttf", 150, fill=YELLOW, stroke=8), 540, 860,
                scale=max(0.01, back((lt - 0.4) / 0.4)))
            self.badge(img, f"{self.name[self.small].upper()} FITS INSIDE", lt, COL[self.small])
            if self.ratio > 12:
                put(img, text_img("+ MORE", "Anton-Regular.ttf", 54, fill=WHITE, stroke=4), 540, LABEL_Y,
                    alpha=ease_out((lt - 2.4) / 0.4))
        return text

    def sc_compare(self, arr, sc, lt, d, t):
        m = sc["metric"]
        va, vb = self.A.get(m) or 0, self.B.get(m) or 0
        top = max(va, vb) or 1
        base, hmax = 1230, 620
        bars = []
        for i, (key, v) in enumerate((("A", va), ("B", vb))):
            x = 320 if key == "A" else 760
            p = back((lt - 0.2 - i * 0.15) / 1.0, 1.1)
            h = max(14, hmax * v / top) * p * (1 + 0.008 * math.sin(t * 3 + i))
            col = np.array(COL[key], np.float32)
            y0 = int(base - h)
            hh = base - y0
            if hh > 2:
                g = np.linspace(1.0, 0.45, hh)[:, None, None] * col
                bar = np.clip(np.repeat(g, 240, axis=1) * np.linspace(0.75, 1.15, 240)[None, :, None], 0, 255).astype(np.uint8)
                gy0 = max(0, y0 - 20)
                glow = arr[gy0:base + 10, x - 140:x + 140].astype(np.float32)
                arr[gy0:base + 10, x - 140:x + 140] = np.clip(glow + col * 0.12, 0, 255).astype(np.uint8)
                arr[y0:base, x - 120:x + 120] = bar
                arr[y0:min(base, y0 + 10), x - 120:x + 120] = np.clip(col * 1.25 + 40, 0, 255).astype(np.uint8)
                for j in range(10):     # sparkles rising inside the bar
                    q = self.particles[j + i * 10]
                    yy = base - ((t * (40 + q[2] * 60) + q[3] * hh) % hh)
                    cv2.circle(arr, (int(x - 100 + q[0] * 200), int(yy)), 2 + int(q[1] * 3), WHITE, -1, cv2.LINE_AA)
                sw = (lt * 0.7) % 1.6 - 0.3        # light sweep up the bar
                ys = int(base - sw * hh)
                if y0 < ys < base:
                    a0, a1 = max(y0, ys - 18), min(base, ys + 18)
                    arr[a0:a1, x - 120:x + 120] = np.clip(arr[a0:a1, x - 120:x + 120].astype(np.float32) + 45, 0, 255).astype(np.uint8)
            bars.append((key, x, y0, v * clamp(p)))

        def text(img):
            self.badge(img, F.METRICS[m][0], lt)
            for key, x, y0, v in bars:
                f = self.flag.get(key)
                fy = y0 - 72
                if f is not None:
                    put_np(img, cv2.resize(FL.wave(f, t + (0 if key == "A" else 1.2), amp=7), (150, 125)), x, fy)
                put(img, fit_text(F.screen_value(m, v), "Anton-Regular.ttf", 84, 420, fill=COL[key], stroke=5), x, fy - 108)
                put(img, fit_text(self.name[key].upper(), "Anton-Regular.ttf", 46, 400, fill=WHITE, stroke=3), x, 1275)
            if va and vb and lt > 1.4:
                r = max(va, vb) / max(1e-9, min(va, vb))
                if r >= 1.15:
                    put(img, text_img(times(r), "Anton-Regular.ttf", 92, fill=YELLOW, stroke=6), 540, 760,
                        scale=max(0.01, back((lt - 1.4) / 0.35)))
        return text

    def sc_fact(self, arr, sc, lt, d, t):
        key = "A" if sc.get("country") == self.name["A"] else "B"
        m = sc.get("metric")
        sp = self.sp_fact.get(key)
        if sp is not None:
            E.draw_sprite(arr, sp, 540, 720, k=0.88 + 0.12 * back(lt / 0.5) + 0.012 * lt, rot=0.035 * math.sin(t * 0.8),
                          glow=1.0, sweep=(lt * 0.5) % 1.3 - 0.15)

        def text(img):
            head = (sc.get("headline") or F.METRICS.get(m, ("",))[0]).upper()
            put(img, fit_text(head, "Anton-Regular.ttf", 76, 980, fill=WHITE, stroke=5), 540, 1120,
                alpha=ease_out((lt - 0.2) / 0.3))
            v = self.c[key].get(m) or 0
            put(img, fit_text(F.screen_value(m, v * ease_out((lt - 0.3) / 1.3)), "Anton-Regular.ttf", 150, 1000,
                              fill=COL[key], stroke=8), 540, 1255, scale=max(0.01, back((lt - 0.3) / 0.4)))
        return text

    @staticmethod
    def _arc(a, b, n=90):
        def vec(lon, lat):
            lo, la = math.radians(lon), math.radians(lat)
            return np.array([math.cos(la) * math.cos(lo), math.cos(la) * math.sin(lo), math.sin(la)])
        va, vb = vec(*a), vec(*b)
        om = math.acos(float(np.clip(va @ vb, -1, 1)))
        pts = []
        for i in range(n + 1):
            s = i / n
            v = (math.sin((1 - s) * om) * va + math.sin(s * om) * vb) / max(math.sin(om), 1e-9)
            pts.append(v / np.linalg.norm(v) * (1 + 0.08 * math.sin(math.pi * s)))   # the arc rises above the ground
        return np.array(pts)

    def sc_locate(self, arr, sc, lt, d, t):
        A, B = self.sh["A"], self.sh["B"]
        p = ease_io((lt - 0.2) / max(1.5, d - 0.8))
        dlon = (B.lon0 - A.lon0 + 180) % 360 - 180
        lon, lat = A.lon0 + dlon * p, A.lat0 + (B.lat0 - A.lat0) * p
        R, cx, cy = 470, 540, VIS_Y + 30
        self.earth.globe(arr, cx, cy, R, lon, lat, highlights=self.hl, border_alpha=0.16)
        arc = self._arc(A.center_ll, B.center_ll)
        q = ease_out((lt - 0.2) / max(1.2, d - 1.0))
        upto = max(2, int(len(arc) * q))
        p0, l0 = math.radians(lat), math.radians(lon)
        rad = np.linalg.norm(arc, axis=1)
        lo = np.arctan2(arc[:, 1], arc[:, 0])
        la = np.arcsin(arc[:, 2] / rad)
        x = np.cos(la) * np.sin(lo - l0) * rad
        y = (math.cos(p0) * np.sin(la) - math.sin(p0) * np.cos(la) * np.cos(lo - l0)) * rad
        cc = math.sin(p0) * np.sin(la) + math.cos(p0) * np.cos(la) * np.cos(lo - l0)
        pts = np.stack([cx + x * R, cy - y * R], 1)[:upto]
        vis = cc[:upto] > -0.05
        for i in range(len(pts) - 1):
            if vis[i] and vis[i + 1]:
                cv2.line(arr, tuple(int(v) for v in pts[i]), tuple(int(v) for v in pts[i + 1]), YELLOW, 5, cv2.LINE_AA)
        if vis[-1]:
            hx, hy = (int(v) for v in pts[-1])
            cv2.circle(arr, (hx, hy), 14 + int(4 * math.sin(t * 8)), WHITE, -1, cv2.LINE_AA)
            cv2.circle(arr, (hx, hy), 26 + int(6 * math.sin(t * 8)), YELLOW, 3, cv2.LINE_AA)

        def text(img):
            full = geo.distance_km(A.center_ll, B.center_ll)
            full = round(full, -3 if full >= 10000 else -2)     # the same rounding the narration uses
            dist = full * q
            self.badge(img, "DISTANCE", lt)
            put(img, text_img(f"{dist:,.0f} KM", "Anton-Regular.ttf", 120, fill=YELLOW, stroke=7), 540, LABEL_Y - 20,
                scale=max(0.01, back((lt - 0.3) / 0.4)))
        return text

    def sc_outro(self, arr, sc, lt, d, t):
        lon, lat = self.mid
        R = 400 + 20 * ease_out(lt / 1.0)
        self.earth.globe(arr, 540, 660, R, lon + lt * 18 - 10, lat * 0.6, highlights=self.hl, border_alpha=0.16)
        q = sc["say"].split("?")[0] + "?" if "?" in sc["say"] else "Which should we compare next?"

        def text(img):
            lines = wrap(q.upper(), 22)[:4]
            for i, ln in enumerate(lines):
                put(img, fit_text(ln, "Anton-Regular.ttf", 80, 1000, fill=WHITE, stroke=6), 540, 1150 + i * 86,
                    alpha=ease_out((lt - 0.1 - i * 0.1) / 0.3))
            put(img, text_img("COMMENT BELOW  ▼", "Inter-Black.otf", 50, fill=YELLOW, stroke=3), 540,
                1180 + len(lines) * 86 + 10 * abs(math.sin(t * 4)), alpha=ease_out((lt - 0.5) / 0.3))
            put(img, text_img("FOLLOW FOR MORE", "Anton-Regular.ttf", 66, fill=WHITE, stroke=4), 540, BADGE_Y,
                alpha=ease_out((lt - 0.3) / 0.3), scale=1 + 0.06 * math.sin(t * 6))
        return text

    # ---------- camera ----------
    def camera(self, arr, sc, lt, t):
        k = 1 + 0.11 * (1 - ease_out(lt / 0.4)) + 0.035 * clamp(lt / max(sc["dur"], 1))
        dx = 7 * math.sin(t * 0.7)
        dy = 6 * math.sin(t * 0.9 + 1)
        if sc["type"] == "overlay" and self.LAND <= lt < self.LAND + 0.4:     # the landing shakes the camera
            a = 16 * math.exp(-(lt - self.LAND) * 10)
            dx += a * math.sin(lt * 90)
            dy += a * math.cos(lt * 77)
        M = cv2.getRotationMatrix2D((W / 2, H / 2), 0.25 * math.sin(t * 0.5), k)
        M[:, 2] += (dx, dy)
        return cv2.warpAffine(arr, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)

    # ---------- one frame ----------
    def scene_at(self, t):
        sc = self.tl[0]
        for x in self.tl:
            if x["start"] <= t:
                sc = x
        return sc

    def render(self, t, cover=None):
        sc = self.scene_at(t)
        lt, d = t - sc["start"], sc["dur"]
        typ = sc["type"]
        if typ in ("title", "locate", "outro"):
            arr = self.space.frame(t)
        elif typ == "compare":
            arr = self.back_dark.frame(t, self.total)
        elif typ == "compare_focus":
            va, vb = self.A.get(sc["metric"]) or 0, self.B.get(sc["metric"]) or 0
            arr = self.back["A" if va >= vb else "B"].frame(t, self.total)
        elif typ == "fact":
            arr = self.back["A" if sc.get("country") == self.name["A"] else "B"].frame(t, self.total)
        else:
            arr = self.back[self.big].frame(t, self.total)
        text = getattr(self, "sc_" + typ)(arr, sc, lt, d, t)
        arr = self.camera(arr, sc, lt, t)
        if lt < 0.12 and sc is not self.tl[0] and cover is None:      # a quick flash on every cut
            a = 0.4 * (1 - lt / 0.12)
            arr = np.clip(arr.astype(np.float32) * (1 - a) + 255 * a, 0, 255).astype(np.uint8)
        if cover is None:
            self.progress(arr, t)
        img = Image.fromarray(arr).convert("RGBA")
        if typ != "title":
            self.header(img, t)
        text(img)
        if cover:
            # a dark band behind the cover words, so labels underneath never show through
            band = np.zeros((img.height, img.width, 4), np.uint8)
            ys = np.arange(img.height)[:, None]
            band[..., 3] = (np.clip(1 - np.abs(ys - 1470) / 330, 0, 1) ** 0.6 * 225).astype(np.uint8)
            img.alpha_composite(Image.fromarray(band))
            for i, ln in enumerate(cover):
                put(img, fit_text(ln, "Anton-Regular.ttf", 150, 1010, fill=YELLOW if i else WHITE, stroke=10), 540,
                    1390 + i * 160)
        elif typ != "outro":       # the outro shows its question in big letters instead
            self.captions(img, t)
        return img.convert("RGB")
