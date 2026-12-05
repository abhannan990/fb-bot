"""TV-style live screen with motion.

Night stadium background, big batter and bowler cards in team colours, a rotating centre panel,
a TV score bar, a scrolling ticker, and animated SIX / FOUR / WICKET / FIFTY moments.
Everything that moves is drawn per frame from sprites made once per ball, so it stays real time.
"""
import math
import random
import re
import time

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageOps

from live.screen import A, IB, IK, IM, W, H, short

WHITE = (255, 255, 255); NAVY = (8, 12, 30); GOLD = (255, 196, 60); RED = (230, 50, 60)
BLUE = (40, 120, 255); LIME = (150, 240, 110); MUTED = (190, 200, 225)
POP = 4.6            # seconds a big moment stays (same as the stream's POP_SECONDS)
PANEL_EVERY = 9.0    # seconds each centre panel stays
SPOT_EVERY = 150.0   # a "player in focus" panel every few minutes when nothing else is happening
SPOT_FOR = 9.0
CARD_Y0, CARD_Y1 = 170, 730
SB_Y = 805           # score bar top
FLY = 0.6            # seconds the ball takes to fly into 'this over'
ASK_EVERY, ASK_FOR = 180.0, 8.0   # 'comment your prediction' pop-up
FALLBACK = [((0, 120, 60), (0, 55, 30)), ((40, 90, 200), (14, 32, 80))]


def ease(k):
    k = min(1.0, max(0.0, k))
    return 1 - (1 - k) ** 3


def back(k):
    k = min(1.0, max(0.0, k))
    c = 1.70158
    return 1 + (c + 1) * (k - 1) ** 3 + c * (k - 1) ** 2


def hexcol(h):
    h = (h or "").strip("#")
    if len(h) != 6:
        return None
    try:
        return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
    except ValueError:
        return None


def team_colours(hx, i):
    """(bright accent, dark panel) from ESPN's team colour, readable on a dark screen."""
    c = hexcol(hx)
    if not c or c in ((0, 0, 0), (255, 255, 255)):
        return FALLBACK[i % 2]
    lum = 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2]
    bright = c if lum > 90 else tuple(min(255, int(x + (150 - lum) * 1.1)) for x in c)
    dark = tuple(int(x * 0.3 + n * 0.7) for x, n in zip(c, (10, 16, 42))) if lum > 60 else tuple(int(x * 0.8) + 8 for x in c)
    return bright, dark


def text_on(col):
    return NAVY if 0.3 * col[0] + 0.59 * col[1] + 0.11 * col[2] > 150 else WHITE


def fit(d, text, maker, size, maxw, low=14):
    f = maker(size)
    while d.textlength(text, font=f) > maxw and size > low:
        size -= 2
        f = maker(size)
    return f


def stadium():
    img = Image.new("RGB", (W, H))
    d = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H
        d.line((0, y, W, y), fill=(int(6 + 20 * t), int(10 + 30 * t), int(35 + 40 * t)))
    rnd = random.Random(3)
    d.polygon([(0, 330), (W, 330), (W, 520), (0, 520)], fill=(18, 20, 40))
    cols = [(200, 40, 60), (40, 160, 80), (230, 230, 230), (255, 200, 40), (60, 90, 200), (90, 90, 110)]
    for _ in range(9000):
        x, y = rnd.randint(0, W), rnd.randint(335, 515)
        c = rnd.choice(cols)
        d.point((x, y), fill=c)
        d.point((x + 1, y), fill=c)
    field = Image.new("RGB", (W, H), (30, 120, 50))
    fd = ImageDraw.Draw(field)
    for i in range(-20, 40):
        x = i * 90
        fd.polygon([(x, H), (x + 45, H), (W / 2 + (x + 45 - W / 2) * 0.35, 470), (W / 2 + (x - W / 2) * 0.35, 470)],
                   fill=(40, 145, 62))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).ellipse((-500, 470, W + 500, H + 900), fill=255)
    img.paste(field, (0, 0), m)
    d.polygon([(W / 2 - 60, 560), (W / 2 + 60, 560), (W / 2 + 150, H), (W / 2 - 150, H)], fill=(196, 170, 115))
    glow = Image.new("RGB", (W, H), 0)
    g = ImageDraw.Draw(glow)
    for cx in (160, 620, 1300, 1760):
        g.ellipse((cx - 110, 120, cx + 110, 300), fill=(255, 250, 220))
        g.polygon([(cx - 60, 210), (cx + 60, 210), (cx + 500, 1080), (cx - 500, 1080)], fill=(60, 60, 50))
    img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(70)))
    d = ImageDraw.Draw(img)
    for cx in (160, 620, 1300, 1760):
        for i in range(4):
            for j in range(3):
                d.ellipse((cx - 50 + i * 28, 190 + j * 22, cx - 34 + i * 28, 204 + j * 22), fill=(255, 255, 240))
    img = img.filter(ImageFilter.GaussianBlur(4))
    return Image.blend(img, Image.new("RGB", (W, H), 0), 0.35)


def fade_mask(w, h, side, bottom=200):
    a, b = Image.new("L", (w, h), 255), Image.new("L", (w, h), 255)
    da, db = ImageDraw.Draw(a), ImageDraw.Draw(b)
    for i in range(160):
        x = w - 1 - i if side == "right" else i
        da.line((x, 0, x, h), fill=int(255 * i / 160))
    for i in range(bottom):
        db.line((0, h - 1 - i, w, h - 1 - i), fill=int(255 * i / bottom))
    return ImageChops.multiply(a, b)


def circle(im, size, ring=None, rw=4):
    im = ImageOps.fit(im.convert("RGB"), (size, size), centering=(0.5, 0.3))
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    m = Image.new("L", (size, size), 0)
    ImageDraw.Draw(m).ellipse((0, 0, size - 1, size - 1), fill=255)
    out.paste(im, (0, 0), m)
    if ring:
        ImageDraw.Draw(out).ellipse((1, 1, size - 2, size - 2), outline=ring, width=rw)
    return out


class Particles:
    def __init__(self, n, cols, seed, burst=False):
        r = random.Random(seed)
        self.p = []
        for _ in range(n):
            if burst:   # thrown up from the middle, then falling
                a = r.uniform(-math.pi * 0.95, -math.pi * 0.05)
                s = r.uniform(500, 1300)
                self.p.append([960, 420, math.cos(a) * s, math.sin(a) * s, r.choice(cols), r.randint(8, 16), r.random() * 6])
            else:
                self.p.append([r.uniform(0, W), r.uniform(-600, 0), r.uniform(-60, 60), r.uniform(180, 380),
                               r.choice(cols), r.randint(8, 16), r.random() * 6])

    def draw(self, d, age):
        for x, y, vx, vy, c, s, ph in self.p:
            px = x + vx * age + 30 * math.sin(age * 3 + ph)
            py = y + vy * age + 420 * age * age
            if -20 < px < W and -20 < py < SB_Y:
                w = s * abs(math.cos(age * 5 + ph)) + 3
                d.rectangle((px, py, px + w, py + s * 1.6), fill=c)


class TV:
    def __init__(self, screen, info):
        self.s = screen
        self.info = info or {}
        self.bg = stadium()
        teams = self.info.get("teams") or []
        self.col = {t["name"]: team_colours(t.get("color"), i) for i, t in enumerate(teams)}
        self.cur = None
        self.v = None
        self.line, self.line_t = "", -99.0
        self.ev_kind, self.ev, self.ev_t = None, None, -99.0
        self.card_t, self.card_kind, self.card_v = -99.0, None, None
        self.score_from, self.score_t = None, -99.0
        self.spot_t, self.spot_v, self.last_busy = -99.0, None, 0.0
        self.panels, self.panel_t0 = [], 0.0
        self.ticker, self.tick_w = None, 1
        self.left = self.right = None   # (sprite, photo, key, born)
        self.bug = None
        self.ev_sprites = None
        self._rays = {}
        self._sil = {}
        self.ball_t, self.gap = -99.0, 35.0
        self.ask_t, self.ask_i = 60.0 - ASK_EVERY, 0
        wm = Image.new("L", (320, 185), 0)
        wd = ImageDraw.Draw(wm)
        for i in range(320):
            wd.line((i, 0, i, 185), fill=int(70 * math.sin(math.pi * i / 320) ** 2))
        self.wave_mask = wm
        rnd2 = random.Random(11)
        names = list(self.col) or ["a", "b"]
        self.flags = [(rnd2.uniform(30, W - 30), rnd2.uniform(355, 470), names[i % len(names)], rnd2.random() * 6)
                      for i in range(14)]
        self.top = self._top()
        rnd = random.Random(7)
        self.specks = [(rnd.uniform(0, W), rnd.uniform(0, H), rnd.uniform(10, 30), rnd.randint(2, 5), rnd.random() * 6)
                       for _ in range(28)]
        self.flashes = [(rnd.uniform(0, W), rnd.uniform(340, 510), rnd.random() * 7, rnd.uniform(4, 9)) for _ in range(40)]

    # ---------- colours / helpers ----------
    def tc(self, team, which=0):
        names = list(self.col)
        if team in self.col:
            return self.col[team][which]
        return FALLBACK[(names.index(team) if team in names else 0) % 2][which]

    @staticmethod
    def abbr(team):
        w = [x for x in team.replace("-", " ").split() if x[:1].isalnum()]
        if len(w) == 1:
            return w[0][:3].upper()
        return "".join(x[0] for x in w[:4]).upper()

    def logo(self, team, r):
        lg = self.s.team_logo.get(team)
        im = Image.new("RGBA", (2 * r + 8, 2 * r + 8), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((0, 0, 2 * r + 7, 2 * r + 7), fill=GOLD)
        d.ellipse((4, 4, 2 * r + 3, 2 * r + 3), fill=(245, 248, 246) if lg is not None else self.tc(team, 1))
        if lg is not None:
            x = lg.copy()
            x.thumbnail((int(r * 1.45), int(r * 1.45)))
            im.paste(x, (r + 4 - x.width // 2, r + 4 - x.height // 2), x)
        else:
            ab = "".join(w[0] for w in team.split()[:3]).upper() or "?"
            f = fit(d, ab, A, int(r * 0.9), r * 1.5)
            d.text((r + 4 - d.textlength(ab, font=f) / 2, r + 4 - f.size * 0.62), ab, font=f, fill=WHITE)
        return im

    def photo(self, name, team, w, h):
        """Real photo when we have one, otherwise a player silhouette in the team's colours."""
        from bot import players as PL
        from live.screen import country
        k = (name, w, h)
        if k in self.s._photo_cache:
            return self.s._photo_cache[k]
        c = country(team)
        src, real = PL.photo_or_card(name, c and c.title(), fetch=False)
        if real:
            out = ImageOps.fit(src, (w, h), centering=(0.5, 0.3))
            self.s._photo_cache[k] = out
            return out
        return self._silhouette(name, team, w, h)

    def _silhouette(self, name, team, w, h):
        k = ("sil", name, team, w, h)
        if k in self._sil:
            return self._sil[k]
        col, dark = self.tc(team, 0), self.tc(team, 1)
        S = 600
        im = Image.new("RGB", (S, S), dark)
        d = ImageDraw.Draw(im)
        for y in range(S):   # soft light from the top
            a = max(0, 1 - y / S)
            d.line((0, y, S, y), fill=tuple(int(dk + (c - dk) * 0.35 * a) for dk, c in zip(dark, col)))
        lg = self.s.team_logo.get(team)
        if lg is not None:   # no photo: the team's logo, big, on the team colour
            x = lg.copy()
            x.thumbnail((int(S * 0.62), int(S * 0.62)))
            d.ellipse((S * 0.14, S * 0.14, S * 0.86, S * 0.86), fill=(245, 248, 246), outline=col, width=12)
            im.paste(x, (S // 2 - x.width // 2, S // 2 - x.height // 2), x)
            out = ImageOps.fit(im, (w, h), centering=(0.5, 0.5))
            self._sil[k] = out
            return out
        body = tuple(int(x * 0.55) for x in col)
        d.ellipse((S * 0.12, S * 0.62, S * 0.88, S * 1.4), fill=body)            # shoulders
        d.rectangle((S * 0.42, S * 0.5, S * 0.58, S * 0.7), fill=body)            # neck
        d.ellipse((S * 0.3, S * 0.18, S * 0.7, S * 0.6), fill=body)              # head
        d.chord((S * 0.27, S * 0.14, S * 0.73, S * 0.46), 180, 360, fill=tuple(int(x * 0.4) for x in col))  # cap
        d.rectangle((S * 0.27, S * 0.29, S * 0.84, S * 0.33), fill=tuple(int(x * 0.4) for x in col))       # peak
        if w <= 160:   # small circles: initials help tell players apart
            ini = "".join(p[0] for p in name.split()[:2]).upper()
            f = A(170)
            d.text((S / 2 - d.textlength(ini, font=f) / 2, S * 0.66), ini, font=f, fill=WHITE)
        out = ImageOps.fit(im, (w, h), centering=(0.5, 0.4))
        self._sil[k] = out
        return out

    # ---------- top bar (made once) ----------
    def _top(self):
        im = Image.new("RGBA", (W, 165), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.text((40, 104), "ALFHA CRICKET", font=IK(26), fill=WHITE)
        d.rounded_rectangle((640, 14, 1280, 156), 26, fill=(10, 18, 60, 240), outline=GOLD, width=5)
        x = 664
        lg = self.s.league_logo
        if lg is not None:
            l2 = lg.copy()
            l2.thumbnail((118, 118))
            im.paste(l2, (x, 85 - l2.height // 2), l2)
            x += l2.width + 18
        league = self.info.get("league") or ""
        m = re.search(r"\(([^)]+)\)", league)
        words = [w for w in re.sub(r"\b(19|20)\d\d(/\d+)?\b", "", league).split() if w[:1].isalnum()]
        big = m.group(1) if m else (league if len(league) <= 18 else
                                    "".join(w if any(c.isdigit() for c in w) else w[0].upper() for w in words))
        big = big or "LIVE CRICKET"
        f = fit(d, big, A, 74, 1256 - x)
        d.text((x + (1256 - x - d.textlength(big, font=f)) / 2, 20), big, font=f, fill=GOLD)
        title = (self.info.get("title") or "").upper()
        f2 = fit(d, title, IB, 24, 1256 - x)
        d.text((x + (1256 - x - d.textlength(title, font=f2)) / 2, 116), title, font=f2, fill=WHITE)
        # the two teams playing, with their logos (top right)
        teams = [x["name"] for x in self.info.get("teams", [])][:2]
        if len(teams) == 2:
            d.rounded_rectangle((1310, 14, 1890, 156), 26, fill=(10, 18, 60, 240), outline=WHITE, width=3)
            for j, tm in enumerate(teams):
                lg = self.logo(tm, 40)
                x = 1340 if j == 0 else 1860 - lg.width
                im.paste(lg, (x, 18), lg)
                ab = self.abbr(tm)
                f = fit(d, ab, A, 30, 120)
                cx = x + lg.width / 2
                d.text((cx - d.textlength(ab, font=f) / 2, 108), ab, font=f, fill=self.tc(tm, 0))
            d.text((1600 - d.textlength("VS", font=A(64)) / 2, 22), "VS", font=A(64), fill=GOLD)
            venue = (self.info.get("venue") or "").split(",")[0].upper()
            if venue:
                f = fit(d, venue, IB, 18, 300)
                d.text((1600 - d.textlength(venue, font=f) / 2, 98), venue, font=f, fill=MUTED)
        return im

    # ---------- big player cards ----------
    def _card(self, side, name, team, label, big, small):
        w, h = 560, CARD_Y1 - CARD_Y0
        col, dark = self.tc(team, 0), self.tc(team, 1)
        sp = Image.new("RGBA", (w + 20, h + 10), (0, 0, 0, 0))
        p = ImageDraw.Draw(sp)
        sk = 70
        poly = [(0, 0), (w, 0), (w - sk, h), (0, h)] if side == "left" else [(sk, 0), (w, 0), (w, h), (0, h)]
        p.polygon(poly, fill=dark + (235,))
        for i in range(3):
            o = 120 + i * 60
            if side == "left":
                p.polygon([(w - o, 0), (w - o + 22, 0), (w - o + 22 - sk * 2, h), (w - o - sk * 2, h)], fill=col + (80,))
            else:
                p.polygon([(o, 0), (o + 22, 0), (o + 22 + sk * 2, h), (o + sk * 2, h)], fill=col + (80,))
        p.line(poly + [poly[0]], fill=col + (255,), width=6)
        # photo: a bit bigger than its window, so it can drift slowly (Ken Burns)
        ph = self.photo(name, team, 500, 500).convert("RGBA")
        ph.putalpha(fade_mask(500, 500, "right" if side == "left" else "left"))
        txt = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(txt)
        tx = 30 if side == "left" else 90
        lw = d.textlength(label, font=IK(28)) + 28
        d.rounded_rectangle((tx, 26, tx + lw, 70), 10, fill=col)
        d.text((tx + 14, 30), label, font=IK(28), fill=text_on(col))
        parts = name.split(" ", 1)
        first, last = (parts[0], parts[1]) if len(parts) == 2 else ("", name)
        d.text((tx, 345), first.upper(), font=IB(34), fill=(235, 235, 235), stroke_width=2, stroke_fill=NAVY)
        f = fit(d, last.upper(), A, 82, w - tx - 90)
        d.text((tx, 383), last.upper(), font=f, fill=WHITE, stroke_width=3, stroke_fill=NAVY)
        d.text((tx, 472), big, font=A(52), fill=col, stroke_width=2, stroke_fill=NAVY)
        lgo = self.logo(team, 52)
        txt.paste(lgo, (w - lgo.width - 22, 18), lgo)   # team logo in the corner
        d.text((tx + d.textlength(big, font=A(52)) + 18, 487), small, font=fit(d, small, IB, 28, w - tx - 140 - d.textlength(big, font=A(52))),
               fill=WHITE)
        return sp, ph, txt

    def _cards(self, v, t):
        st = next((b for b in v["crease"] if b.get("striker")), v["crease"][0] if v["crease"] else None)
        if st:
            sr = st["runs"] * 100 / st["balls"] if st["balls"] else 0
            key = ("L", st["name"], st["runs"], st["balls"])
            if not self.left or self.left[2] != key:
                same = self.left and self.left[2][1] == st["name"]
                spr = self._card("left", st["name"], v["bat_team"], "ON STRIKE" if st.get("striker") else "BATTING",
                                 f"{st['runs']}{'*' if st.get('striker') else ''}",
                                 f"{st['balls']} balls · SR {sr:.0f}")
                self.left = (spr, None, key, self.left[3] if same else t)
        bw = v.get("bowler") or {}
        if bw.get("name"):
            ovs = bw.get("overs", 0)
            econ = bw["runs"] / (int(ovs) + (ovs - int(ovs)) * 10 / 6) if ovs else 0
            key = ("R", bw["name"], bw["wkts"], bw["runs"], ovs)
            if not self.right or self.right[2] != key:
                same = self.right and self.right[2][1] == bw["name"]
                spr = self._card("right", bw["name"], v["bowl_team"], "BOWLING", f"{bw['wkts']}/{bw['runs']}",
                                 f"{ovs:g} overs · ECON {econ:.1f}")
                self.right = (spr, None, key, self.right[3] if same else t)

    def _draw_card(self, img, card, side, t):
        if not card:
            return
        (sp, ph, txt), _, _, born = card
        k = ease((t - born) / 0.7)
        x0 = 40 if side == "left" else W - 600
        x = x0 + (-700 if side == "left" else 700) * (1 - k)
        y = CARD_Y0 + int(4 * math.sin(t * 1.1 + (0 if side == "left" else 2)))
        img.paste(sp, (int(x), y), sp)
        drift = 20 + 20 * math.sin(t * 0.12 + (0 if side == "left" else 1.5))
        crop = ph.crop((int(drift), 10 + int(drift / 2), int(drift) + 450, 10 + int(drift / 2) + 450))
        px = int(x) + (16 if side == "left" else 560 - 466)
        img.paste(crop, (px, y + 16), crop)
        img.paste(txt, (int(x), y), txt)

    # ---------- centre panels (rotate every few seconds) ----------
    def _panel(self, title, accent=GOLD):
        im = Image.new("RGBA", (560, 480), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 559, 479), 26, fill=(8, 12, 30, 235), outline=(80, 90, 130), width=2)
        d.rounded_rectangle((0, 0, 559, 66), 26, fill=accent)
        d.rectangle((0, 40, 559, 66), fill=accent)
        d.text((28, 12), title, font=IK(34), fill=text_on(accent))
        return im, d

    def _panels(self, v):
        """Centre panels: (background sprite, animate(draw, img, x, y, k)) - bars and numbers grow in as k goes 0 -> 1."""
        out = []
        bc, wc = self.tc(v["bat_team"]), self.tc(v["bowl_team"])
        if v.get("win") is not None:
            im, d = self._panel("WIN PREDICTOR")
            rows = ((v["bat_team"], v["win"], bc), (v["bowl_team"], 100 - v["win"], wc))
            for i, (tm, pct, c) in enumerate(rows):
                y = 110 + i * 170
                lg = self.logo(tm, 44)
                im.paste(lg, (28, y), lg)
                d.text((140, y + 4), short(tm, 16).upper(), font=IK(30), fill=WHITE)
                d.rounded_rectangle((140, y + 54, 530, y + 86), 16, fill=(30, 36, 60))
            d.text((28, 430), v["need"][:44], font=fit(d, v["need"], IB, 24, 500), fill=GOLD)

            def anim(dr, img, x, y, k, rows=rows):
                for i, (tm, pct, c) in enumerate(rows):
                    yy = y + 110 + i * 170
                    dr.rounded_rectangle((x + 140, yy + 54, x + 140 + max(32, int(390 * pct / 100 * k)), yy + 86), 16, fill=c)
                    s = f"{int(round(pct * k))}%"
                    dr.text((x + 530 - dr.textlength(s, font=A(46)), yy - 8), s, font=A(46), fill=c)
            out.append((im, anim))
        pr, pb, parts = v["partnership"]
        if pb:
            im, d = self._panel("PARTNERSHIP", LIME)
            s = f"runs from {pb} balls"
            d.text((280 - d.textlength(s, font=IB(30)) / 2, 270), s, font=IB(30), fill=MUTED)
            tot = sum(r for _, r in parts) or 1
            segs, x = [], 30
            for i, (nm, r) in enumerate(parts[:2]):
                wdt = max(60, int(500 * r / tot)) if len(parts) > 1 else 500
                wdt = min(wdt, 530 - x)
                segs.append((x, wdt, LIME if i == 0 else (90, 160, 200)))
                lab = f"{nm.split()[-1]} {r}"
                d.text((x if i == 0 else 530 - d.textlength(lab, font=IB(26)), 395), lab, font=IB(26), fill=WHITE)
                x += wdt + 6

            def anim(dr, img, x, y, k, pr=pr, segs=segs):
                s = str(int(round(pr * k)))
                dr.text((x + 280 - dr.textlength(s, font=A(150)) / 2, y + 80), s, font=A(150), fill=WHITE)
                for sx, wdt, c in segs:
                    dr.rounded_rectangle((x + sx, y + 340, x + sx + max(20, int(wdt * k)), y + 380), 14, fill=c)
            out.append((im, anim))
        n_this, this = v["this_over"]
        n_last, last = v["last_over"]
        if last or this:
            im, d = self._panel("OVER BY OVER", BLUE)
            balls_xy = []
            for row, (n, balls) in enumerate(((n_last, last), (n_this, this))):
                if not balls and row == 0:
                    continue
                y = 110 + row * 160
                d.text((28, y), f"OVER {n}", font=IK(26), fill=MUTED)
                runs = sum(int(re.sub(r"\D", "", s) or 0) + (1 if s in ("wd", "nb") else 0) for s in balls)
                rs = f"{runs} runs"
                d.text((530 - d.textlength(rs, font=IB(26)), y), rs, font=IB(26), fill=WHITE)
                for i, b in enumerate(balls[:8]):
                    balls_xy.append((56 + i * 64, y + 72, b))

            def anim(dr, img, x, y, k, balls_xy=balls_xy):
                for j, (cx, cy, b) in enumerate(balls_xy):
                    sc = back(k * len(balls_xy) * 0.35 - j * 0.3)
                    if sc <= 0:
                        continue
                    r = int(28 * sc)
                    c = {"4": BLUE, "6": GOLD, "W": RED}.get(b, (40, 50, 80))
                    dr.ellipse((x + cx - r, y + cy - r, x + cx + r, y + cy + r), fill=c)
                    if sc > 0.7:
                        f = A(32) if len(b) <= 1 else IB(20)
                        dr.text((x + cx - dr.textlength(b, font=f) / 2, y + cy - (22 if len(b) <= 1 else 12)), b, font=f,
                                fill=NAVY if b == "6" else WHITE)
            out.append((im, anim))
        if v.get("worm"):
            im, d = self._panel("RUN WORM", (90, 160, 200))
            worm = v["worm"]
            lim = (v["limit"] // 6) if v.get("limit") else max([len(w) for w in worm.values()] + [20])
            top = max([max(w) for w in worm.values() if w] + [v["runs"], 60])
            top = int(math.ceil(top / 50.0) * 50)
            x0, y0, x1, y1 = 60, 100, 530, 430
            for i in range(5):
                yy = y1 - (y1 - y0) * i / 4
                d.line((x0, yy, x1, yy), fill=(40, 50, 80), width=1)
                d.text((10, yy - 10), str(int(top * i / 4)), font=IM(16), fill=MUTED)
            cols = {1: LIME, 2: GOLD, 3: BLUE, 4: RED}
            lines = []
            for n, w in sorted(worm.items()):
                pts = [(x0, y1)] + [(x0 + (x1 - x0) * (i + 1) / lim, y1 - (y1 - y0) * r / top) for i, r in enumerate(w[:lim])]
                lines.append((pts, cols.get(n, WHITE)))

            def anim(dr, img, x, y, k, lines=lines):
                for pts, c in lines:   # the lines draw themselves from left to right
                    m = max(2, int(len(pts) * k + 0.999))
                    p = [(x + a, y + b) for a, b in pts[:m]]
                    if len(p) > 1:
                        dr.line(p, fill=c, width=6, joint="curve")
                        ex, ey = p[-1]
                        dr.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=c, outline=WHITE, width=2)
            out.append((im, anim))
        if v.get("fow"):
            im, d = self._panel("FALL OF WICKETS", RED)
            rows = []
            for i, (wk, runs, nm, sc) in enumerate(reversed(v["fow"][-4:])):
                row = Image.new("RGBA", (510, 70), (0, 0, 0, 0))
                rd = ImageDraw.Draw(row)
                rd.rounded_rectangle((0, 0, 112, 62), 14, fill=RED if i == 0 else (50, 56, 90))
                s = f"{wk}-{runs}"
                rd.text((56 - rd.textlength(s, font=A(36)) / 2, 6), s, font=A(36), fill=WHITE)
                rd.text((132, 4), nm, font=fit(rd, nm, IK, 28, 370), fill=WHITE)
                rd.text((132, 38), sc, font=IB(20), fill=MUTED)
                rows.append((96 + i * 92, row))

            def anim(dr, img, x, y, k, rows=rows):
                for j, (ry, row) in enumerate(rows):   # rows slide in one after another
                    e = ease(k * 2.2 - j * 0.35)
                    if e > 0:
                        img.paste(row, (int(x + 28 - 300 * (1 - e)), y + ry), row.getchannel("A").point(lambda a, e=e: int(a * e)))
            out.append((im, anim))
        if v["crease"]:
            bt = max(v["crease"], key=lambda b: b["runs"])
            nxt = 50 if bt["runs"] < 50 else 100 if bt["runs"] < 100 else 150 if bt["runs"] < 150 else 200
            im, d = self._panel("FAN QUESTION", GOLD)
            q = f"Will {bt['name'].split()[-1]} reach {nxt} today?"
            words, lines, cur = q.split(), [], ""
            for wd in words:
                if d.textlength((cur + " " + wd).strip(), font=A(64)) > 500:
                    lines.append(cur)
                    cur = wd
                else:
                    cur = (cur + " " + wd).strip()
            lines.append(cur)
            for i, ln in enumerate(lines[:3]):
                d.text((280 - d.textlength(ln, font=A(64)) / 2, 100 + i * 82), ln, font=A(64), fill=WHITE)

            def anim(dr, img, x, y, k):
                s = 1 + 0.06 * math.sin(time.time() * 6)
                w2, h2 = 220 * s, 35 * s
                dr.rounded_rectangle((x + 280 - w2, y + 395 - h2, x + 280 + w2, y + 395 + h2), int(h2), fill=LIME)
                t2 = "COMMENT YES OR NO"
                dr.text((x + 280 - dr.textlength(t2, font=IK(30)) / 2, y + 378), t2, font=IK(30), fill=NAVY)
            out.append((im, anim))
        if v.get("top_bat") or v.get("top_bowl"):
            im, d = self._panel("TOP PERFORMERS", (200, 120, 255))
            nums = []
            for i, (who, team, a, b) in enumerate(
                    [(x["name"], None, x["runs"], f"off {x['balls']} balls") for x in (v.get("top_bat"),) if x] +
                    [(x["name"], None, (x["wkts"], x["runs"]), f"in {x['overs']:g} overs") for x in (v.get("top_bowl"),) if x]):
                y = 96 + i * 190
                ph = circle(self.photo(who, team or "", 150, 150), 150, GOLD)
                im.paste(ph, (28, y), ph)
                d.text((200, y + 6), who, font=fit(d, who, IK, 32, 340), fill=WHITE)
                nums.append((y, a, b))

            def anim(dr, img, x, y, k, nums=nums):
                for yy, a, b in nums:
                    s = f"{int(round(a * k))}" if isinstance(a, int) else f"{int(round(a[0] * k))}/{int(round(a[1] * k))}"
                    dr.text((x + 200, y + yy + 48), s, font=A(70), fill=GOLD)
                    dr.text((x + 200 + dr.textlength(s, font=A(70)) + 14, y + yy + 86), b, font=IB(24), fill=MUTED)
            out.append((im, anim))
        return out

    def _draw_panel(self, img, t):
        if not self.panels:
            return
        n = len(self.panels)
        el = t - self.panel_t0
        i = int(el // PANEL_EVERY) % n
        k = (el % PANEL_EVERY)
        x0, y0 = 680, 200
        cur, anim = self.panels[i]
        if k < 0.6 and n > 1:   # wipe: the old panel slides out left, the new one reveals from the left
            old, _ = self.panels[(i - 1) % n]
            e = ease(k / 0.6)
            dx = int(-80 * e)
            om = old.getchannel("A").point(lambda a, f=1 - e: int(a * f))
            img.paste(old, (x0 + dx, y0), om)
            wv = max(1, int(560 * e))
            c = cur.crop((0, 0, wv, 480))
            img.paste(c, (x0, y0), c)
            ImageDraw.Draw(img).rectangle((x0 + wv - 6, y0, x0 + wv, y0 + 480), fill=GOLD)
        else:
            yy = y0 + int(3 * math.sin(t * 1.3))
            img.paste(cur, (x0, yy), cur)
            if anim:
                anim(ImageDraw.Draw(img), img, x0, yy, ease((k - 0.6) / 1.4))
        d = ImageDraw.Draw(img)
        for j in range(n):
            cx = 960 - (n - 1) * 14 + j * 28
            d.ellipse((cx - 6, 696, cx + 6, 708), fill=GOLD if j == i else (90, 100, 130))

    # ---------- score bar ----------
    def _bug(self, v):
        im = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        bc, bd = self.tc(v["bat_team"], 0), self.tc(v["bat_team"], 1)
        wc, wd_ = self.tc(v["bowl_team"], 0), self.tc(v["bowl_team"], 1)
        d.rectangle((0, 0, W, 200), fill=NAVY + (250,))
        d.polygon([(0, 0), (560, 0), (500, 200), (0, 200)], fill=bd + (255,))
        d.line((560, 0, 500, 200), fill=bc, width=6)
        lg = self.logo(v["bat_team"], 62)
        im.paste(lg, (20, 30), lg)
        d.text((175, 16), v["bat_team"].upper(), font=fit(d, v["bat_team"].upper(), IK, 34, 340), fill=WHITE)
        bx = 590
        for i, bt in enumerate(v["crease"][:2]):
            yy = 22 + i * 82
            on = bt.get("striker")
            ph = circle(self.photo(bt["name"], v["bat_team"], 66, 66), 66, GOLD if on else WHITE, 3)
            im.paste(ph, (bx, yy), ph)
            nm = bt["name"].upper()
            d.text((bx + 82, yy + 4), nm, font=fit(d, nm, IK, 30, 330), fill=GOLD if on else WHITE)
            d.text((bx + 82, yy + 38), f"{bt['runs']} ({bt['balls']})", font=IB(24), fill=MUTED)
        ox = 1040
        d.line((ox - 20, 25, ox - 20, 175), fill=(60, 70, 100), width=3)
        bw = v.get("bowler") or {}
        if bw.get("name"):
            ph = circle(self.photo(bw["name"], v["bowl_team"], 66, 66), 66, wc, 3)
            im.paste(ph, (ox, 22), ph)
            nm = bw["name"].upper()
            d.text((ox + 82, 26), nm, font=fit(d, nm, IK, 30, 300), fill=wc)
            d.text((ox + 82, 60), f"{bw.get('overs', 0):g} - {bw.get('maidens', 0)} - {bw['runs']} - {bw['wkts']}",
                   font=IB(24), fill=MUTED)
        d.text((ox, 112), "THIS OVER", font=IK(20), fill=(160, 170, 200))
        d.polygon([(1480, 0), (W, 0), (W, 200), (1420, 200)], fill=wd_ + (255,))
        d.line((1480, 0, 1420, 200), fill=wc, width=6)
        lg = self.logo(v["bowl_team"], 56)
        im.paste(lg, (W - 140, 36), lg)
        if v.get("target"):
            d.text((1500, 22), f"TARGET {v['target']}", font=IK(32), fill=wc)
            m = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
            big = f"NEED {m.group(1)} OFF {m.group(2)}" if m else v.get("need", "").upper()
            d.text((1500, 64), big, font=fit(d, big, A, 44, 270), fill=WHITE)
            rr = f"CRR {v['crr']:.2f}" + (f"   RRR {v['rrr']:.2f}" if v.get("rrr") is not None else "")
            d.text((1500, 128), rr, font=IB(24), fill=(220, 235, 225))
        else:
            d.text((1500, 22), f"RUN RATE {v['crr']:.2f}", font=IK(30), fill=wc)
            if v.get("projected"):
                d.text((1500, 64), f"PROJECTED {v['projected']}", font=fit(d, f"PROJECTED {v['projected']}", A, 44, 270),
                       fill=WHITE)
            elif v.get("limit"):
                d.text((1500, 64), f"{v['limit'] // 6} OVERS", font=A(44), fill=WHITE)
            d.text((1500, 128), "1ST INNINGS", font=IB(24), fill=(220, 235, 225))
        return im

    def _draw_bug(self, img, t):
        v = self.v
        img.paste(self.bug, (0, SB_Y), self.bug)
        d = ImageDraw.Draw(img)
        # score counts up when runs come
        k = ease((t - self.score_t) / 0.8)
        runs = v["runs"]
        if self.score_from is not None and k < 1:
            runs = int(round(self.score_from + (v["runs"] - self.score_from) * k))
        s = f"{runs}-{v['wkts']}"
        pulse = 1 + 0.12 * max(0.0, 1 - (t - self.score_t) / 0.6)
        f = A(int(96 * pulse))
        d.text((175, SB_Y + 52 - (f.size - 96) // 2), s, font=f, fill=WHITE)
        d.text((175 + d.textlength(s, font=f) + 20, SB_Y + 92), f"{v['overs']} ov", font=IB(32), fill=(220, 255, 220))
        # striker marker blinks
        if v["crease"]:
            i = next((j for j, b in enumerate(v["crease"][:2]) if b.get("striker")), None)
            if i is not None and int(t * 2) % 2 == 0:
                d.polygon([(575, SB_Y + 48 + i * 82), (563, SB_Y + 40 + i * 82), (563, SB_Y + 56 + i * 82)], fill=GOLD)
        # this over: the newest ball pops in
        _, balls = v["this_over"]
        for i in range(6 if len(balls) <= 6 else len(balls)):
            cx = 1205 + i * 44
            if cx > 1405:
                break
            if i < len(balls):
                b = balls[i]
                sc = back((t - self.ball_t - FLY) / 0.45) if i == len(balls) - 1 else 1
                if sc <= 0:
                    d.ellipse((cx - 20, SB_Y + 104, cx + 20, SB_Y + 144), outline=(90, 100, 130), width=2)
                    continue
                r = max(1, int(20 * sc))
                col = {"4": BLUE, "6": GOLD, "W": RED}.get(b, (40, 50, 80))
                d.ellipse((cx - r, SB_Y + 124 - r, cx + r, SB_Y + 124 + r), fill=col)
                if sc > 0.6:
                    ff = A(26) if len(b) <= 1 else IB(15)
                    d.text((cx - d.textlength(b, font=ff) / 2, SB_Y + (108 if len(b) <= 1 else 115)), b, font=ff,
                           fill=NAVY if b == "6" else WHITE)
            else:
                d.ellipse((cx - 20, SB_Y + 104, cx + 20, SB_Y + 144), outline=(90, 100, 130), width=2)
        # a shine runs across the bar every few seconds
        g = (t % 7) / 1.2
        if g < 1:
            x = int(-300 + (W + 600) * g)
            d2 = Image.new("L", (W, 200), 0)
            ImageDraw.Draw(d2).polygon([(x, 0), (x + 90, 0), (x + 30, 200), (x - 60, 200)], fill=45)
            img.paste(WHITE, (0, SB_Y, W, SB_Y + 200), d2)

    # ---------- ticker ----------
    def set_facts(self, facts):
        f = IK(30)
        text = "   •   ".join(x.upper() for x in facts) + "   •   FOLLOW ALFHA CRICKET FOR EVERY BALL LIVE   •   "
        d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        w = int(d.textlength(text, font=f)) + 4
        im = Image.new("RGB", (w, 52), GOLD)
        ImageDraw.Draw(im).text((0, 6), text, font=f, fill=NAVY)
        self.ticker, self.tick_w = im, w

    def _draw_ticker(self, img, t):
        y = SB_Y + 200
        ImageDraw.Draw(img).rectangle((0, y, W, y + 52), fill=GOLD)
        ImageDraw.Draw(img).rectangle((0, y + 52, W, H), fill=NAVY)
        if self.ticker is None:
            return
        off = int(t * 110) % self.tick_w
        img.paste(self.ticker, (-off, y))
        if self.tick_w - off < W:
            img.paste(self.ticker, (self.tick_w - off, y))
        if self.tick_w * 2 - off < W:
            img.paste(self.ticker, (self.tick_w * 2 - off, y))

    # ---------- lower third: the caption for each ball ----------
    def _draw_caption(self, img, t):
        if not self.line:
            return
        age = t - self.line_t
        if age > 9:
            return
        k = ease(age / 0.4) * (1 - ease((age - 8.5) / 0.5))
        d = ImageDraw.Draw(img)
        f = fit(d, self.line, IK, 34, 1180)
        tw = d.textlength(self.line, font=f)
        w = tw + 60
        x0 = 960 - w / 2
        y0 = 742 + (1 - k) * 60
        if k <= 0.02:
            return
        d.rounded_rectangle((x0, y0, x0 + w, y0 + 54), 27, fill=(255, 255, 255))
        d.rounded_rectangle((x0, y0, x0 + 14, y0 + 54), 7, fill=RED)
        shown = self.line[: int(age * 60) + 1]
        d.text((x0 + 32, y0 + 8), shown, font=f, fill=NAVY)

    # ---------- the always-on motion ----------
    def _ambient(self, img, t):
        d = ImageDraw.Draw(img)
        for x, y, r, ph, s in [(a, b, c, e, f) for a, b, c, e, f in ((p[0], p[1], p[2], p[4], p[3]) for p in self.specks)]:
            yy = (y - t * r) % H
            xx = x + 20 * math.sin(t * 0.5 + ph)
            v = int(120 + 60 * math.sin(t + ph))
            d.ellipse((xx - s, yy - s, xx + s, yy + s), fill=(v, v, int(v * 0.9)))
        for x, y, ph, sp in self.flashes:   # camera flashes in the crowd
            if (t * sp / 7 + ph) % 1 < 0.04:
                d.ellipse((x - 5, y - 5, x + 5, y + 5), fill=WHITE)
        # crowd wave rolling round the stands
        wx = int((t * 260) % (W + 640)) - 320
        img.paste((255, 255, 225), (wx, 333), self.wave_mask)
        r = random.Random(int(t * 8))
        for _ in range(30):
            x = wx + r.randint(40, 280)
            y = r.randint(345, 505)
            d.line((x, y, x + r.randint(-4, 4), y - r.randint(8, 16)), fill=r.choice([WHITE, GOLD, (230, 230, 230)]), width=3)
        # team flags waving in the crowd
        for fx, fy, tm, ph in self.flags:
            col = self.tc(tm, 0)
            d.line((fx, fy, fx, fy + 60), fill=(200, 200, 200), width=3)
            top = [(fx + j * 9, fy + 5 * math.sin(t * 6 + j * 0.9 + ph)) for j in range(6)]
            bot = [(x, y + 30) for x, y in reversed(top)]
            d.polygon(top + bot, fill=col)
        # LIVE pill with a breathing dot
        d.rounded_rectangle((40, 40, 190, 96), 12, fill=RED)
        a = 0.5 + 0.5 * math.sin(t * 5)
        c = (255, int(120 + 135 * a), int(120 + 135 * a))
        d.ellipse((58, 58, 78, 78), fill=c)
        d.text((90, 44), "LIVE", font=A(42), fill=WHITE)

    # ---------- big moments ----------
    def _rays_frames(self, col):
        if col in self._rays:
            return self._rays[col]
        frames = []
        for s in range(12):
            m = Image.new("L", (W // 2, SB_Y // 2), 0)
            d = ImageDraw.Draw(m)
            cx, cy = W // 4, 210
            for i in range(18):
                a0 = math.radians(i * 20 + s * 20 / 12)
                a1 = a0 + math.radians(8)
                d.polygon([(cx, cy), (cx + 1200 * math.cos(a0), cy + 1200 * math.sin(a0)),
                           (cx + 1200 * math.cos(a1), cy + 1200 * math.sin(a1))], fill=90)
            frames.append(m.resize((W, SB_Y), Image.BILINEAR))
        self._rays[col] = frames
        return frames

    def _event_sprites(self, kind, ev, v, frame_now):
        col = {"six": GOLD, "four": BLUE, "wicket": RED, "fifty": GOLD, "hundred": GOLD}[kind]
        small = frame_now.resize((W // 4, H // 4)).filter(ImageFilter.GaussianBlur(3)).resize((W, H))
        dim = Image.blend(small, Image.new("RGB", (W, H), (0, 0, 0)), 0.45)
        f = ev.facts()
        who = f["bowler"] if kind == "wicket" else (ev.extra.get("player") or f["batter"])
        team = v["bowl_team"] if kind == "wicket" else v["bat_team"]
        out_bat = ev.extra.get("player") or f["batter"]
        ph = circle(self.photo(who, team, 520, 520), 520, col, 12)
        tl = self.logo(team, 70)
        ph.paste(tl, (520 - tl.width, 520 - tl.height), tl)
        word = {"six": "SIX!", "four": "FOUR!", "wicket": "WICKET!", "fifty": "FIFTY!", "hundred": "HUNDRED!"}[kind]
        wd = Image.new("RGBA", (1100, 360), (0, 0, 0, 0))
        dd = ImageDraw.Draw(wd)
        wf = fit(dd, word, A, 330, 1060)
        dd.text((0, 0), word, font=wf, fill=col, stroke_width=8, stroke_fill=NAVY)
        info = Image.new("RGBA", (1100, 200), (0, 0, 0, 0))
        di = ImageDraw.Draw(info)
        if kind == "wicket":
            l1 = out_bat.upper()
            how = ev.extra.get("how") or f.get("dismissal") or "out"
            l2 = f"{how} · {short(v['bat_team'], 16)} {ev.extra.get('score', v['score'])} · Bowler {f['bowler']}"
        elif kind in ("fifty", "hundred"):
            l1 = (ev.extra.get("player") or f["batter"]).upper()
            l2 = f"{f['batter_score']} · {short(v['bat_team'], 16)} {v['score']}"
        else:
            l1 = f["batter"].upper()
            l2 = f"{f['batter_score']} · off {f['bowler']} · {short(v['bat_team'], 16)} {v['score']}"
        di.text((0, 0), l1, font=fit(di, l1, A, 96, 1080), fill=WHITE, stroke_width=4, stroke_fill=NAVY)
        di.text((0, 120), l2, font=fit(di, l2, IB, 40, 1080), fill=WHITE, stroke_width=2, stroke_fill=NAVY)
        if kind == "wicket":   # the batter who is out, in grey
            g = circle(ImageOps.grayscale(self.photo(out_bat, v["bat_team"], 220, 220)).convert("RGB"), 220, WHITE, 6)
        else:
            g = None
        parts = None
        if kind in ("six", "fifty", "hundred"):
            parts = Particles(170, [GOLD, WHITE, self.tc(v["bat_team"]), RED, LIME], int(time.time()), burst=True)
        return dict(col=col, dim=dim, ph=ph, word=wd, info=info, out=g, parts=parts, rays=self._rays_frames(col))

    def _draw_event(self, img, t):
        age = t - self.ev_t
        e = self.ev_sprites
        kind = self.ev_kind
        out = 1 - ease((age - (POP - 0.45)) / 0.45)
        img.paste(e["dim"], (0, 0))
        rays = e["rays"][int(age * 12) % len(e["rays"])]
        img.paste(e["col"], (0, 0, W, SB_Y), rays.point(lambda a, f=out: int(a * f)) if out < 1 else rays)
        d = ImageDraw.Draw(img)
        if kind == "four":   # speed lines rushing across
            r = random.Random(int(age * 25))
            for _ in range(26):
                y = r.randint(60, SB_Y - 30)
                x = r.randint(-400, W)
                ln = r.randint(200, 600)
                d.line((x, y, x + ln, y), fill=(140, 200, 255), width=r.randint(2, 6))
        if e["parts"] is not None:
            e["parts"].draw(d, age)
        if kind == "wicket":   # stumps and flying bails
            sx, sy = 1560, 260
            for i in range(3):
                d.rectangle((sx + i * 46, sy + 60, sx + i * 46 + 18, sy + 420), fill=(240, 225, 190))
            for j, (vx, vy, sp) in enumerate(((-260, -700, 9), (300, -620, -11))):
                bx = sx + 20 + j * 46 + vx * age
                by = sy + 50 + vy * age + 900 * age * age
                ang = sp * age
                pts = [(bx + 40 * math.cos(ang) * s1 - 8 * math.sin(ang) * s2, by + 40 * math.sin(ang) * s1 + 8 * math.cos(ang) * s2)
                       for s1, s2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                if by < SB_Y:
                    d.polygon(pts, fill=(255, 220, 120))
        # player photo slides in from the left, word bounces in, details slide from the right
        k = ease(age / 0.5)
        x = int(120 - 700 * (1 - k) - 700 * (1 - out))
        img.paste(e["ph"], (x, 140), e["ph"])
        if e["out"] is not None and age > 0.6:
            k2 = ease((age - 0.6) / 0.4)
            img.paste(e["out"], (int(480 - 300 * (1 - k2)), 470), e["out"])
        sc = back(age / 0.4) if age < 0.4 else 1 + 0.03 * math.sin(age * 8)
        sc *= out if out < 1 else 1
        if sc > 0.05:
            ww, hh = int(1100 * sc), int(360 * sc)
            wd = e["word"].resize((ww, hh), Image.BILINEAR) if abs(sc - 1) > 0.01 else e["word"]
            img.paste(wd, (int(720 + 550 * (1 - sc) * 0.3), int(110 + 180 * (1 - sc))), wd)
        k3 = ease((age - 0.35) / 0.5)
        if k3 > 0:
            img.paste(e["info"], (int(730 + 900 * (1 - k3) + 900 * (1 - out)), 520), e["info"])
        if age < 0.25:   # flash
            fl = Image.new("RGB", (W, H), WHITE if kind != "wicket" else RED)
            img.paste(fl, (0, 0), Image.new("L", (W, H), int(170 * (1 - age / 0.25))))

    # ---------- player in focus / new batter / end of over ----------
    def _spot_sprite(self, title, name, team, stats, line):
        col, dark = self.tc(team, 0), self.tc(team, 1)
        im = Image.new("RGBA", (1360, 610), (0, 0, 0, 0))
        p = ImageDraw.Draw(im)
        p.polygon([(0, 0), (1300, 0), (1150, 600), (0, 600)], fill=dark + (240,))
        p.polygon([(1300, 0), (1340, 0), (1190, 600), (1150, 600)], fill=col + (255,))
        ph = self.photo(name, team, 600, 600).convert("RGBA")
        ph.putalpha(fade_mask(600, 600, "right", 120))
        im.paste(ph, (20, 0), ph)
        d = ImageDraw.Draw(im)
        tw = d.textlength(title, font=IK(34)) + 32
        d.rounded_rectangle((640, 30, 640 + tw, 80), 10, fill=GOLD)
        d.text((656, 34), title, font=IK(34), fill=NAVY)
        parts = name.split(" ", 1)
        first, last = (parts[0], parts[1]) if len(parts) == 2 else ("", name)
        d.text((640, 100), first.upper(), font=IB(48), fill=(230, 230, 230))
        d.text((640, 150), last.upper(), font=fit(d, last.upper(), A, 140, 520), fill=WHITE)
        for i, (k, val) in enumerate(stats[:4]):
            x = 640 + i * 150
            d.text((x, 340), str(val), font=A(70), fill=GOLD)
            d.text((x, 430), k, font=IK(20), fill=(210, 230, 220))
        if line:
            d.text((640, 490), line, font=fit(d, line, IB, 30, 520), fill=WHITE)
        return im

    def _over_sprite(self, on, balls, runs, v):
        im, d = self._panel(f"END OF OVER {on}", BLUE)
        d.text((280 - d.textlength(str(runs), font=A(150)) / 2, 80), str(runs), font=A(150), fill=WHITE)
        s = f"run{'s' if runs != 1 else ''} from the over"
        d.text((280 - d.textlength(s, font=IB(30)) / 2, 268), s, font=IB(30), fill=MUTED)
        d.text((280 - d.textlength(f"{v['score']} after {v['overs']}", font=IK(30)) / 2, 420),
               f"{v['score']} after {v['overs']}", font=IK(30), fill=GOLD)
        return im, list(balls)

    def _draw_spot(self, img, sp, t0, t, dur):
        age = t - t0
        k = ease(age / 0.6) * (1 - ease((age - dur + 0.5) / 0.5))
        x = int(-1400 * (1 - k))
        img.paste(sp, (x, 180), sp)

    # ---------- the stream calls these ----------
    def set(self, up, t):
        self.cur = up
        if up.facts:
            self.set_facts(up.facts)
        if up.kind == "prematch":
            self.pre_start = getattr(up, "start", None)
            return
        v = up.view
        if not v or v.get("prematch"):
            return
        if up.line:
            self.line, self.line_t = up.line, t
        if self.v is not None and v is not self.v:
            if v["runs"] != self.v["runs"]:
                self.score_from, self.score_t = self.v["runs"], t
        if v is not self.v:
            self.cur_t = t
            self.v = v
            self._cards(v, t)
            self.bug = self._bug(v)
            keep = (t - self.panel_t0) // PANEL_EVERY if self.panels else 0
            self.panels = self._panels(v)
            self.panel_t0 = t - keep * PANEL_EVERY - 0.61 if self.panels else t
        if up.ev is not None:
            if self.ball_t > 0 and 5 < t - self.ball_t < 120:
                self.gap = self.gap * 0.7 + (t - self.ball_t) * 0.3
            self.ball_t = t
        if up.kind in ("six", "four", "wicket", "fifty", "hundred") and up.ev is not None:
            frame_now = self._compose(t)
            self.ev_kind, self.ev, self.ev_t = up.kind, up.ev, t
            self.ev_sprites = self._event_sprites(up.kind, up.ev, v, frame_now)
            self.last_busy = t
        elif up.kind == "card":
            ln = up.line or ""
            if ln.startswith("New batter:"):
                nm = ln.split(":", 1)[1].strip()
                bt = next((b for b in v["crease"] if b["name"] == nm), None)
                stats = [("RUNS", bt["runs"] if bt else 0), ("BALLS", bt["balls"] if bt else 0)]
                stats.append(("SCORE", v["score"]))
                self.card_kind, self.card_t = "spot", t
                self.card_v = self._spot_sprite("NEW BATTER", nm, v["bat_team"], stats, f"{v['bat_team']} · {v['overs']} overs")
            elif ln.startswith("End of over"):
                m = re.match(r"End of over (\d+): (\d+)", ln)
                on, runs = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
                _, balls = v["last_over"] if v["last_over"][0] == on else v["this_over"]
                self.card_kind, self.card_t = "over", t
                self.card_over_no = on
                self.card_v = self._over_sprite(on, balls, runs, v)
            self.last_busy = t

    def _maybe_spotlight(self, t):
        """Every few minutes, a full 'player in focus' panel on whoever is doing best."""
        v = self.v
        if not v or t - self.last_busy < 5 or t - self.spot_t < SPOT_EVERY or t - self.ev_t < POP + 2 \
                or t - self.card_t < POP + 2:
            return
        self.spot_t = t
        use_bat = int(t / SPOT_EVERY) % 2 == 0 and v.get("top_bat")
        if use_bat:
            x = v["top_bat"]
            team = v["bat_team"] if any(b["name"] == x["name"] for b in v["crease"]) else v["bowl_team"] \
                if x["name"] not in [b["name"] for b in v["crease"]] else v["bat_team"]
            sr = x["runs"] * 100 / x["balls"] if x["balls"] else 0
            self.spot_v = self._spot_sprite("PLAYER IN FOCUS", x["name"], team,
                                            [("RUNS", x["runs"]), ("BALLS", x["balls"]), ("4s", x["fours"]), ("6s", x["sixes"])],
                                            f"Strike rate {sr:.0f}")
        elif v.get("top_bowl"):
            x = v["top_bowl"]
            ovs = x.get("overs", 0)
            econ = x["runs"] / (int(ovs) + (ovs - int(ovs)) * 10 / 6) if ovs else 0
            self.spot_v = self._spot_sprite("PLAYER IN FOCUS", x["name"], v["bowl_team"],
                                            [("WICKETS", x["wkts"]), ("RUNS", x["runs"]), ("OVERS", f"{ovs:g}"),
                                             ("DOTS", x.get("dots", 0))], f"Economy {econ:.2f}")
        else:
            self.spot_t = -99.0

    def _compose(self, t):
        img = self.bg.copy()
        self._ambient(img, t)
        img.paste(self.top, (0, 0), self.top)
        if self.v is None:
            return img
        spot_on = self.spot_v is not None and t - self.spot_t < SPOT_FOR
        card_on = self.card_kind == "spot" and t - self.card_t < POP
        if spot_on or card_on:
            self._draw_card(img, self.right, "right", t)
            if card_on:
                self._draw_spot(img, self.card_v, self.card_t, t, POP)
            else:
                self._draw_spot(img, self.spot_v, self.spot_t, t, SPOT_FOR)
        else:
            self._draw_card(img, self.left, "left", t)
            self._draw_card(img, self.right, "right", t)
            if self.card_kind == "over" and t - self.card_t < POP:
                self._draw_over(img, t)
            else:
                self._draw_panel(img, t)
            self._draw_milestone(img, t)
        self._draw_ask(img, t)
        self._draw_next(img, t)
        if self.card_kind == "over" and 0 <= t - self.card_t < 1.3:
            self._draw_stinger(img, t - self.card_t)
        self._draw_caption(img, t)
        self._draw_bug(img, t)
        self._draw_ball(img, t)
        self._draw_ticker(img, t)
        return img

    # ---------- extra motion ----------
    def _draw_ball(self, img, t):
        """A red ball flies from the bowler into the 'this over' slot."""
        age = t - self.ball_t
        _, balls = self.v["this_over"]
        if not (0 <= age < FLY) or not balls or len(balls) > 6:
            return
        x0, y0 = 1560, 470
        x1, y1 = 1205 + (len(balls) - 1) * 44, SB_Y + 124
        cx, cy = (x0 + x1) / 2, 120
        d = ImageDraw.Draw(img)
        for g in range(6, -1, -1):
            k = max(0.0, age / FLY - g * 0.035)
            k = ease(k) if g == 0 else k
            x = (1 - k) ** 2 * x0 + 2 * (1 - k) * k * cx + k * k * x1
            y = (1 - k) ** 2 * y0 + 2 * (1 - k) * k * cy + k * k * y1
            r = 22 - g * 2
            if g:
                d.ellipse((x - r, y - r, x + r, y + r), fill=(150 - g * 12, 30, 30))
            else:
                d.ellipse((x - 24, y - 24, x + 24, y + 24), fill=(200, 25, 35), outline=WHITE, width=2)
                a = age * 25
                d.arc((x - 16, y - 16, x + 16, y + 16), math.degrees(a), math.degrees(a) + 140, fill=WHITE, width=3)

    def _draw_next(self, img, t):
        """'NEXT BALL' ring that fills between balls."""
        if self.ball_t < 0:
            return
        p = min(1.0, (t - self.ball_t - FLY) / max(8.0, self.gap))
        if p <= 0:
            return
        d = ImageDraw.Draw(img)
        cx, cy, r = 262, 68, 30
        d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=(60, 70, 100), width=8)
        col = GOLD if p < 1 else (RED if int(t * 3) % 2 else GOLD)
        d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=col, width=8)
        d.ellipse((cx - 9, cy - 9, cx + 9, cy + 9), fill=(200, 25, 35))
        d.text((306, 42), "NEXT BALL", font=IK(26), fill=WHITE)
        sub = "COMING UP..." if p >= 1 else "GET READY"
        d.text((306, 74), sub, font=IB(20), fill=col if p >= 1 else MUTED)

    def _draw_milestone(self, img, t):
        """Pulsing banner when a batter is close to 50 / 100."""
        best = None
        for b in self.v["crease"]:
            nxt = (b["runs"] // 50 + 1) * 50
            need = nxt - b["runs"]
            if 1 <= need <= 10 and (best is None or need < best[1]):
                best = (b, need, nxt)
        if not best or not self.left:
            return
        b, need, nxt = best
        txt = f"{b['name'].split()[-1].upper()} NEEDS {need} FOR {nxt}"
        d = ImageDraw.Draw(img)
        f = fit(d, txt, IK, 30, 470)
        w = d.textlength(txt, font=f) + 40
        x, y = 66, CARD_Y0 + 280 + int(4 * math.sin(t * 1.1))
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        g = int(4 + 6 * pulse)
        d.rounded_rectangle((x - g, y - g, x + w + g, y + 48 + g), 24 + g, fill=(255, int(150 + 60 * pulse), 40))
        d.rounded_rectangle((x, y, x + w, y + 48), 24, fill=GOLD)
        d.text((x + 20, y + 8), txt, font=f, fill=NAVY)

    def _draw_stinger(self, img, age):
        """End-of-over swipe: team-colour bands with both logos sweep across."""
        teams = [x["name"] for x in self.info.get("teams", [])][:2] or [self.v["bat_team"], self.v["bowl_team"]]
        k = age / 1.3
        if k < 0.3:
            lead = -100 + (W + 500) * ease(k / 0.3)
        elif k < 0.7:
            lead = W + 400
        else:
            lead = W + 400 + 3400 * ((k - 0.7) / 0.3) ** 2
        d = ImageDraw.Draw(img)
        for i, (w, col) in enumerate(((3000, self.tc(teams[0], 0)), (2800, self.tc(teams[-1], 1)), (2600, NAVY))):
            x = lead - i * 120
            d.polygon([(x, 0), (x - w, 0), (x - w - 350, SB_Y), (x - 350, SB_Y)], fill=col)
        if 0.3 <= k < 0.7:
            for j, tm in enumerate(teams):
                lg = self.logo(tm, 110)
                img.paste(lg, (560 + j * 580, 250), lg)
            s = f"END OF OVER {self.card_over_no}" if getattr(self, "card_over_no", None) else "END OF OVER"
            f = A(110)
            d.text((960 - d.textlength(s, font=f) / 2, 520), s, font=f, fill=WHITE, stroke_width=4, stroke_fill=NAVY)
            d.text((960 - d.textlength("VS", font=A(80)) / 2, 300), "VS", font=A(80), fill=GOLD)

    def _draw_ask(self, img, t):
        """Every few minutes: ask viewers to comment (keeps them in the chat)."""
        if t - self.ask_t >= ASK_EVERY and t - self.ev_t > POP + 1 and t - self.spot_t > SPOT_FOR + 1:
            self.ask_t, self.ask_i = t, self.ask_i + 1
        age = t - self.ask_t
        if not (0 <= age < ASK_FOR):
            return
        teams = [x["name"] for x in self.info.get("teams", [])][:2]
        ab = ["".join(w[0] for w in tm.split()[:3]).upper() for tm in teams] or ["A", "B"]
        asks = [("WHO WINS TODAY?", f"COMMENT {ab[0]} OR {ab[-1]}"),
                ("NEXT BALL: DOT, 4 OR 6?", "COMMENT YOUR GUESS"),
                ("FINAL SCORE?", "COMMENT YOUR PREDICTION")]
        q, a = asks[self.ask_i % len(asks)]
        k = ease(age / 0.5) * (1 - ease((age - ASK_FOR + 0.5) / 0.5))
        x = int(1310 + 620 * (1 - k))
        y = 548
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((x, y, x + 570, y + 160), 28, fill=WHITE, outline=GOLD, width=5)
        d.polygon([(x + 60, y + 160), (x + 110, y + 160), (x + 50, y + 195)], fill=WHITE)
        d.text((x + 28, y + 18), q, font=fit(d, q, A, 50, 440), fill=NAVY)
        d.text((x + 28, y + 92), a, font=fit(d, a, IK, 32, 440), fill=RED)
        by = y + 70 + 12 * math.sin(t * 8)   # bouncing arrow pointing down to the comments
        d.polygon([(x + 500, by), (x + 548, by), (x + 548, by + 30), (x + 566, by + 30), (x + 524, by + 70),
                   (x + 482, by + 30), (x + 500, by + 30)], fill=RED)

    def _draw_over(self, img, t):
        sp, balls = self.card_v
        age = t - self.card_t - 0.7
        k = ease(age / 0.4) * (1 - ease((age - POP + 1.1) / 0.4))
        y = int(200 + 500 * (1 - k))
        img.paste(sp, (680, y), sp)
        d = ImageDraw.Draw(img)
        n = len(balls[:8])
        for i, b in enumerate(balls[:8]):
            sc = back((age - 0.4 - i * 0.18) / 0.35)
            if sc <= 0:
                continue
            cx = 960 - (n - 1) * 33 + i * 66
            r = int(28 * sc)
            col = {"4": BLUE, "6": GOLD, "W": RED}.get(b, (40, 50, 80))
            d.ellipse((cx - r, y + 340 - r, cx + r, y + 340 + r), fill=col, outline=WHITE, width=2)
            if sc > 0.7:
                f = A(32) if len(b) <= 1 else IB(18)
                d.text((cx - d.textlength(b, font=f) / 2, y + 340 - (22 if len(b) <= 1 else 11)), b, font=f,
                       fill=NAVY if b == "6" else WHITE)

    def _prematch(self, t):
        img = self.bg.copy()
        self._ambient(img, t)
        img.paste(self.top, (0, 0), self.top)
        teams = [x["name"] for x in self.info.get("teams", [])][:2]
        d = ImageDraw.Draw(img)
        # big tournament logo with a turning ring of light
        lg = self.s.league_logo
        cx, cy = 960, 430
        for i in range(12):
            a = math.radians(i * 30 + t * 40)
            x, y = cx + 210 * math.cos(a), cy + 210 * math.sin(a)
            r = 10 + 4 * math.sin(t * 3 + i)
            d.ellipse((x - r, y - r, x + r, y + r), fill=GOLD)
        if lg is not None:
            l2 = lg.copy()
            s = int(300 * (1 + 0.03 * math.sin(t * 2)))
            l2.thumbnail((s, s))
            img.paste(l2, (cx - l2.width // 2, cy - l2.height // 2), l2)
        for i, tm in enumerate(teams):
            k = ease((t - 0.2) / 0.8)
            col, dark = self.tc(tm, 0), self.tc(tm, 1)
            x0 = 60 if i == 0 else W - 620
            x = x0 + (-800 if i == 0 else 800) * (1 - k)
            d.rounded_rectangle((x, 250, x + 560, 610), 30, fill=dark, outline=col, width=6)
            lgo = self.logo(tm, 100)
            img.paste(lgo, (int(x + 280 - 104), 270), lgo)
            nm = tm.upper()
            f = fit(d, nm, A, 60, 520)
            d.text((x + 280 - d.textlength(nm, font=f) / 2, 500), nm, font=f, fill=WHITE)
        d.text((960 - d.textlength("VS", font=A(90)) / 2, 640), "VS", font=A(90), fill=GOLD, stroke_width=3, stroke_fill=NAVY)
        st = getattr(self, "pre_start", None)
        left = int(st - time.time()) if st else None
        txt = (f"STARTS IN {left // 60:02d}:{left % 60:02d}" if left and left > 0 else "STARTING SOON")
        f = IK(64)
        w2 = d.textlength(txt, font=f)
        d.rounded_rectangle((W / 2 - w2 / 2 - 40, 790, W / 2 + w2 / 2 + 40, 880), 24, fill=NAVY, outline=GOLD, width=4)
        d.text((W / 2 - w2 / 2, 798), txt, font=f, fill=GOLD)
        desc = (self.info.get("description") or "").split(" at ")[0]
        if desc:
            d.text((960 - d.textlength(desc, font=IB(28)) / 2, 900), desc, font=fit(d, desc, IB, 28, 1500), fill=WHITE)
        self._draw_ticker(img, t)
        return img

    def frame(self, t):
        if self.cur is None:
            return None
        if self.cur.kind == "prematch" or self.v is None:
            if self.cur.kind == "prematch":
                return self._prematch(t).tobytes()
            if self.v is None:
                return None
        if self.ev_sprites is not None and 0 <= t - self.ev_t < POP:
            img = self.bg.copy()
            self._draw_event(img, t)
            self._draw_bug(img, t)
            self._draw_ticker(img, t)
            shake = 0
            if self.ev_kind in ("six", "wicket") and t - self.ev_t < 0.5:
                shake = int(14 * (1 - (t - self.ev_t) / 0.5) * math.sin((t - self.ev_t) * 60))
            if shake:
                img = ImageChops.offset(img, shake, -shake // 2)
            return img.tobytes()
        self._maybe_spotlight(t)
        return self._compose(t).tobytes()
