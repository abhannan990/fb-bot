"""The markets live screen (1920x1080). Nothing stands still:

- top bar: brand, pulsing LIVE badge, Bitcoin and Gold quotes, London / New York clocks ticking, Fear & Greed gauge
- main panel: a scene that changes every SCENE seconds, sliding in (Bitcoin live candles, heat map, biggest movers,
  Gold vs Bitcoin, latest news, coin of the hour, market mood)
- side rail: top coins + Gold, every price flashing green or red on each live trade, 7-day sparklines
- bottom: latest headline (rotating), a scrolling price ticker, and the AI / not financial advice / data credits line
- BIG MOVE alerts cut in over everything with a flash
"""
import math
import os
import time

from PIL import Image, ImageDraw, ImageFilter

from markets.look import (W, H, BG, TEXT, MUTED, DIM, LINE, UP, DOWN, GOLD, CYAN, BTC_C, NEUTRAL, BRAND, F, text,
                          width, fit, mix, ease, back, price, short_price, pct, big_money, tone, coin_colour, arrow,
                          chip, coin_badge, glass, wrap)
from markets.world import WorldScenes, GLOBAL, TITLES as WORLD_TITLES

BTC_LINE = (90, 170, 255)
SCENE = float(os.environ.get("MARKETS_SCENE", "14"))
SLIDE = 0.55
PX, PY, PW, PH = 36, 112, 1352, 792          # main panel
RX, RW = 1412, 472                           # side rail
ORDER = ["btc", "sessions", "heat", "forex", "movers", "news", "energy", "gold", "rates", "spot", "metals", "mood",
         "news", "economy", "btc", "commod", "movers", "world", "news", "calendar", "heat", "forex", "gold", "sessions"]
FILL = ["btc", "heat", "movers", "gold", "spot", "mood"]     # stands in for a global scene whose data is missing
TITLES = {
    "btc": ("BITCOIN LIVE", "BTC / USD · 1-MINUTE CANDLES · COINBASE"),
    "heat": ("MARKET HEAT MAP", "TOP 30 COINS · SIZE = MARKET CAP · COLOUR = 24H MOVE"),
    "movers": ("BIGGEST MOVERS", "TOP 60 COINS · LAST 24 HOURS"),
    "gold": ("GOLD vs BITCOIN", "LAST 24 HOURS · GOLD = PAX GOLD (PAXG), 1 TOKEN = 1 OZ"),
    "news": ("LATEST NEWS", "HEADLINE FROM THE SOURCE · SUMMARY BY AI"),
    "spot": ("COIN OF THE HOUR", "BIGGEST MOVE IN THE LAST HOUR · TOP 30"),
    "mood": ("MARKET MOOD", "FEAR & GREED INDEX · HOW MANY COINS ARE UP"),
}
TITLES.update(WORLD_TITLES)


class Tween:
    """Numbers glide to their new value instead of jumping."""

    def __init__(self):
        self.v, self.t = {}, {}

    def __call__(self, key, target, t, speed=7.0):
        if target is None:
            return None
        v = self.v.get(key)
        if v is None or abs(target - v) > abs(target) * 0.5 + 1e-12:
            v = target
        else:
            dt = max(0.0, t - self.t.get(key, t))
            v += (target - v) * min(1.0, dt * speed)
        self.v[key], self.t[key] = v, t
        return v


def squarify(items, x, y, w, h):
    """Treemap: [(key, size)] -> {key: (x0, y0, x1, y1)} (largest first, rows along the short side)."""
    out = {}
    items = [i for i in items if i[1] > 0]
    total = sum(s for _, s in items)
    if not items or total <= 0:
        return out
    scale = w * h / total
    rest = [(k, s * scale) for k, s in items]
    while rest:
        short = min(w, h)
        row, best = [], None
        for it in rest:
            trial = row + [it]
            s = sum(a for _, a in trial)
            worst = max(max(short * short * a / (s * s), (s * s) / (short * short * a)) for _, a in trial)
            if best is not None and worst > best:
                break
            row, best = trial, worst
        rest = rest[len(row):]
        s = sum(a for _, a in row)
        if w >= h:
            cw = s / h
            yy = y
            for k, a in row:
                ch = a / cw
                out[k] = (x, yy, x + cw, yy + ch)
                yy += ch
            x, w = x + cw, w - cw
        else:
            rh = s / w
            xx = x
            for k, a in row:
                cw = a / rh
                out[k] = (xx, y, xx + cw, y + rh)
                xx += cw
            y, h = y + rh, h - rh
    return out


class Screen(WorldScenes):
    def __init__(self, feed, macro=None):
        self.feed = feed
        self.macro = macro
        self.tw = Tween()
        self.bg = self._background()
        self.panel = glass(PW, PH)
        self.rail = glass(RW, PH)
        self.alert = None
        self.summary = {}             # headline -> AI summary (filled in by the stream)
        self.news_i = 0
        self._ticker, self._ticker_t = None, -99
        self._heat_cache = None
        self.order = [x.strip() for x in os.environ.get("MARKETS_ORDER", "").split(",") if x.strip() in TITLES] or list(ORDER)
        self.t0 = None

    # ---------- timing ----------
    def scene_at(self, t):
        k = int(t // SCENE)
        return k, self.name_at(k), t - k * SCENE

    def name_at(self, k):
        name = self.order[k % len(self.order)]
        if name in GLOBAL and not self.global_ok(name):
            name = FILL[k % len(FILL)]
        return name

    def headline(self, k):
        hs = self.feed.headlines
        if not hs:
            return None
        return hs[k % min(len(hs), 8)]

    def news_for_scene(self, k):
        """Each news scene shows the next headline."""
        n = sum(1 for i in range(k) if self.order[i % len(self.order)] == "news")
        return self.headline(n)

    # ---------- background ----------
    def _background(self):
        tile = Image.new("RGB", (W, H), BG)
        g = ImageDraw.Draw(tile, "RGBA")
        for y in range(H):
            k = y / H
            g.line((0, y, W, y), fill=mix((8, 14, 36), (3, 5, 14), k) + (255,))
        glow = Image.new("RGB", (W * 3, H), (0, 0, 0))      # drawn 3 wide and cut from the middle: seamless loop
        gg = ImageDraw.Draw(glow)
        for cx, cy, r, c in ((300, 260, 420, (0, 70, 120)), (1500, 860, 520, (0, 90, 60)), (1100, 120, 360, (60, 30, 110))):
            for dx in (0, W, 2 * W):
                gg.ellipse((cx + dx - r, cy - r, cx + dx + r, cy + r), fill=c)
        glow = glow.filter(ImageFilter.GaussianBlur(160)).crop((W, 0, 2 * W, H))
        from PIL import ImageChops
        tile = ImageChops.add(tile, glow)
        g = ImageDraw.Draw(tile, "RGBA")
        for x in range(0, W, 64):
            g.line((x, 0, x, H), fill=(80, 110, 200, 16))
        for y in range(0, H, 64):
            g.line((0, y, W, y), fill=(80, 110, 200, 16))
        big = Image.new("RGB", (W * 2, H))
        big.paste(tile, (0, 0))
        big.paste(tile, (W, 0))
        return big

    # ---------- frame ----------
    def frame(self, t):
        f = self.feed
        off = int(t * 14) % W
        img = self.bg.crop((off, 0, off + W, H))
        d = ImageDraw.Draw(img, "RGBA")
        import contextlib
        with f.lock, (self.macro.lock if self.macro else contextlib.nullcontext()):
            self._top(img, d, t)
            self._main(img, t)
            self._rail(img, d, t)
            self._bottom(img, d, t)
            self._alert(img, d, t)
        return img

    # ---------- top bar ----------
    def _top(self, img, d, t):
        f = self.feed
        # logo: three little candles + brand
        for i, (h0, h1, c) in enumerate(((30, 62, UP), (22, 54, DOWN), (14, 58, UP))):
            x = 42 + i * 18
            wob = 3 * math.sin(t * 2.2 + i)
            d.line((x + 5, 22 + wob * 0.3, x + 5, 86), fill=c, width=2)
            d.rectangle((x, h0 + 10 + wob, x + 10, h1 + 14), fill=c)
        text(d, (108, 54), BRAND, F("A", 52), TEXT, "lm")
        bx = 108 + width(BRAND, F("A", 52)) + 22
        d.rounded_rectangle((bx, 32, bx + 118, 76), 10, fill=(225, 30, 50))
        a = int(140 + 115 * (0.5 + 0.5 * math.sin(t * 5)))
        d.ellipse((bx + 14, 46, bx + 30, 62), fill=(255, 255, 255, a))
        text(d, (bx + 74, 55), "LIVE", F("A", 32), TEXT, "mm")
        text(d, (bx + 132, 55), "24/7", F("A", 30), MUTED, "lm")
        # quotes
        x = 610
        for sym, label, col in (("BTC", "BITCOIN", BTC_C), ("ETH", "ETHEREUM", (130, 140, 255)), ("PAXG", "GOLD", GOLD)):
            p = self.tw(f"top{sym}", f.px(sym), t, 10)
            ch = f.ch24(sym)
            fl = max(0.0, 1 - (time.time() - f.tick_at.get(sym, 0)) / 0.7)
            pc = mix(TEXT, UP if f.tick_dir.get(sym, 1) > 0 else DOWN, fl)
            text(d, (x, 34), label, F("B", 17), col, "ls")
            text(d, (x, 70), short_price(p), F("K", 30), pc, "ls", True)
            cw = width(short_price(p), F("K", 30), True)
            x += cw + 12 + chip(d, x + cw + 12, 45, ch, 17) + 40
        # clocks
        now = time.gmtime(time.time())
        lon = time.strftime("%H:%M:%S", now)
        ny = time.strftime("%H:%M:%S", time.gmtime(time.time() + _ny_offset()))
        for i, (lab, s) in enumerate((("LONDON", lon), ("NEW YORK", ny))):
            cx = 1532 + i * 0
            y = 30 + i * 36
            text(d, (1530, y + 14), lab, F("B", 16), MUTED, "rm")
            text(d, (1540, y + 14), s, F("K", 26), TEXT, "lm", True)
        # fear & greed gauge
        self._gauge(d, 1806, 78, 56, t, small=True)

    def _gauge(self, d, cx, cy, r, t, small=False, intro=1.0):
        fg = self.feed.fng
        v = fg[0] if fg else 50
        for i in range(60):
            a0 = 180 + i * 3
            c = mix(DOWN, GOLD, i / 30) if i < 30 else mix(GOLD, UP, (i - 30) / 30)
            d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 3.4, fill=c, width=max(6, r // 6))
        shown = v * ease(intro) + 1.2 * math.sin(t * 3.1) * ease(intro)
        ang = math.radians(180 + shown * 1.8)
        d.line((cx, cy, cx + (r - r * 0.18) * math.cos(ang), cy + (r - r * 0.18) * math.sin(ang)), fill=TEXT,
               width=max(3, r // 14))
        d.ellipse((cx - r * 0.1, cy - r * 0.1, cx + r * 0.1, cy + r * 0.1), fill=TEXT)
        if small:
            text(d, (cx, cy - r - 6), "FEAR & GREED", F("B", 13), MUTED, "ms")
            text(d, (cx - r - 12, cy), str(int(v)), F("K", 28), _fg_col(v), "rs", True)
        return v

    # ---------- main panel ----------
    def _main(self, img, t):
        k, name, st = self.scene_at(t)
        cur = self._render_scene(img, k, name, st, t)
        if st < SLIDE and k > 0:
            q = ease(st / SLIDE)
            pk = k - 1
            prev = self._render_scene(img, pk, self.name_at(pk), SCENE + st, t)
            pane = Image.new("RGB", (PW, PH))
            dx = int(PW * q)
            pane.paste(prev, (-dx, 0))
            pane.paste(cur, (PW - dx, 0))
            cur = pane
        m = self._panel_mask()
        img.paste(cur, (PX, PY), m)

    def _panel_mask(self):
        if not hasattr(self, "_pm"):
            self._pm = Image.new("L", (PW, PH), 0)
            ImageDraw.Draw(self._pm).rounded_rectangle((0, 0, PW - 1, PH - 1), 24, fill=255)
        return self._pm

    def _render_scene(self, img, k, name, st, t):
        pane = img.crop((PX, PY, PX + PW, PY + PH))
        pane.paste(self.panel, (0, 0), self.panel)
        d = ImageDraw.Draw(pane, "RGBA")
        # title
        title, sub = TITLES[name]
        ti = ease(st / 0.5)
        d.rectangle((0, 34, 10, 84), fill=CYAN)
        text(d, (34 - 30 * (1 - ti), 58), title, F("A", 46), TEXT + (int(255 * ti),), "lm")
        text(d, (36 + width(title, F("A", 46)) + 22, 62), sub, F("B", 17), MUTED + (int(255 * ti),), "lm")
        # sweep light across the panel every few seconds
        sx = ((st * 420) % (PW + 900)) - 300
        for i in range(6):
            d.rectangle((sx + i * 22, 100, sx + i * 22 + 22, PH - 20), fill=(255, 255, 255, 3 + i))
        try:
            getattr(self, "_s_" + name)(pane, d, st, t, k)
        except Exception as e:                       # a scene with missing data never stops the stream
            text(d, (PW / 2, PH / 2), "Loading live data…", F("B", 36), MUTED, "mm")
            from bot.util import log
            log(f"scene {name}: {str(e)[:160]}")
        # scene progress
        q = min(1.0, st / SCENE)
        d.rounded_rectangle((34, PH - 16, PW - 34, PH - 10), 3, fill=(255, 255, 255, 18))
        d.rounded_rectangle((34, PH - 16, 34 + (PW - 68) * q, PH - 10), 3, fill=CYAN + (170,))
        return pane

    # ----- scene: Bitcoin live candles -----
    def _s_btc(self, pane, d, st, t, k):
        f = self.feed
        cs = [list(c) for c in f.btc_1m[-96:]]
        p = f.px("BTC")
        if not cs:
            raise ValueError("no candles")
        if p:
            last = cs[-1]
            if time.time() - last[0] >= 60:
                cs.append([last[0] + 60, last[4], max(last[4], p), min(last[4], p), p, 0])
            else:
                last[4] = p
                last[2], last[3] = max(last[2], p), min(last[3], p)
        cs = cs[-96:]
        # big price
        shown = self.tw("btcbig", p or cs[-1][4], t, 9)
        fl = max(0.0, 1 - (time.time() - f.tick_at.get("BTC", 0)) / 0.6)
        col = mix(TEXT, UP if f.tick_dir.get("BTC", 1) > 0 else DOWN, fl)
        text(d, (PW - 40, 150), price(shown), F("K", 74), col, "rs", True)
        ch = f.ch24("BTC")
        chip(d, PW - 40, 162, ch, 24, anchor="r")
        hi = max(c[2] for c in f.btc_5m[-288:]) if f.btc_5m else None
        lo = min(c[3] for c in f.btc_5m[-288:]) if f.btc_5m else None
        if hi and lo:
            text(d, (34, 132), "24H HIGH", F("B", 16), MUTED)
            text(d, (34, 152), short_price(hi), F("K", 28), UP, num=True)
            text(d, (230, 132), "24H LOW", F("B", 16), MUTED)
            text(d, (230, 152), short_price(lo), F("K", 28), DOWN, num=True)
            m5 = f.move("BTC", 300)
            if m5 is not None:
                text(d, (420, 132), "LAST 5 MIN", F("B", 16), MUTED)
                text(d, (420, 152), pct(m5), F("K", 28), UP if m5 >= 0 else DOWN, num=True)
        # chart area
        x0, x1, y0, y1 = 34, PW - 150, 220, PH - 110
        vy0 = PH - 104
        lo_ = min(c[3] for c in cs)
        hi_ = max(c[2] for c in cs)
        pad = (hi_ - lo_) * 0.12 + 1e-9
        lo_ = self.tw("btclo", lo_ - pad, t, 2)
        hi_ = self.tw("btchi", hi_ + pad, t, 2)
        Y = lambda v: y1 - (v - lo_) / (hi_ - lo_) * (y1 - y0)
        # grid + labels
        step = _nice((hi_ - lo_) / 5)
        g = math.ceil(lo_ / step) * step
        while g < hi_:
            yy = Y(g)
            d.line((x0, yy, x1, yy), fill=(255, 255, 255, 14))
            text(d, (x1 + 14, yy), f"{g:,.0f}", F("M", 18), DIM, "lm", True)
            g += step
        n = len(cs)
        cw = (x1 - x0) / 96
        show = n * ease(st / 1.4) if st < 1.6 else n
        maxv = max(c[5] for c in cs) or 1
        for i, (ts, o, h, l, c, v) in enumerate(cs):
            if i >= show:
                break
            x = x1 - (n - i) * cw + cw / 2
            colr = UP if c >= o else DOWN
            d.line((x, Y(h), x, Y(l)), fill=colr + (200,), width=2)
            top, bot = Y(max(o, c)), Y(min(o, c))
            if bot - top < 2:
                bot = top + 2
            d.rectangle((x - cw * 0.34, top, x + cw * 0.34, bot), fill=colr)
            vh = (v / maxv) * 46
            d.rectangle((x - cw * 0.34, vy0 + 50 - vh, x + cw * 0.34, vy0 + 50), fill=colr + (60,))
        # live price line + tag
        if show >= n and p:
            yy = Y(p)
            for xx in range(int(x0), int(x1), 18):
                d.line((xx, yy, xx + 9, yy), fill=(255, 255, 255, 90), width=2)
            lx = x1 - cw / 2
            pulse = 0.5 + 0.5 * math.sin(t * 6)
            c2 = UP if f.tick_dir.get("BTC", 1) > 0 else DOWN
            for rr, a in ((22, 30), (14, 60), (7, 255)):
                r = rr * (1 + 0.35 * pulse) if rr > 7 else rr
                d.ellipse((lx - r, yy - r, lx + r, yy + r), fill=c2 + (a,))
            d.rounded_rectangle((x1 + 6, yy - 20, PW - 20, yy + 20), 8, fill=c2)
            text(d, (x1 + 14, yy), f"{p:,.0f}", F("K", 22), (5, 10, 20), "lm", True)
        text(d, (x0, PH - 40), "Each candle = 1 minute · newest on the right", F("M", 16), DIM, "lm")

    # ----- scene: heat map -----
    def _s_heat(self, pane, d, st, t, k):
        f = self.feed
        cs = f.coins[:30]
        if not cs:
            raise ValueError("no coins")
        x0, y0, x1, y1 = 34, 110, PW - 34, PH - 40
        rects = squarify([(c["sym"], c["cap"] ** 0.62) for c in cs], x0, y0, x1 - x0, y1 - y0)
        for i, c in enumerate(cs):
            if c["sym"] not in rects:
                continue
            a, b, cc, dd = rects[c["sym"]]
            q = back((st - 0.04 * i) / 0.45)
            if q <= 0:
                continue
            w, h = (cc - a), (dd - b)
            sx, sy = w * (1 - q) / 2, h * (1 - q) / 2
            ch = f.ch24(c["sym"])
            col = tone(ch, 8)
            tick = max(0.0, 1 - (time.time() - f.tick_at.get(c["sym"], 0)) / 0.8)
            col = mix(col, TEXT, 0.22 * tick + 0.05 * (0.5 + 0.5 * math.sin(t * 2 + i)))
            box = (a + 3 + sx, b + 3 + sy, cc - 3 - sx, dd - 3 - sy)
            if box[2] - box[0] < 4 or box[3] - box[1] < 4:
                continue
            rr = int(max(0, min(10, (box[2] - box[0]) / 2 - 2, (box[3] - box[1]) / 2 - 2)))
            d.rounded_rectangle(box, rr, fill=col, outline=(255, 255, 255, int(40 + 180 * tick)), width=2)
            if q < 0.7:
                continue
            bw, bh = box[2] - box[0], box[3] - box[1]
            fs = int(max(14, min(bw / 3.2, bh / 2.4, 92)))
            cx, cy = (box[0] + box[2]) / 2, (box[1] + box[3]) / 2
            if bh > 46 and bw > 50:
                text(d, (cx, cy - fs * 0.32), c["sym"], F("A", fs), TEXT, "mm")
                text(d, (cx, cy + fs * 0.5), pct(ch), F("K", max(12, int(fs * 0.42))), TEXT, "mm", True)
                if bh > 170 and bw > 200:
                    text(d, (cx, cy + fs * 1.05), price(f.px(c["sym"])), F("B", max(12, int(fs * 0.3))),
                         (235, 240, 255), "mm", True)
            elif bw > 30:
                text(d, (cx, cy), c["sym"], F("A", max(11, int(min(bw / 3, bh / 1.6)))), TEXT, "mm")

    # ----- scene: biggest movers -----
    def _s_movers(self, pane, d, st, t, k):
        f = self.feed
        cs = [c for c in f.coins[:60] if f.ch24(c["sym"]) is not None]
        if len(cs) < 6:
            raise ValueError("no coins")
        cs.sort(key=lambda c: -f.ch24(c["sym"]))
        cols = (("TOP GAINERS · 24H", cs[:5], UP), ("TOP LOSERS · 24H", list(reversed(cs[-5:])), DOWN))
        mx = max(abs(f.ch24(c["sym"])) for c in cs[:5] + cs[-5:]) or 1
        for j, (title, rows, col) in enumerate(cols):
            x0 = 34 + j * (PW - 68) / 2 + (24 if j else 0)
            ww = (PW - 68) / 2 - 24
            text(d, (x0, 136), title, F("A", 34), col)
            for i, c in enumerate(rows):
                q = ease((st - 0.25 - i * 0.12 - j * 0.06) / 0.7)
                y = 196 + i * 108
                d.rounded_rectangle((x0, y, x0 + ww, y + 94), 16, fill=(255, 255, 255, 10), outline=LINE + (255,), width=2)
                coin_badge(pane, d, x0 + 46, y + 47, 30, c["sym"])
                text(d, (x0 + 92, y + 34), c["sym"], F("A", 34), TEXT, "lm")
                text(d, (x0 + 92, y + 68), c["name"][:16], F("M", 18), MUTED, "lm")
                ps = price(f.px(c["sym"]))
                text(d, (x0 + 290, y + 34), ps, fit(ps, "B", 24, ww - 290 - 200), TEXT, "lm", True)
                ch = f.ch24(c["sym"])
                bx0, bx1 = x0 + 290, x0 + ww - 200
                d.rounded_rectangle((bx0, y + 58, bx1, y + 74), 8, fill=(255, 255, 255, 14))
                bw = (bx1 - bx0) * abs(ch) / mx * q
                if bw > 4:
                    d.rounded_rectangle((bx0, y + 58, bx0 + bw, y + 74), 8, fill=col)
                text(d, (x0 + ww - 20, y + 48), pct(ch * q), F("K", 34), col, "rm", True)

    # ----- scene: gold vs bitcoin -----
    def _s_gold(self, pane, d, st, t, k):
        f = self.feed
        g, b = f.gold_5m[-288:], f.btc_5m[-288:]
        if len(g) < 10 or len(b) < 10:
            raise ValueError("no gold candles")
        n = min(len(g), len(b))
        g, b = g[-n:], b[-n:]
        gs = [c[4] / g[0][4] * 100 - 100 for c in g]
        bs = [c[4] / b[0][4] * 100 - 100 for c in b]
        if f.px("PAXG"):
            gs[-1] = f.px("PAXG") / g[0][4] * 100 - 100
        if f.px("BTC"):
            bs[-1] = f.px("BTC") / b[0][4] * 100 - 100
        x0, x1, y0, y1 = 60, PW - 230, 250, PH - 80
        lo, hi = min(gs + bs + [0]), max(gs + bs + [0])
        pad = (hi - lo) * 0.15 + 0.2
        lo, hi = lo - pad, hi + pad
        Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
        X = lambda i: x0 + i / (n - 1) * (x1 - x0)
        d.line((x0, Y(0), x1, Y(0)), fill=(255, 255, 255, 60), width=2)
        text(d, (x0 - 10, Y(0)), "0%", F("B", 18), MUTED, "rm")
        for hh in range(0, 25, 6):
            xx = x1 - hh / 24 * (x1 - x0)
            text(d, (xx, y1 + 26), "now" if hh == 0 else f"-{hh}h", F("M", 17), DIM, "mm")
        upto = max(2, int(n * ease(st / 2.2)))
        for vals, col, wid in ((bs, BTC_LINE, 5), (gs, GOLD, 5)):
            pts = [(X(i), Y(vals[i])) for i in range(upto)]
            d.line(pts, fill=col + (40,), width=wid + 12, joint="curve")
            d.line(pts, fill=col + (90,), width=wid + 5, joint="curve")
            d.line(pts, fill=col, width=wid, joint="curve")
            ex, ey = pts[-1]
            pulse = 0.5 + 0.5 * math.sin(t * 6)
            r = 9 + 6 * pulse
            d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=col + (90,))
            d.ellipse((ex - 7, ey - 7, ex + 7, ey + 7), fill=col)
        if upto >= n:
            ys = [Y(gs[-1]), Y(bs[-1])]
            if abs(ys[0] - ys[1]) < 50:                  # keep the two end labels apart
                mid = (ys[0] + ys[1]) / 2
                sgn = 1 if ys[0] >= ys[1] else -1
                ys = [mid + 25 * sgn, mid - 25 * sgn]
            for (vals, col, name), ey in zip(((gs, GOLD, "GOLD"), (bs, BTC_LINE, "BTC")), ys):
                d.rounded_rectangle((x1 + 22, ey - 22, PW - 30, ey + 22), 10, fill=col)
                text(d, (x1 + 34, ey), f"{name} {pct(vals[-1])}", F("K", 20), (10, 10, 20), "lm", True)
        # cards
        for i, (sym, label, col) in enumerate((("PAXG", "GOLD (PAXG) · per oz", GOLD), ("BTC", "BITCOIN", BTC_LINE))):
            cx = 34 + i * 440
            q = ease((st - 0.2 - i * 0.15) / 0.5)
            d.rounded_rectangle((cx, 118 - 20 * (1 - q), cx + 420, 210 - 20 * (1 - q)), 16,
                                fill=col + (int(28 * q),), outline=col + (int(200 * q),), width=2)
            text(d, (cx + 20, 140), label, F("B", 18), col + (int(255 * q),))
            text(d, (cx + 20, 196), price(self.tw("gv" + sym, f.px(sym), t)), F("K", 38), TEXT + (int(255 * q),), "ls", True)
            if q > 0.8:
                chip(d, cx + 400, 160, f.ch24(sym), 20, anchor="r")
        lead = "GOLD" if gs[-1] > bs[-1] else "BITCOIN"
        text(d, (PW - 40, 162), f"{lead} LEADS TODAY", F("A", 36), GOLD if lead == "GOLD" else BTC_LINE, "rm")

    # ----- scene: news -----
    def _s_news(self, pane, d, st, t, k):
        h = self.news_for_scene(k)
        if not h:
            raise ValueError("no news")
        age = max(0, int((time.time() - h["ts"]) / 60))
        ago = "just now" if age < 2 else f"{age} min ago" if age < 60 else f"{age // 60} h ago"
        x0 = 60
        d.rounded_rectangle((x0, 130, x0 + 22 + width(h["source"].upper(), F("A", 30)) + 22, 178), 10, fill=CYAN)
        text(d, (x0 + 22, 154), h["source"].upper(), F("A", 30), (5, 10, 20), "lm")
        text(d, (x0 + 60 + width(h["source"].upper(), F("A", 30)), 154), ago.upper(), F("B", 20), MUTED, "lm")
        # radar pulse
        for i in range(3):
            r = ((st * 60 + i * 40) % 120)
            d.ellipse((PW - 120 - r, 154 - r, PW - 120 + r, 154 + r), outline=CYAN + (int(160 * (1 - r / 120)),), width=3)
        d.ellipse((PW - 130, 144, PW - 110, 164), fill=CYAN)
        f = F("K", 58)
        lines = wrap(h["title"], f, PW - 160, 4)
        shown = int((st - 0.3) * 70)
        y = 222
        used = 0
        for ln in lines:
            part = ln[:max(0, shown - used)]
            used += len(ln) + 1
            text(d, (x0, y), part, f, TEXT)
            y += 74
        if 0 < shown < sum(len(l) + 1 for l in lines) and int(t * 3) % 2 == 0:
            d.rectangle((x0 + f.getlength(part) + 6, y - 70, x0 + f.getlength(part) + 14, y - 14), fill=CYAN)
        summ = self.summary.get(h["title"])
        if summ:
            q = ease((st - 2.2) / 0.8)
            if q > 0:
                d.line((x0, y + 26, x0 + 300 * q, y + 26), fill=CYAN, width=3)
                yy = y + 54
                for ln in wrap(summ, F("M", 32), PW - 160, 4):
                    text(d, (x0, yy), ln, F("M", 32), (210, 220, 245) + (int(255 * q),))
                    yy += 44
        text(d, (x0, PH - 44), "Headline from the source named above · summary written by AI · not financial advice",
             F("M", 17), DIM, "lm")

    # ----- scene: coin of the hour -----
    def _s_spot(self, pane, d, st, t, k):
        f = self.feed
        cs = [c for c in f.coins[:30] if c.get("ch1h") is not None]
        if not cs:
            raise ValueError("no coins")
        c = max(cs, key=lambda c: abs(c["ch1h"]))
        q = back(st / 0.6)
        coin_badge(pane, d, 150, 250, int(84 * max(0.2, q)), c["sym"])
        text(d, (270, 210), c["name"].upper(), fit(c["name"].upper(), "A", 78, 620), TEXT, "lm")
        text(d, (272, 280), f"{c['sym']} · RANK #{c.get('rank') or '?'} · MARKET CAP {big_money(c['cap'])}",
             F("B", 20), MUTED, "lm")
        p = self.tw("spot", f.px(c["sym"]), t)
        text(d, (PW - 40, 236), price(p), F("K", 70), TEXT, "rm", True)
        x = PW - 40
        for lab, v in (("7D", c.get("ch7d")), ("24H", f.ch24(c["sym"])), ("1H", c.get("ch1h"))):
            w = chip(d, x, 288, v, 22, anchor="r")
            text(d, (x - w / 2, 340), lab, F("B", 16), MUTED, "mm")
            x -= w + 18
        sp = c.get("spark") or []
        if len(sp) > 5:
            x0, x1, y0, y1 = 60, PW - 60, 380, PH - 70
            lo, hi = min(sp), max(sp)
            rng = (hi - lo) or 1
            m = len(sp)
            upto = max(2, int(m * ease((st - 0.3) / 2.0)))
            pts = [(x0 + i / (m - 1) * (x1 - x0), y1 - (sp[i] - lo) / rng * (y1 - y0)) for i in range(upto)]
            col = UP if sp[-1] >= sp[0] else DOWN
            d.polygon(pts + [(pts[-1][0], y1), (pts[0][0], y1)], fill=col + (34,))
            d.line(pts, fill=col + (80,), width=12, joint="curve")
            d.line(pts, fill=col, width=4, joint="curve")
            ex, ey = pts[-1]
            r = 8 + 5 * (0.5 + 0.5 * math.sin(t * 6))
            d.ellipse((ex - r, ey - r, ex + r, ey + r), fill=col)
            text(d, (x0, y0 - 14), f"7-DAY HIGH {short_price(hi)}", F("B", 17), UP, "ls", True)
            text(d, (x0, y1 + 26), f"7-DAY LOW {short_price(lo)}", F("B", 17), DOWN, "lm", True)

    # ----- scene: market mood -----
    def _s_mood(self, pane, d, st, t, k):
        f = self.feed
        v = self._gauge(d, 360, 520, 250, t, intro=st / 1.6)
        lab = f.fng[1].upper() if f.fng else "—"
        text(d, (360, 590), str(int(v * ease(st / 1.6))), F("K", 96), _fg_col(v), "mm", True)
        text(d, (360, 668), lab, F("A", 44), _fg_col(v), "mm")
        text(d, (110, 560), "FEAR", F("B", 18), DOWN, "mm")
        text(d, (610, 560), "GREED", F("B", 18), UP, "mm")
        cs = f.coins[:50]
        ups = sum(1 for c in cs if (f.ch24(c["sym"]) or 0) >= 0)
        downs = len(cs) - ups
        cx, cy, r = 980, 400, 190
        q = ease((st - 0.4) / 1.4)
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(255, 255, 255, 20), width=44)
        if cs:
            a_up = 360 * ups / len(cs) * q
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + a_up, fill=UP, width=44)
            d.arc((cx - r, cy - r, cx + r, cy + r), -90 + a_up, -90 + a_up + 360 * downs / len(cs) * q, fill=DOWN, width=44)
        text(d, (cx, cy - 30), f"{int(ups * q)}", F("K", 80), UP, "mm", True)
        text(d, (cx, cy + 42), f"OF TOP {len(cs)} UP", F("B", 22), MUTED, "mm")
        text(d, (cx, cy + 250), f"{downs} DOWN TODAY", F("A", 40), DOWN, "mm")
        tot = sum(c["cap"] for c in cs) or 1
        btc = next((c for c in cs if c["sym"] == "BTC"), None)
        if btc:
            text(d, (cx, cy + 310), f"BITCOIN = {btc['cap'] / tot * 100:.1f}% OF TOP {len(cs)} VALUE", F("B", 22), BTC_C, "mm")

    # ---------- side rail ----------
    def _rail(self, img, d, t):
        img.paste(self.rail, (RX, PY), self.rail)
        f = self.feed
        wr = self.world_rows()
        if len(wr) >= 5 and int(t // 30) % 2 == 1:
            return self._rail_world(img, d, t, wr, t % 30)
        text(d, (RX + 26, PY + 40), "LIVE PRICES", F("A", 32), TEXT, "lm")
        dot = int(150 + 105 * math.sin(t * 5))
        d.ellipse((RX + 194, PY + 33, RX + 208, PY + 47), fill=UP + (dot,))
        text(d, (RX + RW - 24, PY + 42), "24H", F("B", 16), MUTED, "rm")
        rows = [c["sym"] for c in f.coins[:9]] + ["PAXG"]
        names = {c["sym"]: c["name"] for c in f.coins}
        names["PAXG"] = "Gold (PAXG)"
        for i, sym in enumerate(rows):
            y = PY + 72 + i * 68
            fl = max(0.0, 1 - (time.time() - f.tick_at.get(sym, 0)) / 0.8)
            dirc = UP if f.tick_dir.get(sym, 1) > 0 else DOWN
            base = (255, 255, 255, 8) if i % 2 == 0 else (255, 255, 255, 0)
            d.rounded_rectangle((RX + 12, y, RX + RW - 12, y + 64), 12, fill=base)
            if fl > 0:
                d.rounded_rectangle((RX + 12, y, RX + RW - 12, y + 64), 12, fill=dirc + (int(70 * fl),))
            if sym == "PAXG":
                d.rounded_rectangle((RX + 12, y, RX + RW - 12, y + 64), 12, outline=GOLD + (160,), width=2)
            coin_badge(img, d, RX + 44, y + 32, 22, sym)
            text(d, (RX + 78, y + 22), sym if sym != "PAXG" else "GOLD", F("A", 26), TEXT, "lm")
            text(d, (RX + 78, y + 47), names.get(sym, "")[:14], F("M", 14), MUTED, "lm")
            p = self.tw("r" + sym, f.px(sym), t, 10)
            text(d, (RX + 312, y + 24), price(p), fit(price(p), "K", 22, 160), mix(TEXT, dirc, fl), "rm", True)
            ch = f.ch24(sym)
            text(d, (RX + 312, y + 48), pct(ch), F("B", 16), UP if (ch or 0) >= 0 else DOWN, "rm", True)
            sp = next((c["spark"] for c in f.coins if c["sym"] == sym), None)
            if sym == "PAXG" and f.gold_5m:
                sp = [c[4] for c in f.gold_5m[-288:]]
            if sp and len(sp) > 3:
                sp = sp[::max(1, len(sp) // 40)]
                lo, hi = min(sp), max(sp)
                rng = (hi - lo) or 1
                sx0, sx1, sy0, sy1 = RX + 330, RX + RW - 26, y + 14, y + 50
                pts = [(sx0 + j / (len(sp) - 1) * (sx1 - sx0), sy1 - (v - lo) / rng * (sy1 - sy0)) for j, v in enumerate(sp)]
                col = UP if sp[-1] >= sp[0] else DOWN
                d.line(pts, fill=col, width=2)
        text(d, (RX + RW / 2, PY + PH - 18), "Sparklines: last 7 days · Gold: last 24 h", F("M", 13), DIM, "mm")

    def _rail_world(self, img, d, t, rows, st):
        text(d, (RX + 26, PY + 40), "WORLD MARKETS", F("A", 32), TEXT, "lm")
        text(d, (RX + RW - 24, PY + 42), "DAY", F("B", 16), MUTED, "rm")
        for i, (lab, sub, val, ch, col) in enumerate(rows[:10]):
            q = ease((st - i * 0.06) / 0.4)
            y = PY + 72 + i * 68
            x = RX + 40 * (1 - q)
            d.rounded_rectangle((x + 12, y, RX + RW - 12, y + 64), 12, fill=(255, 255, 255, 8 if i % 2 == 0 else 0))
            d.rounded_rectangle((x + 22, y + 14, x + 28, y + 50), 3, fill=col)
            text(d, (x + 42, y + 22), lab, F("A", 26), TEXT + (int(255 * q),), "lm")
            text(d, (x + 42, y + 47), sub, F("M", 14), MUTED + (int(255 * q),), "lm")
            text(d, (RX + RW - 26, y + 24), val, F("K", 24), TEXT + (int(255 * q),), "rm", True)
            if ch is not None:
                text(d, (RX + RW - 26, y + 48), pct(ch), F("B", 16), (UP if ch >= 0 else DOWN) + (int(255 * q),), "rm", True)
        text(d, (RX + RW / 2, PY + PH - 18), "FX: ECB reference · oil: daily close · silver: indicative", F("M", 13), DIM, "mm")

    # ---------- bottom ----------
    def _bottom(self, img, d, t):
        f = self.feed
        y0 = PY + PH + 14
        d.rounded_rectangle((PX, y0, W - 36, y0 + 64), 14, fill=(12, 18, 40, 235), outline=LINE + (255,), width=2)
        d.rounded_rectangle((PX, y0, PX + 150, y0 + 64), 14, fill=GOLD)
        text(d, (PX + 75, y0 + 33), "LATEST", F("A", 32), (10, 10, 20), "mm")
        k = int(t // 9)
        h = self.headline(k + 3)
        if h:
            st = t - k * 9
            q = ease(st / 0.5) if st < 8.5 else 1 - ease((st - 8.5) / 0.5)
            dy = int(30 * (1 - q))
            s = h["title"]
            fnt = fit(s, "B", 28, W - 36 - PX - 190 - 260)
            text(d, (PX + 172, y0 + 33 + dy), s, fnt, TEXT + (int(255 * q),), "lm")
            text(d, (W - 56, y0 + 33 + dy), h["source"].upper(), F("B", 18), CYAN + (int(255 * q),), "rm")
        # ticker
        ty = y0 + 76
        if self._ticker is None or t - self._ticker_t > 10:
            self._ticker, self._ticker_t = self._build_ticker(), t
        tk = self._ticker
        off = int(t * 120) % tk.width
        strip = Image.new("RGB", (W, 40), (8, 12, 28))
        strip.paste(tk, (-off, 0))
        strip.paste(tk, (tk.width - off, 0))
        img.paste(strip, (0, ty))
        d.line((0, ty, W, ty), fill=LINE, width=1)
        m = self.macro
        credits = [CREDITS[0]] + ([CREDITS[1]] if m and m.series else []) + ([CREDITS[2]] if m and (m.fx or m.world) else [])
        text(d, (W / 2, H - 16), credits[int(t // 12) % len(credits)], F("M", 16), DIM, "mm")

    def _build_ticker(self):
        f = self.feed
        items = [c["sym"] for c in f.coins[:30]] + ["PAXG"]
        parts = []
        for s in items:
            p, ch = f.px(s), f.ch24(s)
            parts.append((("GOLD" if s == "PAXG" else s), short_price(p), ch))
        world = self.world_rows()
        for i, (lab, _, val, ch, _) in enumerate(world):      # spread FX / oil / yields through the crypto list
            parts.insert(min(len(parts), 3 + i * 4), (lab, val, ch))
        wtot = sum(int(width(a, F("K", 22)) + width(b, F("B", 22), True) + width(pct(c), F("B", 20), True) + 110)
                   for a, b, c in parts)
        im = Image.new("RGB", (wtot + 400, 40), (8, 12, 28))
        d = ImageDraw.Draw(im)
        x = 20
        for a, b, c in parts:
            text(d, (x, 20), a, F("K", 22), TEXT, "lm")
            x += width(a, F("K", 22)) + 10
            text(d, (x, 20), b, F("B", 22), (200, 210, 235), "lm", True)
            x += width(b, F("B", 22), True) + 14
            col = UP if (c or 0) >= 0 else DOWN
            arrow(d, x + 6, 20, (c or 0) >= 0, 12, col)
            text(d, (x + 18, 20), pct(c), F("B", 20), col, "lm", True)
            x += width(pct(c), F("B", 20), True) + 66
            d.ellipse((x - 30, 17, x - 24, 23), fill=DIM)
        im = im.crop((0, 0, int(x), 40))
        if im.width < W:                       # short list: repeat it so the strip is always full
            rep = Image.new("RGB", (im.width * (W // im.width + 1), 40))
            for i in range(W // im.width + 1):
                rep.paste(im, (i * im.width, 0))
            im = rep
        return im

    # ---------- BIG MOVE alert ----------
    def set_alert(self, a, t):
        a = dict(a)
        a["t0"] = t
        self.alert = a

    def _alert(self, img, d, t):
        a = self.alert
        if not a:
            return
        st = t - a["t0"]
        if st > 7.5:
            self.alert = None
            return
        col = UP if a["pct"] >= 0 else DOWN
        # edge flash
        fl = (0.5 + 0.5 * math.sin(st * 14)) * (1 - ease((st - 5) / 2.5))
        for i, wdt in enumerate((18, 9)):
            d.rectangle((i * 6, i * 6, W - 1 - i * 6, H - 1 - i * 6), outline=col + (int(200 * fl / (i + 1)),), width=wdt)
        # banner slides in, holds, slides out
        q = ease(st / 0.45) if st < 6.8 else 1 - ease((st - 6.8) / 0.6)
        bw, bh = 1180, 300
        bx = PX + (PW - bw) / 2 - (1 - q) * (PW + 200)
        by = PY + (PH - bh) / 2
        d.rectangle((PX, PY, PX + PW, PY + PH), fill=(0, 0, 0, int(120 * q)))
        d.rounded_rectangle((bx, by, bx + bw, by + bh), 28, fill=mix(col, (8, 10, 20), 0.72) + (245,),
                            outline=col, width=5)
        d.rounded_rectangle((bx, by, bx + bw, by + 86), 28, fill=col)
        d.rectangle((bx, by + 56, bx + bw, by + 86), fill=col)
        text(d, (bx + bw / 2, by + 44), a.get("title", "BIG MOVE"), F("A", 66), (8, 10, 20), "mm")
        coin_badge(img, d, bx + 110, by + 190, 62, a["sym"])
        line = a.get("line") or f"{a['sym']} {pct(a['pct'])}"
        text(d, (bx + 200, by + 160), line, fit(line, "A", 70, bw - 240), TEXT, "lm")
        text(d, (bx + 200, by + 232), f"NOW {price(a.get('price'))}", F("K", 40), col, "lm", True)
        arrow(d, bx + bw - 90, by + 190, a["pct"] >= 0, 90 + 12 * math.sin(st * 8), col)


CREDITS = [
    "AI news reader  ·  Not financial advice  ·  Prices: Coinbase  ·  Data by CoinGecko  ·  Gold = PAX Gold token (1 oz)  ·  "
    "Fear & Greed: alternative.me",
    "This product uses the FRED® API but is not endorsed or certified by the Federal Reserve Bank of St. Louis  ·  "
    "FRED terms: fred.stlouisfed.org/legal",
    "FX: ECB reference rates via Frankfurter  ·  World Bank data (CC BY 4.0)  ·  Bank Rate: Bank of England  ·  "
    "Silver: xaus.com  ·  Not financial advice",
]


def _fg_col(v):
    return mix(DOWN, GOLD, v / 50) if v < 50 else mix(GOLD, UP, (v - 50) / 50)


def _nice(x):
    if x <= 0:
        return 1
    e = 10 ** math.floor(math.log10(x))
    for m in (1, 2, 2.5, 5, 10):
        if x <= m * e:
            return m * e
    return 10 * e


def _ny_offset():
    """New York's UTC offset in seconds (US daylight saving: 2nd Sunday of March to 1st Sunday of November)."""
    import datetime as dt
    now = dt.datetime.now(dt.timezone.utc)
    y = now.year
    mar = dt.datetime(y, 3, 8, 7, tzinfo=dt.timezone.utc)
    start = mar + dt.timedelta(days=(6 - mar.weekday()) % 7)
    nov = dt.datetime(y, 11, 1, 6, tzinfo=dt.timezone.utc)
    end = nov + dt.timedelta(days=(6 - nov.weekday()) % 7)
    return -4 * 3600 if start <= now < end else -5 * 3600
