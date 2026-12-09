"""Vertical 1080x1920 frames for the money Shorts, in the AH MARKETS look (navy, cyan, gold, green/red).

Layout keeps the bottom ~360 px clear for the Shorts / Reels buttons and caption bar.
"""
import math
import os

import requests
from PIL import Image, ImageDraw, ImageFilter

from markets.look import TEXT, MUTED, DIM, UP, DOWN, GOLD, CYAN, F, text, width, fit, mix, ease, back, wrap

W, H = 1080, 1920
FLAG_DIR = os.path.expanduser("~/.cache/moneyshorts/flags")
ROW_Y, ROW_H = 470, 104
CAP_Y = 1460


def _bg():
    img = Image.new("RGB", (W, H))
    g = ImageDraw.Draw(img)
    for y in range(H):
        g.line((0, y, W, y), fill=mix((10, 18, 46), (3, 5, 16), y / H))
    glow = Image.new("RGB", (W, H * 2), (0, 0, 0))
    gg = ImageDraw.Draw(glow)
    for cx, cy, r, c in ((200, 300, 380, (0, 80, 130)), (900, 1100, 420, (0, 90, 60)), (500, 1700, 380, (70, 30, 120)),
                         (200, 2300, 380, (0, 80, 130)), (900, 3100, 420, (0, 90, 60))):
        gg.ellipse((cx - r, cy - r, cx + r, cy + r), fill=c)
    glow = glow.filter(ImageFilter.GaussianBlur(150))
    from PIL import ImageChops
    tall = Image.new("RGB", (W, H * 2))
    tall.paste(img, (0, 0))
    tall.paste(img, (0, H))
    tall = ImageChops.add(tall, glow)
    g = ImageDraw.Draw(tall, "RGBA")
    for x in range(0, W, 60):
        g.line((x, 0, x, 2 * H), fill=(80, 110, 200, 14))
    for y in range(0, 2 * H, 60):
        g.line((0, y, W, y), fill=(80, 110, 200, 14))
    return tall


_BG = None


def flag(iso2, r):
    """Round flag from flagcdn.com (public-domain flags), cached; None if it can't be fetched."""
    key = (iso2, r)
    if key in _FL:
        return _FL[key]
    p = os.path.join(FLAG_DIR, f"{iso2}.png")
    im = None
    try:
        if not os.path.exists(p):
            os.makedirs(FLAG_DIR, exist_ok=True)
            rr = requests.get(f"https://flagcdn.com/w320/{iso2}.png", timeout=15)
            rr.raise_for_status()
            open(p, "wb").write(rr.content)
        src = Image.open(p).convert("RGBA")
        s = 2 * r
        sc = max(s / src.width, s / src.height)
        src = src.resize((int(src.width * sc) + 1, int(src.height * sc) + 1), Image.LANCZOS)
        x0, y0 = (src.width - s) // 2, (src.height - s) // 2
        src = src.crop((x0, y0, x0 + s, y0 + s))
        m = Image.new("L", (s * 4, s * 4), 0)
        ImageDraw.Draw(m).ellipse((0, 0, s * 4 - 1, s * 4 - 1), fill=255)
        src.putalpha(m.resize((s, s), Image.LANCZOS))
        im = src
    except Exception:
        im = None
    _FL[key] = im
    return im


_FL = {}


def paste_flag(img, d, iso2, cx, cy, r, label=""):
    f = flag(iso2, r)
    if f is not None:
        img.paste(f, (int(cx - r), int(cy - r)), f)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 200), width=max(2, r // 14))
    else:
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=(40, 60, 110), outline=(255, 255, 255, 200), width=3)
        text(d, (cx, cy), (label or iso2).upper()[:3], F("K", int(r * 0.7)), TEXT, "mm")


def fmt(v, kind):
    if v is None:
        return "—"
    if kind == "pct":
        return f"{v:.1f}%"
    if v >= 100_000:
        return f"${v / 1000:,.0f}K"
    return f"${v:,.0f}"


class Frame:
    def __init__(self, spec, timeline, words, total):
        global _BG
        if _BG is None:
            _BG = _bg()
        self.s = spec
        self.tl = timeline            # [{"kind": intro|item|row|outro, "i": index, "start": t}]
        self.words = words            # [(word, start, end)]
        self.total = total
        self.chunks = _chunks(words)
        self.kind_fmt = spec.get("fmt", "money")

    # ---------- common ----------
    def draw(self, t):
        off = int(t * 22) % H
        img = _BG.crop((0, off, W, off + H))
        d = ImageDraw.Draw(img, "RGBA")
        self._header(d, t)
        if self.s["kind"] == "versus":
            self._versus(img, d, t)
        else:
            self._rank(img, d, t)
        self._outro(d, t)
        self._captions(d, t)
        src = self.s["source"]
        y = 1560
        for ln in wrap("Source: " + src, F("M", 22), W - 120, 2):
            text(d, (W / 2, y), ln, F("M", 22), MUTED, "mm")
            y += 30
        text(d, (W / 2, y + 6), "Facts only · not financial advice", F("M", 20), DIM, "mm")
        return img

    def _header(self, d, t):
        for i, (h0, h1, c) in enumerate(((30, 62, UP), (22, 54, DOWN), (14, 58, UP))):
            x = 60 + i * 16
            wob = 3 * math.sin(t * 2.2 + i)
            d.line((x + 5, 62 + wob * 0.3, x + 5, 122), fill=c, width=2)
            d.rectangle((x, h0 + 50 + wob, x + 10, h1 + 54), fill=c)
        text(d, (118, 92), "AH MARKETS", F("A", 46), TEXT, "lm")
        k = self.s["kicker"]
        q = ease(t / 0.5)
        kw = width(k, F("B", 26)) + 44
        d.rounded_rectangle((60, 168, 60 + kw, 218), 25, fill=CYAN + (int(40 * q),), outline=CYAN + (int(220 * q),), width=2)
        text(d, (82, 193), k, F("B", 26), CYAN + (int(255 * q),), "lm")
        lines = wrap(self.s["title"].upper(), F("A", 88), W - 120, 2)
        y = 250
        for i, ln in enumerate(lines):
            qi = back((t - 0.1 - i * 0.12) / 0.5)
            text(d, (60 - 40 * (1 - min(1, qi)), y), ln, fit(ln, "A", 88, W - 120), TEXT + (int(255 * min(1, qi)),))
            y += 96

    def _scene(self, t):
        cur = None
        for s in self.tl:
            if t >= s["start"]:
                cur = s
        return cur

    def _start(self, kind, i=None):
        for s in self.tl:
            if s["kind"] == kind and (i is None or s.get("i") == i):
                return s["start"]
        return None

    # ---------- ranking ----------
    def _rank(self, img, d, t):
        items = self.s["items"]
        n = len(items)
        first = self._start("item", 0) or 1.0
        mx = max(it["value"] for it in items) or 1
        if t < first:                               # hook: the big cover line
            a, b = self.s["cover"]
            q = back((t - 0.4) / 0.6)
            pulse = 1 + 0.03 * math.sin(t * 5)
            fa = fit(a, "A", int(110 * pulse), W - 100)
            fb = fit(b, "A", int(120 * pulse), W - 100)
            y = 820
            text(d, (W / 2, y - 100 * (1 - min(1, q))), a, fa, TEXT + (int(255 * min(1, max(0, q))),), "mm")
            q2 = back((t - 0.9) / 0.6)
            text(d, (W / 2, y + 150), b, fb, GOLD + (int(255 * min(1, max(0, q2))),), "mm")
            return
        cur = self._scene(t)
        for i, it in enumerate(items):
            rank = it["rank"]
            y = ROW_Y + (rank - 1) * ROW_H
            st = self._start("item", i)
            shown = st is not None and t >= st
            app = min(1.0, max(0.0, (t - first + 0.05 * (n - rank)) / 0.4))
            if not shown:                           # waiting slot
                d.rounded_rectangle((50, y + 6, W - 50, y + ROW_H - 6), 18, fill=(255, 255, 255, int(10 * app)),
                                    outline=(90, 110, 170, int(70 * app)), width=2)
                text(d, (80, y + ROW_H / 2), f"#{rank}", F("A", 44), DIM + (int(255 * app),), "lm")
                sh = (t * 1.4 + rank * 0.13) % 2
                if sh < 1:
                    x = 160 + sh * 820
                    d.rectangle((x, y + 14, x + 40, y + ROW_H - 14), fill=(255, 255, 255, 10))
                text(d, (W - 80, y + ROW_H / 2), "?", F("A", 48), DIM + (int(255 * app),), "rm")
                continue
            q = back((t - st) / 0.45)
            dx = (1 - min(1, q)) * 500
            active = cur and cur["kind"] == "item" and cur["i"] == i
            col = GOLD if rank == 1 else CYAN
            fill = col + (46,) if active else (255, 255, 255, 14)
            d.rounded_rectangle((50 + dx, y + 6, W - 50 + dx, y + ROW_H - 6), 18, fill=fill,
                                outline=col + (230 if active else 90,), width=3 if active else 2)
            text(d, (80 + dx, y + ROW_H / 2), f"#{rank}", F("A", 44), GOLD if rank <= 3 else TEXT, "lm")
            paste_flag(img, d, self.s["iso2"].get(it["c"], ""), 196 + dx, y + ROW_H / 2, 34, it["c"])
            nm = it["name"]
            text(d, (248 + dx, y + 36), nm, fit(nm, "K", 38, 470), TEXT, "lm")
            gq = ease((t - st - 0.15) / 0.9)
            bw = 520 * (it["value"] / mx) * gq
            d.rounded_rectangle((248 + dx, y + 66, 248 + dx + max(10, bw), y + 80), 7, fill=col)
            val = it["value"] * ease((t - st) / 0.8)
            text(d, (W - 76 + dx, y + ROW_H / 2), fmt(val, self.kind_fmt), F("K", 46), GOLD if rank == 1 else TEXT,
                 "rm", True)
            if rank == 1 and 0 < t - st < 1.2:     # number one flash
                a = int(160 * (1 - (t - st) / 1.2))
                d.rounded_rectangle((44, y, W - 44, y + ROW_H), 22, outline=GOLD + (a,), width=8)
        unit = self.s.get("unit_line")
        if unit:
            text(d, (W / 2, ROW_Y - 22), unit, F("B", 22), MUTED, "mm")

    # ---------- versus ----------
    def _versus(self, img, d, t):
        s = self.s
        cx = (270, 810)
        q = back((t - 0.2) / 0.6)
        for j, (c, nm) in enumerate(((s["a"], s["name_a"]), (s["b"], s["name_b"]))):
            x = cx[j] + (-1 if j == 0 else 1) * 300 * (1 - min(1, q))
            paste_flag(img, d, s["iso2"].get(c, ""), x, 560, 84, c)
            text(d, (x, 682), nm.upper(), fit(nm.upper(), "A", 52, 440), TEXT, "mm")
        pulse = 1 + 0.08 * math.sin(t * 6)
        text(d, (W / 2, 565), "VS", F("A", int(76 * pulse)), GOLD, "mm")
        rows = s["rows"]
        y0, rh = 720, 118
        cur = self._scene(t)
        for i, r in enumerate(rows):
            st = self._start("row", i)
            y = y0 + i * rh
            if st is None or t < st:
                d.rounded_rectangle((50, y + 6, W - 50, y + rh - 6), 18, fill=(255, 255, 255, 8),
                                    outline=(90, 110, 170, 50), width=2)
                continue
            qq = back((t - st) / 0.45)
            dy = (1 - min(1, qq)) * 60
            active = cur and cur["kind"] == "row" and cur["i"] == i
            d.rounded_rectangle((50, y + 6 + dy, W - 50, y + rh - 6 + dy), 18,
                                fill=CYAN + (34,) if active else (255, 255, 255, 14),
                                outline=CYAN + (220 if active else 80,), width=3 if active else 2)
            text(d, (W / 2, y + 32 + dy), r["label"], F("B", 24), CYAN, "mm")
            big = max(r["a"], r["b"]) or 1
            g = ease((t - st - 0.1) / 0.9)
            for j, (v, sv) in enumerate(((r["a"], r["show_a"]), (r["b"], r["show_b"]))):
                hi = v >= (r["b"] if j == 0 else r["a"])
                colr = GOLD if hi else TEXT
                text(d, (cx[j], y + 76 + dy), sv, F("K", 50), colr, "mm", True)
                L = 380 * (v / big) * g
                if j == 0:
                    d.rounded_rectangle((W / 2 - 10 - max(8, L), y + rh - 26 + dy, W / 2 - 10, y + rh - 16 + dy), 5,
                                        fill=(GOLD if hi else (120, 140, 200)))
                else:
                    d.rounded_rectangle((W / 2 + 10, y + rh - 26 + dy, W / 2 + 10 + max(8, L), y + rh - 16 + dy), 5,
                                        fill=(GOLD if hi else (120, 140, 200)))

    # ---------- outro + captions ----------
    def _outro(self, d, t):
        st = self._start("outro")
        if st is None or t < st:
            return
        q = back((t - st) / 0.5)
        y = 1372 + 60 * (1 - min(1, q))
        s = "FOLLOW · A MONEY FACT EVERY DAY"
        wdt = width(s, F("A", 40)) + 60
        bounce = 6 * math.sin((t - st) * 7)
        d.rounded_rectangle((W / 2 - wdt / 2, y - 34 + bounce, W / 2 + wdt / 2, y + 34 + bounce), 34, fill=(230, 30, 50))
        text(d, (W / 2, y + bounce), s, F("A", 40), TEXT, "mm")

    def _captions(self, d, t):
        ch = None
        for c in self.chunks:
            if c[0][1] - 0.05 <= t:
                ch = c
        if not ch or t > ch[-1][2] + 1.2:
            return
        words = [w for w, _, _ in ch]
        f = F("K", 60)
        line = " ".join(words)
        f = fit(line, "K", 60, W - 100)
        x = W / 2 - width(line, f) / 2
        y = CAP_Y + (0 if not self._start("outro") or t < self._start("outro") else 40)
        for w, s0, e0 in ch:
            on = s0 - 0.03 <= t
            col = GOLD if s0 - 0.03 <= t < e0 + 0.08 else (TEXT if on else (200, 205, 220))
            for ox, oy in ((-3, 0), (3, 0), (0, -3), (0, 3), (3, 4)):
                text(d, (x + ox, y + oy), w, f, (0, 0, 0, 200), "lm")
            text(d, (x, y), w, f, col, "lm")
            x += width(w + " ", f)


def _chunks(words, maxw=4):
    out, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= maxw or w[0][-1:] in ".!?,:":
            out.append(cur)
            cur = []
    if cur:
        out.append(cur)
    return out
