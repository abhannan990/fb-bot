"""Template 1: the night-broadcast live screen.

Night crowd photo (blurred, slow pan, floodlight flicker, camera flashes) behind:
  - a big top-left panel that rotates through real-data scenes (runs per over, run worm, partnership,
    win chance, the two batters, this over, fall of wickets), each animating in,
  - a player card on the right (striker, then the bowler) with the photo slowly drifting,
  - the commentary strip and 'this over' balls,
  - the score bar (team, score, both batters, bowler) and the gold need / run-rate bar with a win bar.
Only real match data is shown: nothing is invented (no ball speed, no pitch maps).
SIX / FOUR / WICKET / milestones, player in focus, end of over and the pre-match screen come from TV.
"""
import math
import os
import random
import re

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from live.screen import A, IB, IK, IM, W, H, ROOT, short
from live.tv import (TV, WHITE, NAVY, GOLD, RED, BLUE, LIME, MUTED, POP, SPOT_FOR, ease, back, fit, circle,
                     text_on)

CYAN = (0, 220, 255)
GREEN = (0, 170, 90)
DARK = (8, 12, 30)
GREY = (50, 60, 95)
PX0, PY0, PW, PH = 60, 120, 1200, 500        # top-left panel
CX0, CY0, CW, CH = 1360, 150, 500, 480       # player card
ST_Y = 660                                   # commentary strip / this over
BAR_Y = 780                                  # score bar
NEED_Y = 960                                 # gold bar
TICK_Y = 1028
SCENE_EVERY = 10.0
CARD_BAT, CARD_BOWL = 16.0, 8.0
BALL_FOR = 9.0                               # seconds 'this ball' stays after each ball              # seconds the striker / bowler card stays
BALL_COL = {"4": (0, 150, 255), "6": (240, 130, 0), "W": RED}


def _nm(part):
    a = (part or {}).get("athlete") or {}
    return a.get("displayName") or a.get("name") or ""


def runs_of(b):
    return int(re.sub(r"\D", "", b) or 0) + (1 if b in ("wd", "nb") else 0)


def ball_col(b):
    return BALL_COL.get(b, GREY)


# ---------- 'this ball': facts read from the ball's feed text (only what it actually says) ----------
LENGTHS = [("full toss", "FULL TOSS"), ("yorker", "YORKER"), ("half-volley", "HALF-VOLLEY"), ("half volley", "HALF-VOLLEY"),
           ("bouncer", "BOUNCER"), ("back of a length", "BACK OF A LENGTH"), ("short of a length", "SHORT OF A LENGTH"),
           ("good length", "GOOD LENGTH"), ("short", "SHORT"), ("full", "FULL"), ("length", "GOOD LENGTH")]
LINES = [("outside off", "OUTSIDE OFF"), ("off stump", "OFF STUMP"), ("middle stump", "MIDDLE"), ("on middle", "MIDDLE"),
         ("leg stump", "LEG STUMP"), ("down leg", "DOWN LEG"), ("on the pads", "ON THE PADS"), ("wide", "WIDE")]
SHOTS = [("reverse sweep", "REVERSE SWEEP"), ("reverse-sweep", "REVERSE SWEEP"), ("cover drive", "COVER DRIVE"),
         ("straight drive", "STRAIGHT DRIVE"), ("sweep", "SWEEP"), ("scoop", "SCOOP"), ("ramp", "RAMP"), ("pull", "PULL"),
         ("hook", "HOOK"), ("upper cut", "UPPER CUT"), ("cut", "CUT"), ("slog", "SLOG"), ("heave", "SLOG"),
         ("flick", "FLICK"), ("glance", "GLANCE"), ("clip", "CLIP"), ("punch", "PUNCH"), ("drive", "DRIVE"),
         ("loft", "LOFTED SHOT"), ("defend", "DEFENDED"), ("block", "BLOCKED"), ("leave", "LEFT ALONE"),
         ("edge", "EDGE"), ("dab", "DAB"), ("nudge", "NUDGE"), ("swing", "SWING"), ("swat", "SWAT")]
FIELD = [("third man", -150), ("fine leg", 155), ("long leg", 150), ("short fine", 160), ("backward point", -110),
         ("backward square", 115), ("square leg", 95), ("deep midwicket", 60), ("midwicket", 60), ("mid-wicket", 60),
         ("cow corner", 45), ("long-on", 22), ("long on", 22), ("mid-on", 25), ("mid on", 25), ("long-off", -22),
         ("long off", -22), ("mid-off", -25), ("mid off", -25), ("extra cover", -50), ("cover", -68), ("point", -95),
         ("gully", -125), ("slip", -160), ("keeper", 180), ("straight", 0), ("down the ground", 0), ("bowler", 0)]
DEEP = ("deep", "long", "boundary", "rope", "fence", "stands", "third man", "fine leg", "cow corner", "six", "four")


def _first(text, table):
    for k, lab in table:
        if re.search(r"\b" + re.escape(k), text):
            return lab
    return None


def ball_facts(it):
    """What this ball's feed text says: length, line, shot, where it went, speed and distance if mentioned."""
    raw = " ".join(str((it or {}).get(k) or "") for k in ("text", "shortText"))
    text = re.sub(r"<[^>]+>", " ", raw).lower()
    out = {}
    m = re.search(r"(\d{2,3}(?:\.\d)?)\s?(?:kph|km/h|kmph|kmh)", text)
    if m and 60 <= float(m.group(1)) <= 165:
        out["speed"] = m.group(1)
    m = re.search(r"(\d{2,3})\s?(?:m|metres|meters)\b", text)
    if m and 40 <= int(m.group(1)) <= 130:
        out["distance"] = m.group(1)
    ln, li = _first(text, LENGTHS), _first(text, LINES)
    if ln or li:
        out["length"] = " · ".join(x for x in (ln, li) if x)
    sh = _first(text, SHOTS)
    if sh:
        out["shot"] = sh
    for k, ang in FIELD:
        if re.search(r"\b" + re.escape(k), text):
            out["to"] = (k.replace("-", " ").upper(), ang, any(w in text for w in DEEP))
            break
    return out


def night_bg():
    """The night-crowd photo, blurred and darkened, a bit bigger than the screen so it can pan."""
    p = os.path.join(ROOT, "assets", "venues", "night-crowd.jpg")
    try:
        im = Image.open(p).convert("RGB")
    except OSError:
        return None
    bw = int(W * 1.18)
    bh = int(bw * im.height / im.width)
    if bh < int(H * 1.06):
        bh = int(H * 1.06)
        bw = int(bh * im.width / im.height)
    im = im.resize((bw, bh), Image.LANCZOS).filter(ImageFilter.GaussianBlur(6))
    im = ImageEnhance.Brightness(ImageEnhance.Color(im).enhance(1.2)).enhance(0.5)
    g = Image.linear_gradient("L").resize((bw, 600))
    im.paste((4, 8, 20), (0, bh - 600, bw, bh), g)
    top = ImageOps.flip(Image.linear_gradient("L")).resize((bw, 220)).point(lambda a: int(a * 0.6))
    im.paste((4, 8, 20), (0, 0, bw, 220), top)
    return im


def rbox(size, r, fill, outline=None, width=2):
    im = Image.new("RGBA", size, (0, 0, 0, 0))
    ImageDraw.Draw(im).rounded_rectangle((0, 0, size[0] - 1, size[1] - 1), r, fill=fill, outline=outline, width=width)
    return im


class T1(TV):
    def __init__(self, screen, info):
        super().__init__(screen, info)
        self.night = night_bg()
        if self.night is not None:
            self.bg = self.night.crop((0, 0, W, H))   # TV's pre-match screen draws on this too
        rnd = random.Random(5)
        self.cam = [(rnd.uniform(0, 60), rnd.randint(0, W), rnd.randint(int(H * 0.35), int(H * 0.7))) for _ in range(70)]
        glow = Image.new("L", (W, 330), 0)
        gd = ImageDraw.Draw(glow)
        for x in (W * 0.08, W * 0.31, W * 0.69, W * 0.92):
            gd.ellipse((x - 170, 60, x + 170, 260), fill=255)
        glow = glow.filter(ImageFilter.GaussianBlur(55))
        self.glows = [glow.point(lambda a, k=k: int(a * k)) for k in (0.16, 0.2, 0.24, 0.28, 0.32)]
        self.header = self._header()
        self.scenes, self.scene_t0 = [], 0.0
        self.force = None                         # (scene, t0, dur): end of over
        self.card_flip = None
        self.cards = {}
        self.bar = self.need_bar = None
        self.win_from, self.win_t = None, -99.0
        self.this_prev = 0
        self.tick = None
        self._spot_small = {}
        self.ball_scene, self.ball_scene_t = None, -99.0

    # ---------- background ----------
    def _bg(self, t):
        if self.night is None:
            return self.bg.copy()
        bw, bh = self.night.size
        k = 0.5 + 0.5 * math.sin(t * 2 * math.pi / 180)          # slow pan back and forth, 3 minutes
        ox = int((bw - W) * k)
        oy = int((bh - H) * (0.5 + 0.3 * math.sin(t * 2 * math.pi / 240)))
        img = self.night.crop((ox, oy, ox + W, oy + H))
        lvl = int((2 + 1.6 * math.sin(t * 2.1) + 0.6 * math.sin(t * 5.3)) + 0.5)
        img.paste((255, 250, 225), (0, 0, W, 330), self.glows[max(0, min(4, lvl))])
        d = ImageDraw.Draw(img)
        for ft, x, y in self.cam:                                  # camera flashes in the stands
            dt = (t - ft) % 60
            if dt < 0.12:
                r = 3 + int(5 * (1 - dt / 0.12))
                d.ellipse((x - r, y - r, x + r, y + r), fill=WHITE)
        return img

    def _ambient(self, img, t):   # TV's pre-match screen calls this
        self._draw_live(img, t)

    def _draw_live(self, img, t):
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((60, 50, 210, 100), 25, fill=RED)
        on = int(t * 2) % 2 == 0
        d.ellipse((78, 66, 96, 84), fill=WHITE if on else (255, 170, 170))
        d.text((112, 75), "LIVE", font=IK(30), fill=WHITE, anchor="lm")

    def _header(self):
        im = Image.new("RGBA", (W, 150), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        info = self.info
        teams = [x["name"] for x in info.get("teams", [])][:2]
        title = " v ".join(teams) if len(teams) == 2 else (info.get("title") or "")
        league = re.sub(r"\b(19|20)\d\d(/\d+)?\b", "", info.get("league") or "").strip(" -,")
        venue = (info.get("venue") or "").split(",")[0]
        parts = [p.upper() for p in (title, league, venue) if p]
        txt = "  ·  ".join(parts)
        d.text((240, 75), txt, font=fit(d, txt, IB, 26, 1440), fill=(230, 235, 245), anchor="lm")
        lg = self.s.league_logo
        if lg is not None:
            l2 = lg.copy()
            l2.thumbnail((140, 140))          # tournament logo, big
            im.paste(l2, (W - 50 - l2.width, 75 - l2.height // 2), l2)
        return im

    # ---------- ticker (slim, under the gold bar) ----------
    def set_facts(self, facts):
        f = IB(22)
        text = "   •   ".join(x.upper() for x in facts) + "   •   FOLLOW ALFHA CRICKET FOR EVERY BALL LIVE   •   "
        d = ImageDraw.Draw(Image.new("RGB", (1, 1)))
        w = int(d.textlength(text, font=f)) + 4
        im = Image.new("RGBA", (w, 36), (0, 0, 0, 0))
        ImageDraw.Draw(im).text((0, 4), text, font=f, fill=(200, 210, 235))
        self.tick = (im, w)

    def _draw_ticker(self, img, t):
        if not self.tick:
            return
        im, w = self.tick
        off = int(t * 90) % w
        for k in range(3):
            x = k * w - off + 60
            if x < W:
                img.paste(im, (x, TICK_Y), im)
        ImageDraw.Draw(img).rectangle((0, TICK_Y, 58, TICK_Y + 36), fill=(4, 8, 20))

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
        old = self.v
        if old is not None and v is not old:
            if v["runs"] != old["runs"]:
                self.score_from, self.score_t = old["runs"], t
            if v.get("win") is not None and old.get("win") is not None and v["win"] != old["win"]:
                self.win_from, self.win_t = old["win"], t
        if v is not old:
            self.s.refresh_logos(self.info)   # logos found by the background search show from the next ball
            self.v = v
            keep = (t - self.scene_t0) // SCENE_EVERY if self.scenes else 0
            self.scenes = self._scenes(v)
            self.scene_t0 = t - keep * SCENE_EVERY - 0.8 if self.scenes else t
            self.cards = self._cards_t1(v, t)
            self.bar = self._bar(v)
            self.need_bar = self._need(v)
        if up.ev is not None:
            if self.ball_t > 0 and 5 < t - self.ball_t < 120:
                self.gap = self.gap * 0.7 + (t - self.ball_t) * 0.3
            self.ball_t = t
            try:
                self.ball_scene, self.ball_scene_t = self._scene_ball(up.ev, v), t
            except Exception:
                self.ball_scene = None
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
                stats = [("RUNS", bt["runs"] if bt else 0), ("BALLS", bt["balls"] if bt else 0), ("SCORE", v["score"])]
                self.card_kind, self.card_t = "spot", t
                self.card_v = self._spot_sprite("NEW BATTER", nm, v["bat_team"], stats, f"{v['bat_team']} · {v['overs']} overs")
            elif ln.startswith("End of over"):
                m = re.match(r"End of over (\d+): (\d+)", ln)
                on, runs = (int(m.group(1)), int(m.group(2))) if m else (0, 0)
                _, balls = v["last_over"] if v["last_over"][0] == on else v["this_over"]
                self.card_kind, self.card_t = "over", t
                self.card_over_no = on
                self.force = (self._scene_over(on, balls, runs, v), t + 1.1, POP + 3)
            self.last_busy = t

    # ---------- panel scenes ----------
    def _shell(self, title, right=""):
        im = rbox((PW, PH), 24, (10, 16, 36, 215), (255, 255, 255, 60), 2)
        d = ImageDraw.Draw(im)
        d.text((28, 30), title, font=IK(24), fill=CYAN, anchor="lm")
        if right:
            d.text((PW - 28, 30), right.upper(), font=fit(d, right.upper(), IK, 22, 600), fill=WHITE, anchor="rm")
        d.line((28, 54, PW - 28, 54), fill=(255, 255, 255, 30), width=1)
        return im, d

    def _scenes(self, v):
        out = []
        st = next((b for b in v["crease"] if b.get("striker")), None)
        bw = v.get("bowler") or {}
        duel = f"{bw['name'].split()[-1]}  ›  {st['name'].split()[-1]}" if st and bw.get("name") else ""
        out.append(self._scene_manhattan(v, duel))
        if v.get("worm") and any(len(w) >= 2 for w in v["worm"].values()):
            out.append(self._scene_worm(v))
        if v["crease"]:
            out.append(self._scene_crease(v))
        if v["partnership"][1]:
            out.append(self._scene_partner(v))
        if v.get("win") is not None:
            out.append(self._scene_win(v))
        if bw.get("name"):
            out.append(self._scene_bowler(v, bw))
        if v.get("fow"):
            out.append(self._scene_fow(v))
        return [s for s in out if s]

    def _scene_ball(self, ev, v):
        it = ev.item or {}
        f = ball_facts(it)
        bw = _nm(it.get("bowler")) or (v.get("bowler") or {}).get("name", "")
        bt = _nm(it.get("batsman"))
        duel = f"{bw.split()[-1]}  ›  {bt.split()[-1]}" if bw and bt else ""
        im, d = self._shell("THIS BALL", duel)
        # field map: batter at the centre, bowler's end straight down
        cx, cy, R = 330, 262, 188
        d.ellipse((cx - R - 22, cy - R - 22, cx + R + 22, cy + R + 22), fill=(20, 40, 30, 255))
        for i in range(8):
            c = (28, 110, 50) if i % 2 else (34, 126, 58)
            y0 = cy - R + i * 2 * R / 8
            band = Image.new("L", im.size, 0)
            ImageDraw.Draw(band).rectangle((cx - R, y0, cx + R, y0 + 2 * R / 8), fill=255)
            circ = Image.new("L", im.size, 0)
            ImageDraw.Draw(circ).ellipse((cx - R, cy - R, cx + R, cy + R), fill=255)
            im.paste(c + (255,), (0, 0), ImageChops.multiply(band, circ))
        d = ImageDraw.Draw(im)
        d.ellipse((cx - R, cy - R, cx + R, cy + R), outline=WHITE, width=3)
        for a in range(0, 360, 12):   # inner ring, dashed
            r2 = R * 0.55
            a0, a1 = math.radians(a), math.radians(a + 6)
            d.line((cx + r2 * math.cos(a0), cy + r2 * math.sin(a0), cx + r2 * math.cos(a1), cy + r2 * math.sin(a1)),
                   fill=(255, 255, 255, 120), width=2)
        d.rectangle((cx - 9, cy - 4, cx + 9, cy + 60), fill=(205, 180, 125))
        d.text((cx - R + 10, cy + R + 4), "OFF", font=IK(16), fill=MUTED)
        d.text((cx + R - 10, cy + R + 4), "LEG", font=IK(16), fill=MUTED, anchor="ra")
        runs = int(((it.get("scoreValue") if it.get("scoreValue") is not None else 0)) or 0)
        out = ev.kind == "wicket"
        res = "OUT" if out else ("SIX" if ev.kind == "six" else "FOUR" if ev.kind == "four" else
                                 ("NO RUN" if runs == 0 else f"{runs} RUN{'S' if runs != 1 else ''}"))
        if out:
            how = (it.get("dismissal") or {}).get("type") or ""
            res = f"OUT · {how.upper()}" if how else "OUT"
        rows = []
        if f.get("speed"):
            rows.append(("SPEED", f"{f['speed']} km/h", True))
        if f.get("length"):
            rows.append(("LENGTH", f["length"], False))
        if f.get("shot"):
            rows.append(("SHOT", f["shot"], False))
        if f.get("to"):
            rows.append(("WENT TO", f["to"][0], False))
        if f.get("distance"):
            rows.append(("DISTANCE", f"{f['distance']} m", True))
        rows.append(("RESULT", res, True))
        if len(rows) < 3 and bt:          # little detail in the feed: fill with the batter's and bowler's real figures
            b_ = it.get("batsman") or {}
            rows.append(("BATTER", f"{bt.upper()}  {b_.get('totalRuns', 0)} ({b_.get('faced', 0)})", False))
        if len(rows) < 3 and bw:
            w_ = it.get("bowler") or {}
            rows.append(("BOWLER", f"{bw.upper()}  {w_.get('wickets', 0)}-{w_.get('conceded', 0)} ({w_.get('overs', 0):g})", False))
        rows = rows[:5]
        gap = min(110, 400 / max(1, len(rows)))
        tight = gap < 95
        for i, (k_, s_, big) in enumerate(rows):
            y = 76 + i * gap
            d.text((720, y), k_, font=IK(18 if tight else 20), fill=CYAN)
            col = RED if k_ == "RESULT" and out else (GOLD if k_ in ("RESULT", "DISTANCE") else WHITE)
            size = (40 if tight else 50) if big else (28 if tight else 32)
            d.text((720, y + (22 if tight else 26)), s_, font=fit(d, s_, A if big else IK, size, 450), fill=col)
        to = f.get("to")
        kind = ev.kind

        def anim(dr, img, x, y, k, t, to=to, kind=kind):
            if not to:
                pr = 0.5 + 0.5 * math.sin(t * 4)
                dr.ellipse((x + cx - 8 - 6 * pr, y + cy - 8 - 6 * pr, x + cx + 8 + 6 * pr, y + cy + 8 + 6 * pr),
                           outline=GOLD, width=3)
                return
            _, ang, deep = to
            a = math.radians(90 - ang)        # 0 = straight down the ground, off side on the left
            L = R * (0.97 if deep or kind in ("four", "six") else 0.6) * ease(k * 1.3)
            ex, ey = x + cx + L * math.cos(a), y + cy + L * math.sin(a)
            col = GOLD if kind in ("four", "six") else (RED if kind == "wicket" else WHITE)
            dr.line((x + cx, y + cy, ex, ey), fill=col, width=6)
            pr = 0.5 + 0.5 * math.sin(t * 6)
            r = 10 + 5 * pr
            dr.ellipse((ex - r - 6, ey - r - 6, ex + r + 6, ey + r + 6), outline=col, width=2)
            dr.ellipse((ex - 9, ey - 9, ex + 9, ey + 9), fill=(200, 25, 35), outline=WHITE, width=2)
        return im, anim

    def _scene_manhattan(self, v, duel):
        im, d = self._shell("RUNS PER OVER", duel)
        n = v.get("innings", 1)
        cum = (v.get("worm") or {}).get(n, [])
        per = [b - a for a, b in zip([0] + cum[:-1], cum)]
        on, balls = v["this_over"]
        now = sum(runs_of(b) for b in balls) if balls and len(cum) < on else None
        lim = max(v["limit"] // 6 if v.get("limit") else 0, len(per) + 1, 10)
        top = max(per + [now or 0, 12])
        top = int(math.ceil(top / 4.0) * 4)
        x0, y0, x1, y1 = 80, 90, 820, 440
        for i in range(5):
            yy = y1 - (y1 - y0) * i / 4
            d.line((x0, yy, x1, yy), fill=(255, 255, 255, 25), width=1)
            d.text((x0 - 14, yy), str(int(top * i / 4)), font=IM(16), fill=MUTED, anchor="rm")
        bw_ = (x1 - x0) / lim
        wk_overs = set()
        for (_, r, _, _) in v.get("fow") or []:
            for i, c in enumerate(cum):
                if c >= r:
                    wk_overs.add(i)
                    break
            else:
                if now is not None:
                    wk_overs.add(len(cum))
        bars = [(i, r, BLUE if r < 10 else GOLD) for i, r in enumerate(per)]
        if now is not None:
            bars.append((len(per), now, (120, 140, 190)))
        step = 5 if lim > 20 else 2
        for i in range(0, lim, step):
            d.text((x0 + bw_ * (i + 0.5) + bw_ * (step - 1), y1 + 16), str(i + step), font=IM(15), fill=MUTED, anchor="mm")
        # right side: real numbers
        last5 = sum(per[-5:]) if per else 0
        best = max(range(len(per)), key=lambda i: per[i]) if per else None
        stats = [("RUN RATE", f"{v['crr']:.2f}")]
        if len(per) >= 5:
            stats.append(("LAST 5 OVERS", str(last5)))
        if best is not None:
            stats.append(("BEST OVER", f"{per[best]} (over {best + 1})"))
        if v.get("rrr") is not None:
            stats.append(("REQUIRED RATE", f"{v['rrr']:.2f}"))
        elif v.get("projected"):
            stats.append(("PROJECTED", str(v["projected"])))
        for i, (k, s) in enumerate(stats[:4]):
            d.text((880, 84 + i * 94), k, font=IK(18), fill=CYAN)
            d.text((880, 106 + i * 94), s, font=fit(d, s, A, 44, 290), fill=WHITE if i else GOLD)

        def anim(dr, img, x, y, k, t, bars=bars, wk=wk_overs):
            n_ = len(bars)
            for j, (i, r, c) in enumerate(bars):
                e = ease(k * (1 + n_ * 0.06) - j * 0.06)
                if e <= 0:
                    continue
                bx = x + x0 + bw_ * i + 3
                h = (y1 - y0) * r / top * e
                live = j == n_ - 1 and c == (120, 140, 190)
                if live:
                    c = tuple(int(a + (255 - a) * 0.3 * (0.5 + 0.5 * math.sin(t * 5))) for a in c)
                dr.rectangle((bx, y + y1 - h, bx + bw_ - 6, y + y1), fill=c)
                if i in wk and e > 0.8:
                    dr.ellipse((bx + bw_ / 2 - 11, y + y1 - h - 28, bx + bw_ / 2 + 7, y + y1 - h - 10), fill=RED,
                               outline=WHITE, width=2)
                if e > 0.95 and bw_ > 26 and r:
                    dr.text((bx + (bw_ - 6) / 2, y + y1 - h - (36 if i in wk else 12)), str(r), font=IB(15), fill=WHITE,
                            anchor="mb")
        return im, anim

    def _scene_worm(self, v):
        worm = v["worm"]
        right = f"{short(v['bowl_team'], 18)} {v['other_score']}" if v.get("other_score") else ""
        im, d = self._shell("RUN WORM", right)
        lim = (v["limit"] // 6) if v.get("limit") else max([len(w) for w in worm.values()] + [20])
        top = max([max(w) for w in worm.values() if w] + [v["runs"], v.get("target") or 0, 40])
        top = int(math.ceil(top / 40.0) * 40)          # 4 grid steps, each a round 10s number
        x0, y0, x1, y1 = 90, 90, 1150, 440
        for i in range(5):
            yy = y1 - (y1 - y0) * i / 4
            d.line((x0, yy, x1, yy), fill=(255, 255, 255, 25), width=1)
            d.text((x0 - 14, yy), str(int(top * i / 4)), font=IM(16), fill=MUTED, anchor="rm")
        for i in range(0, lim + 1, 5 if lim > 20 else 2):
            d.text((x0 + (x1 - x0) * i / lim, y1 + 18), str(i), font=IM(15), fill=MUTED, anchor="mm")
        if v.get("target"):
            ty = y1 - (y1 - y0) * v["target"] / top
            for xx in range(x0, x1, 24):
                d.line((xx, ty, xx + 12, ty), fill=RED, width=2)
            d.text((x1, ty - 6), f"TARGET {v['target']}", font=IK(18), fill=RED, anchor="rb")
        cols = {}
        teams = [x["name"] for x in self.info.get("teams", [])][:2]
        cur_n = v.get("innings", 1)
        lines = []
        for n, w in sorted(worm.items()):
            team = v["bat_team"] if n == cur_n else v["bowl_team"]
            c = self.tc(team, 0) if team in teams else (GOLD if n == cur_n else CYAN)
            if c in cols.values():
                c = GOLD if c != GOLD else CYAN
            cols[n] = c
            pts = [(x0, y1)] + [(x0 + (x1 - x0) * (i + 1) / lim, y1 - (y1 - y0) * r / top) for i, r in enumerate(w[:lim])]
            lines.append((pts, c, short(team, 14).upper()))
        for i, (_, c, nm) in enumerate(lines):
            d.rounded_rectangle((x0 + 20 + i * 240, y0 - 4, x0 + 44 + i * 240, y0 + 12), 4, fill=c)
            d.text((x0 + 54 + i * 240, y0 + 4), nm, font=IK(18), fill=WHITE, anchor="lm")

        def anim(dr, img, x, y, k, t, lines=lines):
            for pts, c, _ in lines:
                m = max(2, int(len(pts) * k + 0.999))
                p = [(x + a, y + b) for a, b in pts[:m]]
                if len(p) > 1:
                    dr.line(p, fill=c, width=6, joint="curve")
                    ex, ey = p[-1]
                    r = 9 + 3 * math.sin(t * 6)
                    dr.ellipse((ex - r, ey - r, ex + r, ey + r), fill=c, outline=WHITE, width=2)
        return im, anim

    def _scene_crease(self, v):
        im, d = self._shell("AT THE CREASE", f"{short(v['bat_team'], 20)} {v['score']} ({v['overs']})")
        rows = []
        for i, b in enumerate(v["crease"][:2]):
            y = 80 + i * 205
            ph = circle(self.photo(b["name"], v["bat_team"], 170, 170), 170, GOLD if b.get("striker") else (120, 130, 160), 5)
            im.paste(ph, (36, y), ph)
            nm = b["name"].upper() + ("  *" if b.get("striker") else "")
            d.text((236, y + 30), nm, font=fit(d, nm, IK, 34, 560), fill=WHITE, anchor="lm")
            sr = b["runs"] * 100 / b["balls"] if b["balls"] else 0
            stats = [("BALLS", b["balls"]), ("4s", b.get("fours", 0)), ("6s", b.get("sixes", 0)), ("SR", f"{sr:.0f}")]
            for j, (k_, s) in enumerate(stats):
                xx = 640 + j * 130
                d.text((xx, y + 72), str(s), font=A(48), fill=WHITE)
                d.text((xx, y + 136), k_, font=IK(16), fill=MUTED)
            d.rounded_rectangle((236, y + 156, 600, y + 170), 7, fill=(30, 36, 60))
            rows.append((y, b["runs"], sr))

        def anim(dr, img, x, y, k, t, rows=rows):
            for j, (yy, r, sr) in enumerate(rows):
                e = ease(k * 1.4 - j * 0.3)
                s = str(int(round(r * e)))
                dr.text((x + 236, y + yy + 52), s, font=A(72), fill=GOLD)
                w_ = 364 * min(1.0, sr / 200) * e
                if w_ > 16:
                    dr.rounded_rectangle((x + 236, y + yy + 156, x + 236 + w_, y + yy + 170), 7, fill=LIME)
        return im, anim

    def _scene_partner(self, v):
        pr, pb, parts = v["partnership"]
        rr = pr * 6 / pb if pb else 0
        im, d = self._shell("PARTNERSHIP", f"for wicket {v['wkts'] + 1}")
        d.text((600, 250), f"runs from {pb} balls  ·  run rate {rr:.2f}", font=IB(30), fill=MUTED, anchor="mm")
        tot = sum(r for _, r in parts) or 1
        segs, x = [], 100
        for i, (nm, r) in enumerate(parts[:2]):
            wdt = max(80, int(1000 * r / tot)) if len(parts) > 1 else 1000
            wdt = min(wdt, 1100 - x)
            c = LIME if i == 0 else CYAN
            segs.append((x, wdt, c))
            lab = f"{nm.upper()}  {r}"
            if i == 0:
                d.text((100, 410), lab, font=fit(d, lab, IK, 30, 480), fill=c, anchor="lm")
            else:
                d.text((1100, 410), lab, font=fit(d, lab, IK, 30, 480), fill=c, anchor="rm")
            x += wdt + 8

        def anim(dr, img, x, y, k, t, pr=pr, segs=segs):
            s = str(int(round(pr * ease(k))))
            dr.text((x + 600, y + 160), s, font=A(150), fill=WHITE, anchor="mm")
            for sx, wdt, c in segs:
                dr.rounded_rectangle((x + sx, y + 320, x + sx + max(24, int(wdt * ease(k))), y + 364), 18, fill=c)
        return im, anim

    def _scene_win(self, v):
        im, d = self._shell("WIN CHANCE", v.get("need", ""))
        rows = ((v["bat_team"], v["win"], self.tc(v["bat_team"], 0)), (v["bowl_team"], 100 - v["win"], self.tc(v["bowl_team"], 0)))
        for i, (tm, pct, c) in enumerate(rows):
            y = 100 + i * 170
            lg = self.logo(tm, 72)
            im.paste(lg, (30, y - 14), lg)
            d.text((210, y + 30), tm.upper(), font=fit(d, tm.upper(), IK, 36, 700), fill=WHITE, anchor="lm")
            d.rounded_rectangle((210, y + 76, 980, y + 112), 18, fill=(30, 36, 60))
        d.text((40, 450), "Based on runs needed, balls left and wickets in hand", font=IM(20), fill=MUTED, anchor="lm")

        def anim(dr, img, x, y, k, t, rows=rows):
            for i, (tm, pct, c) in enumerate(rows):
                yy = y + 100 + i * 170
                e = ease(k)
                dr.rounded_rectangle((x + 210, yy + 76, x + 210 + max(36, int(770 * pct / 100 * e)), yy + 112), 18, fill=c)
                s = f"{int(round(pct * e))}%"
                dr.text((x + 1160, yy + 60), s, font=A(80), fill=c, anchor="rm")
        return im, anim

    def _scene_bowler(self, v, bw):
        im, d = self._shell("BOWLER", f"{short(v['bowl_team'], 20)}")
        ph = circle(self.photo(bw["name"], v["bowl_team"], 230, 230), 230, self.tc(v["bowl_team"], 0), 6)
        im.paste(ph, (40, 100), ph)
        d.text((310, 120), bw["name"].upper(), font=fit(d, bw["name"].upper(), A, 64, 840), fill=WHITE, anchor="lm")
        ovs = bw.get("overs", 0)
        econ = bw["runs"] / (int(ovs) + (ovs - int(ovs)) * 10 / 6) if ovs else 0
        stats = [("OVERS", f"{ovs:g}"), ("RUNS", bw["runs"]), ("WICKETS", bw["wkts"]), ("ECONOMY", f"{econ:.2f}")]
        if bw.get("dots") is not None:
            stats.append(("DOTS", bw["dots"]))
        for j, (k_, s) in enumerate(stats):
            d.text((310 + j * 170, 190), str(s), font=A(60), fill=GOLD if k_ == "WICKETS" else WHITE)
            d.text((310 + j * 170, 272), k_, font=IK(18), fill=MUTED)
        on, balls = v["this_over"]
        d.text((310, 345), f"OVER {on}" if on else "THIS OVER", font=IK(22), fill=CYAN, anchor="lm")

        def anim(dr, img, x, y, k, t, balls=list(balls[:9])):
            for j, b in enumerate(balls):
                sc = back(k * len(balls) * 0.5 - j * 0.4)
                if sc <= 0:
                    continue
                cx, cy, r = x + 340 + j * 92, y + 410, 36 * sc
                dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ball_col(b), outline=WHITE, width=2)
                if sc > 0.7:
                    dr.text((cx, cy), b, font=A(38) if len(b) <= 1 else IB(22), fill=WHITE, anchor="mm")
        return im, anim

    def _scene_fow(self, v):
        im, d = self._shell("FALL OF WICKETS", short(v["bat_team"], 24))
        rows = []
        for i, (wk, runs, nm, sc) in enumerate(reversed(v["fow"][-4:])):
            row = Image.new("RGBA", (1140, 86), (0, 0, 0, 0))
            rd = ImageDraw.Draw(row)
            rd.rounded_rectangle((0, 0, 1139, 85), 16, fill=(255, 255, 255, 18))
            rd.rounded_rectangle((0, 0, 150, 85), 16, fill=RED if i == 0 else (60, 66, 100))
            rd.text((75, 43), f"{wk}-{runs}", font=A(44), fill=WHITE, anchor="mm")
            rd.text((180, 30), nm.upper(), font=fit(rd, nm.upper(), IK, 30, 900), fill=WHITE, anchor="lm")
            rd.text((180, 64), sc, font=fit(rd, sc, IB, 22, 900), fill=MUTED, anchor="lm")
            rows.append((72 + i * 104, row))

        def anim(dr, img, x, y, k, t, rows=rows):
            for j, (ry, row) in enumerate(rows):
                e = ease(k * 2.2 - j * 0.35)
                if e > 0:
                    img.paste(row, (int(x + 30 - 400 * (1 - e)), y + ry), row.getchannel("A").point(lambda a, e=e: int(a * e)))
        return im, anim

    def _scene_over(self, on, balls, runs, v):
        im, d = self._shell(f"END OF OVER {on}", f"{short(v['bat_team'], 20)} {v['score']}")
        d.text((330, 370), f"run{'s' if runs != 1 else ''} from the over", font=IB(32), fill=MUTED, anchor="mm")
        bw = v.get("bowler") or {}
        if bw.get("name"):
            s = f"{bw['name']}  {bw.get('overs', 0):g} - {bw['runs']} - {bw['wkts']}"
            d.text((330, 430), s, font=fit(d, s, IB, 28, 560), fill=WHITE, anchor="mm")

        def anim(dr, img, x, y, k, t, balls=list(balls[:9]), runs=runs):
            dr.text((x + 330, y + 220), str(int(round(runs * ease(k * 1.5)))), font=A(220), fill=GOLD, anchor="mm")
            n = len(balls)
            for j, b in enumerate(balls):
                sc = back(k * 3 - j * 0.3)
                if sc <= 0:
                    continue
                cx, cy, r = x + 690 + (j % 6) * 88, y + 180 + (j // 6) * 110, 38 * sc
                dr.ellipse((cx - r, cy - r, cx + r, cy + r), fill=ball_col(b), outline=WHITE, width=3)
                if sc > 0.7:
                    dr.text((cx, cy), b, font=A(42) if len(b) <= 1 else IB(24), fill=WHITE, anchor="mm")
        return im, anim

    def _draw_scenes(self, img, t):
        spot_on = self.spot_v is not None and t - self.spot_t < SPOT_FOR
        new_bat = self.card_kind == "spot" and t - self.card_t < POP
        if spot_on or new_bat:
            sp = self.card_v if new_bat else self.spot_v
            key = id(sp)
            if key not in self._spot_small:
                self._spot_small = {key: sp.resize((int(sp.width * PH / sp.height * 0.98), int(PH * 0.98)), Image.BILINEAR)}
            sm = self._spot_small[key]
            t0, dur = (self.card_t, POP) if new_bat else (self.spot_t, SPOT_FOR)
            age = t - t0
            k = ease(age / 0.6) * (1 - ease((age - dur + 0.5) / 0.5))
            img.paste(sm, (int(PX0 - 1300 * (1 - k)), PY0 + 4), sm)
            return
        if self.force and self.force[1] <= t < self.force[1] + self.force[2]:
            (sp, anim), t0, dur = self.force
            age = t - t0
            img.paste(sp, (PX0, PY0), sp)
            anim(ImageDraw.Draw(img), img, PX0, PY0, ease(age / 1.6), t)
            return
        if self.ball_scene and 0 <= t - self.ball_scene_t < BALL_FOR and t - self.ball_scene_t < self.gap - 2:
            sp, anim = self.ball_scene
            age = t - self.ball_scene_t
            e = ease(age / 0.5)
            img.paste(sp, (PX0, PY0 + int(30 * (1 - e))), sp)
            anim(ImageDraw.Draw(img), img, PX0, PY0 + int(30 * (1 - e)), ease((age - 0.4) / 1.2), t)
            self.scene_t0 = t - 0.8              # the rotation starts fresh after it
            return
        if not self.scenes:
            return
        n = len(self.scenes)
        el = t - self.scene_t0
        i = int(el // SCENE_EVERY) % n
        k = el % SCENE_EVERY
        cur, anim = self.scenes[i]
        d = ImageDraw.Draw(img)
        if k < 0.8 and n > 1:      # wipe: the new scene opens behind a cyan scan line
            old, _ = self.scenes[(i - 1) % n]
            e = ease(k / 0.8)
            img.paste(old, (PX0, PY0), old)
            wv = max(1, int(PW * e))
            c = cur.crop((0, 0, wv, PH))
            img.paste(c, (PX0, PY0), c)
            d.rectangle((PX0 + wv - 4, PY0 + 6, PX0 + wv, PY0 + PH - 6), fill=CYAN)
        else:
            img.paste(cur, (PX0, PY0), cur)
            anim(d, img, PX0, PY0, ease((k - 0.8) / 1.6), t)
        # progress line and scene dots
        p = (el % SCENE_EVERY) / SCENE_EVERY
        d.rectangle((PX0 + 24, PY0 + PH - 10, PX0 + 24 + int((PW - 48) * p), PY0 + PH - 7), fill=CYAN)
        for j in range(n):
            cx = PX0 + PW - 40 - (n - 1 - j) * 22
            d.ellipse((cx - 5, PY0 + PH - 30, cx + 5, PY0 + PH - 20), fill=CYAN if j == i else (80, 90, 120))

    # ---------- right card: striker, then bowler ----------
    def _card1(self, name, team, label, stats, accent):
        ph = self.photo(name, team, CW + 40, 300).convert("RGB")
        im = rbox((CW, CH), 26, (10, 16, 36, 215), (255, 255, 255, 60), 2)
        d = ImageDraw.Draw(im)
        nm = name.upper()
        d.text((30, 330), nm, font=fit(d, nm, A, 56, CW - 60), fill=WHITE, anchor="lm")
        for i, (k, s) in enumerate(stats[:4]):
            xx = 30 + i * 118
            d.text((xx, 398), str(s), font=fit(d, str(s), A, 52, 112), fill=GOLD, anchor="lm")
            d.text((xx, 444), k, font=IK(17), fill=(170, 180, 210), anchor="lm")
        lab = Image.new("RGBA", (CW, 110), (0, 0, 0, 0))
        ld = ImageDraw.Draw(lab)
        lw = ld.textlength(label, font=IK(20)) + 28
        ld.rounded_rectangle((16, 14, 16 + lw, 50), 10, fill=accent)
        ld.text((30, 32), label, font=IK(20), fill=text_on(accent), anchor="lm")
        lg = self.logo(team, 44)
        lab.paste(lg, (CW - lg.width - 10, 8), lg)
        return im, ph, lab

    def _cards_t1(self, v, t):
        out = {}
        st = next((b for b in v["crease"] if b.get("striker")), v["crease"][0] if v["crease"] else None)
        if st:
            out["bat"] = self._card1(st["name"], v["bat_team"], "ON STRIKE" if st.get("striker") else "BATTING",
                                     [("RUNS", st["runs"]), ("BALLS", st["balls"]), ("FOURS", st.get("fours", 0)),
                                      ("SIXES", st.get("sixes", 0))], GOLD)
        bw = v.get("bowler") or {}
        if bw.get("name"):
            ovs = bw.get("overs", 0)
            econ = bw["runs"] / (int(ovs) + (ovs - int(ovs)) * 10 / 6) if ovs else 0
            out["bowl"] = self._card1(bw["name"], v["bowl_team"], "BOWLING",
                                      [("WICKETS", bw["wkts"]), ("RUNS", bw["runs"]), ("OVERS", f"{ovs:g}"),
                                       ("ECON", f"{econ:.1f}")], self.tc(v["bowl_team"], 0))
        return out

    def _draw_card1(self, img, t):
        if not self.cards:
            return
        cyc = CARD_BAT + CARD_BOWL
        ph_ = t % cyc
        which = "bat" if ph_ < CARD_BAT or "bowl" not in self.cards else "bowl"
        if which not in self.cards:
            which = next(iter(self.cards))
        edge = min(ph_, abs(ph_ - CARD_BAT), cyc - ph_)
        sq = 1.0
        if "bowl" in self.cards and "bat" in self.cards and edge < 0.3:
            sq = max(0.04, edge / 0.3)          # card flips over at each change
        box, ph, lab = self.cards[which]
        card = box.copy()
        drift = (math.sin(t * 0.15) + 1) * 20
        crop = ph.crop((int(drift), int(drift / 2), int(drift) + CW, int(drift / 2) + 280))
        card.paste(crop, (0, 0), self._photo_mask())
        card.alpha_composite(lab)
        self._milestone_tag(card, which, t)
        if sq < 1:
            w = max(2, int(CW * sq))
            card = card.resize((w, CH), Image.BILINEAR)
            img.paste(card, (CX0 + (CW - w) // 2, CY0), card)
        else:
            img.paste(card, (CX0, CY0 + int(3 * math.sin(t * 1.1))), card)

    def _photo_mask(self):
        if not hasattr(self, "_pm"):
            m = Image.new("L", (CW, 280), 0)
            ImageDraw.Draw(m).rounded_rectangle((0, 0, CW - 1, 320), 26, fill=255)
            g = Image.linear_gradient("L").resize((CW, 60))
            m.paste(ImageOps.invert(g), (0, 220), None)
            self._pm = ImageChops.multiply(m, Image.new("L", (CW, 280), 255))
        return self._pm

    def _milestone_tag(self, card, which, t):
        if which != "bat" or not self.v:
            return
        st = next((b for b in self.v["crease"] if b.get("striker")), None)
        if not st:
            return
        nxt = (st["runs"] // 50 + 1) * 50
        need = nxt - st["runs"]
        if not 1 <= need <= 10:
            return
        txt = f"NEEDS {need} FOR {nxt}"
        d = ImageDraw.Draw(card)
        w = d.textlength(txt, font=IK(22)) + 36
        pulse = 0.5 + 0.5 * math.sin(t * 6)
        x, y = CW - w - 16, 236
        g = int(2 + 4 * pulse)
        d.rounded_rectangle((x - g, y - g, x + w + g, y + 38 + g), 19 + g, fill=(255, int(150 + 60 * pulse), 40))
        d.rounded_rectangle((x, y, x + w, y + 38), 19, fill=GOLD)
        d.text((x + w / 2, y + 19), txt, font=IK(22), fill=NAVY, anchor="mm")

    # ---------- commentary strip + this over ----------
    def _draw_strip(self, img, t):
        v = self.v
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((PX0, ST_Y, 1300, ST_Y + 90), 18, fill=(255, 255, 255))
        d.rounded_rectangle((PX0, ST_Y, 230, ST_Y + 90), 18, fill=GREEN)
        d.rectangle((210, ST_Y, 230, ST_Y + 90), fill=GREEN)
        d.text((145, ST_Y + 45), v["overs"], font=fit(d, v["overs"], A, 48, 150), fill=WHITE, anchor="mm")
        if self.line:
            age = t - self.line_t
            f = fit(d, self.line, IB, 32, 1010)
            n = int(age * 70) + 1
            shown = self.line[:n]
            cur = "|" if n < len(self.line) and int(t * 4) % 2 else ""
            d.text((260, ST_Y + 45), shown + cur, font=f, fill=(15, 20, 35), anchor="lm")
        # this over
        x = CX0
        d.rounded_rectangle((x, ST_Y, x + CW, ST_Y + 90), 18, fill=DARK)
        d.text((x + 24, ST_Y + 45), "THIS\nOVER", font=IK(18), fill=(170, 180, 210), anchor="lm", spacing=2)
        _, balls = v["this_over"]
        show = balls[-6:] if len(balls) > 6 else balls
        step = 58
        for i in range(6):
            bx = x + 135 + i * step
            if i < len(show):
                b = show[i]
                sc = back((t - self.ball_t) / 0.45) if i == len(show) - 1 and t - self.ball_t < 1 else 1
                if sc <= 0:
                    continue
                r = 25 * sc
                d.ellipse((bx - r, ST_Y + 45 - r, bx + r, ST_Y + 45 + r), fill=ball_col(b))
                if sc > 0.6:
                    d.text((bx, ST_Y + 45), b, font=A(28) if len(b) <= 1 else IB(16), fill=WHITE, anchor="mm")
            elif i == len(show):
                a = int(130 + 110 * math.sin(t * 6))
                d.ellipse((bx - 25, ST_Y + 20, bx + 25, ST_Y + 70), outline=(a, a, a), width=3)
            else:
                d.ellipse((bx - 25, ST_Y + 20, bx + 25, ST_Y + 70), outline=(60, 70, 100), width=2)

    # ---------- score bar ----------
    def _bar(self, v):
        im = rbox((W - 120, 170), 26, (8, 12, 30, 240))
        d = ImageDraw.Draw(im)
        bc, bd = self.tc(v["bat_team"], 0), self.tc(v["bat_team"], 1)
        d.rounded_rectangle((0, 0, 500, 169), 26, fill=bd)
        d.rectangle((480, 0, 500, 169), fill=bd)
        d.rectangle((496, 0, 502, 169), fill=bc)
        lg = self.logo(v["bat_team"], 70)       # batting team's logo fills the team block
        im.paste(lg, (12, (170 - lg.height) // 2), lg)
        x = 540
        for b in v["crease"][:2]:
            on = b.get("striker")
            ph = circle(self.photo(b["name"], v["bat_team"], 110, 110), 110, GOLD if on else (90, 100, 130), 4)
            im.paste(ph, (x, 30), ph)
            last = b["name"].split()[-1].upper()
            d.text((x + 130, 62), last, font=fit(d, last, IK, 32, 190), fill=WHITE, anchor="lm")
            r = str(b["runs"])
            d.text((x + 130, 118), r, font=A(60), fill=GOLD if on else WHITE, anchor="lm")
            d.text((x + 140 + d.textlength(r, font=A(60)), 124), f"({b['balls']})", font=IB(28), fill=(160, 170, 200),
                   anchor="lm")
            x += 340
        d.line((x - 20, 25, x - 20, 145), fill=(60, 70, 110), width=3)
        bw = v.get("bowler") or {}
        if bw.get("name"):
            wc = self.tc(v["bowl_team"], 0)
            ph = circle(self.photo(bw["name"], v["bowl_team"], 110, 110), 110, wc, 4)
            im.paste(ph, (x, 30), ph)
            last = bw["name"].split()[-1].upper()
            d.text((x + 130, 62), last, font=fit(d, last, IK, 32, 230), fill=WHITE, anchor="lm")
            s = f"{bw['wkts']}-{bw['runs']} ({bw.get('overs', 0):g})"
            d.text((x + 130, 118), s, font=fit(d, s, A, 54, 260), fill=(120, 230, 160), anchor="lm")
        lg2 = self.logo(v["bowl_team"], 58)
        rx = W - 120 - 24 - lg2.width
        im.paste(lg2, (rx, 6), lg2)
        if v.get("target"):
            d.text((rx + lg2.width // 2, 152), f"TARGET {v['target']}", font=IK(20), fill=WHITE, anchor="mm")
        elif v.get("other_score"):
            d.text((rx + lg2.width // 2, 152), v["other_score"], font=IK(20), fill=WHITE, anchor="mm")
        return im

    def _need(self, v):
        im = rbox((W - 120, 56), 16, GOLD + (255,))
        d = ImageDraw.Draw(im)
        if v.get("target"):
            m = re.search(r"need (\d+) runs? from (\d+) balls", v.get("need", ""))
            txt = (f"{short(v['bat_team'], 18)} NEED {m.group(1)} RUNS FROM {m.group(2)} BALLS".upper() if m
                   else v.get("need", "").upper())
        else:
            txt = f"{short(v['bat_team'], 18).upper()}  {v['score']}  AFTER {v['overs']} OVERS"
        d.text((30, 28), txt, font=fit(d, txt, IK, 30, 820), fill=DARK, anchor="lm")
        rr = f"CRR {v['crr']:.2f}"
        if v.get("rrr") is not None:
            rr = f"RRR {v['rrr']:.2f}  ·  " + rr
        elif v.get("projected"):
            rr += f"  ·  PROJECTED {v['projected']}"
        cx = 1060 if v.get("win") is not None else W - 150
        d.text((cx, 28), rr, font=IB(26), fill=DARK, anchor="mm" if v.get("win") is not None else "rm")
        return im

    def _draw_bars(self, img, t):
        v = self.v
        img.paste(self.bar, (60, BAR_Y), self.bar)
        d = ImageDraw.Draw(img)
        k = ease((t - self.score_t) / 0.8)
        runs = v["runs"]
        if self.score_from is not None and k < 1:
            runs = int(round(self.score_from + (v["runs"] - self.score_from) * k))
        s = f"{runs}/{v['wkts']}"
        pulse = 1 + 0.12 * max(0.0, 1 - (t - self.score_t) / 0.6)
        d.text((395, BAR_Y + 66), s, font=fit(d, s, A, int(96 * pulse), 280), fill=WHITE, anchor="mm")
        d.text((395, BAR_Y + 136), f"{v['overs']} OVERS", font=A(38), fill=GOLD, anchor="mm")
        i = next((j for j, b in enumerate(v["crease"][:2]) if b.get("striker")), None)
        if i is not None:                                   # striker: a ring that pulses round the photo
            g = int(6 + 5 * (0.5 + 0.5 * math.sin(t * 5)))
            x = 600 + i * 340
            d.ellipse((x - g, BAR_Y + 30 - g, x + 110 + g, BAR_Y + 140 + g), outline=GOLD, width=3)
        g = (t % 7) / 1.2                                   # a shine runs across the bar
        if g < 1:
            x = int(-300 + (W + 600) * g)
            m = Image.new("L", (W - 120, 170), 0)
            ImageDraw.Draw(m).polygon([(x, 0), (x + 90, 0), (x + 30, 170), (x - 60, 170)], fill=40)
            m = ImageChops.multiply(m, self.bar.getchannel("A"))
            img.paste(WHITE, (60, BAR_Y, W - 60, BAR_Y + 170), m)
        img.paste(self.need_bar, (60, NEED_Y), self.need_bar)
        if v.get("win") is not None:
            p = v["win"] / 100
            if self.win_from is not None:
                p = (self.win_from + (v["win"] - self.win_from) * ease((t - self.win_t) / 1.5)) / 100
            x0, x1, y = W - 640, W - 90, NEED_Y + 14
            bc, wc = self.tc(v["bat_team"], 0), self.tc(v["bowl_team"], 0)
            if bc == wc:
                wc = DARK
            d.rounded_rectangle((x0, y, x1, y + 28), 14, fill=wc)
            d.rounded_rectangle((x0, y, x0 + max(28, int((x1 - x0) * p)), y + 28), 14, fill=bc)
            d.text((x0 + 14, y + 14), f"{self.abbr(v['bat_team'])} {round(p * 100)}%", font=IK(20), fill=text_on(bc), anchor="lm")
            d.text((x1 - 14, y + 14), f"{100 - round(p * 100)}% {self.abbr(v['bowl_team'])}", font=IK(20), fill=text_on(wc),
                   anchor="rm")

    # ---------- frame ----------
    def _compose(self, t):
        img = self._bg(t)
        img.paste(self.header, (0, 0), self.header)
        self._draw_live(img, t)
        if self.v is None:
            return img
        self._draw_scenes(img, t)
        self._draw_card1(img, t)
        self._draw_strip(img, t)
        self._draw_bars(img, t)
        self._draw_ticker(img, t)
        self._draw_ask(img, t)
        if self.card_kind == "over" and 0 <= t - self.card_t < 1.3:
            self._draw_stinger(img, t - self.card_t)
        return img

    def frame(self, t):
        if self.cur is None:
            return None
        if self.cur.kind == "prematch":
            self.bg = self._bg(t)
            return self._prematch(t).tobytes()
        if self.v is None:
            return None
        if self.ev_sprites is not None and 0 <= t - self.ev_t < POP:
            img = self._bg(t)
            self._draw_event(img, t)
            self._draw_bars(img, t)
            self._draw_ticker(img, t)
            shake = 0
            if self.ev_kind in ("six", "wicket") and t - self.ev_t < 0.5:
                shake = int(14 * (1 - (t - self.ev_t) / 0.5) * math.sin((t - self.ev_t) * 60))
            if shake:
                img = ImageChops.offset(img, shake, -shake // 2)
            return img.tobytes()
        self._maybe_spotlight(t)
        return self._compose(t).tobytes()
