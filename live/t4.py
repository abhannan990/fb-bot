"""Template 4 ("AH LIVE"): a bright data-wall live screen. Everything that matters is on screen all the time.

  - top: a big scoreboard: batting side (logo, score, overs) | tournament logo + LAST BALL box | other side,
  - strip: LIVE, channel, run rates, partnership, the chase,
  - left: three player cards (both batters + bowler) with cut-out photos in team colours,
  - centre: scenes that change every few seconds: THIS OVER / LAST OVER, OVER BY OVER bars, AT THIS STAGE,
  - right: win chance (or projected score), then real viewer comments from our YouTube chat; when nobody is
    talking, match facts,
  - bottom: a gold ticker.
Moving all the time: drifting light stripes, pulsing LIVE, the last ball popping in, a flash on every new ball.
No commentary text on screen (the voice carries it). LIVE_STYLE=t4 picks it.
"""
import math
import os
import re

from PIL import Image, ImageDraw, ImageFilter

from live import t1 as T
from live.screen import A, IB, IK, W, H, short
from live.t3 import T3
from live.tv import WHITE, GOLD, RED, ease, back, fit, circle, text_on

BRAND = os.environ.get("LIVE_BRAND", "AH CRICKET")
INK = (8, 10, 30)
TOP_H, STRIP_Y, STRIP_H = 214, 214, 62
BODY_Y, BODY_B = 296, 966
TICK_Y, TICK_H = 984, 64
LX0, LX1 = 26, 566            # left rail (players)
CX0, CX1 = 590, 1330          # centre scenes
RX0, RX1 = 1354, 1894         # right rail
SCENE_EVERY = 8.0
BALL_COL = {"4": (0, 140, 255), "6": (255, 120, 0), "W": (230, 25, 50)}


def ball_col(b):
    if b in BALL_COL:
        return BALL_COL[b]
    if b in ("nb", "wd", "lb", "b") or b.endswith(("nb", "wd", "lb")):
        return (150, 70, 210)
    return (60, 66, 110) if b in ("0", "•", "") else (40, 150, 90)


def grad(w, h, c1, c2, horiz=True):
    g = Image.linear_gradient("L").resize((h, w) if horiz else (w, h))
    if horiz:
        g = g.rotate(90, expand=True).transpose(Image.FLIP_LEFT_RIGHT)
    return Image.composite(Image.new("RGBA", (w, h), c2 + (255,)), Image.new("RGBA", (w, h), c1 + (255,)), g)


def mix(a, b, k):
    return tuple(int(x + (y - x) * k) for x, y in zip(a, b))


def rounded(im, r):
    m = Image.new("L", im.size, 0)
    ImageDraw.Draw(m).rounded_rectangle((0, 0, im.width - 1, im.height - 1), r, fill=255)
    out = im.copy()
    out.putalpha(Image.composite(im.getchannel("A"), m, m) if im.mode == "RGBA" else m)
    return out


class T4(T3):
    def __init__(self, screen, info):
        super().__init__(screen, info)
        teams = [x["name"] for x in info.get("teams", [])][:2]
        self.teams = teams
        self._bgbase = self._make_bg((40, 60, 200), (150, 30, 190))     # bright blue to purple
        self._stripes = self._make_stripes()
        self.base, self.base_v = None, None
        self.top = None
        self.flash_t = -99
        self.facts_list = []

    # ---------- background: vivid team-colour gradient + drifting light stripes ----------
    def _make_bg(self, c1, c2):
        a = mix(c1, (10, 10, 40), 0.35)
        b = mix(c2, (10, 10, 40), 0.35)
        im = grad(W, H, a, b)
        vg = Image.new("L", (W, H), 0)
        ImageDraw.Draw(vg).ellipse((-W * 0.2, -H * 0.3, W * 1.2, H * 1.3), fill=255)
        vg = vg.filter(ImageFilter.GaussianBlur(160))
        dark = Image.new("RGBA", (W, H), (4, 4, 18, 255))
        im = Image.composite(im, dark, vg)
        d = ImageDraw.Draw(im)
        for x in range(0, W, 40):                       # fine dot grid
            for y in range(0, H, 40):
                d.point((x, y), fill=(255, 255, 255))
        return im.convert("RGB")

    @staticmethod
    def _make_stripes():
        w = W * 2
        m = Image.new("L", (w, H), 0)
        d = ImageDraw.Draw(m)
        for i, (x, bw, a) in enumerate(((100, 160, 26), (520, 60, 20), (900, 240, 18), (1500, 90, 26), (2300, 200, 20),
                                        (2900, 70, 24), (3300, 140, 18))):
            d.polygon([(x, 0), (x + bw, 0), (x + bw - 500, H), (x - 500, H)], fill=a)
        return m.filter(ImageFilter.GaussianBlur(10))

    def _bg(self, t):
        img = self._bgbase.copy()
        off = int(t * 40) % W
        img.paste(WHITE, (-off, 0), self._stripes)
        return img

    # ---------- top scoreboard ----------
    def _side_scores(self, v):
        """[(team, big score, small)] for the two sides, in the match's order (left = first team)."""
        out = []
        for tm in self.teams:
            if tm == v["bat_team"]:
                out.append((tm, f"{v['runs']}/{v['wkts']}", f"{v['overs']} OV", True))
            else:
                sc = (v.get("other_score") or "").strip()
                m = re.match(r"(\d+/\d+|\d+)\s*(?:\(([\d.]+)\s*ov\))?", sc)
                if m and sc:
                    out.append((tm, m.group(1), f"{m.group(2)} OV" if m.group(2) else "", False))
                else:
                    out.append((tm, "YET TO BAT", "", False))
        return out

    def _make_top(self, v):
        im = Image.new("RGBA", (W, TOP_H), (0, 0, 0, 0))
        cw0, cw1 = 760, 1160
        for i, (tm, big, small, bat) in enumerate(self._side_scores(v)):
            c, cd = self.tc(tm, 0), self.tc(tm, 1)
            x0, x1 = (0, cw0) if i == 0 else (cw1, W)
            g = grad(x1 - x0, TOP_H, mix(cd, (0, 0, 0), 0.2), mix(c, (0, 0, 0), 0.05)) if i == 0 else \
                grad(x1 - x0, TOP_H, mix(c, (0, 0, 0), 0.05), mix(cd, (0, 0, 0), 0.2))
            im.paste(g, (x0, 0))
            d = ImageDraw.Draw(im)
            d.rectangle((x0, TOP_H - 8, x1, TOP_H), fill=GOLD if bat else (255, 255, 255, 90))
            lg = self.logo(tm, 78)
            lx = x0 + 22 if i == 0 else x1 - 22 - lg.width
            im.paste(lg, (lx, (TOP_H - lg.height) // 2), lg)
            tx = lx + lg.width + 26 if i == 0 else lx - 26
            anc = "l" if i == 0 else "r"
            name = short(tm, 22).upper()
            ink = text_on(c)
            sub = (240, 240, 250) if ink == WHITE else (20, 20, 30)
            d.text((tx, 44), name + ("  ● BATTING" if bat else ""), font=fit(d, name, IK, 30, 470), fill=sub, anchor=anc + "m")
            fb = A(118) if big != "YET TO BAT" else A(70)
            d.text((tx, 130), big, font=fb, fill=ink, anchor=anc + "m", stroke_width=3,
                   stroke_fill=(0, 0, 0) if ink == WHITE else (255, 255, 255))
            if small:
                bw_ = d.textlength(big, font=fb)
                sx = tx + bw_ + 20 if i == 0 else tx - bw_ - 20
                d.text((sx, 150), small, font=A(44), fill=GOLD if ink == WHITE else INK, anchor=anc + "m")
        # centre: tournament logo on a white badge
        d = ImageDraw.Draw(im)
        d.rectangle((cw0, 0, cw1, TOP_H), fill=(10, 12, 34))
        lb = self.s.league_logo
        d.rounded_rectangle((cw0 + 14, 14, cw0 + 196, TOP_H - 14), 22, fill=WHITE)
        if lb is not None:
            x = lb.copy()
            x.thumbnail((164, 170))
            im.paste(x, (cw0 + 105 - x.width // 2, TOP_H // 2 - x.height // 2), x)
        else:
            fm = (self.info.get("format") or "T20").upper()
            d.text((cw0 + 105, TOP_H // 2), fm, font=A(60), fill=INK, anchor="mm")
        return im

    def _draw_bars(self, img, t):              # the top scoreboard: kept on screen during big moments too
        v = self.v
        if v is None:
            return
        if self.top is None or self.top[0] is not v:
            self.top = (v, self._make_top(v))
        img.paste(self.top[1], (0, 0), self.top[1])
        d = ImageDraw.Draw(img)
        # LAST BALL box: pops on every ball
        _, balls = v["this_over"]
        last = balls[-1] if balls else (v["last_over"][1][-1] if v["last_over"][1] else "")
        x0, x1, y0, y1 = 970, 1146, 14, TOP_H - 14
        col = ball_col(last) if last else (60, 66, 110)
        age = t - self.ball_t
        k = back(age / 0.45) if 0 <= age < 0.6 else 1
        pad = int((1 - k) * 40)
        d.rounded_rectangle((x0 + pad, y0 + pad, x1 - pad, y1 - pad), 22, fill=col)
        if 0 <= age < 1.2 and int(age * 8) % 2 == 0:
            d.rounded_rectangle((x0 - 6, y0 - 6, x1 + 6, y1 + 6), 26, outline=WHITE, width=5)
        txt = {"W": "OUT", "•": "0"}.get(last, last.upper() if last else "-")
        if k > 0.5:
            d.text(((x0 + x1) / 2, (y0 + y1) / 2 - 14), txt, font=fit(d, txt, A, int(110 * min(1, k)), x1 - x0 - 20),
                   fill=WHITE, anchor="mm")
            d.text(((x0 + x1) / 2, y1 - 22), "LAST BALL", font=IK(18), fill=(255, 255, 255), anchor="mm")
        self._draw_strip(img, t)

    # ---------- the strip under the scoreboard ----------
    def _make_strip(self, v):
        im = grad(W, STRIP_H, (190, 20, 110), (90, 30, 200))
        d = ImageDraw.Draw(im)
        bw = d.textlength(BRAND, font=IK(28))
        d.rectangle((180, 0, 180 + bw + 44, STRIP_H), fill=INK)
        d.text((202, STRIP_H // 2), BRAND, font=IK(28), fill=WHITE, anchor="lm")
        x = 180 + bw + 80
        items = [("CRR", f"{v['crr']:.2f}")]
        if v.get("rrr") is not None:
            items.append(("RRR", f"{v['rrr']:.2f}"))
        elif v.get("projected"):
            items.append(("PROJECTED", str(v["projected"])))
        pr, pb, _ = v.get("partnership") or (0, 0, [])
        items.append(("P'SHIP", f"{pr} ({pb})"))
        for k, val in items:
            d.text((x, STRIP_H // 2), k, font=IK(26), fill=(255, 220, 255), anchor="lm")
            x += d.textlength(k, font=IK(26)) + 14
            d.text((x, STRIP_H // 2), val, font=A(40), fill=WHITE, anchor="lm")
            x += d.textlength(val, font=A(40)) + 44
        if v.get("target"):
            m = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
            txt = (f"{self.abbr(v['bat_team'])} NEED {m.group(1)} RUNS IN {m.group(2)} BALLS" if m
                   else v.get("need", "").upper())
        else:
            fow = v.get("fow") or []
            txt = f"LAST WKT: {fow[-1][2].split()[-1].upper()} {fow[-1][3]}" if fow else f"{v['overs']} OVERS"
        d.text((W - 30, STRIP_H // 2), txt, font=fit(d, txt, A, 42, W - x - 60), fill=GOLD, anchor="rm")
        return im

    def _draw_strip(self, img, t):
        v = self.v
        if getattr(self, "_strip", (None,))[0] is not v:
            self._strip = (v, self._make_strip(v))
        img.paste(self._strip[1], (0, STRIP_Y), self._strip[1])
        d = ImageDraw.Draw(img)
        on = 0.5 + 0.5 * math.sin(t * 5)
        d.rectangle((0, STRIP_Y, 180, STRIP_Y + STRIP_H), fill=mix((170, 0, 20), RED, on))
        r = 9 + 3 * on
        d.ellipse((30 - r, STRIP_Y + 31 - r, 30 + r, STRIP_Y + 31 + r), fill=WHITE)
        d.text((52, STRIP_Y + 31), "LIVE", font=A(42), fill=WHITE, anchor="lm")

    # ---------- left: player cards ----------
    def _player_card(self, name, team, big, small, sub, on, role):
        w, h = LX1 - LX0, 212
        c, cd = self.tc(team, 0), self.tc(team, 1)
        im = rounded(grad(w, h, mix(cd, (0, 0, 0), 0.25), mix(c, (0, 0, 0), 0.35)), 22)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, 200, h - 1), 22, fill=c + (255,))
        cut = self._cut(name, team)
        if cut is not None:
            ph = cut[0].copy()
            if ph.width > ph.height * 0.95:                 # wide studio crop: keep the head and shoulders centre
                cw = int(ph.height * 0.95)
                ph = ph.crop(((ph.width - cw) // 2, 0, (ph.width + cw) // 2, ph.height))
            ph.thumbnail((196, 206), Image.LANCZOS)
            im.paste(ph, (100 - ph.width // 2, h - ph.height), ph)
        else:
            ph = self.photo(name, team, 196, 206).convert("RGBA")
            im.paste(rounded(ph, 18), (2, 3))
        d.text((222, 40), name.split()[-1].upper() + (" *" if on else ""), font=fit(d, name.split()[-1].upper(), A, 50, 250),
               fill=WHITE, anchor="lm")
        d.text((w - 18, 40), role, font=IK(18), fill=GOLD, anchor="rm")
        d.text((222, 122), big, font=A(96), fill=GOLD if on or role == "BOWLING" else WHITE, anchor="lm")
        bx = 232 + d.textlength(big, font=A(96))
        d.text((bx, 136), small, font=A(40), fill=(210, 215, 235), anchor="lm")
        d.text((222, 188), sub, font=fit(d, sub, IB, 22, w - 240), fill=(225, 230, 245), anchor="lm")
        if on:
            d.rounded_rectangle((0, 0, w - 1, h - 1), 22, outline=GOLD, width=5)
        return im

    def _cards_v(self, v):
        out = []
        for b in v["crease"][:2]:
            sr = b["runs"] * 100 / b["balls"] if b.get("balls") else 0
            out.append(self._player_card(b["name"], v["bat_team"], str(b["runs"]), f"({b['balls']})",
                                         f"4s {b.get('fours', 0)}  ·  6s {b.get('sixes', 0)}  ·  SR {sr:.0f}",
                                         b.get("striker"), "BATTING"))
        bw = v.get("bowler") or {}
        if bw.get("name"):
            ov = float(bw.get("overs") or 0)
            balls = int(ov) * 6 + round((ov % 1) * 10)
            econ = bw["runs"] * 6 / balls if balls else 0
            out.append(self._player_card(bw["name"], v["bowl_team"], f"{bw['wkts']}-{bw['runs']}", f"({ov:g})",
                                         f"ECON {econ:.2f}", False, "BOWLING"))
        return out

    # ---------- centre scenes ----------
    def _p4(self, title, accent):
        w, h = CX1 - CX0, BODY_B - BODY_Y
        im = rounded(grad(w, h, (24, 18, 70), (60, 14, 90), horiz=False), 24)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 70), 24, fill=accent + (255,))
        d.rectangle((0, 40, w - 1, 70), fill=accent + (255,))
        d.text((28, 36), title, font=A(44), fill=text_on(accent), anchor="lm")
        return im, d

    def _s4_overs(self, v):
        """THIS OVER and LAST OVER as big balls."""
        im, d = self._p4("THIS OVER", (0, 190, 120))
        w = im.width
        n, balls = v["this_over"]
        d.text((w - 28, 36), f"OVER {n + 1}" if balls or n else "", font=A(40), fill=WHITE, anchor="rm")
        self._balls(d, balls, (w - 6 * 112 + 18) // 2, 200, 47)
        tot = sum(int(re.sub(r"\D", "", b) or 0) + (1 if b in ("nb", "wd") else 0) for b in balls if b != "W")
        d.text((w // 2, 300), f"{tot} RUNS SO FAR" if balls else "NEW OVER COMING UP", font=A(44), fill=GOLD, anchor="mm")
        ln, lb = v["last_over"]
        if lb:
            d.line((40, 350, w - 40, 350), fill=(255, 255, 255, 50), width=2)
            lt = sum(int(re.sub(r"\D", "", b) or 0) + (1 if b in ("nb", "wd") else 0) for b in lb if b != "W")
            d.text((40, 395), f"LAST OVER", font=A(40), fill=WHITE, anchor="lm")
            d.text((w - 40, 395), f"{lt} RUNS", font=A(40), fill=GOLD, anchor="rm")
            self._balls(d, lb, (w - 6 * 96 + 18) // 2, 480, 39)
        fow = v.get("fow") or []
        if fow:
            wk, runs, who, sc = fow[-1]
            d.rounded_rectangle((40, 560, w - 40, 640), 18, fill=(230, 25, 50, 255))
            d.text((w // 2, 600), f"LAST WICKET: {who.upper()} {sc}  ·  {runs}/{wk}",
                   font=fit(d, f"LAST WICKET: {who.upper()} {sc}  ·  {runs}/{wk}", A, 38, w - 120), fill=WHITE, anchor="mm")
        return im

    @staticmethod
    def _balls(d, balls, x0, y, r):
        show = balls[-6:]
        step = r * 2 + 18
        for i in range(max(6, len(show))):
            x = x0 + r + i * step
            if i < len(show):
                b = show[i]
                d.ellipse((x - r, y - r, x + r, y + r), fill=ball_col(b) + (255,), outline=WHITE, width=3)
                t_ = {"0": "•"}.get(b, b)
                d.text((x, y), t_, font=A(int(r * 1.1)) if len(t_) == 1 else IK(int(r * 0.6)), fill=WHITE, anchor="mm")
            else:
                d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 90), width=3)

    def _s4_manhattan(self, v):
        im, d = self._p4("RUNS EVERY OVER", (255, 140, 0))
        w, h = im.size
        worm = (v.get("worm") or {}).get(v.get("innings", 1)) or []
        per = [b - a for a, b in zip([0] + worm[:-1], worm)]
        if not per:
            d.text((w // 2, h // 2), "FIRST OVER UNDER WAY", font=A(50), fill=WHITE, anchor="mm")
            return im
        n = max(len(per), min(20, v.get("limit", 120) // 6 or 20))
        x0, x1, y0, y1 = 70, w - 30, 110, h - 70
        top = max(12, max(per) + 2)
        for k in range(0, top + 1, 4 if top <= 16 else 6):
            yy = y1 - (y1 - y0) * k / top
            d.line((x0, yy, x1, yy), fill=(255, 255, 255, 30))
            d.text((x0 - 12, yy), str(k), font=IB(18), fill=(200, 200, 230), anchor="rm")
        bw = (x1 - x0) / n
        wk_overs = {}
        for wk, runs, who, sc in v.get("fow") or []:
            o = next((i for i, c in enumerate(worm) if c >= runs), len(worm))
            wk_overs[o] = wk_overs.get(o, 0) + 1
        for i, r in enumerate(per):
            col = (230, 25, 50) if r >= 12 else (255, 150, 0) if r >= 8 else (0, 190, 120) if r >= 4 else (90, 120, 200)
            bx = x0 + i * bw
            d.rounded_rectangle((bx + 3, y1 - (y1 - y0) * r / top, bx + bw - 3, y1), 6, fill=col + (255,))
            if n <= 20:
                d.text((bx + bw / 2, y1 - (y1 - y0) * r / top - 18), str(r), font=IK(18), fill=WHITE, anchor="mm")
            for j in range(wk_overs.get(i, 0)):
                cy = y1 - (y1 - y0) * r / top - 46 - j * 30
                d.ellipse((bx + bw / 2 - 13, cy - 13, bx + bw / 2 + 13, cy + 13), fill=(230, 25, 50, 255), outline=WHITE, width=2)
                d.text((bx + bw / 2, cy), "W", font=IK(14), fill=WHITE, anchor="mm")
        d.text((x0, y1 + 34), "OVERS", font=IK(18), fill=(200, 200, 230), anchor="lm")
        return im

    def _s4_stage(self, v):
        """Chase: where the first side was at the same stage. First innings: run rate and projection."""
        im, d = self._p4("AT THIS STAGE" if v.get("target") else "SCORING", (0, 150, 255))
        w, h = im.size
        worm = v.get("worm") or {}
        ov = v["balls"] // 6
        rows = []
        if v.get("target") and worm.get(1) and ov:
            first = worm[1][min(ov, len(worm[1])) - 1]
            rows.append((self.abbr(v["bat_team"]), f"{v['runs']}/{v['wkts']}", self.tc(v["bat_team"], 0)))
            rows.append((self.abbr(v["bowl_team"]), f"{first}", self.tc(v["bowl_team"], 0)))
            diff = v["runs"] - first
            msg = f"{abs(diff)} RUNS {'AHEAD' if diff >= 0 else 'BEHIND'}" if diff else "LEVEL"
        else:
            rows.append(("RUN RATE", f"{v['crr']:.2f}", (0, 190, 120)))
            if v.get("projected"):
                rows.append(("PROJECTED", str(v["projected"]), (255, 150, 0)))
            msg = f"{v['overs']} OVERS GONE"
        for i, (k, val, col) in enumerate(rows):
            y = 150 + i * 170
            d.rounded_rectangle((40, y, w - 40, y + 140), 24, fill=col + (255,))
            ink = text_on(col)
            d.text((80, y + 70), k, font=A(64), fill=ink, anchor="lm")
            d.text((w - 80, y + 70), val, font=A(100), fill=ink, anchor="rm")
        d.text((w // 2, h - 90), msg + (f" AFTER {ov} OVERS" if v.get("target") and ov else ""), font=A(52), fill=GOLD,
               anchor="mm")
        return im

    def _scenes_t4(self, v):
        out = [self._s4_overs, self._s4_manhattan]
        if v.get("target") or v.get("projected"):
            out.append(self._s4_stage)
        return out

    # ---------- right rail ----------
    def _win_card(self, v):
        w, h = RX1 - RX0, 270
        im = rounded(grad(w, h, (24, 18, 70), (14, 40, 100), horiz=False), 24)
        d = ImageDraw.Draw(im)
        if v.get("win") is not None:
            d.text((28, 38), "WIN CHANCE", font=A(40), fill=WHITE, anchor="lm")
            p = v["win"] / 100
            bc, wc = self.tc(v["bat_team"], 0), self.tc(v["bowl_team"], 0)
            cx, cy, r = 130, 160, 88
            d.ellipse((cx - r, cy - r, cx + r, cy + r), outline=wc, width=26)
            d.arc((cx - r, cy - r, cx + r, cy + r), -90, -90 + 360 * p, fill=bc, width=26)
            d.text((cx, cy - 8), f"{v['win']}%", font=A(52), fill=WHITE, anchor="mm")
            d.text((cx, cy + 38), self.abbr(v["bat_team"]), font=A(26), fill=bc, anchor="mm")
            d.text((w - 28, 120), self.abbr(v["bowl_team"]), font=A(40), fill=wc, anchor="rm")
            d.text((w - 28, 175), f"{100 - v['win']}%", font=A(72), fill=WHITE, anchor="rm")
        else:
            d.text((28, 38), "PROJECTED SCORE", font=A(40), fill=WHITE, anchor="lm")
            pr = v.get("projected")
            d.text((w // 2, 150), str(pr) if pr else "-", font=A(130), fill=GOLD, anchor="mm")
            d.text((w // 2, 238), f"AT {v['crr']:.2f} AN OVER", font=IK(24), fill=WHITE, anchor="mm")
        return im

    def _comments(self):
        try:
            from live import ytstats
            return ytstats.LIVE.recent() if ytstats.LIVE else []
        except Exception:
            return []

    def _draw_feed(self, img, t):
        """Real viewer comments when there are any, else match facts; rotating."""
        x0, y0, x1, y1 = RX0, BODY_Y + 286, RX1, BODY_B
        w, h = x1 - x0, y1 - y0
        cm = self._comments()
        live_chat = bool(cm)
        im = rounded(grad(w, h, (255, 255, 255), (232, 236, 250), horiz=False), 24)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w - 1, 64), 24, fill=(230, 25, 50, 255) if live_chat else (90, 30, 200, 255))
        d.rectangle((0, 34, w - 1, 64), fill=(230, 25, 50, 255) if live_chat else (90, 30, 200, 255))
        d.text((24, 33), "LIVE CHAT" if live_chat else "MATCH FACTS", font=A(38), fill=WHITE, anchor="lm")
        if live_chat:
            on = int(t * 2) % 2 == 0
            d.ellipse((w - 44, 22, w - 24, 42), fill=WHITE if on else (255, 150, 150))
            y = 86
            for who, txt in cm[-4:]:
                d.text((24, y), who, font=IK(22), fill=(200, 20, 60), anchor="la")
                lines = self._wrap(d, txt, IB(24), w - 48)[:2]
                for j, ln in enumerate(lines):
                    d.text((24, y + 30 + j * 30), ln, font=IB(24), fill=INK, anchor="la")
                y += 40 + 30 * len(lines) + 12
                if y > h - 60:
                    break
        else:
            facts = self.facts_list or ["Like the stream if you're watching live"]
            i = int(t // 6) % len(facts)
            k = ease((t % 6) / 0.5)
            lines = self._wrap(d, facts[i].upper(), A(46), w - 130)[:5]
            for j, ln in enumerate(lines):
                d.text((30 + int(60 * (1 - k)), 110 + j * 62), ln, font=A(46), fill=INK, anchor="la")
            for j in range(len(facts[:8])):
                cx = w // 2 - (len(facts[:8]) - 1) * 14 + j * 28
                d.ellipse((cx - 6, h - 34, cx + 6, h - 22), fill=(90, 30, 200) if j == i % 8 else (200, 200, 220))
        img.paste(im, (x0, y0), im)

    @staticmethod
    def _wrap(d, text, f, maxw):
        out, cur = [], ""
        for wd in text.split():
            if cur and d.textlength(cur + " " + wd, font=f) > maxw:
                out.append(cur)
                cur = wd
            else:
                cur = (cur + " " + wd).strip()
        if cur:
            out.append(cur)
        return out

    # ---------- ticker ----------
    def set_facts(self, facts):
        super().set_facts(facts)
        self.facts_list = [f for f in facts if f][:10]
        f = A(34)
        text = "   //   ".join(x.upper() for x in self.facts_list + ["LIKE THE STREAM IF YOU'RE WATCHING LIVE",
                                                                    f"{BRAND}: EVERY BIG MATCH LIVE"]) + "   //   "
        dd = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        w = int(dd.textlength(text, font=f)) + 4
        im = Image.new("RGBA", (w, TICK_H), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, TICK_H // 2), text, font=f, fill=INK, anchor="lm")
        self.tick4 = (im, w)

    def _draw_ticker(self, img, t):
        d = ImageDraw.Draw(img)
        if not hasattr(self, "_tickbg"):
            self._tickbg = grad(W, TICK_H, (255, 200, 0), (255, 150, 0)).convert("RGB")
        img.paste(self._tickbg, (0, TICK_Y))
        tk = getattr(self, "tick4", None)
        if tk:
            im, w = tk
            off = int(t * 110) % w
            for k in range(3):
                x = 250 + k * w - off
                if x < W:
                    img.paste(im, (x, TICK_Y), im)
        d.rectangle((0, TICK_Y, 240, TICK_Y + TICK_H), fill=INK)
        d.text((120, TICK_Y + TICK_H // 2), "LIVE SCORE", font=A(36), fill=GOLD, anchor="mm")
        d.rectangle((0, TICK_Y + TICK_H, W, H), fill=INK)
        venue = (self.info.get("venue") or "").upper()
        lbl = (self.info.get("description") or "").split(",")[0].upper()
        d.text((30, TICK_Y + TICK_H + 16), "  ·  ".join(x for x in (lbl, venue) if x), font=IB(20), fill=(200, 205, 230),
               anchor="lm")

    # ---------- frame ----------
    def _compose(self, t):
        img = self._bg(t)
        v = self.v
        if v is None:
            return img
        if self.base_v is not v:
            self.base_v = v
            self.cards4 = self._cards_v(v)
            self.win4 = self._win_card(v)
            self.scenes4 = [f(v) for f in self._scenes_t4(v)]
            self.flash_t = t
        self._draw_bars(img, t)
        # left: cards slide in, the striker card breathes
        for i, c in enumerate(self.cards4):
            k = ease((t - self.flash_t - i * 0.08) / 0.4) if t - self.flash_t < 1 else 1
            img.paste(c, (LX0 - int(60 * (1 - k)), BODY_Y + i * 229), c)
        # centre: scenes rotate
        if self.scenes4:
            n = len(self.scenes4)
            i = int(t // SCENE_EVERY) % n
            ph = t % SCENE_EVERY
            sc = self.scenes4[i]
            if ph < 0.45:
                k = ease(ph / 0.45)
                prev = self.scenes4[(i - 1) % n]
                img.paste(prev, (CX0 - int((CX1 - CX0 + 40) * k), BODY_Y), prev)
                img.paste(sc, (CX0 + int((CX1 - CX0 + 40) * (1 - k)), BODY_Y), sc)
            else:
                img.paste(sc, (CX0, BODY_Y), sc)
            d = ImageDraw.Draw(img)
            for j in range(n):
                cx = (CX0 + CX1) // 2 - (n - 1) * 16 + j * 32
                d.ellipse((cx - 7, BODY_B - 26, cx + 7, BODY_B - 12), fill=GOLD if j == i else (120, 110, 170))
        img.paste(self.win4, (RX0, BODY_Y), self.win4)
        self._draw_feed(img, t)
        self._draw_ticker(img, t)
        # a light sweep across the board on every new ball
        age = t - self.ball_t
        if 0 <= age < 0.8:
            x = int(-400 + (W + 800) * ease(age / 0.8))
            m = Image.new("L", (300, TOP_H + STRIP_H), 0)
            ImageDraw.Draw(m).polygon([(80, 0), (300, 0), (220, TOP_H + STRIP_H), (0, TOP_H + STRIP_H)], fill=70)
            img.paste(WHITE, (x, 0, x + 300, TOP_H + STRIP_H), m)
        return img
