"""Template 2 ("AH broadcast"): a TV-style live screen built around the players.

  - left: the hero, a big photo of the striker (then the bowler) on a slanted slab in his team's colours,
    with his name and numbers in huge type; the photo drifts and the hero changes with a wipe,
  - right: the data scenes of template 1 (runs per over, worm, partnership, win chance, this ball...) in a
    new slanted glass panel, and under it the live commentary caption,
  - bottom: one broadcast score bug: team, score, both batters, the bowler, this over, and a gold strip with
    the chase / run rate and the win bar,
  - top: LIVE and the channel name, the match and its format.
SIX / FOUR / WICKET moments, end of over, player in focus and the pre-match screen come from TV / T1.
LIVE_STYLE=t2 picks it.
"""
import math
import os
import re

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from live import t1 as T
from live.screen import A, IB, IK, W, H, short
from live.tv import WHITE, NAVY, GOLD, RED, ease, back, fit, circle, text_on

BRAND = os.environ.get("LIVE_BRAND", "AH CRICKET")
INK = (6, 10, 22)
GLASS = (8, 12, 28, 228)
HX, HY, HW, HH = 0, 96, 900, 772          # hero area
PHW, PHH = 720, 900                      # hero photo
PLATE = 330                              # name plate height
CAP_Y = 776                              # commentary caption (bottom of the right column)
TILE_Y = CAP_Y - 16 - 130                # three stat tiles
SX, SCALE = 905, 0.79                    # data panel (template 1 scenes, scaled)
SW, SH = int(T.PW * SCALE), int(T.PH * SCALE)
SY = TILE_Y - 16 - SH
BUG_Y = 878                              # score bug
STRIP_Y = BUG_Y + 118
TICK_Y = 1046
HERO_BAT, HERO_BOWL = 15.0, 9.0
SLANT = 34


def slab(w, h, fill, slant=SLANT, left=True, right=True):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    a = slant if left else 0
    b = slant if right else 0
    ImageDraw.Draw(im).polygon([(a, 0), (w, 0), (w - b, h), (0, h)], fill=fill)
    return im


class T2(T.T1):
    def __init__(self, screen, info):
        super().__init__(screen, info)
        self.header = self._header()
        self.hero = {}
        self.hero_prev = None
        self._vign = self._vignette()

    # ---------- background: the night crowd, darker at the edges ----------
    @staticmethod
    def _vignette():
        m = Image.new("L", (W // 8, H // 8), 0)
        ImageDraw.Draw(m).ellipse((-W // 16, -H // 10, W // 8 + W // 16, H // 8 + H // 10), fill=255)
        m = m.filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR)
        return ImageOps.invert(m).point(lambda a: int(a * 0.75))

    def _bg(self, t):
        img = super()._bg(t)
        img.paste(INK, (0, 0, W, H), self._vign)
        return img

    # ---------- top bar ----------
    def _header(self):
        im = Image.new("RGBA", (W, 96), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        teams = [x["name"] for x in self.info.get("teams", [])][:2]
        title = " v ".join(teams).upper() if len(teams) == 2 else (self.info.get("title") or "").upper()
        fmt = (self.info.get("description") or self.info.get("format") or "").split(",")[0].split("(")[0].strip().upper()
        venue = (self.info.get("venue") or "").split(",")[0].upper()
        two = len(teams) == 2 and all(self.s.team_logo.get(n) is not None for n in teams)
        right = fmt if two else "  ·  ".join(x for x in (fmt, venue) if x)   # big team names need the room
        x1 = W - 40
        if right:
            f = IK(24)
            tw = d.textlength(right, font=f)
            d.text((x1, 58), right, font=f, fill=GOLD, anchor="rm")
            x1 -= tw + 30
        tl = [self.s.team_logo.get(n) for n in teams]
        lgw = 92 if two else 0
        lb = self.s.league_logo
        if lb is not None:            # tournament logo, white badge, right of the brand chip
            x = lb.copy()
            x.thumbnail((150, 74))
            bx0 = 214 + d.textlength(BRAND, font=A(40)) + 70
            d.rounded_rectangle((bx0, 12, bx0 + x.width + 24, 88), 14, fill=(255, 255, 255, 245))
            im.paste(x, (int(bx0 + 12), int(50 - x.height / 2)), x)
        if lgw:
            names = [x.upper() for x in teams]
            f = fit(d, names[0] + " V " + names[1], A, 60, x1 - 560 - 2 * lgw)
            w2 = d.textlength(names[1], font=f)
            vw = d.textlength("  V  ", font=f)
            w1 = d.textlength(names[0], font=f)
            x = x1 - w2
            d.text((x, 56), names[1], font=f, fill=WHITE, anchor="lm")
            self._paste_fit(im, tl[1], x - lgw - 12, 2, lgw)
            x -= lgw + 12 + vw
            d.text((x + vw / 2, 56), "V", font=f, fill=GOLD, anchor="mm")
            x -= w1 + lgw + 24
            self._paste_fit(im, tl[0], x, 2, lgw)
            d.text((x + lgw + 12, 56), names[0], font=f, fill=WHITE, anchor="lm")
        else:
            f = fit(d, title, A, 40, x1 - 700)
            d.text((x1, 56), title, font=f, fill=WHITE, anchor="rm")
        # brand: LIVE chip + channel name on a dark chip
        bw = d.textlength(BRAND, font=A(40))
        d.polygon([(196, 30), (226 + bw + 24, 30), (212 + bw + 24, 86), (182, 86)], fill=INK + (240,))
        d.text((214, 57), BRAND, font=A(40), fill=WHITE, anchor="lm")
        d.rectangle((214, 78, 214 + bw, 82), fill=GOLD)
        return im

    @staticmethod
    def _paste_fit(im, lg, x, y, size):
        if lg is None:
            return
        lg = lg.copy()
        lg.thumbnail((size, size))
        im.paste(lg, (int(x + (size - lg.width) / 2), int(y + (size - lg.height) / 2)), lg)

    # ---------- every few minutes: a big "team v team" slide over the data panel ----------
    MATCHUP_EVERY, MATCHUP_FOR = 150.0, 8.0

    def _matchup_card(self):
        if getattr(self, "_mcard", None) is not None:
            return self._mcard
        teams = self.info.get("teams", [])[:2]
        w, h = W - SX - 30, BUG_Y - 120 - 12
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        s = SLANT
        d.polygon([(s, 0), (w, 0), (w - s, h), (0, h)], fill=(6, 10, 26, 255))
        d.polygon([(s, 0), (w, 0), (w - 2, 10), (s - 2, 10)], fill=GOLD)
        for i, t in enumerate(teams):       # each half in the team's colour (blended, the card stays solid)
            col = self.tc(t["name"], 0)
            x0 = s + 10 if i == 0 else w / 2 + 10
            lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(lay).polygon([(x0 + 20, 40), (x0 + w / 2 - 60, 40), (x0 + w / 2 - 80, h - 150), (x0, h - 150)],
                                        fill=col + (110,))
            im = Image.alpha_composite(im, lay)
        d = ImageDraw.Draw(im)
        lb = self.s.league_logo
        if lb is not None:
            x = lb.copy()
            x.thumbnail((190, 150))
            bw, bh = x.width + 40, x.height + 30
            d.rounded_rectangle((w / 2 - bw / 2, 26, w / 2 + bw / 2, 26 + bh), 22, fill=(255, 255, 255, 250))
            im.paste(x, (int(w / 2 - x.width / 2), 41), x)
        for i, t in enumerate(teams):
            cx = w * (0.26 if i == 0 else 0.74)
            self._paste_fit(im, self.s.team_logo.get(t["name"]), cx - 150, 190, 300)
            nm = t["name"].upper()
            d.text((cx, 540), nm, font=fit(d, nm, A, 54, w / 2 - 80), fill=WHITE, anchor="mm")
            sc = (t.get("score") or "").split("(")[0].strip()
        d.text((w / 2, 340), "VS", font=A(110), fill=GOLD, anchor="mm", stroke_width=4, stroke_fill=(0, 0, 0))
        fmt = (self.info.get("description") or self.info.get("format") or "").split(",")[0].split("(")[0].strip().upper()
        if fmt:
            d.text((w / 2, h - 90), fmt, font=fit(d, fmt, A, 60, w - 200), fill=GOLD, anchor="mm")
        self._mcard = im
        return im

    def _draw_matchup(self, img, t):
        k = t % self.MATCHUP_EVERY
        if t < 30 or k > self.MATCHUP_FOR:
            return
        card = self._matchup_card()
        a = min(1.0, k / 0.45, (self.MATCHUP_FOR - k) / 0.45)
        x = int(SX + (1 - ease(max(0.0, min(1.0, a)))) * (W - SX))
        img.paste(card, (x, 112), card)

    def _draw_live(self, img, t):
        d = ImageDraw.Draw(img)
        d.polygon([(40, 30), (196, 30), (182, 86), (26, 86)], fill=RED)
        on = int(t * 2) % 2 == 0
        d.ellipse((50, 48, 70, 68), fill=WHITE if on else (255, 160, 160))
        d.text((82, 58), "LIVE", font=A(40), fill=WHITE, anchor="lm")

    # ---------- right panel: template 1's scenes, new skin, scaled ----------
    def _shell(self, title, right=""):
        im = Image.new("RGBA", (T.PW, T.PH), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        s = int(SLANT / SCALE)
        d.polygon([(s, 0), (T.PW, 0), (T.PW - s, T.PH), (0, T.PH)], fill=GLASS)
        d.polygon([(s, 0), (T.PW, 0), (T.PW - 2, 8), (s - 2, 8)], fill=GOLD)
        d.text((s + 26, 46), title, font=A(38), fill=GOLD, anchor="lm")
        if right:
            d.text((T.PW - s - 30, 46), right.upper(), font=fit(d, right.upper(), IK, 24, 600), fill=WHITE, anchor="rm")
        d.line((s + 10, 76, T.PW - s - 20, 76), fill=(255, 255, 255, 40), width=2)
        return im, d

    def _draw_panel(self, img, t):
        cv = Image.new("RGBA", (T.PX0 + T.PW, T.PY0 + T.PH), (0, 0, 0, 0))
        T.T1._draw_scenes(self, cv, t)
        cv = cv.crop((T.PX0, T.PY0, T.PX0 + T.PW, T.PY0 + T.PH)).resize((SW, SH), Image.BILINEAR)
        img.paste(cv, (SX, SY), cv)

    # ---------- three stat tiles under the panel ----------
    def _tiles(self, v):
        tiles = []
        pr, pb, _ = v.get("partnership") or (0, 0, [])
        tiles.append(("PARTNERSHIP", f"{pr}", f"off {pb} balls"))
        if v.get("rrr") is not None:
            tiles.append(("RUN RATE", f"{v['crr']:.2f}", f"needed {v['rrr']:.2f}"))
        elif v.get("projected"):
            tiles.append(("PROJECTED", f"{v['projected']}", f"run rate {v['crr']:.2f}"))
        else:
            tiles.append(("RUN RATE", f"{v['crr']:.2f}", f"{v['overs']} overs"))
        if v.get("fow"):
            wk, runs, who, sc = v["fow"][-1]
            tiles.append(("LAST WICKET", f"{runs}/{wk}", f"{who.split()[-1]} {sc}"))
        elif v.get("top_bowl"):
            b = v["top_bowl"]
            tiles.append(("BEST BOWLER", f"{b['wkts']}-{b['runs']}", b["name"].split()[-1]))
        n = len(tiles)
        tw = (SW - 16 * (n - 1)) // n
        im = Image.new("RGBA", (SW, 130), (0, 0, 0, 0))
        for i, (k, big, small) in enumerate(tiles):
            x = i * (tw + 16)
            sl = slab(tw, 130, GLASS, slant=20)
            im.paste(sl, (x, 0), sl)
            d = ImageDraw.Draw(im)
            d.polygon([(x + 20, 0), (x + tw, 0), (x + tw - 1, 5), (x + 19, 5)], fill=self.tc(v["bat_team"], 0))
            d.text((x + 34, 32), k, font=IK(20), fill=GOLD, anchor="lm")
            d.text((x + 32, 82), big, font=fit(d, big, A, 56, tw - 60), fill=WHITE, anchor="lm")
            bx = x + 44 + d.textlength(big, font=fit(d, big, A, 56, tw - 60))
            d.text((bx, 90), small, font=fit(d, small, IB, 22, x + tw - bx - 24), fill=(180, 190, 215), anchor="lm")
        return im

    def _draw_tiles(self, img, t):
        if getattr(self, "_tiles_v", None) is not self.v:
            self._tiles_v, self._tiles_im = self.v, self._tiles(self.v)
        k = ease((t - self.ball_t) / 0.5) if t - self.ball_t < 0.6 else 1
        im = self._tiles_im
        img.paste(im, (SX + int(30 * (1 - k)), TILE_Y), im)

    # ---------- commentary caption ----------
    def _draw_caption(self, img, t):
        v = self.v
        d = ImageDraw.Draw(img)
        x0, x1, y0, y1 = SX, SX + SW, CAP_Y, CAP_Y + 92
        img.paste(slab(x1 - x0, y1 - y0, (250, 250, 252, 245)), (x0, y0), slab(x1 - x0, y1 - y0, (250, 250, 252, 245)))
        chip = slab(200, y1 - y0, (0, 150, 80, 255))
        img.paste(chip, (x0, y0), chip)
        d.text((x0 + 100, y0 + 46), v["overs"], font=fit(d, v["overs"], A, 54, 150), fill=WHITE, anchor="mm")
        if self.line:
            age = t - self.line_t
            f = fit(d, self.line, IB, 32, x1 - x0 - 280)
            n = int(age * 80) + 1
            shown = self.line[:n]
            cur = "|" if n < len(self.line) and int(t * 4) % 2 else ""
            d.text((x0 + 226, y0 + 46), shown + cur, font=f, fill=INK, anchor="lm")

    # ---------- hero: striker, then bowler ----------
    def _hero(self, name, team, label, big, small, stats, accent):
        col, dark = self.tc(team, 0), self.tc(team, 1)
        base = Image.new("RGBA", (HW, HH), (0, 0, 0, 0))
        d = ImageDraw.Draw(base)
        shape = [(0, 40), (HW - 120, 40), (HW - 300, HH), (0, HH)]
        d.polygon(shape, fill=dark + (235,))
        d.polygon([(HW - 120, 40), (HW - 84, 40), (HW - 264, HH), (HW - 300, HH)], fill=col + (255,))
        ab = self.abbr(team)
        wm = Image.new("L", (HW, HH), 0)
        ImageDraw.Draw(wm).text((30, HH - 40), ab, font=A(470), fill=46, anchor="ls")
        base.paste(WHITE, (0, 0), ImageChops.multiply(wm, base.getchannel("A")))
        ph = self._hero_photo(name, team, PHW + 60, PHH + 40).convert("RGB")
        ph = ImageEnhance.Contrast(ImageEnhance.Color(ph).enhance(1.12)).enhance(1.06)
        m = Image.new("L", (PHW, PHH), 255)
        md = ImageDraw.Draw(m)
        for i in range(220):                      # fade the right edge and the bottom
            md.line((PHW - 1 - i, 0, PHW - 1 - i, PHH), fill=int(255 * i / 220))
        fb = Image.linear_gradient("L").resize((PHW, 300))
        m.paste(ImageChops.multiply(m.crop((0, PHH - 300, PHW, PHH)), ImageOps.invert(fb)), (0, PHH - 300))
        clip = Image.new("L", (PHW, PHH), 0)            # the photo stays inside the slanted slab
        oy = HH - PHH - 20
        ImageDraw.Draw(clip).polygon([(x - 10, y - oy) for x, y in shape], fill=255)
        m = ImageChops.multiply(m, clip)
        # name plate
        pl = Image.new("RGBA", (HW, PLATE), (0, 0, 0, 0))
        p = ImageDraw.Draw(pl)
        p.polygon([(0, 70), (HW - 150, 70), (HW - 200, PLATE), (0, PLATE)], fill=(4, 8, 20, 235))
        p.polygon([(0, 64), (HW - 148, 64), (HW - 150, 72), (0, 72)], fill=accent)
        lw = p.textlength(label, font=IK(26)) + 36
        p.polygon([(30, 20), (30 + lw + 16, 20), (30 + lw, 64), (14, 64)], fill=accent)
        p.text((30 + lw / 2 + 4, 42), label, font=IK(26), fill=text_on(accent), anchor="mm")
        lg = self.logo(team, 30)
        pl.paste(lg, (int(52 + lw), 16), lg)
        parts = name.split(" ", 1)
        first, last = (parts[0], parts[1]) if len(parts) == 2 else ("", name)
        p.text((34, 100), first.upper(), font=IB(32), fill=(215, 222, 240), anchor="lm")
        p.text((30, 162), last.upper(), font=fit(p, last.upper(), A, 92, HW - 260), fill=WHITE, anchor="lm")
        p.line((34, 214, HW - 240, 214), fill=(255, 255, 255, 50), width=2)
        bf = A(84)
        p.text((34, 270), big, font=bf, fill=GOLD, anchor="lm")
        bx = 34 + p.textlength(big, font=bf) + 14
        p.text((bx, 284), small, font=IB(30), fill=(210, 215, 235), anchor="lm")
        sx = max(bx + p.textlength(small, font=IB(30)) + 40, 330)
        for i, (k, s) in enumerate(stats[:3]):
            x = sx + i * 105
            if x + 80 > HW - 220:
                break
            p.text((x, 258), str(s), font=A(44), fill=WHITE, anchor="lm")
            p.text((x, 298), k, font=IK(16), fill=(160, 170, 200), anchor="lm")
        return dict(base=base, ph=ph, mask=m, plate=pl)

    def _hero_photo(self, name, team, w, h):
        """The player's photo; without one, his team's logo big on the team colours (never an empty shape)."""
        from bot import players as PL
        from live.screen import country
        c = country(team)
        if PL.get(name, c and c.title(), fetch=False)[0] or PL.get(name, team, fetch=False)[0]:
            return self.photo(name, team, w, h)
        col, dark = self.tc(team, 0), self.tc(team, 1)
        im = Image.new("RGB", (w, h), dark)
        d = ImageDraw.Draw(im)
        for y in range(h):
            a = max(0.0, 1 - y / h)
            d.line((0, y, w, y), fill=tuple(int(dk + (cc - dk) * 0.45 * a) for dk, cc in zip(dark, col)))
        lg = self.s.team_logo.get(team)
        if lg is not None:
            x = lg.copy()
            x.thumbnail((int(w * 0.62), int(h * 0.42)))
            im.paste(x, (int(w * 0.42 - x.width / 2), int(h * 0.3 - x.height / 2)), x)
        return im

    def _cards_t1(self, v, t):
        out = {}
        st = next((b for b in v["crease"] if b.get("striker")), v["crease"][0] if v["crease"] else None)
        if st:
            sr = st["runs"] * 100 / st["balls"] if st["balls"] else 0
            out["bat"] = self._hero(st["name"], v["bat_team"], "ON STRIKE" if st.get("striker") else "BATTING",
                                    str(st["runs"]), f"({st['balls']})",
                                    [("4s", st.get("fours", 0)), ("6s", st.get("sixes", 0)), ("SR", f"{sr:.0f}")], GOLD)
        bw = v.get("bowler") or {}
        if bw.get("name"):
            ovs = bw.get("overs", 0)
            econ = bw["runs"] / (int(ovs) + (ovs - int(ovs)) * 10 / 6) if ovs else 0
            out["bowl"] = self._hero(bw["name"], v["bowl_team"], "BOWLING", f"{bw['wkts']}-{bw['runs']}",
                                     f"({ovs:g} ov)", [("ECON", f"{econ:.1f}"), ("DOTS", bw.get("dots", 0))],
                                     self.tc(v["bowl_team"], 0))
        return out

    def _draw_hero(self, img, t):
        if not self.cards:
            return
        cyc = HERO_BAT + HERO_BOWL
        ph_ = t % cyc
        which = "bat" if ph_ < HERO_BAT or "bowl" not in self.cards else "bowl"
        if which not in self.cards:
            which = next(iter(self.cards))
        h = self.cards[which]
        since = ph_ if which == "bat" else ph_ - HERO_BAT
        if len(self.cards) < 2:
            since = 9
        k = ease(since / 0.7)                       # slides in from the left at each change
        dx = int(-HW * 0.55 * (1 - k))
        img.paste(h["base"], (HX + dx, HY), h["base"])
        drift = (math.sin(t * 0.13) + 1) * 30      # slow camera drift over the photo
        crop = h["ph"].crop((int(drift), int(drift / 3), int(drift) + PHW, int(drift / 3) + PHH))
        py = HY + HH - PHH - 20
        img.paste(crop, (HX + dx - 10, py), h["mask"])
        k2 = ease((since - 0.25) / 0.6)
        img.paste(h["plate"], (HX + int(-HW * (1 - k2)), HY + HH - PLATE), h["plate"])
        if since < 0.35:                             # white flash line on the wipe
            d = ImageDraw.Draw(img)
            x = HX + dx + HW - 120
            d.polygon([(x, HY + 40), (x + 14, HY + 40), (x - 166, HY + HH), (x - 180, HY + HH)], fill=WHITE)
        if which == "bat":
            self._milestone_t2(img, t)

    def _milestone_t2(self, img, t):
        st = next((b for b in (self.v or {}).get("crease", []) if b.get("striker")), None)
        if not st:
            return
        nxt = (st["runs"] // 50 + 1) * 50
        need = nxt - st["runs"]
        if not 1 <= need <= 10:
            return
        txt = f"NEEDS {need} FOR {nxt}"
        d = ImageDraw.Draw(img)
        w = d.textlength(txt, font=IK(26)) + 44
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        x, y = 420, HY + HH - PLATE + 16
        g = int(2 + 5 * pulse)
        d.rounded_rectangle((x - g, y - g, x + w + g, y + 46 + g), 23 + g, fill=(255, int(140 + 60 * pulse), 40))
        d.rounded_rectangle((x, y, x + w, y + 46), 23, fill=GOLD)
        d.text((x + w / 2, y + 23), txt, font=IK(26), fill=NAVY, anchor="mm")

    # ---------- the score bug ----------
    def _bar(self, v):
        bw_, bh = W - 80, 116
        im = slab(bw_, bh, (6, 10, 24, 240), slant=0)
        d = ImageDraw.Draw(im)
        bc, bd = self.tc(v["bat_team"], 0), self.tc(v["bat_team"], 1)
        tb = slab(300, bh, bd + (255,), left=False)
        im.paste(tb, (0, 0), tb)
        d.polygon([(300 - SLANT, bh), (300, 0), (310, 0), (310 - SLANT, bh)], fill=bc)
        lg = self.logo(v["bat_team"], 34)
        im.paste(lg, (18, bh // 2 - lg.height // 2), lg)
        ab = self.abbr(v["bat_team"])
        d.text((106, 44), ab, font=fit(d, ab, A, 54, 150), fill=WHITE, anchor="lm")
        sub = f"TARGET {v['target']}" if v.get("target") else f"v {self.abbr(v['bowl_team'])}"
        d.text((108, 90), sub, font=fit(d, sub, IK, 20, 170), fill=(220, 225, 240), anchor="lm")
        x = 620
        for b in v["crease"][:2]:
            on = b.get("striker")
            ph = circle(self.photo(b["name"], v["bat_team"], 84, 84), 84, GOLD if on else (90, 100, 130), 4)
            im.paste(ph, (x, 16), ph)
            last = b["name"].split()[-1].upper()
            d.text((x + 98, 38), last + (" *" if on else ""), font=fit(d, last, IK, 26, 160), fill=WHITE, anchor="lm")
            r = str(b["runs"])
            d.text((x + 98, 82), r, font=A(48), fill=GOLD if on else WHITE, anchor="lm")
            d.text((x + 108 + d.textlength(r, font=A(48)), 88), f"({b['balls']})", font=IB(24), fill=(160, 170, 200),
                   anchor="lm")
            x += 290
        d.line((x - 16, 18, x - 16, bh - 18), fill=(60, 70, 110), width=3)
        bw = v.get("bowler") or {}
        if bw.get("name"):
            wc = self.tc(v["bowl_team"], 0)
            ph = circle(self.photo(bw["name"], v["bowl_team"], 84, 84), 84, wc, 4)
            im.paste(ph, (x, 16), ph)
            last = bw["name"].split()[-1].upper()
            d.text((x + 98, 38), last, font=fit(d, last, IK, 26, 190), fill=WHITE, anchor="lm")
            s = f"{bw['wkts']}-{bw['runs']} ({bw.get('overs', 0):g})"
            d.text((x + 98, 82), s, font=fit(d, s, A, 44, 200), fill=(120, 230, 160), anchor="lm")
        self.over_x = x + 320
        return im

    def _need(self, v):
        im = slab(W - 80, 44, GOLD + (255,), slant=18)
        d = ImageDraw.Draw(im)
        if v.get("target"):
            m = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
            txt = (f"{short(v['bat_team'], 18)} NEED {m.group(1)} RUNS FROM {m.group(2)} BALLS".upper() if m
                   else v.get("need", "").upper())
        else:
            txt = f"{short(v['bat_team'], 18).upper()}  {v['score']}  AFTER {v['overs']} OVERS"
        d.text((36, 22), txt, font=fit(d, txt, IK, 26, 760), fill=INK, anchor="lm")
        rr = f"CRR {v['crr']:.2f}"
        if v.get("rrr") is not None:
            rr = f"RRR {v['rrr']:.2f}   ·   " + rr
        elif v.get("projected"):
            rr += f"   ·   PROJECTED {v['projected']}"
        d.text((W - 640 if v.get("win") is not None else W - 130, 22), rr, font=IK(24), fill=INK, anchor="rm")
        return im

    def _draw_bars(self, img, t):
        v = self.v
        img.paste(self.bar, (40, BUG_Y), self.bar)
        d = ImageDraw.Draw(img)
        # score, counting up when it changes
        k = ease((t - self.score_t) / 0.8)
        runs = v["runs"]
        if self.score_from is not None and k < 1:
            runs = int(round(self.score_from + (v["runs"] - self.score_from) * k))
        s = f"{runs}/{v['wkts']}"
        pulse = 1 + 0.12 * max(0.0, 1 - (t - self.score_t) / 0.6)
        d.text((480, BUG_Y + 48), s, font=fit(d, s, A, int(72 * pulse), 280), fill=WHITE, anchor="mm")
        d.text((480, BUG_Y + 98), f"{v['overs']} OVERS", font=IK(22), fill=GOLD, anchor="mm")
        # this over
        x0 = 40 + getattr(self, "over_x", 1560)
        _, balls = v["this_over"]
        show = balls[-6:] if len(balls) > 6 else balls
        d.text((x0, BUG_Y + 20), "THIS OVER", font=IK(16), fill=(160, 170, 200), anchor="lm")
        for i in range(6):
            bx, by = x0 + 22 + i * 44, BUG_Y + 72
            if i < len(show):
                b = show[i]
                sc = back((t - self.ball_t) / 0.45) if i == len(show) - 1 and t - self.ball_t < 1 else 1
                if sc <= 0:
                    continue
                r = 19 * sc
                d.ellipse((bx - r, by - r, bx + r, by + r), fill=T.ball_col(b))
                if sc > 0.6:
                    d.text((bx, by), b, font=A(24) if len(b) <= 1 else IB(13), fill=WHITE, anchor="mm")
            elif i == len(show):
                a = int(130 + 110 * math.sin(t * 6))
                d.ellipse((bx - 19, by - 19, bx + 19, by + 19), outline=(a, a, a), width=3)
            else:
                d.ellipse((bx - 19, by - 19, bx + 19, by + 19), outline=(60, 70, 100), width=2)
        i = next((j for j, b in enumerate(v["crease"][:2]) if b.get("striker")), None)
        if i is not None:                                   # striker: a ring that pulses round the photo
            g = int(4 + 4 * (0.5 + 0.5 * math.sin(t * 5)))
            x = 40 + 620 + i * 290
            d.ellipse((x - g, BUG_Y + 16 - g, x + 84 + g, BUG_Y + 100 + g), outline=GOLD, width=3)
        g = (t % 8) / 1.2                                   # a shine runs across the bug
        if g < 1:
            x = int(-300 + (W + 600) * g)
            m = Image.new("L", self.bar.size, 0)
            ImageDraw.Draw(m).polygon([(x, 0), (x + 90, 0), (x + 30, 116), (x - 60, 116)], fill=36)
            img.paste(WHITE, (40, BUG_Y, 40 + self.bar.width, BUG_Y + 116), m)
        img.paste(self.need_bar, (40, STRIP_Y), self.need_bar)
        if v.get("win") is not None:
            p = v["win"] / 100
            if self.win_from is not None:
                p = (self.win_from + (v["win"] - self.win_from) * ease((t - self.win_t) / 1.5)) / 100
            x0, x1, y = W - 560, W - 70, STRIP_Y + 9
            bc, wc = self.tc(v["bat_team"], 0), self.tc(v["bowl_team"], 0)
            if bc == wc:
                wc = INK
            d.rounded_rectangle((x0, y, x1, y + 26), 13, fill=wc)
            d.rounded_rectangle((x0, y, x0 + max(26, int((x1 - x0) * p)), y + 26), 13, fill=bc)
            d.text((x0 + 12, y + 13), f"{self.abbr(v['bat_team'])} {round(p * 100)}%", font=IK(18), fill=text_on(bc),
                   anchor="lm")
            d.text((x1 - 12, y + 13), f"{100 - round(p * 100)}% {self.abbr(v['bowl_team'])}", font=IK(18),
                   fill=text_on(wc), anchor="rm")

    # ---------- ticker ----------
    def set_facts(self, facts):
        f = IB(21)
        text = "   •   ".join(x.upper() for x in facts) + f"   •   SUBSCRIBE TO {BRAND} FOR EVERY MATCH LIVE   •   "
        dd = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        w = int(dd.textlength(text, font=f)) + 4
        im = Image.new("RGBA", (w, 32), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 3), text, font=f, fill=(200, 210, 235))
        self.tick = (im, w)

    def _draw_ticker(self, img, t):
        if not self.tick:
            return
        im, w = self.tick
        off = int(t * 90) % w
        for k in range(3):
            x = k * w - off + 40
            if x < W:
                img.paste(im, (x, TICK_Y), im)
        ImageDraw.Draw(img).rectangle((0, TICK_Y, 38, TICK_Y + 32), fill=INK)

    # ---------- frame ----------
    def _compose(self, t):
        img = self._bg(t)
        if self.v is None:
            img.paste(self.header, (0, 0), self.header)
            self._draw_live(img, t)
            return img
        self._draw_hero(img, t)
        img.paste(self.header, (0, 0), self.header)
        self._draw_live(img, t)
        self._draw_panel(img, t)
        self._draw_tiles(img, t)
        self._draw_caption(img, t)
        self._draw_bars(img, t)
        self._draw_ticker(img, t)
        self._draw_matchup(img, t)
        self._draw_ask(img, t)
        if self.card_kind == "over" and 0 <= t - self.card_t < 1.3:
            self._draw_stinger(img, t - self.card_t)
        return img
