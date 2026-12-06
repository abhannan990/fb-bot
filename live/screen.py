"""Draws the 1920x1080 live screen from the match view, plus the SIX / FOUR / WICKET / milestone pop-ups."""
import math
import os
import random
import re

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

from bot import players as PL
from live import logos as LG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
W, H = 1920, 1080
BG = (5, 20, 14); CARD = (4, 16, 11); PANEL = (10, 38, 26); PANEL2 = (14, 52, 36); GREEN = (1, 140, 72)
LIME = (170, 255, 90); WHITE = (255, 255, 255); MUTED = (150, 180, 165); RED = (235, 64, 64)
GOLD = (255, 196, 60); BLUE = (40, 90, 200); EDGE = (40, 110, 75); BLUE_L = (90, 170, 255)
ACCENT = {"six": GOLD, "four": LIME, "wicket": RED, "fifty": GOLD, "hundred": GOLD}
COUNTRIES = ["pakistan", "india", "sri lanka", "australia", "england", "south africa", "new zealand",
             "bangladesh", "afghanistan", "west indies"]

_fonts = {}


def font(name, size):
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fonts[k]


A = lambda s: font("Anton-Regular.ttf", s)
IB = lambda s: font("Inter-Bold.otf", s)
IK = lambda s: font("Inter-Black.otf", s)
IM = lambda s: font("Inter-Medium.otf", s)


def country(team):
    t = (team or "").lower()
    return next((c for c in COUNTRIES if t.startswith(c)), None)


def short(team, n=14):
    return team if len(team) <= n else (team.split()[0] if len(team.split()[0]) <= n else team[:n])


def _background():
    img = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(img)
    g.ellipse((300, -500, 1620, 500), fill=(18, 90, 55))
    g.ellipse((-400, 500, 700, 1400), fill=(10, 50, 32))
    g.ellipse((1300, 450, 2400, 1400), fill=(10, 50, 32))
    img = img.filter(ImageFilter.GaussianBlur(160))
    bk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    b = ImageDraw.Draw(bk)
    rnd = random.Random(4)
    for _ in range(40):
        x, y, r = rnd.randint(0, W), rnd.randint(0, 200), rnd.randint(4, 14)
        b.ellipse((x - r, y - r, x + r, y + r), fill=(220, 255, 230, rnd.randint(25, 60)))
    bk = bk.filter(ImageFilter.GaussianBlur(3))
    img.paste(bk, (0, 0), bk)
    return img


class Screen:
    def __init__(self, brand="ALFHA", sub="CRICKET", fetch_photos=True):
        self.brand, self.sub, self.fetch = brand, sub, fetch_photos
        self.team_logo, self.league_logo, self.league = {}, None, ""
        self.bg = _background()
        self._photo_cache = {}

    def set_match(self, info):
        """Load the team and tournament logos once, before the stream starts."""
        for t in info.get("teams", []):
            im = LG.get(t.get("logo"), t["name"])
            if im is not None:
                self.team_logo[t["name"]] = im
        self.league = info.get("league", "")
        self.league_logo = LG.get(info.get("league_logo"), self.league)
        if self.league_logo is None:  # no logo anywhere: our own badge with the short name (e.g. ILT20)
            self.league_logo = self.league_badge(self.league)

    def refresh_logos(self, info):
        """Pick up logos saved to assets/logos while the stream runs (by the background search)."""
        for t in info.get("teams", []):
            if t["name"] not in self.team_logo and os.path.exists(os.path.join(LG.OWN, LG._slug(t["name"]) + ".png")):
                LG._mem.pop(os.path.join(LG.OWN, LG._slug(t["name"]) + ".png"), None)
                im = LG._get(None, t["name"])
                if im is not None:
                    self.team_logo[t["name"]] = im

    @staticmethod
    def league_badge(league):
        m = re.search(r"\(([^)]+)\)", league or "")
        words = [w for w in re.sub(r"\b(19|20)\d\d(/\d+)?\b", "", league or "").split() if w[0].isalnum()]
        ab = m.group(1) if m else "".join(w if any(c.isdigit() for c in w) else w[0].upper() for w in words)[:6]
        if not ab:
            return None
        im = Image.new("RGBA", (300, 300), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((6, 6, 294, 294), fill=(20, 24, 60, 255), outline=GOLD + (255,), width=12)
        f = A(140)
        while d.textlength(ab, font=f) > 230 and f.size > 40:
            f = A(f.size - 6)
        d.text((150 - d.textlength(ab, font=f) / 2, 150 - f.size * 0.62), ab, font=f, fill=GOLD + (255,))
        return im

    def league_box(self, x0, y0, x1, y1):
        """Tournament logo + name, right side of the top bar."""
        d = self.d
        x = x0
        if self.league_logo is not None:
            lg = self.league_logo.copy()
            lg.thumbnail((y1 - y0, y1 - y0))
            self.img.paste(lg, (x, y0 + (y1 - y0 - lg.height) // 2), lg)
            x += lg.width + 14
        if self.league:
            words, l1, l2 = self.league.split(), "", ""
            for wd in words:  # two lines at most
                if not l2 and self.tw((l1 + " " + wd).strip(), IK(22)) <= x1 - x:
                    l1 = (l1 + " " + wd).strip()
                else:
                    l2 = (l2 + " " + wd).strip()
            mid = (y0 + y1) // 2
            if l2:
                d.text((x, mid - 28), l1, font=IK(24), fill=GOLD)
                d.text((x, mid + 2), l2, font=self.fit(l2, IB, 22, x1 - x), fill=WHITE)
            else:
                d.text((x, mid - 16), l1, font=IK(26), fill=GOLD)

    # ---------- helpers ----------
    def _start(self):
        self.img = self.bg.copy()
        self.d = ImageDraw.Draw(self.img)

    def rr(self, box, r, fill, outline=None, w=0):
        self.d.rounded_rectangle(box, radius=r, fill=fill, outline=outline, width=w)

    def tw(self, t, fn):
        return self.d.textlength(t, font=fn)

    def ct(self, cx, y, t, fn, fill):
        self.d.text((cx - self.tw(t, fn) / 2, y), t, font=fn, fill=fill)

    def rt(self, rx, y, t, fn, fill):
        self.d.text((rx - self.tw(t, fn), y), t, font=fn, fill=fill)

    def fit(self, t, fn_maker, size, maxw):
        while size > 12 and self.tw(t, fn_maker(size)) > maxw:
            size -= 2
        return fn_maker(size)

    def card(self, x0, y0, x1, y1, title=None, right=None):
        self.rr((x0, y0, x1, y1), 22, CARD, outline=EDGE, w=2)
        if title:
            self.d.text((x0 + 22, y0 + 16), title, font=IK(19), fill=LIME)
        if right:
            self.rt(x1 - 22, y0 + 16, right, IB(18), MUTED)

    def player_img(self, name, team, w, h):
        k = (name, w, h)
        if k in self._photo_cache:
            return self._photo_cache[k]
        src, real = PL.photo_or_card(name, country(team) and country(team).title(), fetch=self.fetch)
        out = ImageOps.fit(src, (w, h), centering=(0.5, 0.3))
        if real:  # keep trying for a real photo until the background search has found one
            self._photo_cache[k] = out
        return out

    def photo(self, x, y, w, h, name, team, ring, img=None):
        img = img or self.img
        t = self.player_img(name, team, w, h)
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=16, fill=255)
        img.paste(t, (int(x), int(y)), m)
        ImageDraw.Draw(img).rounded_rectangle((x, y, x + w, y + h), radius=16, outline=ring, width=4)

    def badge(self, x, y, team, col, r=46):
        lg = self.team_logo.get(team)
        if lg is not None:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=(245, 248, 246), outline=WHITE, width=4)
            im = lg.copy()
            im.thumbnail((int(r * 1.5), int(r * 1.5)))
            self.img.paste(im, (x - im.width // 2, y - im.height // 2), im)
            return
        fl = PL.flag(country(team)) if country(team) else None
        if fl:
            fl = ImageOps.fit(fl, (2 * r, 2 * r), centering=(0.3 if country(team) == "pakistan" else 0.5, 0.5))
            m = Image.new("L", (2 * r, 2 * r), 0)
            ImageDraw.Draw(m).ellipse((0, 0, 2 * r - 1, 2 * r - 1), fill=255)
            self.img.paste(fl, (x - r, y - r), m)
            self.d.ellipse((x - r, y - r, x + r, y + r), outline=WHITE, width=4)
        else:
            self.d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=WHITE, width=4)
            ab = "".join(w[0] for w in team.split()[:3]).upper() or "?"
            self.ct(x, y - int(r * 0.57), ab, A(int(r * 0.83)), WHITE)

    # ---------- before the first ball ----------
    def prematch(self, info, start_text=""):
        """'Starting soon' screen. The countdown itself is drawn on every frame by the stream."""
        self._start()
        d = self.d
        self.rr((30, 24, W - 30, 96), 20, CARD)
        d.text((56, 30), self.brand, font=A(48), fill=WHITE)
        d.text((56 + self.tw(self.brand, A(48)) + 16, 52), self.sub, font=IB(20), fill=LIME)
        self.rr((330, 42, 422, 78), 10, RED)
        d.text((364, 47), "LIVE", font=IK(22), fill=WHITE)
        teams = [t["name"] for t in info.get("teams", [])] or ["", ""]
        a, b = (teams + [""])[:2]
        self.card(160, 150, W - 160, 880)
        self.ct(W / 2, 190, "STARTING SOON", IK(40), LIME)
        if self.league_logo is not None:  # big tournament logo between the two teams
            lg = self.league_logo.copy()
            lg.thumbnail((190, 190))
            self.img.paste(lg, (W // 2 - lg.width // 2, 470 - lg.height // 2), lg)
        if self.league:
            self.ct(W / 2, 360, self.league.upper(), self.fit(self.league.upper(), IK, 28, 700), GOLD)
        self.ct(W / 2, 580 if self.league_logo is not None else 450, "VS", A(80 if self.league_logo is not None else 110), GOLD)
        if start_text:
            self.ct(W / 2, 684, start_text, IB(26), MUTED)
        desc = (info.get("description") or "").split(" at ")[0]
        self.ct(W / 2, 842, desc, self.fit(desc, IM, 22, 1400), MUTED)
        # same commentary strip + ticker frames as the main screen
        self.rr((30, 926, W - 30, 1012), 22, CARD, outline=LIME, w=3)
        w = self.tw("LIVE COMMENTARY", IK(20)) + 56
        self.rr((52, 938, 52 + w, 972), 17, LIME)
        d.ellipse((62, 946, 80, 964), fill=WHITE)
        d.text((90, 943), "LIVE COMMENTARY", font=IK(20), fill=BG)
        self.rr((30, 1024, W - 30, 1070), 14, CARD)
        self.rr((30, 1024, 260, 1070), 14, GREEN)
        d.text((50, 1034), "MATCH FACTS", font=IK(22), fill=WHITE)
        return self.img

    # ---------- the main screen ----------
    def base(self, v, watching=None):
        self._start()
        d = self.d
        # top bar
        self.rr((30, 24, W - 30, 96), 20, CARD)
        d.text((56, 30), self.brand, font=A(48), fill=WHITE)
        d.text((56 + self.tw(self.brand, A(48)) + 16, 52), self.sub, font=IB(20), fill=LIME)
        self.rr((330, 42, 422, 78), 10, RED)
        d.text((364, 47), "LIVE", font=IK(22), fill=WHITE)
        title = v["title"] + (f"  ·  {v['format']}" if v.get("format") else "")
        self.ct(W / 2 - 40, 42, title, self.fit(title, IB, 28, 820), WHITE)
        self.league_box(W - 500, 16, W - 50, 104)

        # at the crease
        x0, y0, x1, y1 = 30, 112, 640, 520
        self.card(x0, y0, x1, y1, "AT THE CREASE")
        for i, bt in enumerate(v["crease"][:2]):
            y = y0 + 50 + 160 * i
            strike = bt.get("striker")
            ring = LIME if strike else (60, 110, 85)
            self.rr((x0 + 16, y, x1 - 16, y + 150), 18, PANEL if strike else (8, 28, 19))
            self.photo(x0 + 30, y + 12, 112, 126, bt["name"], v["bat_team"], ring)
            d.text((x0 + 166, y + 22), bt["name"], font=self.fit(bt["name"], IB, 34, 280), fill=WHITE)
            if strike:
                w = self.tw("ON STRIKE", IK(16)) + 44
                self.rr((x0 + 166, y + 70, x0 + 166 + w, y + 100), 15, LIME)
                d.polygon([(x0 + 180, y + 93), (x0 + 192, y + 77), (x0 + 197, y + 80), (x0 + 185, y + 96)], fill=BG)
                d.text((x0 + 204, y + 75), "ON STRIKE", font=IK(16), fill=BG)
            else:
                d.text((x0 + 166, y + 74), "Non-striker", font=IM(20), fill=MUTED)
            sr = bt["runs"] * 100 / bt["balls"] if bt["balls"] else 0
            d.text((x0 + 166, y + 110), f"4s {bt['fours']}   6s {bt['sixes']}   SR {sr:.1f}", font=IM(20), fill=MUTED)
            self.rt(x1 - 36, y + 14, str(bt["runs"]), A(84), LIME if strike else WHITE)
            self.rt(x1 - 36, y + 112, f"{bt['balls']} balls", IB(20), MUTED)
        # milestone
        my = y0 + 374
        mile = None
        for bt in sorted(v["crease"], key=lambda b: -b["runs"]):
            nxt = 50 if bt["runs"] < 50 else 100 if bt["runs"] < 100 else 150 if bt["runs"] < 150 else 200
            if nxt - bt["runs"] <= 25:
                mile = (f"{bt['name'].split()[-1]} needs {nxt - bt['runs']} more for {nxt}", (bt["runs"] % 50) / 50)
                break
        if not mile and v["crease"]:
            bt = max(v["crease"], key=lambda b: b["runs"])
            nxt = (bt["runs"] // 50 + 1) * 50
            mile = (f"{bt['name'].split()[-1]} is {nxt - bt['runs']} away from {nxt}", (bt["runs"] % 50) / 50)
        if mile:
            d.text((x0 + 22, my), "MILESTONE", font=IK(16), fill=GOLD)
            d.text((x0 + 140, my - 2), mile[0], font=IB(18), fill=WHITE)
            self.rr((x0 + 22, my + 26, x1 - 22, my + 34), 4, PANEL2)
            self.rr((x0 + 22, my + 26, x0 + 22 + (x1 - x0 - 44) * max(0.02, mile[1]), my + 34), 4, GOLD)

        # score
        x0, y0, x1, y1 = 660, 112, 1260, 452
        self.card(x0, y0, x1, y1)
        cx = (x0 + x1) / 2
        self.badge(x0 + 92, y0 + 104, v["bat_team"], GREEN, r=70)
        self.badge(x1 - 92, y0 + 104, v["bowl_team"], BLUE, r=70)
        self.ct(x0 + 92, y0 + 180, short(v["bat_team"]).upper(), IB(18), WHITE)
        self.ct(x1 - 92, y0 + 180, short(v["bowl_team"]).upper(), IB(18), WHITE)
        if v.get("other_score"):  # e.g. "239/4 (40/40 ov)" -> "239/4 · 40 ov", on its own line
            m = re.match(r"\s*([\d/]+)\s*(?:\(([\d.]+)(?:/[\d.]+)?\s*ov)?", v["other_score"])
            os_ = (m.group(1) + (f" · {m.group(2)} ov" if m.group(2) else "")) if m and m.group(1) else v["other_score"][:14]
            self.ct(x1 - 92, y0 + 202, os_, IB(16), MUTED)
        self.ct(cx, y0 + 18, f"{short(v['bat_team'], 22).upper()} BATTING", IB(20), MUTED)
        self.ct(cx, y0 + 44, v["score"], A(108), WHITE)
        ov = f"{v['overs']} OVERS" + (f"  ·  TARGET {v['target']}" if v.get("target") else "")
        self.ct(cx, y0 + 190, ov, IB(22), LIME)
        chips = [("CURRENT RR", f"{v['crr']:.2f}", WHITE)]
        if v.get("rrr") is not None:
            chips.append(("REQUIRED RR", f"{v['rrr']:.2f}", LIME))
        if v.get("projected"):
            chips.append(("PROJECTED", str(v["projected"]), WHITE))
        if v.get("win") is not None:
            chips.append(("WIN CHANCE", f"{v['win']}%", GOLD))
        cw = (x1 - x0 - 44 - 14 * (len(chips) - 1)) / len(chips)
        for i, (k, val, c) in enumerate(chips):
            bx = x0 + 22 + i * (cw + 14)
            self.rr((bx, y0 + 224, bx + cw, y0 + 280), 14, PANEL)
            self.ct(bx + cw / 2, y0 + 226, val, A(30), c)
            self.ct(bx + cw / 2, y0 + 262, k, IB(13), MUTED)
        self.rr((x0 + 16, y0 + 290, x1 - 16, y0 + 324), 14, LIME)
        self.ct(cx, y0 + 292, v["need"], self.fit(v["need"], IK, 24, 540), BG)

        # partnership
        x0, y0, x1, y1 = 660, 466, 1260, 520
        self.rr((x0, y0, x1, y1), 18, CARD, outline=EDGE, w=2)
        pr, pb, parts = v["partnership"]
        d.text((x0 + 20, y0 + 15), "PARTNERSHIP", font=IK(18), fill=LIME)
        d.text((x0 + 160, y0 + 12), f"{pr} ({pb})", font=IB(22), fill=WHITE)
        bx0, bx1 = x0 + 290, x1 - 18
        tot = sum(r for _, r in parts) or 1
        if parts:
            pb_x = bx0 + (bx1 - bx0) * (parts[0][1] / tot if len(parts) > 1 else 1)
            self.rr((bx0, y0 + 13, max(bx0 + 20, pb_x), y0 + 41), 10, LIME)
            if len(parts) > 1:
                self.rr((min(bx1 - 20, pb_x + 3), y0 + 13, bx1, y0 + 41), 10, (90, 150, 120))
            d.text((bx0 + 12, y0 + 15), f"{parts[0][0].split()[-1]} {parts[0][1]}", font=IK(17), fill=BG)
            if len(parts) > 1:
                self.rt(bx1 - 12, y0 + 15, f"{parts[1][0].split()[-1]} {parts[1][1]}", IK(17), BG)

        # bowler
        x0, y0, x1, y1 = 1280, 112, 1890, 520
        self.card(x0, y0, x1, y1, "BOWLING NOW")
        bw = v.get("bowler") or {}
        if bw:
            self.photo(x0 + 24, y0 + 48, 104, 112, bw["name"], v["bowl_team"], BLUE)
            d.text((x0 + 144, y0 + 60), bw["name"], font=self.fit(bw["name"], IB, 32, 430), fill=WHITE)
            d.text((x0 + 144, y0 + 104), v["bowl_team"], font=self.fit(v["bowl_team"], IM, 20, 430), fill=MUTED)
            ovs = bw.get("overs", 0)
            econ = bw["runs"] / (int(ovs) + (ovs - int(ovs)) * 10 / 6) if ovs else 0
            for i, (k, val) in enumerate([("OVERS", f"{ovs:g}"), ("RUNS", bw["runs"]), ("WKTS", bw["wkts"]),
                                          ("ECON", f"{econ:.2f}"), ("DOTS", bw.get("dots", 0))]):
                bx = x0 + 22 + i * 114
                self.rr((bx, y0 + 170, bx + 104, y0 + 250), 12, PANEL)
                self.ct(bx + 52, y0 + 176, str(val), A(34), WHITE)
                self.ct(bx + 52, y0 + 224, k, IB(13), MUTED)
        hy = y0 + 268
        self.rr((x0 + 16, hy, x1 - 16, hy + 124), 16, (8, 28, 19))
        d.text((x0 + 34, hy + 12), "BOWLING FIGURES", font=IK(16), fill=GOLD)
        for i, b in enumerate(v["bowlers"][:3]):
            yy = hy + 40 + i * 26
            d.text((x0 + 34, yy), b["name"], font=IB(19), fill=WHITE)
            self.rt(x1 - 34, yy, f"{b['overs']:g}-{b['maidens']}-{b['runs']}-{b['wkts']}", IB(19), LIME if i == 0 else WHITE)

        # run worm
        x0, y0, x1, y1 = 30, 536, 640, 790
        self.card(x0, y0, x1, y1, "RUN WORM", "runs per over")
        px0, py0, px1, py1 = x0 + 50, y0 + 50, x1 - 24, y1 - 36
        worm = v["worm"]
        lim = (v["limit"] // 6) if v.get("limit") else max([len(w) for w in worm.values()] + [20])
        top = max([max(w) for w in worm.values() if w] + [v["runs"], 60])
        top = int(math.ceil(top / 50.0) * 50)
        for i in range(5):
            yy = py1 - (py1 - py0) * i / 4
            d.line((px0, yy, px1, yy), fill=(25, 60, 42), width=1)
            self.rt(px0 - 8, yy - 9, str(int(top * i / 4)), IM(14), MUTED)
        for k in range(0, lim + 1, max(1, lim // 5)):
            self.ct(px0 + (px1 - px0) * k / lim, py1 + 6, str(k), IM(14), MUTED)
        cols = {1: BLUE, 2: LIME, 3: GOLD, 4: RED}
        for n, w in sorted(worm.items()):
            pts = [(px0, py1)] + [(px0 + (px1 - px0) * (i + 1) / lim, py1 - (py1 - py0) * r / top) for i, r in enumerate(w[:lim])]
            if len(pts) > 1:
                d.line(pts, fill=cols.get(n, WHITE), width=5, joint="curve")
        lx = px0 + 10
        for n in sorted(worm):
            d.text((lx, py0 - 4), f"— Innings {n}", font=IB(16), fill=cols.get(n, WHITE))
            lx += 130

        # this over
        x0, y0, x1, y1 = 660, 536, 1260, 790
        n_this, this = v["this_over"]
        n_last, last = v["last_over"]
        self.card(x0, y0, x1, y1, "THIS OVER", f"Over {n_this}")

        def row(y, label, balls):
            d.text((x0 + 22, y + 18), label, font=IB(16), fill=MUTED)
            for i, t in enumerate(balls[:7]):
                x = x0 + 110 + i * 68
                col = {"4": (LIME, BG), "6": (GOLD, BG), "W": (RED, WHITE), "0": (PANEL, MUTED)}.get(t, (PANEL2, WHITE))
                d.ellipse((x, y, x + 56, y + 56), fill=col[0])
                self.ct(x + 28, y + (8 if len(t) == 1 else 14), t, A(34) if len(t) == 1 else IB(20), col[1])
            for i in range(len(balls), 6):
                x = x0 + 110 + i * 68
                d.ellipse((x, y, x + 56, y + 56), outline=(70, 110, 90), width=3)
        row(y0 + 56, f"Over {n_last}" if last else "", last)
        row(y0 + 130, f"Over {n_this}", this)
        runs_this = sum(int(re.sub(r"\D", "", s) or 0) + (1 if s in ("wd", "nb") else 0) for s in this)
        d.text((x0 + 22, y0 + 206), "Runs this over:", font=IB(18), fill=MUTED)
        d.text((x0 + 170, y0 + 206), str(runs_this), font=IB(18), fill=WHITE)

        # fall of wickets
        x0, y0, x1, y1 = 1280, 536, 1890, 790
        self.card(x0, y0, x1, y1, "FALL OF WICKETS")
        if not v["fow"]:
            d.text((x0 + 22, y0 + 70), "No wickets yet", font=IB(26), fill=MUTED)
        for i, (wk, runs, nm, sc) in enumerate(reversed(v["fow"])):
            yy = y0 + 58 + i * 46
            self.rr((x0 + 22, yy, x0 + 110, yy + 36), 10, RED if i == 0 else PANEL2)
            self.ct(x0 + 66, yy + 5, f"{wk}-{runs}", IB(20), WHITE)
            d.text((x0 + 128, yy + 4), nm, font=IB(22), fill=WHITE)
            self.rt(x1 - 22, yy + 4, sc, IB(22), MUTED)

        # bottom cards
        y0, y1 = 806, 912
        cw = (W - 60 - 3 * 16) / 4
        xs = [30 + i * (cw + 16) for i in range(4)]
        x = xs[0]
        self.card(x, y0, x + cw, y1, "WIN CHANCE" if v.get("win") is not None else "RUN RATE")
        if v.get("win") is not None:
            bx0, bx1 = x + 22, x + cw - 22
            self.rr((bx0, y0 + 50, bx1, y0 + 72), 11, (18, 40, 90))
            self.rr((bx0, y0 + 50, bx0 + (bx1 - bx0) * max(0.03, v["win"] / 100), y0 + 72), 11, GREEN)
            d.text((bx0, y0 + 78), f"{short(v['bat_team'], 10)} {v['win']}%", font=IB(18), fill=WHITE)
            self.rt(bx1, y0 + 78, f"{short(v['bowl_team'], 10)} {100 - v['win']}%", IB(18), MUTED)
        else:
            d.text((x + 22, y0 + 50), f"{v['crr']:.2f} an over", font=A(36), fill=WHITE)
        x = xs[1]
        self.card(x, y0, x + cw, y1, "TOP PERFORMERS")
        if v.get("top_bat"):
            t = v["top_bat"]
            d.text((x + 22, y0 + 46), f"{t['name']}  {t['runs']} ({t['balls']})", font=self.fit(t['name'], IB, 20, 300), fill=WHITE)
            self.rt(x + cw - 22, y0 + 46, "bat", IM(16), MUTED)
        if v.get("top_bowl"):
            t = v["top_bowl"]
            d.text((x + 22, y0 + 74), f"{t['name']}  {t['wkts']}/{t['runs']}", font=self.fit(t['name'], IB, 20, 300), fill=WHITE)
            self.rt(x + cw - 22, y0 + 74, "bowl", IM(16), MUTED)
        x = xs[2]
        self.card(x, y0, x + cw, y1, "FAN QUESTION", "comment below")
        q = self.question(v)
        d.text((x + 22, y0 + 46), q, font=self.fit(q, IB, 20, cw - 44), fill=WHITE)
        d.text((x + 22, y0 + 76), "Type YES or NO in the comments", font=IB(16), fill=LIME)
        x = xs[3]
        self.card(x, y0, x + cw, y1, "MATCH")
        d.text((x + 22, y0 + 46), v.get("venue", "")[:44], font=IB(18), fill=WHITE)
        desc = v.get("description", "").split(" at ")[0]
        d.text((x + 22, y0 + 74), desc[:46], font=IM(16), fill=MUTED)
        # commentary strip + ticker frames (text drawn each frame)
        self.rr((30, 926, W - 30, 1012), 22, CARD, outline=LIME, w=3)
        w = self.tw("LIVE COMMENTARY", IK(20)) + 56
        self.rr((52, 938, 52 + w, 972), 17, LIME)
        d.ellipse((62, 946, 80, 964), fill=WHITE)
        d.text((90, 943), "LIVE COMMENTARY", font=IK(20), fill=BG)
        self.rr((30, 1024, W - 30, 1070), 14, CARD)
        self.rr((30, 1024, 260, 1070), 14, GREEN)
        d.text((50, 1034), "MATCH FACTS", font=IK(22), fill=WHITE)
        return self.img

    @staticmethod
    def question(v):
        if v["crease"]:
            bt = max(v["crease"], key=lambda b: b["runs"])
            nxt = 50 if bt["runs"] < 50 else 100 if bt["runs"] < 100 else 150
            return f"Will {bt['name'].split()[-1]} reach {nxt}?"
        return f"Will {short(v['bat_team'], 16)} win?"

    # ---------- cards ----------
    def _card_frame(self, w, h, acc):
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=CARD + (245,))
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, outline=acc, width=6)
        return im, d

    def card_new_batter(self, name, team, v):
        acc = LIME
        im, d = self._card_frame(620, 300, acc)
        t = self.player_img(name, team, 170, 210)
        m = Image.new("L", (170, 210), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, 169, 209), radius=16, fill=255)
        im.paste(t, (26, 44), m)
        d.rounded_rectangle((26, 44, 196, 254), radius=16, outline=acc, width=4)
        d.text((224, 40), "NEW BATTER", font=IK(30), fill=acc)
        nf = A(64)
        while d.textlength(name.upper(), font=nf) > 370 and nf.size > 28:
            nf = A(nf.size - 4)
        d.text((224, 84), name.upper(), font=nf, fill=WHITE)
        d.text((224, 180), short(team, 26), font=IB(24), fill=MUTED)
        d.text((224, 216), f"{short(team, 12)} {v['score']} · {v['overs']} ov", font=IB(24), fill=WHITE)
        return im

    def card_over(self, over_no, balls, runs, v):
        acc = BLUE_L
        im, d = self._card_frame(620, 250, acc)
        d.text((30, 24), f"END OF OVER {over_no}", font=IK(30), fill=acc)
        d.text((30, 64), f"{runs} run{'s' if runs != 1 else ''} from the over", font=IB(24), fill=WHITE)
        x = 30
        for b in balls[:9]:
            col = {"4": LIME, "6": GOLD, "W": RED}.get(b, PANEL2)
            d.ellipse((x, 110, x + 56, 166), fill=col)
            f = IK(24 if len(b) <= 1 else 18)
            d.text((x + 28 - d.textlength(b, font=f) / 2, 124 if len(b) <= 1 else 127), b, font=f,
                   fill=BG if col in (LIME, GOLD) else WHITE)
            x += 64
        bw = v.get("bowler") or {}
        line = f"{v['score']} after {v['overs']} overs"
        if bw.get("name"):
            line += f"  ·  {bw['name'].split()[-1]} {bw.get('wkts', 0)}/{bw.get('runs', 0)}"
        d.text((30, 190), line, font=self.fit(line, IB, 24, 560), fill=MUTED)
        return im

    # ---------- pop-ups ----------
    def popup(self, kind, ev, v):
        acc = ACCENT.get(kind, LIME)
        w, h = 620, 350
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=CARD + (245,))
        rays = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        r = ImageDraw.Draw(rays)
        cx, cy = 420, 150
        for i in range(24):
            a0, a1 = math.radians(i * 15), math.radians(i * 15 + 6)
            r.polygon([(cx, cy), (cx + 900 * math.cos(a0), cy + 900 * math.sin(a0)),
                       (cx + 900 * math.cos(a1), cy + 900 * math.sin(a1))], fill=acc + (45,))
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), radius=26, fill=255)
        im.paste(rays, (0, 0), Image.composite(rays.getchannel("A"), Image.new("L", (w, h), 0), m))
        d = ImageDraw.Draw(im)
        f = ev.facts()
        who = f["bowler"] if kind == "wicket" else (ev.extra.get("player") or f["batter"])
        team = v["bowl_team"] if kind == "wicket" else v["bat_team"]
        t = self.player_img(who, team, 170, 210)
        tm = Image.new("L", (170, 210), 0)
        ImageDraw.Draw(tm).rounded_rectangle((0, 0, 169, 209), radius=16, fill=255)
        im.paste(t, (24, 24), tm)
        d.rounded_rectangle((24, 24, 194, 234), radius=16, outline=acc, width=5)
        nm = who.split()[-1].upper() if who else ""
        d.rounded_rectangle((18, 218, 200, 258), radius=10, fill=acc)
        nf = A(26)
        while d.textlength(nm, font=nf) > 170 and nf.size > 14:
            nf = A(nf.size - 2)
        d.text((109 - d.textlength(nm, font=nf) / 2, 219), nm, font=nf, fill=BG)
        word = {"six": "SIX!", "four": "FOUR!", "wicket": "WICKET!", "fifty": "FIFTY!", "hundred": "100!"}[kind]
        wf = A(150 if len(word) <= 5 else 118)
        d.text((222, 6 if len(word) <= 5 else 28), word, font=wf, fill=acc, stroke_width=4, stroke_fill=WHITE)
        if kind == "wicket":
            l1 = f"{ev.extra.get('player', f['batter'])}"
            how = ev.extra.get("how") or f["dismissal"]
            l2 = f"{how} · {v['bat_team'].split()[0]} {ev.extra.get('score', v['score'])}" if how else f"{v['bat_team'].split()[0]} {ev.extra.get('score', v['score'])}"
            chips = [f"Partnership {ev.extra.get('partnership', 0)} ends", f"Bowler: {f['bowler'].split()[-1]}"]
        elif kind in ("fifty", "hundred"):
            l1 = f"{ev.extra.get('player')} reaches {ev.extra.get('runs')}"
            l2 = f"{f['batter_score']} · {v['bat_team'].split()[0]} {v['score']}"
            chips = ["Raise the bat!", f"{v['overs']} overs"]
        else:
            l1 = f"{f['batter']} {f['batter_score']}"
            l2 = f"off {f['bowler']} · {v['bat_team'].split()[0]} {v['score']}"
            chips = [f"Over {f['over']}", f"Run rate {v['crr']:.2f}"]
        for text, y, fn in ((l1, 200, IK), (l2, 236, IB)):
            size = 26 if y == 200 else 22
            ff = fn(size)
            while d.textlength(text, font=ff) > 380 and ff.size > 14:
                ff = fn(ff.size - 2)
            d.text((224, y), text, font=ff, fill=WHITE if y == 200 else (215, 230, 220))
        x = 24
        for c in chips:
            cw = d.textlength(c, font=IB(20)) + 32
            d.rounded_rectangle((x, 284, x + cw, 324), radius=20, outline=acc, width=3, fill=(10, 30, 20))
            d.text((x + 16, 292), c, font=IB(20), fill=WHITE)
            x += cw + 12
        d.rounded_rectangle((0, 0, w - 1, h - 1), radius=26, outline=acc, width=6)
        return im
