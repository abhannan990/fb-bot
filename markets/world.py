"""Global-markets scenes for the AH MARKETS screen (mixed in to markets.screen.Screen).

Every scene says on screen what kind of number it shows (live, daily close, reference rate, monthly average,
yearly), because none of the free sources is a live exchange feed except crypto and the gold token.
A scene whose data did not load is skipped (Screen.scene_at swaps in a crypto scene).
"""
import datetime as dt
import math
import time

from markets.look import (TEXT, MUTED, DIM, UP, DOWN, GOLD, CYAN, F, text, width, fit, mix, ease, back, pct, chip,
                          tone)
from markets.macro import session_status

SILVER = (200, 210, 225)
OIL = (255, 140, 60)
VIOLET = (160, 120, 255)
GLOBAL = ("sessions", "forex", "metals", "energy", "commod", "rates", "economy", "world", "calendar")

TITLES = {
    "sessions": ("WORLD MARKETS", "STOCK EXCHANGE TRADING HOURS · LOCAL TIME · HOLIDAYS NOT SHOWN"),
    "forex": ("FOREX", "ECB REFERENCE RATES · UPDATED ONCE A DAY · NOT LIVE QUOTES"),
    "metals": ("GOLD & SILVER", "GOLD = PAX GOLD TOKEN (LIVE) · SILVER = INDICATIVE SPOT"),
    "energy": ("OIL & GAS", "DAILY CLOSING PRICES · U.S. EIA VIA FRED"),
    "commod": ("COMMODITIES", "MONTHLY AVERAGE PRICES · IMF VIA FRED · CHANGE OVER 12 MONTHS"),
    "rates": ("RATES & BONDS", "U.S. TREASURY YIELDS (DAILY) · CENTRAL BANK RATES"),
    "economy": ("U.S. ECONOMY", "LATEST OFFICIAL FIGURES · BLS, BEA, CENSUS VIA FRED"),
    "world": ("WORLD ECONOMY", "GDP GROWTH AND INFLATION · WORLD BANK (YEARLY)"),
    "calendar": ("ECONOMIC CALENDAR", "UPCOMING U.S. DATA RELEASES · DATES FROM FRED"),
}

FLAGS = {"USD": (60, 110, 220), "EUR": (40, 70, 190), "GBP": (200, 40, 60), "JPY": (230, 230, 240), "CHF": (220, 40, 40),
         "CAD": (220, 50, 50), "AUD": (30, 60, 150), "NZD": (20, 40, 120), "CNY": (220, 30, 30), "INR": (255, 150, 50),
         "MXN": (0, 130, 70), "TRY": (225, 20, 40), "SGD": (230, 40, 50), "KRW": (60, 80, 200)}


def fx_fmt(r):
    if r is None:
        return "—"
    if r >= 100:
        return f"{r:,.2f}"
    if r >= 10:
        return f"{r:,.3f}"
    return f"{r:.4f}"


def num(v, dec=2):
    return "—" if v is None else f"{v:,.{dec}f}"


def day_label(s):
    try:
        return dt.date.fromisoformat(s).strftime("%d %b %Y").lstrip("0").upper()
    except Exception:
        return s or ""


def month_label(s):
    try:
        return dt.date.fromisoformat(s).strftime("%b %Y").upper()
    except Exception:
        return s or ""


def at_date(obs, back_days):
    """Value of a (date, value) series on or before `back_days` before its last date."""
    if not obs:
        return None
    last = dt.date.fromisoformat(obs[-1][0])
    tgt = (last - dt.timedelta(days=back_days)).isoformat()
    best = None
    for d0, v in obs:
        if d0 <= tgt:
            best = v
        else:
            break
    return best


def spark(d, vals, box, col, w=3, upto=1.0, fill=True):
    x0, y0, x1, y1 = box
    vals = [v for v in vals if v is not None]
    if len(vals) < 2:
        return
    lo, hi = min(vals), max(vals)
    rng = (hi - lo) or 1
    n = len(vals)
    m = max(2, int(n * max(0.0, min(1.0, upto))))
    pts = [(x0 + i / (n - 1) * (x1 - x0), y1 - (vals[i] - lo) / rng * (y1 - y0)) for i in range(m)]
    if fill:
        d.polygon(pts + [(pts[-1][0], y1), (pts[0][0], y1)], fill=col + (30,))
    d.line(pts, fill=col, width=w, joint="curve")
    return pts[-1]


class WorldScenes:
    """Needs self.macro (markets.macro.Macro or None), self.feed, self.tw."""

    macro = None

    def global_ok(self, name):
        if name == "sessions":
            return True
        if name == "metals":
            return bool(self.feed.px("PAXG"))
        m = self.macro
        return bool(m and m.has(name))

    # ----- trading sessions -----
    def _s_sessions(self, pane, d, st, t, k):
        ss = session_status()
        n = len(ss)
        cw, gap, x0 = 238, 18, 34
        for i, s in enumerate(ss):
            q = back((st - 0.1 - i * 0.12) / 0.6)
            x = x0 + i * (cw + gap)
            y = 118 + 40 * (1 - min(1, q))
            col = UP if s["open"] else (120, 130, 160)
            d.rounded_rectangle((x, y, x + cw, y + 250), 18, fill=col + (26 if s["open"] else 10,),
                                outline=col + (210 if s["open"] else 80,), width=3 if s["open"] else 2)
            text(d, (x + 20, y + 36), s["name"], fit(s["name"], "A", 38, cw - 40), TEXT, "lm")
            text(d, (x + 20, y + 72), s["exchange"] + " · " + s["hours"], F("B", 16), MUTED, "lm")
            text(d, (x + 20, y + 124), s["local"], F("K", 54), TEXT, "lm", True)
            if s["open"]:
                a = int(150 + 105 * math.sin(t * 5 + i))
                d.rounded_rectangle((x + 20, y + 162, x + 128, y + 196), 17, fill=UP)
                d.ellipse((x + 30, y + 172, x + 44, y + 186), fill=(5, 30, 15, a))
                text(d, (x + 86, y + 180), "OPEN", F("A", 24), (5, 20, 10), "mm")
                lab = "closes in " + _dur(s["secs"])
            else:
                d.rounded_rectangle((x + 20, y + 162, x + 140, y + 196), 17, fill=(70, 80, 110))
                text(d, (x + 80, y + 180), "CLOSED", F("A", 24), TEXT, "mm")
                lab = "opens in " + _dur(s["secs"])
            text(d, (x + 20, y + 222), lab, F("B", 18), UP if s["open"] else MUTED, "lm", True)
            if s["open"]:
                d.rounded_rectangle((x + 16, y + 240, x + cw - 16, y + 245), 2, fill=(255, 255, 255, 30))
                d.rounded_rectangle((x + 16, y + 240, x + 16 + (cw - 32) * s["done"], y + 245), 2, fill=UP)
        # 24-hour UTC timeline
        tx0, tx1, ty0, rh = 200, PWX - 40, 440, 56
        now = time.gmtime()
        hnow = now.tm_hour + now.tm_min / 60 + now.tm_sec / 3600
        X = lambda h: tx0 + h / 24 * (tx1 - tx0)
        text(d, (34, ty0 + n * rh + 22), "24 HOURS · GMT", F("B", 17), MUTED, "lm")
        for h in range(0, 25, 3):
            text(d, (X(h), ty0 - 22), f"{h:02d}:00", F("M", 15), DIM, "mm", True)
            d.line((X(h), ty0 - 8, X(h), ty0 + n * rh), fill=(255, 255, 255, 12))
        grow = ease((st - 0.6) / 1.2)
        for i, s in enumerate(ss):
            y = ty0 + i * rh
            text(d, (34, y + 22), s["name"], F("A", 24), TEXT if s["open"] else MUTED, "lm")
            a, b = s["utc_open"], s["utc_close"]
            segs = [(a, b)] if a < b else [(a, 24), (0, b)]
            col = UP if s["open"] else (90, 105, 150)
            for sa, sb in segs:
                xe = X(sa) + (X(sb) - X(sa)) * grow
                d.rounded_rectangle((X(sa), y + 8, max(X(sa) + 2, xe), y + 36), 10, fill=col + (200 if s["open"] else 120,))
        nx = X(hnow)
        pulse = 0.5 + 0.5 * math.sin(t * 4)
        d.line((nx, ty0 - 6, nx, ty0 + n * rh), fill=CYAN, width=3)
        d.ellipse((nx - 7 - 4 * pulse, ty0 - 13 - 4 * pulse, nx + 7 + 4 * pulse, ty0 + 1 + 4 * pulse), fill=CYAN)
        text(d, (nx, ty0 + n * rh + 22), "NOW " + time.strftime("%H:%M GMT", now), F("K", 18), CYAN, "mm", True)
        opens = [s["name"].title() for s in ss if s["open"]]
        msg = ("OPEN NOW: " + ", ".join(opens).upper()) if opens else "ALL MAJOR STOCK EXCHANGES CLOSED · CRYPTO TRADES 24/7"
        if "London" in opens and "New York" in opens:
            msg = "LONDON + NEW YORK OVERLAP · BUSIEST HOURS FOR FOREX"
        text(d, (PWX - 40, 92), msg, fit(msg, "A", 26, 760), UP if opens else GOLD, "rm")

    # ----- forex -----
    def _s_forex(self, pane, d, st, t, k):
        m = self.macro
        with m.lock:
            pairs = list(m.fx.items())[:16]
            day = m.fx_date
        cols, rows = 4, 4
        x0, y0, gx, gy = 34, 112, 14, 14
        cw = (PWX - 68 - gx * (cols - 1)) / cols
        ch = (PHX - 160 - y0 - gy * (rows - 1)) / rows
        for i, (name, v) in enumerate(pairs):
            r, c = divmod(i, cols)
            q = back((st - 0.1 - i * 0.05) / 0.5)
            x = x0 + c * (cw + gx)
            y = y0 + r * (ch + gy) + 26 * (1 - min(1, q))
            col = UP if v["ch"] >= 0 else DOWN
            d.rounded_rectangle((x, y, x + cw, y + ch), 14, fill=tone(v["ch"], 1.0) + (60,), outline=col + (90,), width=2)
            a, b = name.split("/")
            for j, cur in enumerate((a, b)):
                d.ellipse((x + 16 + j * 16, y + 16, x + 40 + j * 16, y + 40), fill=FLAGS.get(cur, (120, 120, 140)),
                          outline=(255, 255, 255, 140), width=2)
            text(d, (x + 70, y + 28), name, F("A", 28), TEXT, "lm")
            chip(d, x + cw - 14, y + 14, v["ch"], 16, anchor="r")
            text(d, (x + 16, y + 74), fx_fmt(self.tw("fx" + name, v["rate"], t, 4)), F("K", 36), TEXT, "lm", True)
            text(d, (x + 16, y + ch - 16), f"30 DAYS {pct(v['ch30'])}", F("B", 14), UP if v["ch30"] >= 0 else DOWN, "lm", True)
            spark(d, v["hist"][-30:], (x + cw * 0.58, y + 54, x + cw - 16, y + ch - 12), UP if v["ch30"] >= 0 else DOWN,
                  2, (st - 0.4 - i * 0.04) / 1.2)
        # currency strength vs the dollar today
        strength = {}
        for name, v in pairs:
            a, b = name.split("/")
            if b == "USD":
                strength[a] = v["ch"]
            elif a == "USD":
                strength[b] = -v["ch"]
        ys = PHX - 128
        text(d, (34, ys), "VS U.S. DOLLAR TODAY", F("B", 17), MUTED, "lm")
        items = sorted(strength.items(), key=lambda kv: -kv[1])
        if items:
            bw = (PWX - 68 - 250) / len(items)
            mx = max(0.3, max(abs(v) for _, v in items))
            for i, (cur, v) in enumerate(items):
                x = 284 + i * bw
                hgt = 36 * (abs(v) / mx) * ease((st - 0.8) / 1.0)
                col = UP if v >= 0 else DOWN
                if v >= 0:
                    d.rectangle((x + 8, ys - hgt, x + bw - 8, ys), fill=col)
                else:
                    d.rectangle((x + 8, ys, x + bw - 8, ys + hgt), fill=col)
                text(d, (x + bw / 2, ys + 52), cur, F("B", 15), TEXT, "mm")
            d.line((284, ys, PWX - 34, ys), fill=(255, 255, 255, 60), width=1)
        text(d, (34, PHX - 40), f"Euro foreign exchange reference rates (ECB) via Frankfurter · rates of {day_label(day)}",
             F("M", 16), DIM, "lm")

    # ----- gold & silver -----
    def _s_metals(self, pane, d, st, t, k):
        f = self.feed
        g = f.px("PAXG")
        sv = (self.macro.silver or {}).get("price") if self.macro else None
        cards = [("GOLD · PER OUNCE", g, GOLD, f.ch24("PAXG")), ("GOLD · PER GRAM", g / 31.1035 if g else None, GOLD, f.ch24("PAXG"))]
        if sv:
            so = (self.macro.silver or {}).get("open")
            cards.append(("SILVER · PER OUNCE", sv, SILVER, (sv / so - 1) * 100 if so and so != sv else None))
        cw = (PWX - 68 - 2 * 20) / 3
        for i, (lab, v, col, ch) in enumerate(cards):
            q = back((st - 0.1 - i * 0.15) / 0.6)
            x = 34 + i * (cw + 20)
            y = 116 + 30 * (1 - min(1, q))
            d.rounded_rectangle((x, y, x + cw, y + 170), 18, fill=col + (26,), outline=col + (200,), width=3)
            text(d, (x + 22, y + 34), lab, F("B", 20), col, "lm")
            vv = self.tw("met" + lab, v, t, 8)
            s = "—" if vv is None else f"${vv:,.2f}"
            text(d, (x + 22, y + 90), s, fit(s, "K", 58, cw - 44), TEXT, "lm", True)
            if ch is not None:
                chip(d, x + 22, y + 132, ch, 18)
        # gold 24h line
        gl = [c[4] for c in f.gold_5m[-288:]]
        if len(gl) > 10:
            box = (60, 380, PWX - 420, PHX - 110)
            d.rounded_rectangle((34, 320, PWX - 400, PHX - 62), 16, fill=(255, 255, 255, 6))
            text(d, (54, 344), "GOLD · LAST 24 HOURS", F("B", 18), GOLD, "lm")
            gl[-1] = g or gl[-1]
            end = spark(d, gl, box, GOLD, 4, (st - 0.4) / 2.0)
            if end and st > 2.4:
                r = 8 + 5 * (0.5 + 0.5 * math.sin(t * 6))
                d.ellipse((end[0] - r, end[1] - r, end[0] + r, end[1] + r), fill=GOLD)
            text(d, (box[0], box[3] + 18), f"low ${min(gl):,.0f}", F("B", 16), DOWN, "lm", True)
            text(d, (box[2], box[3] + 18), f"high ${max(gl):,.0f}", F("B", 16), UP, "rm", True)
        # gold / silver ratio gauge
        cx, cy, r = PWX - 210, 540, 150
        text(d, (cx, 344), "GOLD / SILVER RATIO", F("B", 18), MUTED, "mm")
        if g and sv:
            ratio = g / sv
            for i in range(40):
                a0 = 150 + i * 6
                d.arc((cx - r, cy - r, cx + r, cy + r), a0, a0 + 5, fill=mix(SILVER, GOLD, i / 40), width=18)
            frac = max(0.0, min(1.0, (ratio - 40) / 80)) * ease((st - 0.5) / 1.2)
            ang = math.radians(150 + 240 * frac)
            d.line((cx, cy, cx + (r - 30) * math.cos(ang), cy + (r - 30) * math.sin(ang)), fill=TEXT, width=5)
            d.ellipse((cx - 10, cy - 10, cx + 10, cy + 10), fill=TEXT)
            text(d, (cx, cy + 70), f"{ratio:.1f}", F("K", 56), TEXT, "mm", True)
            text(d, (cx, cy + 116), f"ounces of silver = 1 oz gold", F("M", 16), MUTED, "mm")
            text(d, (cx - r + 10, cy + r * 0.62), "40", F("B", 14), DIM, "mm")
            text(d, (cx + r - 10, cy + r * 0.62), "120", F("B", 14), DIM, "mm")
        else:
            text(d, (cx, cy), "silver price loading", F("B", 20), DIM, "mm")
        text(d, (34, PHX - 40), "Gold: PAX Gold (PAXG) token on Coinbase, 1 token = 1 troy oz · Silver: xaus.com indicative spot",
             F("M", 15), DIM, "lm")

    # ----- oil & gas -----
    def _s_energy(self, pane, d, st, t, k):
        m = self.macro
        items = [(key, OIL if key in ("wti", "brent") else CYAN) for key in ("wti", "brent", "natgas", "heating", "gasoline")
                 if m.s(key)]
        cw = (PWX - 68 - 14 * (len(items) - 1)) / max(1, len(items))
        for i, (key, col) in enumerate(items):
            s = m.s(key)
            q = back((st - 0.1 - i * 0.1) / 0.5)
            x = 34 + i * (cw + 14)
            y = 114 + 30 * (1 - min(1, q))
            ch = (s["latest"] / s["prev"] - 1) * 100 if s["prev"] else None
            d.rounded_rectangle((x, y, x + cw, y + 190), 16, fill=col + (22,), outline=col + (170,), width=2)
            text(d, (x + 18, y + 30), s["label"].upper(), fit(s["label"].upper(), "B", 17, cw - 36), col, "lm")
            val = f"${s['latest']:,.2f}"
            text(d, (x + 18, y + 86), val, fit(val, "K", 48, cw - 36), TEXT, "lm", True)
            text(d, (x + 18, y + 122), _unit(s["unit"]), F("M", 16), MUTED, "lm")
            if ch is not None:
                chip(d, x + 18, y + 142, ch, 17)
            text(d, (x + cw - 18, y + 160), day_label(s["date"]), F("B", 14), DIM, "rm")
        # WTI and Brent, last 90 days
        box = (70, 390, PWX - 260, PHX - 100)
        d.rounded_rectangle((34, 330, PWX - 34, PHX - 62), 16, fill=(255, 255, 255, 6))
        text(d, (54, 356), "CRUDE OIL · LAST 90 DAYS ($ PER BARREL)", F("B", 18), OIL, "lm")
        series = [(key, c) for key, c in (("brent", OIL), ("wti", (255, 210, 120))) if m.s(key)]
        allv = []
        data = {}
        for key, _ in series:
            o = m.s(key)["obs"]
            cut = (dt.date.fromisoformat(o[-1][0]) - dt.timedelta(days=90)).isoformat()
            data[key] = [v for d0, v in o if d0 >= cut]
            allv += data[key]
        if allv:
            lo, hi = min(allv), max(allv)
            pad = (hi - lo) * 0.1 + 0.5
            lo, hi = lo - pad, hi + pad
            x0, y0, x1, y1 = box
            for key, col in series:
                vals = data[key]
                n = len(vals)
                if n < 2:
                    continue
                upto = max(2, int(n * ease((st - 0.4) / 2.0)))
                pts = [(x0 + j / (n - 1) * (x1 - x0), y1 - (vals[j] - lo) / (hi - lo) * (y1 - y0)) for j in range(upto)]
                d.line(pts, fill=col + (70,), width=10, joint="curve")
                d.line(pts, fill=col, width=4, joint="curve")
                if upto >= n:
                    ex, ey = pts[-1]
                    d.rounded_rectangle((x1 + 16, ey - 20, PWX - 50, ey + 20), 9, fill=col)
                    text(d, (x1 + 28, ey), f"{m.s(key)['label'].split()[0].upper()} ${vals[-1]:,.2f}", F("K", 18),
                         (20, 10, 5), "lm", True)
        text(d, (34, PHX - 40), "Source: U.S. Energy Information Administration via FRED, Federal Reserve Bank of St. Louis",
             F("M", 15), DIM, "lm")

    # ----- commodities -----
    def _s_commod(self, pane, d, st, t, k):
        m = self.macro
        rows = []
        for key, s in m.series.items():
            if s["kind"] != "commod":
                continue
            old = at_date(s["obs"], 365)
            if old:
                rows.append((s["label"], s["latest"], s["unit"], (s["latest"] / old - 1) * 100, s["date"]))
        rows.sort(key=lambda r: -r[3])
        n = len(rows)
        y0, rh = 124, min(54, (PHX - 190) / max(1, n))
        cx = 640
        mx = max([abs(r[3]) for r in rows] + [10])
        sc = (PWX - 300 - cx) / mx
        d.line((cx, y0 - 10, cx, y0 + n * rh), fill=(255, 255, 255, 50), width=2)
        for i, (lab, v, unit, ch, day) in enumerate(rows):
            y = y0 + i * rh
            q = ease((st - 0.2 - i * 0.06) / 0.7)
            col = UP if ch >= 0 else DOWN
            text(d, (34, y + rh / 2), lab.upper(), F("A", 28), TEXT, "lm")
            val = f"{v:,.0f} {unit}" if v >= 100 else f"{v:,.2f} {unit}"
            text(d, (cx - 24, y + rh / 2), val, F("B", 19), MUTED, "rm", True)
            L = abs(ch) * sc * q
            if ch >= 0:
                d.rounded_rectangle((cx, y + 8, cx + max(4, L), y + rh - 8), 6, fill=col)
                text(d, (cx + L + 12, y + rh / 2), pct(ch), F("K", 20), col, "lm", True)
            else:
                L = min(L, cx - 60)
                d.rounded_rectangle((cx, y + 8, cx + max(4, L), y + rh - 8), 6, fill=col)
                text(d, (cx + L + 12, y + rh / 2), pct(ch), F("K", 20), col, "lm", True)
        if rows:
            text(d, (PWX - 34, 92), "LATEST MONTH: " + month_label(rows[0][4]), F("B", 18), GOLD, "rm")
        text(d, (34, PHX - 40), "Primary commodity prices, International Monetary Fund, via FRED · monthly averages, "
             "bars = change vs a year earlier", F("M", 16), DIM, "lm")

    # ----- rates & bonds -----
    def _s_rates(self, pane, d, st, t, k):
        m = self.macro
        tenors = [(key, lab, yrs) for key, lab, yrs in (("us3m", "3M", 0.25), ("us2y", "2Y", 2), ("us5y", "5Y", 5),
                                                         ("us10y", "10Y", 10), ("us30y", "30Y", 30)) if m.s(key)]
        x0, y0, x1, y1 = 90, 200, 820, PHX - 110
        curves = [("NOW", 0, CYAN, 5), ("1 MONTH AGO", 30, (150, 160, 200), 3), ("1 YEAR AGO", 365, VIOLET, 3)]
        vals = {c[0]: [m.s(key)["latest"] if c[1] == 0 else at_date(m.s(key)["obs"], c[1]) for key, _, _ in tenors]
                for c in curves}
        allv = [v for vs in vals.values() for v in vs if v is not None]
        if allv and len(tenors) >= 3:
            lo, hi = math.floor(min(allv) - 0.3), math.ceil(max(allv) + 0.3)
            X = lambda i: x0 + i / (len(tenors) - 1) * (x1 - x0)
            Y = lambda v: y1 - (v - lo) / (hi - lo) * (y1 - y0)
            g = lo
            while g <= hi:
                d.line((x0, Y(g), x1, Y(g)), fill=(255, 255, 255, 14))
                text(d, (x0 - 14, Y(g)), f"{g:.0f}%", F("M", 16), DIM, "rm")
                g += 1 if hi - lo <= 6 else 2
            for i, (_, lab, _) in enumerate(tenors):
                text(d, (X(i), y1 + 26), lab, F("B", 19), MUTED, "mm")
            for j, (name, _, col, wd) in enumerate(reversed(curves)):
                vs = vals[name]
                pts = [(X(i), Y(v)) for i, v in enumerate(vs) if v is not None]
                if len(pts) < 2:
                    continue
                q = ease((st - 0.3 - j * 0.4) / 1.0)
                upto = max(2, int(len(pts) * q + 0.999)) if q > 0 else 0
                if upto:
                    d.line(pts[:upto], fill=col, width=wd, joint="curve")
                    for px_, py_ in pts[:upto]:
                        d.ellipse((px_ - wd - 2, py_ - wd - 2, px_ + wd + 2, py_ + wd + 2), fill=col)
            for i, v in enumerate(vals["NOW"]):
                if v is not None and st > 1.4:
                    text(d, (X(i), Y(v) - 22), f"{v:.2f}%", F("K", 18), CYAN, "mm", True)
            for i, (name, _, col, _) in enumerate(curves):
                d.rounded_rectangle((x0 + i * 230, 130, x0 + i * 230 + 26, 140), 4, fill=col)
                text(d, (x0 + i * 230 + 36, 135), name, F("B", 16), col, "lm")
            text(d, (x0, 172), "U.S. TREASURY YIELD CURVE", F("A", 26), TEXT, "lm")
        # spread + central banks
        rx = 880
        s2, s10 = m.s("us2y"), m.s("us10y")
        cards = []
        if m.s("fed_hi") and m.s("fed_lo"):
            cards.append(("U.S. FEDERAL RESERVE", f"{m.s('fed_lo')['latest']:.2f}–{m.s('fed_hi')['latest']:.2f}%",
                          "target range", m.s("fed_hi")["date"], (90, 150, 255)))
        if m.s("ecb"):
            cards.append(("EUROPEAN CENTRAL BANK", f"{m.s('ecb')['latest']:.2f}%", "deposit rate", m.s("ecb")["date"],
                          (80, 110, 230)))
        if m.boe:
            cards.append(("BANK OF ENGLAND", f"{m.boe[0]:.2f}%", "Bank Rate", m.boe[1], (220, 60, 80)))
        if s2 and s10:
            sp = s10["latest"] - s2["latest"]
            cards.append(("10Y MINUS 2Y SPREAD", f"{sp:+.2f}", "percentage points · " + ("normal curve" if sp >= 0 else "inverted"),
                          s10["date"], UP if sp >= 0 else DOWN))
        ch = (PHX - 170) / max(1, len(cards)) - 12
        for i, (lab, val, sub, day, col) in enumerate(cards):
            q = back((st - 0.3 - i * 0.15) / 0.5)
            x = rx + 40 * (1 - min(1, q))
            y = 112 + i * (ch + 12)
            d.rounded_rectangle((x, y, PWX - 34, y + ch), 16, fill=col + (26,), outline=col + (180,), width=2)
            d.rectangle((x, y + 14, x + 6, y + ch - 14), fill=col)
            text(d, (x + 24, y + 30), lab, F("B", 17), col, "lm")
            text(d, (x + 24, y + ch / 2 + 12), val, F("K", 46), TEXT, "lm", True)
            text(d, (PWX - 54, y + ch - 24), sub + " · " + (day_label(day) if "-" in str(day) else str(day)),
                 F("M", 14), MUTED, "rm")
        text(d, (34, PHX - 40), "Treasury yields + Fed range: FRED · ECB deposit rate: ECB Data Portal · Bank Rate: Bank of England",
             F("M", 16), DIM, "lm")

    # ----- U.S. economy -----
    def _s_economy(self, pane, d, st, t, k):
        m = self.macro
        tiles = []
        cpi, cday = m.yoy("cpi")
        if cpi is not None:
            tiles.append(("INFLATION (CPI)", f"{cpi:.1f}%", "year on year", cday, _yoy_hist(m, "cpi"), "lower"))
        core, kday = m.yoy("core")
        if core is not None:
            tiles.append(("CORE INFLATION", f"{core:.1f}%", "excl. food & energy, y/y", kday, _yoy_hist(m, "core"), "lower"))
        u = m.s("unrate")
        if u:
            tiles.append(("UNEMPLOYMENT", f"{u['latest']:.1f}%", "of the labour force", u["date"],
                          [v for _, v in u["obs"][-13:]], "lower"))
        p = m.s("payems")
        if p and len(p["obs"]) > 13:
            diffs = [p["obs"][i][1] - p["obs"][i - 1][1] for i in range(len(p["obs"]) - 12, len(p["obs"]))]
            tiles.append(("JOBS ADDED", f"{diffs[-1]:+,.0f}k", "non-farm payrolls, month", p["date"], diffs, "bars"))
        g = m.s("gdp")
        if g:
            tiles.append(("GDP GROWTH", f"{g['latest']:+.1f}%", "quarter, annualised", g["date"],
                          [v for _, v in g["obs"][-8:]], "bars"))
        r = m.s("retail")
        if r and len(r["obs"]) > 13:
            mom = [(r["obs"][i][1] / r["obs"][i - 1][1] - 1) * 100 for i in range(len(r["obs"]) - 12, len(r["obs"]))]
            tiles.append(("RETAIL SALES", f"{mom[-1]:+.1f}%", "month on month", r["date"], mom, "bars"))
        cols = 3
        cw = (PWX - 68 - 2 * 18) / cols
        ch = (PHX - 120 - 112 - 18) / 2
        for i, (lab, val, sub, day, hist, kind) in enumerate(tiles[:6]):
            rr, cc = divmod(i, cols)
            q = back((st - 0.1 - i * 0.1) / 0.5)
            x = 34 + cc * (cw + 18)
            y = 112 + rr * (ch + 18) + 30 * (1 - min(1, q))
            d.rounded_rectangle((x, y, x + cw, y + ch), 16, fill=(255, 255, 255, 10), outline=(90, 110, 180, 120), width=2)
            text(d, (x + 22, y + 32), lab, F("B", 19), CYAN, "lm")
            text(d, (x + 22, y + 96), val, F("K", 60), TEXT, "lm", True)
            text(d, (x + 22, y + 140), sub, F("M", 16), MUTED, "lm")
            text(d, (x + cw - 20, y + 32), month_label(day), F("B", 15), DIM, "rm")
            hb = (x + 22, y + 168, x + cw - 22, y + ch - 18)
            hist = [h for h in hist if h is not None]
            if kind == "bars" and hist:
                mx = max(abs(h) for h in hist) or 1
                bw = (hb[2] - hb[0]) / len(hist)
                mid = (hb[1] + hb[3]) / 2
                for j, h in enumerate(hist):
                    hh = (h / mx) * (hb[3] - hb[1]) / 2 * ease((st - 0.5 - j * 0.03) / 0.6)
                    col = UP if h >= 0 else DOWN
                    d.rectangle((hb[0] + j * bw + 3, min(mid, mid - hh), hb[0] + (j + 1) * bw - 3, max(mid, mid - hh)),
                                fill=col + (210 if j == len(hist) - 1 else 120,))
            elif hist:
                spark(d, hist, hb, CYAN, 3, (st - 0.4) / 1.2)
        text(d, (34, PHX - 40), "Sources: U.S. Bureau of Labor Statistics, Bureau of Economic Analysis, Census Bureau, via FRED",
             F("M", 16), DIM, "lm")

    # ----- world economy -----
    def _s_world(self, pane, d, st, t, k):
        m = self.macro
        rows = sorted(m.world, key=lambda r: -r.get("gdp", 0))[:12]
        y0 = 150
        rh = (PHX - 110 - y0) / max(1, len(rows))
        gx, ix = 560, 1010
        text(d, (gx, 120), "GDP GROWTH", F("B", 18), UP, "mm")
        text(d, (ix, 120), "INFLATION", F("B", 18), GOLD, "mm")
        mg = max([abs(r.get("gdp", 0)) for r in rows] + [4])
        mi = max([abs(r.get("infl", 0)) for r in rows] + [5])
        for i, r in enumerate(rows):
            y = y0 + i * rh
            q = ease((st - 0.2 - i * 0.07) / 0.7)
            if i % 2 == 0:
                d.rectangle((34, y, PWX - 34, y + rh), fill=(255, 255, 255, 6))
            text(d, (54, y + rh / 2), r["name"].upper(), F("A", 26), TEXT, "lm")
            for cx, key, mx, base in ((gx, "gdp", mg, UP), (ix, "infl", mi, GOLD)):
                v = r.get(key)
                if v is None:
                    continue
                L = abs(v) / mx * 180 * q
                col = (DOWN if v < 0 else base)
                if v >= 0:
                    d.rounded_rectangle((cx, y + 9, cx + max(3, L), y + rh - 9), 5, fill=col)
                else:
                    d.rounded_rectangle((cx - max(3, L), y + 9, cx, y + rh - 9), 5, fill=col)
                text(d, (cx - 14 if v >= 0 else cx - L - 12, y + rh / 2), f"{v:+.1f}%", F("K", 18), col, "rm", True)
                text(d, (cx + max(3, L) + 10 if v >= 0 else cx + 10, y + rh / 2), str(r.get(key + "_year", "")),
                     F("M", 13), DIM, "lm")
        for cx in (gx, ix):
            d.line((cx, y0 - 6, cx, y0 + len(rows) * rh), fill=(255, 255, 255, 50), width=2)
        text(d, (34, PHX - 40), "Source: World Bank, World Development Indicators (CC BY 4.0) · latest full year available",
             F("M", 16), DIM, "lm")

    # ----- calendar -----
    def _s_calendar(self, pane, d, st, t, k):
        m = self.macro
        today = dt.date.today()
        rows = [c for c in m.calendar if c["date"] >= today.isoformat()][:10]
        y0, rh = 124, min(62, (PHX - 180) / max(1, len(rows)))
        for i, c in enumerate(rows):
            q = back((st - 0.1 - i * 0.08) / 0.5)
            y = y0 + i * rh
            x = 34 + 60 * (1 - min(1, q))
            dd = dt.date.fromisoformat(c["date"])
            days = (dd - today).days
            when = "TODAY" if days == 0 else "TOMORROW" if days == 1 else f"IN {days} DAYS"
            col = DOWN if days == 0 else GOLD if days <= 2 else CYAN
            d.rounded_rectangle((x, y + 4, PWX - 34, y + rh - 4), 12, fill=col + (22 if days > 2 else 40,))
            d.rounded_rectangle((x, y + 4, x + 160, y + rh - 4), 12, fill=col)
            text(d, (x + 80, y + rh / 2), dd.strftime("%a %d %b").upper(), F("A", 24), (8, 10, 20), "mm")
            text(d, (x + 186, y + rh / 2), c["name"], fit(c["name"], "B", 28, 780), TEXT, "lm")
            if days == 0:
                a = int(140 + 115 * math.sin(t * 6))
                d.ellipse((PWX - 260, y + rh / 2 - 7, PWX - 246, y + rh / 2 + 7), fill=DOWN + (a,))
            text(d, (PWX - 60, y + rh / 2), when, F("K", 22), col, "rm")
        text(d, (34, PHX - 40), "Release dates from FRED (Federal Reserve Bank of St. Louis) · times not shown · dates can change",
             F("M", 16), DIM, "lm")

    # ---------- rail: world prices ----------
    def world_rows(self):
        """[(label, sub, value string, change %, colour)] for the side rail and ticker."""
        m = self.macro
        out = []
        if not m:
            return out
        fx = [(p, m.fx.get(p)) for p in ("EUR/USD", "GBP/USD", "USD/JPY", "USD/CHF", "AUD/USD", "USD/CAD", "USD/CNY",
                                          "USD/INR", "EUR/GBP", "USD/MXN") if m.fx.get(p)]
        if m.silver:
            so = m.silver.get("open")
            sv = m.silver["price"]
            out.append(("SILVER", "per oz", f"${sv:,.2f}", (sv / so - 1) * 100 if so else None, SILVER))
        for key, lab in (("wti", "WTI OIL"), ("brent", "BRENT")):
            s = m.s(key)
            if s:
                out.append((lab, "daily close", f"${s['latest']:,.2f}", (s["latest"] / s["prev"] - 1) * 100, OIL))
        s = m.s("us10y")
        if s:
            out.append(("US 10Y", "Treasury yield", f"{s['latest']:.2f}%", None, VIOLET))
        room = max(6, 10 - len(out))           # FX fills the rail up to 10 rows
        return [(p, "FX reference", fx_fmt(v["rate"]), v["ch"], CYAN) for p, v in fx[:room]] + out


def _unit(u):
    return {"$/bbl": "per barrel", "$/MMBtu": "per million BTU", "$/gal": "per gallon"}.get(u, u)


def _yoy_hist(m, key):
    o = m.s(key)["obs"]
    return [(o[i][1] / o[i - 12][1] - 1) * 100 for i in range(max(12, len(o) - 12), len(o))]


def _dur(secs):
    secs = int(max(0, secs))
    h, mnt = secs // 3600, (secs % 3600) // 60
    if h >= 24:
        return f"{h // 24}d {h % 24}h"
    return f"{h}h {mnt:02d}m" if h else f"{mnt} min"


PWX, PHX = 1352, 792       # panel size (same as markets.screen PW, PH)
