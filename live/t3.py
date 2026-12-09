"""Template 3 ("AH TV"): template 2 with a TV-broadcast feel.

  - the hero is the player CUT OUT of his photo (no rectangle), standing big over his team's slab, with a soft
    glow in the team colour, breathing slightly; until the cut-out is ready, template 2's photo is used,
  - faster tempo: the data scenes change every 7 s, the hero swaps batter / bowler more often,
  - a light sweep runs over the hero and the panel every few seconds, so the screen never stands still.
LIVE_STYLE=t3 picks it.
"""
import math

from PIL import Image, ImageChops, ImageDraw, ImageFilter

from live import t1 as T1M
from live import t2 as T2M
from live.t2 import T2, HX, HY, HW, HH, PLATE, SX, SY, SW, SH, BUG_Y
from live.tv import WHITE, ease

T1M.SCENE_EVERY = 7.0
T2M.HERO_BAT, T2M.HERO_BOWL = 11.0, 7.0
CUT_H = HH + 10            # cut-out height (head to waist fills the slab)


class T3(T2):
    def __init__(self, screen, info):
        super().__init__(screen, info)
        self._cut_cache = {}
        self._sweep = self._make_sweep()

    # ---------- cut-out hero ----------
    def _cut(self, name, team):
        k = (name, team)
        if k in self._cut_cache:
            return self._cut_cache[k]
        from bot import cutout
        im = cutout.get(name)               # only the saved one: making it is done in the background
        if im is None:
            return None                     # not cached: try again at the next hero change
        h = CUT_H
        w = int(im.width * h / im.height)
        if w > HW - 140:
            w = HW - 140
            h = int(im.height * w / im.width)
        im = im.resize((w, h), Image.LANCZOS)
        a = im.getchannel("A")
        glow = Image.new("RGBA", (w + 120, h + 120), self.tc(team, 0) + (0,))
        ga = Image.new("L", glow.size, 0)
        ga.paste(a, (60, 60))
        ga = ga.filter(ImageFilter.GaussianBlur(28)).point(lambda v: int(v * 0.75))
        glow.putalpha(ga)
        rim = Image.new("RGBA", im.size, (255, 255, 255, 0))   # thin light rim on the edge, like studio light
        edge = ImageChops.subtract(a, a.filter(ImageFilter.MinFilter(5)))
        rim.putalpha(edge.point(lambda v: int(v * 0.55)))
        out = (im, glow, rim)
        self._cut_cache[k] = out
        return out

    def _hero(self, name, team, label, big, small, stats, accent):
        h = super()._hero(name, team, label, big, small, stats, accent)
        h["cut"] = self._cut(name, team)
        h["who"] = (name, team)
        return h

    def _draw_hero(self, img, t):
        if not self.cards:
            return
        cyc = T2M.HERO_BAT + T2M.HERO_BOWL
        ph_ = t % cyc
        which = "bat" if ph_ < T2M.HERO_BAT or "bowl" not in self.cards else "bowl"
        if which not in self.cards:
            which = next(iter(self.cards))
        h = self.cards[which]
        if h.get("cut") is None:
            cut = self._cut(*h.get("who", (None, None))) if h.get("who") else None
            if cut is None:
                return super()._draw_hero(img, t)
            h["cut"] = cut
        since = ph_ if which == "bat" else ph_ - T2M.HERO_BAT
        if len(self.cards) < 2:
            since = 9
        k = ease(since / 0.7)
        dx = int(-HW * 0.55 * (1 - k))
        img.paste(h["base"], (HX + dx, HY), h["base"])
        im, glow, rim = h["cut"]
        k3 = ease((since - 0.12) / 0.6)                        # the player comes in a beat after the slab
        bob = math.sin(t * 0.9) * 6                            # breathing
        x = HX + dx + int(-120 * (1 - k3)) + (HW - 250 - im.width) // 2 + 20
        y = HY + HH - PLATE + 120 - im.height + int(bob)
        img.paste(glow, (x - 60, y - 60), glow)
        img.paste(im, (x, y), im)
        img.paste(rim, (x, y), rim)
        k2 = ease((since - 0.25) / 0.6)
        img.paste(h["plate"], (HX + int(-HW * (1 - k2)), HY + HH - PLATE), h["plate"])
        if since < 0.35:
            d = ImageDraw.Draw(img)
            xx = HX + dx + HW - 120
            d.polygon([(xx, HY + 40), (xx + 14, HY + 40), (xx - 166, HY + HH), (xx - 180, HY + HH)], fill=WHITE)
        if which == "bat":
            self._milestone_t2(img, t)

    # ---------- big moments: the player cut out, big, instead of a round photo ----------
    def _event_sprites(self, kind, ev, v, frame_now):
        e = super()._event_sprites(kind, ev, v, frame_now)
        try:
            f = ev.facts()
            who = f["bowler"] if kind == "wicket" else (ev.extra.get("player") or f["batter"])
            team = v["bowl_team"] if kind == "wicket" else v["bat_team"]
            c = self._cut(who, team)
            if c is not None:
                im, glow, _ = c
                h = 820
                w = int(im.width * h / im.height)
                if w > 640:
                    w, h = 640, int(im.height * 640 / im.width)
                big = Image.new("RGBA", (w + 120, h + 60), (0, 0, 0, 0))
                gl = glow.resize((w + 120, h + 120))
                big.paste(gl, (0, 0), gl)
                big.paste(im.resize((w, h), Image.LANCZOS), (60, 60), im.resize((w, h), Image.LANCZOS))
                e["ph"] = big
        except Exception:
            pass
        return e

    # ---------- a light sweep over hero and panel every few seconds ----------
    @staticmethod
    def _make_sweep():
        w, h = 420, BUG_Y - 100
        m = Image.new("L", (w, h), 0)
        d = ImageDraw.Draw(m)
        for i in range(w):
            a = int(46 * math.sin(math.pi * i / w) ** 2)
            d.line((i, 0, i - h * 0.35, h), fill=a)
        return m

    def _draw_sweep(self, img, t):
        g = (t % 6.5) / 1.1
        if g >= 1:
            return
        x = int(-500 + (img.width + 800) * ease(g))
        img.paste(WHITE, (x, 100, x + self._sweep.width, 100 + self._sweep.height), self._sweep)

    def _compose(self, t):
        img = super()._compose(t)
        if self.v is not None:
            self._draw_sweep(img, t)
        return img
