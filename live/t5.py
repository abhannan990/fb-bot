"""Template 5 ("AH FAN"): a fan-first live screen, made to read on a phone.

  - left: the batter on strike, big (cut-out photo, name, runs and balls), the partner in a small pill,
  - right: the bowler, big (figures, economy),
  - centre: the drama line ("PAKISTAN NEED 38 OFF 22"), the win chance bar, and real viewer comments from our
    YouTube chat with their names (match facts when nobody is talking),
  - bottom: a TV score bar with both sides and THIS OVER ball by ball,
  - top: pulsing LIVE, channel, match title, and a like goal.
Big moments take the whole screen: SIX / FOUR (gold / blue burst, Hindi call), WICKET (red, the batter in grey,
how out), FIFTY / HUNDRED. Moving all the time: floodlight beams, pulsing LIVE, new-ball pops, sliding cards,
falling confetti. LIVE_STYLE=t5 picks it.
"""
import math
import os
import random
import re
import time

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from live.screen import A, IB, IK, W, H, ROOT
from live.t4 import T4, ball_col, grad, mix, rounded
from live.tv import WHITE, GOLD, RED, POP, ease, back, fit, text_on

BRAND = os.environ.get("LIVE_BRAND", "AH CRICKET")
INK = (6, 10, 24)
DEVA = next((p for p in (os.path.join(ROOT, "assets", "fonts", "FreeSansBold.ttf"),
                         "/usr/share/fonts/truetype/freefont/FreeSansBold.ttf") if os.path.exists(p)), None)
HINDI = os.environ.get("LIVE_LANG", "en").lower() in ("hi", "ur")
TOP_Y, TOP_H = 24, 60
CARD_Y, CARD_B = 108, 860           # player cards
LCX0, LCX1 = 30, 530
RCX0, RCX1 = 1390, 1890
MX0, MX1 = 560, 1360               # centre column
BAR_Y, BAR_B = 880, 1052            # score bar
CALL = {"six": ("SIX!", "छक्का", (255, 190, 0)), "four": ("FOUR!", "चौका", (0, 150, 255)),
        "wicket": ("OUT!", "आउट", (230, 30, 50)), "fifty": ("FIFTY!", "पचास", (255, 190, 0)),
        "hundred": ("CENTURY!", "शतक", (255, 190, 0))}
_FONTS = {}


def D(size):
    """Devanagari font (falls back to Anton when the system has none)."""
    if not DEVA:
        return A(size)
    if size not in _FONTS:
        from PIL import ImageFont
        _FONTS[size] = ImageFont.truetype(DEVA, size)
    return _FONTS[size]


def surname(n):
    return (n or "").split()[-1] if n else ""


def overs_to_balls(ov):
    ov = float(ov or 0)
    return int(ov) * 6 + round((ov % 1) * 10)


def box(size, r, c1, c2=None, alpha=235, horiz=False):
    w, h = size
    g = grad(w, h, c1, c2 or c1, horiz=horiz)
    g.putalpha(alpha)
    return rounded(g, r)


def shadow(img, xy, text, font, fill, anchor="la", blur=5, off=(3, 6)):
    """Text with a soft drop shadow (only used on prebuilt layers, not per frame)."""
    L = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(L).text((xy[0] + off[0], xy[1] + off[1]), text, font=font, fill=(0, 0, 0, 190), anchor=anchor)
    img.alpha_composite(L.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).text(xy, text, font=font, fill=fill, anchor=anchor)


class T5(T4):
    def __init__(self, screen, info):
        super().__init__(screen, info)
        self._stadium = self._make_stadium()
        self._beams = self._make_beams()
        self.layer, self.layer_v, self.layer_t = None, None, -99
        self.chat_layer, self.chat_t = None, -99
        self.top5, self.top5_t = None, -99
        self.take = None                 # (kind, base image, sprites)
        self._rays5()                    # made now, so the first big moment does not stall the stream

    # ---------- background: the night stadium, floodlight beams drifting ----------
    def _make_stadium(self):
        p = os.path.join(ROOT, "assets", "venues", "night-crowd.jpg")
        try:
            s = Image.open(p).convert("RGB")
            sc = H / s.height
            s = s.resize((int(s.width * sc) + 1, H), Image.LANCZOS)
            x = (s.width - W) // 2
            s = s.crop((x, 0, x + W, H)).filter(ImageFilter.GaussianBlur(6))
            s = ImageEnhance.Brightness(s).enhance(0.5)
        except Exception:
            s = Image.new("RGB", (W, H), (10, 16, 40))
        tint = grad(W, H, (10, 20, 70), (2, 4, 14), horiz=False).convert("RGB")
        return Image.blend(s, tint, 0.45)

    @staticmethod
    def _make_beams():
        m = Image.new("L", (W + 600, H), 0)
        d = ImageDraw.Draw(m)
        for cx, lean in ((300, 260), (900, -200), (1500, 240), (2100, -260)):
            d.polygon([(cx - 18, 0), (cx + 18, 0), (cx + lean + 230, H), (cx + lean - 230, H)], fill=26)
        return m.filter(ImageFilter.GaussianBlur(36))

    def _bg(self, t):
        img = self._stadium.copy()
        off = int(300 + 300 * math.sin(t * 0.25))
        img.paste((255, 255, 240), (-off, 0), self._beams)
        return img

    # ---------- the people ----------
    @staticmethod
    def trusted(name):
        """Only photos we know are this player: ESPN's own headshot (found by the player's id), the photo on the
        player's Wikipedia page, or one we added by hand. A web search can return the wrong person, and a wrong
        face on a big card is worse than none."""
        try:
            from bot import players as PL
            if PL._own_photo(name):
                return True
            e = PL._index().get(PL.slug(name)) or {}
            if e.get("source") in ("espn", "wikimedia-lead", "wikimedia", "bing-free"):
                return True
            # a web photo only when it passed our face checks (matched the Wikipedia face, or the same face
            # showed up across several search results) and the kit check: those are saved with check "ok..."
            return e.get("source") == "web" and str(e.get("check") or "").startswith("ok")
        except Exception:
            return False

    def _initials(self, name, team, w, h):
        """No trusted photo: the team colours, the flag or logo, and the player's initials, big."""
        c, cd = self.tc(team, 0), self.tc(team, 1)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        r = min(w, h) // 2 - 20
        cx, cy = w // 2, h // 2 + 10
        d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mix(c, (0, 0, 0), 0.25), outline=(255, 255, 255, 220), width=6)
        ini = "".join(p[0] for p in (name or "?").split()[:2]).upper()
        d.text((cx, cy), ini, font=A(int(r * 0.95)), fill=WHITE, anchor="mm")
        fl = self._flag(team, int(r * 0.55))
        if fl is not None:
            im.alpha_composite(fl, (cx + int(r * 0.45), cy + int(r * 0.45)))
        return im

    def _figure(self, name, team, w, h, role="bat"):
        """No trusted photo: a 3D player figure as a team-colour silhouette with a bright rim (clearly not a
        photo of the man), his surname big behind it, and the flag. Better than plain initials on a big card."""
        key = ("fig", role, team, w, h, name)
        cache = self.__dict__.setdefault("_fig_cache", {})
        if key in cache:
            return cache[key]
        c, cd = self.tc(team, 0), self.tc(team, 1)
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        sur = surname(name or "").upper()
        if sur:
            f = fit(d, sur, A, int(h * 0.30), w - 10, 40)
            d.text((w // 2, int(h * 0.40)), sur, font=f, fill=mix(c, WHITE, 0.25) + (70,), anchor="mm")
        p = os.path.join(ROOT, "assets", "figures", "bowler.png" if role == "bowl" else "batter_shot.png")
        try:
            fig = Image.open(p).convert("RGBA")
            s = min(w * 0.95 / fig.width, h * 0.96 / fig.height)
            fig = fig.resize((int(fig.width * s), int(fig.height * s)), Image.LANCZOS)
            a = fig.getchannel("A")
            lum = ImageOps.grayscale(fig.convert("RGB")).point(lambda v: int(60 + v * 0.75))
            top, bot = mix(c, WHITE, 0.45), mix(cd if cd != c else c, (0, 0, 0), 0.55)
            g = grad(fig.width, fig.height, top, bot, horiz=False).convert("RGB")
            body = Image.composite(g, Image.new("RGB", fig.size, (0, 0, 0)), lum).convert("RGBA")
            body.putalpha(a)
            rim = Image.new("RGBA", fig.size, mix(c, WHITE, 0.8) + (255,))
            edge = a.filter(ImageFilter.MaxFilter(7))
            rim.putalpha(edge.point(lambda v: int(v * 0.9)))
            x, y = (w - fig.width) // 2, h - fig.height
            im.alpha_composite(rim, (x, y))
            im.alpha_composite(body, (x, y))
        except Exception as e:
            print("t5 figure failed:", e, flush=True)
            im = self._initials(name, team, w, h)
        fl = self._flag(team, int(min(w, h) * 0.22))
        if fl is not None:
            im.alpha_composite(fl, (w - fl.width - 14, h - fl.height - 14))
        cache[key] = im
        return im

    def _face(self, name, team, w, h, gray=False, role="bat"):
        """Cut-out photo fitted into w x h (bottom aligned); team-colour initials when no trusted photo."""
        from bot import cutout
        im = None
        if not self.trusted(name):
            return self._figure(name, team, w, h, role)
        try:
            im = cutout.get(name)
        except Exception:
            im = None
        if im is not None:
            bb = im.getbbox()
            if bb:
                im = im.crop(bb)
            s = min(w / im.width, h / im.height) * 1.0
            s = max(s, h * 0.92 / im.height) if im.width * h * 0.92 / im.height <= w * 1.25 else s
            im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.LANCZOS)
            if im.width > w:
                x = (im.width - w) // 2
                im = im.crop((x, 0, x + w, im.height))
        else:
            from bot import players as PL
            src, real = PL.photo_or_card(name, None, fetch=False)
            if not real:
                return self._figure(name, team, w, h, role)
            im = ImageOps.fit(src, (w, h), centering=(0.5, 0.3)).convert("RGBA")
        if gray:
            a = im.getchannel("A")
            im = ImageOps.grayscale(im.convert("RGB")).convert("RGBA")
            im.putalpha(a)
        return im

    def _card(self, name, team, role, big, small, sub, w, h, tag_gold=False):
        c, cd = self.tc(team, 0), self.tc(team, 1)
        im = box((w, h), 30, mix(c, (0, 0, 0), 0.15), mix(cd, (0, 0, 0), 0.6))
        face = self._face(name, team, w - 20, h - 150, role="bowl" if role == "BOWLING" else "bat")
        glow = Image.new("RGBA", (w, h), mix(c, WHITE, 0.35) + (0,))
        ga = Image.new("L", (w, h), 0)
        ga.paste(face.getchannel("A"), ((w - face.width) // 2, h - 150 - face.height))
        glow.putalpha(ga.filter(ImageFilter.GaussianBlur(26)).point(lambda v: int(v * 0.8)))
        im.alpha_composite(glow)
        im.alpha_composite(face, ((w - face.width) // 2, h - 150 - face.height))
        d = ImageDraw.Draw(im)
        tw = d.textlength(role, font=IK(24))
        d.rounded_rectangle((20, 20, 20 + tw + 40, 62), 12, fill=GOLD if tag_gold else (255, 255, 255))
        d.text((40, 41), role, font=IK(24), fill=INK, anchor="lm")
        plate = Image.new("RGBA", (w, 160), (0, 0, 0, 0))
        ImageDraw.Draw(plate).rounded_rectangle((0, 0, w - 1, 159), 30, fill=(0, 0, 0, 205))
        ImageDraw.Draw(plate).rectangle((0, 0, w - 1, 40), fill=(0, 0, 0, 205))
        im.alpha_composite(plate, (0, h - 160))
        nm = name.upper()
        d.text((26, h - 132), nm, font=fit(d, nm, IK, 38, w - 52), fill=WHITE, anchor="lm")
        shadow(im, (24, h - 28), big, A(82), GOLD, anchor="ls", blur=3, off=(2, 4))
        bw = d.textlength(big, font=A(82))
        d.text((34 + bw, h - 34), small, font=A(44), fill=(225, 230, 245), anchor="ls")
        if sub:
            d.text((w - 24, h - 40), sub, font=IB(24), fill=(220, 225, 240), anchor="rm")
        return im

    # ---------- centre ----------
    def _drama(self, v):
        """(small line, BIG line, under line) for the centre card."""
        bt = (v["bat_team"] or "").upper()
        left_w = 10 - v["wkts"]
        if v.get("target") and v.get("limit"):
            m = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
            if m:
                r, b = int(m.group(1)), int(m.group(2))
                return (f"{bt} NEED", f"{r} OFF {b}",
                        f"REQUIRED RATE {v.get('rrr') or 0:.2f}   •   {left_w} WICKET{'S' if left_w != 1 else ''} IN HAND")
            return ("RESULT", (v.get("need") or "").upper(), "")
        if v.get("target"):
            need = max(0, v["target"] - v["runs"])
            return (f"{bt} NEED", f"{need} TO WIN", f"{left_w} WICKETS IN HAND   •   {v['overs']} OVERS")
        proj = v.get("projected")
        if not proj and v.get("balls", 0) >= 30:
            fmt = f"{v.get('format', '')} {v.get('description', '')}".lower()
            lim = v.get("limit") or (300 if "odi" in fmt or "one-day" in fmt else 120 if "t20" in fmt else 0)
            proj = int(v["crr"] * lim / 6) if lim and v["balls"] < lim else None
        if proj:
            v = dict(v, projected=proj)
        if v.get("projected"):
            return (f"{bt} ARE HEADING FOR", str(v["projected"]),
                    f"RUN RATE {v['crr']:.2f}   •   {v['overs']} OVERS")
        pr, pb, _ = v.get("partnership") or (0, 0, [])
        return (f"{bt}", f"{v['runs']}/{v['wkts']}",
                f"{v['overs']} OVERS   •   RUN RATE {v['crr']:.2f}   •   PARTNERSHIP {pr} ({pb})")

    def _make_drama(self, v):
        w, h = MX1 - MX0, 300
        im = box((w, h), 34, (205, 20, 45), (110, 10, 70), horiz=True)
        d = ImageDraw.Draw(im)
        a, b, c = self._drama(v)
        d.text((w // 2, 50), a, font=fit(d, a, IK, 40, w - 60), fill=(255, 220, 228), anchor="mm")
        shadow(im, (w // 2, 160), b, fit(d, b, A, 150, w - 60), WHITE, anchor="mm", blur=6)
        if c:
            d.text((w // 2, 262), c, font=fit(d, c, IK, 28, w - 50), fill=(255, 232, 238), anchor="mm")
        return im

    def _make_win(self, v):
        w, h = MX1 - MX0, 96
        im = box((w, h), 24, (0, 0, 0), alpha=180)
        d = ImageDraw.Draw(im)
        if v.get("win") is None:
            fow = v.get("fow") or []
            if fow:
                wk, runs, who, sc = fow[-1]
                d.text((30, 30), "LAST WICKET", font=IK(24), fill=(200, 210, 235), anchor="lm")
                txt = f"{who.upper()} {sc}  •  FELL AT {runs}/{wk}"
            else:
                bw = (v.get("top_bowl") or {})
                d.text((30, 30), "BEST BOWLER", font=IK(24), fill=(200, 210, 235), anchor="lm")
                txt = f"{bw.get('name', '').upper()} {bw.get('wkts', 0)}-{bw.get('runs', 0)}" if bw else ""
            d.text((30, 68), txt, font=fit(d, txt, A, 40, w - 60), fill=WHITE, anchor="lm")
            return im
        p = v["win"] / 100
        bc, wc = self.tc(v["bat_team"], 0), self.tc(v["bowl_team"], 0)
        if sum(abs(x - y) for x, y in zip(bc, wc)) < 90:
            wc = mix(wc, WHITE, 0.55)
        d.text((30, 30), "WIN CHANCE", font=IK(24), fill=(200, 210, 235), anchor="lm")
        lab = f"{self.abbr(v['bat_team'])} {v['win']}%   •   {self.abbr(v['bowl_team'])} {100 - v['win']}%"
        d.text((w - 30, 30), lab, font=IK(24), fill=WHITE, anchor="rm")
        x0, x1 = 30, w - 30
        mid = x0 + int((x1 - x0) * p)
        d.rounded_rectangle((x0, 56, x1, 82), 12, fill=wc)
        if mid > x0 + 12:
            d.rounded_rectangle((x0, 56, mid, 82), 12, fill=bc)
        return im

    @staticmethod
    def _game():
        try:
            from live import ytstats
            return ytstats.LIVE
        except Exception:
            return None

    def _make_pred(self, t, g):
        """Chat prediction league: FOUR / SIX / OUT for this over, live votes, the last over's winners, top 3."""
        w, h = MX1 - MX0, 284
        im = box((w, h), 24, (20, 8, 40), (0, 0, 0), alpha=200)
        d = ImageDraw.Draw(im)
        res = g.result()
        names, what, when = g.last_win
        if t - getattr(self, 'pred_t', -99) < 9:          # the over just finished: who called it right
            d.text((30, 34), "PREDICTION RESULT", font=IK(26), fill=GOLD, anchor="lm")
            d.text((w // 2, 100), what or "OVER DONE", font=A(64), fill=WHITE, anchor="mm")
            msg = ("SAHI CALL: " if HINDI else "CALLED IT: ") + ", ".join(names[:4]) + "  +1" if names else \
                ("Is baar kisi ka sahi nahi!" if HINDI else "Nobody called it this time!")
            d.rounded_rectangle((30, 150, w - 30, 206), 16, fill=(0, 170, 90) if names else (90, 90, 110))
            d.text((w // 2, 178), msg, font=fit(d, msg, IK, 30, w - 90), fill=WHITE, anchor="mm")
        else:
            q = res[0] if res else "NEXT OVER"
            d.text((30, 34), f"PREDICTION LEAGUE • {q}", font=IK(26), fill=GOLD, anchor="lm")
            ask = "Chat mein likho:" if HINDI else "Type in chat:"
            d.text((w - 30, 34), ask, font=IB(22), fill=(220, 210, 245), anchor="rm")
            votes = res[2] if res else {}
            tot = max(1, sum(votes.values()))
            cols = {"FOUR": (0, 150, 255), "SIX": (160, 60, 255), "OUT": (230, 30, 50)}
            pw = (w - 60 - 2 * 20) // 3
            pulse = 0.5 + 0.5 * math.sin(t * 4)
            for i, o in enumerate(("FOUR", "SIX", "OUT")):
                x = 30 + i * (pw + 20)
                c = cols[o]
                d.rounded_rectangle((x, 64, x + pw, 196), 18, fill=mix(c, (0, 0, 0), 0.55),
                                    outline=mix(c, WHITE, 0.3 * pulse), width=3)
                d.text((x + pw // 2, 108), o, font=A(56), fill=WHITE, anchor="mm")
                k = votes.get(o, 0) / tot
                d.rounded_rectangle((x + 16, 156, x + pw - 16, 176), 10, fill=(0, 0, 0, 150))
                if k > 0:
                    d.rounded_rectangle((x + 16, 156, x + 16 + max(20, int((pw - 32) * k)), 176), 10, fill=c)
        top = g.board(3)
        y = 236
        if top:
            d.text((30, y), "TOP:", font=IK(24), fill=GOLD, anchor="lm")
            x = 100
            for i, (n, p) in enumerate(top):
                lab = f"{i + 1}. {n[:12]}  {p}"
                d.text((x, y), lab, font=IK(24), fill=WHITE, anchor="lm")
                x += int(d.textlength(lab, font=IK(24))) + 34
        else:
            d.text((w // 2, y), "Har sahi call = 1 point. Leaderboard par naam aayega!" if HINDI else
                   "Every right call = 1 point. Get your name on the leaderboard!", font=IB(24),
                   fill=(220, 210, 245), anchor="mm")
        return im

    def _make_chat(self, t):
        g = self._game()
        if g is not None and g.q and (int(t // 8) % 2 == 1 or t - getattr(self, 'pred_t', -99) < 9):
            return self._make_pred(t, g)
        w, h = MX1 - MX0, 284
        im = box((w, h), 24, (0, 0, 0), alpha=170)
        d = ImageDraw.Draw(im)
        cm = self._comments()
        if cm:
            d.text((30, 34), "LIVE CHAT", font=IK(26), fill=GOLD, anchor="lm")
            ask = "Comment karo, screen par aao!" if HINDI else "Comment and see your name here!"
            d.text((w - 30, 34), ask, font=IB(22), fill=(200, 210, 235), anchor="rm")
            cols = [(0, 200, 120), (80, 150, 255), (255, 170, 40), (255, 90, 140), (170, 120, 255)]
            for i, (who, txt) in enumerate(cm[-3:]):
                y = 70 + i * 70
                col = cols[sum(map(ord, who or "?")) % len(cols)]
                d.ellipse((30, y, 80, y + 50), fill=col)
                d.text((55, y + 25), (who or "?")[:1].upper(), font=IK(28), fill=WHITE, anchor="mm")
                d.text((100, y + 2), (who or "")[:40], font=IK(22), fill=col)
                line = self._wrap(d, txt or "", IB(26), w - 130)[:1]
                d.text((100, y + 28), line[0] if line else "", font=IB(26), fill=WHITE)
        else:
            facts = self.facts_list or []
            d.text((30, 34), "MATCH FACTS", font=IK(26), fill=GOLD, anchor="lm")
            ask = "Comment karo, screen par aao!" if HINDI else "Comment and see your name here!"
            d.text((w - 30, 34), ask, font=IB(22), fill=(200, 210, 235), anchor="rm")
            if facts:
                f = facts[int(t // 7) % len(facts)]
                lines = self._wrap(d, f.upper(), A(46), w - 60)[:3]
                for j, ln in enumerate(lines):
                    d.text((30, 80 + j * 60), ln, font=A(46), fill=WHITE)
        return im

    # ---------- top bar ----------
    def _make_top(self, v):
        im = Image.new("RGBA", (W, TOP_H), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        bw = d.textlength(BRAND, font=IK(30))
        d.rounded_rectangle((186, 0, 186 + bw + 40, TOP_H - 1), 14, fill=(0, 0, 0, 175))
        d.text((206, TOP_H // 2), BRAND, font=IK(30), fill=GOLD, anchor="lm")
        teams = [x["name"] for x in self.info.get("teams", [])][:2]
        desc = (self.info.get("description") or "").split(",")[0].strip()
        fmt = (self.info.get("format") or "").upper()
        title = "  •  ".join(x for x in (" vs ".join(t.upper() for t in teams), fmt, desc.upper()) if x)
        x0 = 186 + bw + 70
        likes = None
        try:
            from live import ytstats
            likes = ytstats.LIVE.likes if ytstats.LIVE else None
        except Exception:
            likes = None
        x1 = 1440 if likes is not None else W - 30
        d.rounded_rectangle((x0, 0, x1, TOP_H - 1), 14, fill=(0, 0, 0, 160))
        d.text(((x0 + x1) // 2, TOP_H // 2), title, font=fit(d, title, IK, 30, x1 - x0 - 40), fill=WHITE, anchor="mm")
        if likes is not None:
            goal = max(50, 10 ** len(str(max(1, likes))) // 2 if likes < 50 else ((likes // 100) + 1) * 100)
            d.rounded_rectangle((1460, 0, W - 30, TOP_H - 1), 14, fill=(0, 0, 0, 175))
            d.text((1480, TOP_H // 2), "LIKE GOAL", font=IK(24), fill=WHITE, anchor="lm")
            d.rounded_rectangle((1640, 19, 1800, 41), 11, fill=(255, 255, 255, 60))
            k = min(1, likes / goal)
            if k > 0.05:
                d.rounded_rectangle((1640, 19, 1640 + int(160 * k), 41), 11, fill=GOLD)
            d.text((W - 44, TOP_H // 2), f"{likes}/{goal}", font=IB(20), fill=WHITE, anchor="rm")
        return im

    def _flag(self, team, d):
        """Round national flag from assets/flags, or None."""
        k = ("flag", team, d)
        c = getattr(self, "_flags", {})
        self._flags = c
        if k in c:
            return c[k]
        slug = re.sub(r"[^a-z]+", "-", (team or "").lower().replace(" women", "").replace(" under-19s", "")).strip("-")
        p = os.path.join(ROOT, "assets", "flags", slug + ".png")
        out = None
        if os.path.exists(p):
            im = Image.open(p).convert("RGBA")
            im = ImageOps.fit(im, (d, d), Image.LANCZOS)
            m = Image.new("L", (d, d), 0)
            ImageDraw.Draw(m).ellipse((0, 0, d - 1, d - 1), fill=255)
            out = Image.new("RGBA", (d, d), (0, 0, 0, 0))
            out.paste(im, (0, 0), m)
            ImageDraw.Draw(out).ellipse((0, 0, d - 1, d - 1), outline=(255, 255, 255), width=4)
        c[k] = out
        return out

    # ---------- bottom score bar ----------
    def _make_bar(self, v):
        w, h = W - 60, BAR_B - BAR_Y
        im = box((w, h), 28, (8, 14, 34), (14, 22, 52), alpha=242, horiz=True)
        sides = sorted(self._side_scores(v), key=lambda x: not x[3])     # the batting side on the left
        for i, (tm, big, small, bat) in enumerate(sides):
            c, cd = self.tc(tm, 0), self.tc(tm, 1)
            bw_ = 770 if bat else 470
            x0 = 0 if i == 0 else w - bw_
            g = box((bw_, h), 28, mix(c, (0, 0, 0), 0.1), mix(cd, (0, 0, 0), 0.45), horiz=True) if i == 0 else \
                box((bw_, h), 28, mix(cd, (0, 0, 0), 0.45), mix(c, (0, 0, 0), 0.1), horiz=True)
            im.alpha_composite(g, (x0, 0))
            lg = self._flag(tm, 124) or self.logo(tm, 58)
            ink = text_on(c)
            d = ImageDraw.Draw(im)
            if i == 0:
                im.alpha_composite(lg, (x0 + 18, (h - lg.height) // 2))
                tx, anc = x0 + 160, "l"
            else:
                im.alpha_composite(lg, (x0 + bw_ - 18 - lg.width, (h - lg.height) // 2))
                tx, anc = x0 + bw_ - 160, "r"
            nm = tm.upper()
            d.text((tx, 36), nm, font=fit(d, nm, IK, 32, 330), fill=WHITE, anchor=anc + "m")
            fb = A(92) if big != "YET TO BAT" else A(54)
            d.text((tx, 140), big, font=fb, fill=WHITE, anchor=anc + "s", stroke_width=2, stroke_fill=(0, 0, 0))
            if bat:
                d.text((x0 + 470, 128), str(v["overs"]), font=A(58), fill=GOLD, anchor="ls")
                d.text((x0 + 472, 136), "OVERS", font=IK(20), fill=(230, 240, 255), anchor="lt")
                d.text((x0 + 620, 128), f"{v['crr']:.2f}", font=A(58), fill=WHITE, anchor="ls")
                d.text((x0 + 622, 136), "RUN RATE", font=IK(20), fill=(230, 240, 255), anchor="lt")
            elif small:
                d.text((tx, 160), small, font=IK(20), fill=(210, 220, 245), anchor=anc + "s")
        d = ImageDraw.Draw(im)
        bwn = (v.get("bowler") or {}).get("name", "")
        n, balls = v["this_over"]
        lab = "THIS OVER" + (f"  •  {surname(bwn).upper()}" if bwn else "")
        d.text((810, 30), lab, font=IK(24), fill=(170, 190, 230), anchor="lm")
        return im

    def _chips(self, img, t):
        """THIS OVER ball by ball; the newest ball pops in."""
        _, balls = self.v["this_over"]
        show = balls[-7:]
        d = ImageDraw.Draw(img)
        x0, y, r = 30 + 810 + 34, BAR_Y + 108, 34
        age = t - self.ball_t
        for i in range(max(6, len(show))):
            x = x0 + i * 84
            if i < len(show):
                b = show[i]
                rr = r
                if i == len(show) - 1 and 0 <= age < 0.5:
                    rr = int(r * (0.3 + 0.7 * back(age / 0.5)))
                col = {"4": (0, 150, 255), "6": (160, 60, 255), "W": (230, 30, 50)}.get(b)
                if col is None:
                    col = ball_col(b) if b not in ("0", "•", "") else (70, 80, 100)
                d.ellipse((x - rr, y - rr, x + rr, y + rr), fill=col, outline=WHITE, width=3)
                lab = "0" if b in ("•", "") else b.upper()
                d.text((x, y + 2), lab, font=A(int(rr * 1.05)) if len(lab) == 1 else IK(int(rr * 0.62)), fill=WHITE,
                       anchor="mm")
            else:
                d.ellipse((x - r, y - r, x + r, y + r), outline=(255, 255, 255, 90), width=3)

    # ---------- the static layer (rebuilt when the score changes) ----------
    def _make_layer(self, v):
        L = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        cards = []
        cr = v.get("crease") or []
        st = next((b for b in cr if b.get("striker")), cr[0] if cr else None)
        ns = next((b for b in cr if b is not st), None)
        if st:
            sr = st["runs"] * 100 / st["balls"] if st.get("balls") else 0
            c = self._card(st["name"], v["bat_team"], "ON STRIKE", f"{st['runs']}{'*' if st.get('striker') else ''}",
                           f"({st['balls']})", f"4s {st.get('fours', 0)}  •  6s {st.get('sixes', 0)}  •  SR {sr:.0f}",
                           LCX1 - LCX0, CARD_B - CARD_Y, tag_gold=True)
            if ns:
                d = ImageDraw.Draw(c)
                txt = f"{surname(ns['name']).upper()} {ns['runs']} ({ns['balls']})"
                tw = d.textlength(txt, font=IK(22))
                d.rounded_rectangle((c.width - tw - 60, 20, c.width - 20, 62), 12, fill=(0, 0, 0, 190))
                d.text((c.width - 40, 41), txt, font=IK(22), fill=WHITE, anchor="rm")
            cards.append((c, LCX0))
        bw = v.get("bowler") or {}
        if bw.get("name"):
            balls = overs_to_balls(bw.get("overs"))
            econ = bw["runs"] * 6 / balls if balls else 0
            c = self._card(bw["name"], v["bowl_team"], "BOWLING", f"{bw['wkts']}-{bw['runs']}",
                           f"({float(bw.get('overs') or 0):g})", f"ECON {econ:.2f}", RCX1 - RCX0, CARD_B - CARD_Y)
            cards.append((c, RCX0))
        drama = self._make_drama(v)
        win = self._make_win(v)
        bar = self._make_bar(v)
        return {"cards": cards, "drama": drama, "win": win, "bar": bar}

    # ---------- frame ----------
    def _compose(self, t):
        img = self._bg(t).convert("RGBA")
        v = self.v
        self._draw_top(img, t)
        if v is None:
            return img.convert("RGB")
        if self.layer_v is not v:
            old = self.layer
            self.layer, self.layer_v = self._make_layer(v), v
            changed = old is None or old.get("drama_key") != self._drama(v)[1]
            self.layer["drama_key"] = self._drama(v)[1]
            self.layer_t = t
            self.drama_pop = t if changed and old is not None else getattr(self, "drama_pop", -99)
        L = self.layer
        age = t - self.layer_t
        for i, (c, x) in enumerate(L["cards"]):
            k = ease((age - i * 0.1) / 0.45) if age < 1 else 1
            dx = int((-80 if x < W // 2 else 80) * (1 - k))
            bob = int(math.sin(t * 0.9 + i) * 4)
            img.alpha_composite(c, (x + dx, CARD_Y + bob))
        # drama card: pops when its number changes, breathes gently
        dp = t - getattr(self, "drama_pop", -99)
        dr = L["drama"]
        if 0 <= dp < 0.5:
            s = 0.9 + 0.1 * back(dp / 0.5)
            im = dr.resize((int(dr.width * s), int(dr.height * s)))
            img.alpha_composite(im, (MX0 + (dr.width - im.width) // 2, 120 + (dr.height - im.height) // 2))
        else:
            img.alpha_composite(dr, (MX0, 120))
        img.alpha_composite(L["win"], (MX0, 450))
        if self.chat_layer is None or t - self.chat_t > 2.0:
            try:
                self.chat_layer, self.chat_t = self._make_chat(t), t
            except Exception as e:      # a panel must never stop the stream
                print("t5 chat panel failed:", e, flush=True)
                self.chat_t = t
                if self.chat_layer is None:
                    self.chat_layer = Image.new("RGBA", (MX1 - MX0, 284), (0, 0, 0, 0))
        img.alpha_composite(self.chat_layer, (MX0, 576))
        img.alpha_composite(L["bar"], (30, BAR_Y))
        self._chips(img, t)
        # a light sweep across the score bar on every new ball
        ab = t - self.ball_t
        if 0 <= ab < 0.8:
            x = int(-400 + (W + 800) * ease(ab / 0.8))
            m = Image.new("L", (300, BAR_B - BAR_Y), 0)
            ImageDraw.Draw(m).polygon([(80, 0), (300, 0), (220, BAR_B - BAR_Y), (0, BAR_B - BAR_Y)], fill=70)
            img.paste(WHITE, (x, BAR_Y, x + 300, BAR_B), m)
        return img.convert("RGB")

    def _draw_top(self, img, t):
        if self.v is not None and (self.top5 is None or t - self.top5_t > 5):
            self.top5, self.top5_t = self._make_top(self.v), t
        if self.top5 is not None:
            img.alpha_composite(self.top5, (0, TOP_Y))
        d = ImageDraw.Draw(img)
        on = 0.5 + 0.5 * math.sin(t * 5)
        d.rounded_rectangle((30, TOP_Y, 176, TOP_Y + TOP_H - 1), 14, fill=mix((170, 0, 20), RED, on))
        r = 9 + 3 * on
        d.ellipse((56 - r, TOP_Y + 30 - r, 56 + r, TOP_Y + 30 + r), fill=WHITE)
        d.text((76, TOP_Y + 30), "LIVE", font=IK(34), fill=WHITE, anchor="lm")

    # ---------- big moments ----------
    def _take_sprites(self, kind, ev, v, base):
        word, hi, col = CALL[kind]
        f = ev.facts()
        who = ev.extra.get("player") or f.get("batter") or ""
        team = v["bat_team"]
        back_ = base.filter(ImageFilter.GaussianBlur(14))
        back_ = Image.blend(back_, Image.new("RGB", back_.size, (0, 0, 0)), 0.72).convert("RGBA")
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((1420 - 520, 520 - 520, 1420 + 520, 520 + 520), fill=col + (95,))
        back_.alpha_composite(glow.filter(ImageFilter.GaussianBlur(150)))
        if kind == "wicket":
            S = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            d = ImageDraw.Draw(S)
            for i in range(-2, 7):
                d.polygon([(i * 380, 0), (i * 380 + 90, 0), (i * 380 - 310, H), (i * 380 - 400, H)], fill=(220, 0, 40, 55))
            back_.alpha_composite(S)
        rays = self._rays5()
        face = self._face(who, team, 880, 900, gray=(kind == "wicket"))
        fa = face.getchannel("A")
        fade = Image.linear_gradient("L").resize(face.size)        # soft bottom
        fade = fade.point(lambda p: 255 if p < 170 else int(255 * (255 - p) / 85))
        from PIL import ImageChops
        face.putalpha(ImageChops.multiply(fa, fade))
        # the big call, made once at full size
        wf = A(290)
        dd = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        tw = int(dd.textlength(word, font=wf)) + 40
        big = Image.new("RGBA", (tw, 330), (0, 0, 0, 0))
        shadow(big, (tw // 2, 165), word, wf, GOLD if kind in ("six", "fifty", "hundred") else WHITE, anchor="mm",
               blur=10, off=(5, 10))
        hib = None
        if HINDI and DEVA:
            hib = Image.new("RGBA", (900, 170), (0, 0, 0, 0))
            shadow(hib, (450, 85), hi, D(120), col if kind != "wicket" else WHITE, anchor="mm", blur=6)
        # the info card
        info = Image.new("RGBA", (900, 260), (0, 0, 0, 0))
        di = ImageDraw.Draw(info)
        di.rounded_rectangle((0, 0, 899, 170), 26, fill=(0, 0, 0, 220))
        di.rounded_rectangle((0, 0, 14, 170), 6, fill=col)
        bt = next((b for b in v.get("crease") or [] if b["name"] == who), None)
        nm = (who or "").upper()
        di.text((40, 20), nm, font=fit(di, nm, IK, 46, 560), fill=WHITE)
        if kind == "wicket":
            how = (f.get("dismissal") or "").replace("_", " ")
            line = how.title() if how else "Wicket"
            if f.get("bowler"):
                line += f"  •  b {surname(f['bowler'])}"
            score = f.get("batter_score") or ""
            m = re.match(r"(\d+) \((\d+)\)", score)
            big_s = f"{m.group(1)} ({m.group(2)})" if m else score
            under = f"{(v['bat_team'] or '').upper()} {v['runs']}/{v['wkts']}"
            if v.get("target") and v.get("limit"):
                mm = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
                if mm:
                    under += f"   •   NEED {mm.group(1)} OFF {mm.group(2)}"
        else:
            sixes = bt.get("sixes") if bt else None
            fours = bt.get("fours") if bt else None
            line = {"six": f"{sixes}{self._th(sixes)} six of his innings" if sixes else "Into the crowd!",
                    "four": f"{fours}{self._th(fours)} four of his innings" if fours else "Races to the rope!",
                    "fifty": "Fifty up!", "hundred": "What an innings!"}[kind]
            big_s = f"{bt['runs']}* ({bt['balls']})" if bt else ""
            under = f"{(v['bat_team'] or '').upper()} {v['runs']}/{v['wkts']}"
            if v.get("target") and v.get("limit"):
                mm = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
                if mm:
                    under = f"{(v['bat_team'] or '').upper()} NEED {mm.group(1)} OFF {mm.group(2)}"
        di.text((40, 86), line, font=fit(di, line, IB, 34, 520), fill=(230, 235, 255) if kind != "wicket" else (255, 205, 210))
        di.text((870, 150), big_s, font=A(84), fill=GOLD, anchor="rs")
        di.rounded_rectangle((0, 190, 899, 250), 16, fill=col)
        di.text((450, 220), under, font=fit(di, under, IK, 28, 860), fill=INK if kind in ("six", "fifty", "hundred") else WHITE,
                anchor="mm")
        rnd = random.Random(hash(who) & 0xffff)
        conf = [(rnd.uniform(980, W), rnd.uniform(-H, 0), rnd.uniform(160, 320), rnd.choice([GOLD, WHITE, col, (0, 200, 120)]),
                 rnd.randint(6, 12), rnd.randint(10, 20)) for _ in range(90)] if kind != "wicket" else []
        return {"back": back_, "rays": rays, "face": face, "big": big, "hi": hib, "info": info, "conf": conf, "col": col}

    def _rays5(self):
        """16 screen-size ray masks, one 20-degree period, so turning them costs nothing per frame."""
        if getattr(self, "_rays_c", None) is None:
            out = []
            cx, cy = 1420, 520
            for st in range(16):
                m = Image.new("L", (W, H), 0)
                d = ImageDraw.Draw(m)
                for k in range(18):
                    a = k * math.pi / 9 + st * (math.pi / 9) / 16
                    a2 = a + math.pi / 18
                    d.polygon([(cx, cy), (cx + 2600 * math.cos(a), cy + 2600 * math.sin(a)),
                               (cx + 2600 * math.cos(a2), cy + 2600 * math.sin(a2))], fill=40)
                out.append(m)
            self._rays_c = out
        return self._rays_c

    @staticmethod
    def _th(n):
        n = int(n or 0)
        return "th" if 10 <= n % 100 <= 20 else {1: "st", 2: "nd", 3: "rd"}.get(n % 10, "th")

    def _draw_take(self, t):
        kind, t0, s = self.take
        age = t - t0
        img = s["back"].copy()
        rays = s["rays"][int(age * 10) % 16]
        img.paste(s["col"], (0, 0), rays)
        d = ImageDraw.Draw(img)
        for (x, y0, sp, c, w, h) in s["conf"]:
            y = (y0 + sp * age * 2.2) % (H + 40)
            d.rectangle((x, y, x + w, y + h), fill=c)
        k = ease((age - 0.1) / 0.5)
        face = s["face"]
        img.alpha_composite(face, (1000 + (880 - face.width) // 2 + int(160 * (1 - k)), H - 80 - face.height))
        kb = back(min(1, age / 0.45)) if age < 0.45 else 1
        big = s["big"]
        sc = max(0.2, 0.4 + 0.6 * kb)
        bi = big.resize((max(1, int(big.width * sc)), max(1, int(big.height * sc)))) if sc != 1 else big
        img.alpha_composite(bi, (540 - bi.width // 2, 330 - bi.height // 2))
        if s["hi"] is not None and age > 0.25:
            kh = ease((age - 0.25) / 0.35)
            img.alpha_composite(s["hi"], (540 - 450, 480 + int(40 * (1 - kh))))
        ki = ease((age - 0.35) / 0.5)
        img.alpha_composite(s["info"], (90, 680 + int(300 * (1 - ki))))
        if kind == "wicket" and age < 0.25 and int(age * 20) % 2 == 0:
            img.alpha_composite(Image.new("RGBA", (W, H), (255, 255, 255, 60)))
        self._draw_top(img, t)
        # fade out at the end
        out = img.convert("RGB")
        if age > POP - 0.4:
            out = Image.blend(out, self._compose(t), min(1, (age - (POP - 0.4)) / 0.4))
        return out

    def set(self, up, t):
        super().set(up, t)
        g = self._game()
        if g is not None and up.view and not up.view.get("prematch"):
            before = g.last_win[2]
            g.game_tick(up.view)
            if g.last_win[2] != before:
                self.pred_t = t
                self.chat_t = -99
        if up.kind in CALL and up.ev is not None and self.v is not None:
            try:
                base = self._compose(t)
                self.take = (up.kind, t, self._take_sprites(up.kind, up.ev, self.v, base))
            except Exception as e:
                print("t5 takeover failed:", e, flush=True)
                self.take = None

    def frame(self, t):
        if self.cur is None:
            return None
        if self.cur.kind == "prematch":
            self.bg = self._bg(t)
            return self._prematch(t).tobytes()
        if self.v is None:
            return None
        if self.take is not None and 0 <= t - self.take[1] < POP:
            return self._draw_take(t).tobytes()
        return self._compose(t).tobytes()
