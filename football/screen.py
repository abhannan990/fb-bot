"""The football live screen (1920x1080), all our own graphics drawn from match data:

- top: score bug with both crests, the match clock and the competition
- left: a live tactical pitch: both starting line-ups in their formations, and every event drawn where it
  happened (shots fly to goal, corners from the flag, fouls and offsides marked), the player involved lit up
- right: live team stats (possession, shots, on target, corners, fouls, cards) and the key events so far
- bottom: the attack-momentum graph over the 90 minutes, and a caption bar for what just happened
- pop-ups: GOAL (full screen, scoring team's colours), red card, substitution, yellow card, half-time / full-time
"""
import math
import os
import random
import re

import requests
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from bot.util import log
from football.data import shape
from football import photos
from football.tracker import Tracker
from football import live3d

FL, FW = 105.0, 68.0


def to_field(side, x, y):
    """ESPN spot (0-100 towards the team's attack) -> field metres (home attacks towards 105)."""
    if x is None or y is None:
        return None
    x, y = float(x) / 100, float(y) / 100
    if side != "home":
        x, y = 1 - x, 1 - y
    return x * FL, y * FW

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
W, H = 1920, 1080
BG = (7, 11, 26)
PANEL = (14, 20, 42)
PANEL2 = (22, 30, 60)
LINE = (44, 56, 98)
WHITE = (255, 255, 255)
MUTED = (150, 160, 195)
CYAN = (0, 224, 255)
GOLD = (255, 200, 40)
RED = (235, 40, 55)
YELLOW = (255, 214, 0)
GREEN = (60, 230, 120)
BRAND = os.environ.get("FOOTBALL_BRAND", "AH FOOTBALL")

PX0, PY0, PW, PH = 56, 196, 1110, 700      # the pitch
RX0, RX1 = 1200, 1866                      # right panel
CY0, CY1 = 166, 600                        # the rotating card in it
CARD_SECS = 9.0
LAYOUT = os.environ.get("FOOTBALL_LAYOUT", "scenes")   # scenes: big data scenes + small tracker; pitch: big tracker
TW, TH = RX1 - RX0, 420                                # the small tracker box (top right)
SCENE_LEN = 11.0
VIEW3D = os.environ.get("FOOTBALL_3D_VIEW", "1") != "0"         # 3D live pitch in the big area once its views exist
LABEL3D = "3D LIVE VIEW · ball and player movement animated from live data · real events pinned where they happened"
Y_TOP, Y_BOT = PY0 + 92, PY0 + PH - 26          # the pitch seen from a high broadcast camera
WT, WB = PW * 0.66, PW - 30


def proj(fx, fy, z=0.0):
    """Field metres -> screen (x, y, scale), with the far touchline smaller (perspective)."""
    v = fy / FW
    vp = v * 1.4 / (1 + 0.4 * v)
    w = WT + (WB - WT) * vp
    sy = Y_TOP + (Y_BOT - Y_TOP) * vp
    sx = PX0 + PW / 2 + (fx / FL - 0.5) * w
    return sx, sy - z * w / FL * 1.6, 0.74 + 0.36 * vp

_fonts = {}


def font(name, size):
    k = (name, size)
    if k not in _fonts:
        _fonts[k] = ImageFont.truetype(os.path.join(FONTS, name), size)
    return _fonts[k]


A = lambda s: font("Anton-Regular.ttf", s)
BB = lambda s: font("BebasNeue-Regular.ttf", s)
IK = lambda s: font("Inter-Black.otf", s)
IB = lambda s: font("Inter-Bold.otf", s)
IM = lambda s: font("Inter-Medium.otf", s)


def lum(c):
    return 0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]


def mix(a, b, k):
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def bright(c, min_l=95):
    """A version of the colour that reads on the dark screen."""
    c = tuple(c)
    k = 0
    while lum(c) < min_l and k < 8:
        c = mix(c, WHITE, 0.22)
        k += 1
    return c


def ink(c):
    return (10, 12, 20) if lum(c) > 150 else WHITE


def dist(a, b):
    return sum((a[i] - b[i]) ** 2 for i in range(3)) ** 0.5


def team_colours(info, kit=True):
    """(home, away) colours: the kit of the day when known (kit=True), else the club colour; kept apart."""
    out = []
    for t in info["teams"][:2]:
        k = ((info.get("lineups") or {}).get(t["side"]) or {}).get("kit") if kit else None
        out.append(tuple(k or t["color"]))
    if len(out) < 2:
        out += [(200, 30, 40), (30, 90, 220)][len(out):]
    if dist(out[0], out[1]) < 90:
        t = info["teams"][1]
        alt = t.get("alt") or WHITE
        out[1] = tuple(alt) if dist(out[0], alt) >= 90 else (WHITE if lum(out[0]) < 150 else (20, 30, 60))
    return out


_CREST = {}
_MASTER = {}


def _master(team):
    """The club badge from the feed, downloaded once per team (None when not available)."""
    tid = team.get("id")
    if tid in _MASTER:
        return _MASTER[tid]
    img = None
    d = os.path.expanduser("~/.cache/football/crests")
    os.makedirs(d, exist_ok=True)
    path = os.path.join(d, f"{tid}.png")
    try:
        if not os.path.exists(path) and team.get("logo"):
            r = requests.get(team["logo"], timeout=15)
            r.raise_for_status()
            with open(path, "wb") as f:
                f.write(r.content)
        if os.path.exists(path):
            img = Image.open(path).convert("RGBA")
            bb = img.getbbox()
            if bb:
                img = img.crop(bb)
    except Exception as e:
        log(f"crest {team.get('name')}: {str(e)[:120]}")
    _MASTER[tid] = img
    return img


def crest(team, size):
    """The club badge (or a round badge with the short name), fitted in size x size."""
    key = (team.get("id"), size)
    if key in _CREST:
        return _CREST[key]
    m = _master(team)
    if m is not None:
        img = m.copy()
        img.thumbnail((size, size), Image.LANCZOS)
    else:
        img = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        g = ImageDraw.Draw(img)
        c = tuple(team.get("color") or (120, 120, 120))
        g.ellipse((2, 2, size - 2, size - 2), fill=c + (255,), outline=WHITE + (255,), width=max(2, size // 30))
        g.text((size / 2, size / 2), (team.get("abbr") or "?")[:3], font=IK(int(size * 0.32)), fill=ink(c), anchor="mm")
    _CREST[key] = img
    return img


_GLASS = {}


def glass(w, h, r=20, top=(30, 40, 78), bottom=(10, 14, 32), border=(70, 86, 140)):
    """A glossy broadcast panel: vertical gradient, a light edge on top, a thin coloured border."""
    key = (w, h, r, top, bottom, border)
    if key not in _GLASS:
        grad = Image.new("RGBA", (1, h))
        for y in range(h):
            k = y / max(1, h - 1)
            grad.putpixel((0, y), mix(top, bottom, k ** 0.8) + (246,))
        im = grad.resize((w, h))
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        out.paste(im, (0, 0), m)
        g = ImageDraw.Draw(out)
        g.rounded_rectangle((0, 0, w - 1, h - 1), r, outline=tuple(border) + (255,), width=2)
        g.line((r, 2, w - r, 2), fill=(255, 255, 255, 70), width=2)
        _GLASS[key] = out
    return _GLASS[key]


def put_glass(img, box, r=20, **kw):
    x0, y0, x1, y1 = [int(v) for v in box]
    gl = glass(x1 - x0, y1 - y0, r, **kw)
    if img.mode == "RGBA":
        img.alpha_composite(gl, (x0, y0))
    else:
        img.paste(gl, (x0, y0), gl)


def paste_c(base, im, cx, cy):
    base.paste(im, (int(cx - im.width / 2), int(cy - im.height / 2)), im)


def fit(text, maker, size, maxw, minsize=14):
    f = maker(size)
    while size > minsize and f.getlength(text) > maxw:
        size -= 2
        f = maker(size)
    return f


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def short_name(n):
    parts = (n or "").split()
    if len(parts) <= 1:
        return n or ""
    return parts[-1] if len(parts[-1]) > 3 else " ".join(parts[-2:])


ICON = {"goal": "GOAL", "own_goal": "OWN GOAL", "penalty_goal": "PENALTY GOAL", "yellow": "YELLOW CARD",
        "red": "RED CARD", "sub": "SUBSTITUTION", "save": "SHOT SAVED", "chance": "SHOT OFF TARGET",
        "blocked": "SHOT BLOCKED", "post": "OFF THE WOODWORK", "corner": "CORNER", "foul": "FOUL",
        "offside": "OFFSIDE", "penalty_won": "PENALTY!", "penalty_miss": "PENALTY MISSED", "var": "VAR CHECK",
        "kickoff": "KICK-OFF", "half_time": "HALF-TIME", "second_half": "SECOND HALF", "full_time": "FULL-TIME",
        "end_regular": "END OF 90 MINUTES", "added_time": "ADDED TIME"}
GOALS = ("goal", "own_goal", "penalty_goal")
MOMENT_TITLE = {"goal": "GOAL!", "own_goal": "OWN GOAL", "penalty_goal": "PENALTY GOAL!", "yellow": "YELLOW CARD",
                "red": "RED CARD", "sub": "SUBSTITUTION", "save": "BIG SAVE", "chance": "CHANCE!", "post": "OFF THE WOODWORK!",
                "penalty_miss": "PENALTY MISSED", "penalty_won": "PENALTY!", "blocked": "SHOT BLOCKED", "var": "VAR CHECK"}
SHOTS = ("save", "chance", "blocked", "post", "penalty_miss") + GOALS


class Screen:
    def __init__(self, info):
        self.info = info
        self.teams = info["teams"]
        self.cols = team_colours(info)
        self.dot = [bright(c, 70) if lum(c) < 70 else c for c in self.cols]
        self.acc = [bright(c, 110) for c in self.cols]     # team colour for text / bars on the dark screen
        self.state = {}
        self.base = None
        self.dirty = True
        self.anim = None            # current event on the pitch: (ev, start time)
        self.trail = []             # recent event spots [(x, y, side, kind)]
        self.popup = None           # (kind, image, start, duration, mode)
        self.lower = None           # lower-third chip (image, start, duration)
        self.caption = ("", 0.0, WHITE)
        self.field = None
        self.shift = [0.0, 0.0]     # team shapes pushed up / dropped back (eased)
        self.sprites = {}           # player dot sprites
        self.cards = []             # rotating cards in the top-right panel
        self.goal_t = -99.0         # when the last goal went in (score pop)
        self.key_t = -99.0          # when the last key moment was added (row flash)
        self.ticker = None
        self._pitch_layer()
        self._setup_lineups()
        self.view3d = live3d.View(os.environ.get("FOOTBALL_3D_PLATES"), self.slots) if VIEW3D else None
        self.small = None           # the data scenes, shrunk into the side box under the 3D view: (image, at)
        self.pcard = None           # player card: (image, start, duration)
        self.banner = None          # GOAL ELSEWHERE: (image, start, duration)
        self.board = []             # other scores [(home, away, score, label)]
        self.table_now = None       # league table as it stands
        self.pending_card = None    # scorer card shown after the GOAL band
        self.ledboard = None        # 4th official's board: (image, start, duration)
        self.callout = None         # set-piece banner on the pitch: (text, colour, team index, start)
        self.var_t = -99.0          # VAR check graphic
        self.moment = None          # the last real moment for the big scene: (event, start, line)
        self.chat_lines = []        # viewers' live chat messages [(name, text)]
        self._pins = {}             # player photo pins for the shots on the pitch
        self.keys = []              # goals and cards so far: (kind, team index, shirt number, minute)
        self.feat = {}              # big feature scenes over the pitch: kind -> (image, built at)
        self.feat_order = ["stats", "spotlight", "grounds", "table"]
        self.tracker = Tracker()    # the ball, always moving (real moments + animated passing in between)
        self.cam = [PX0 + PW / 2, PY0 + PH / 2, 1.06]     # camera: centre x, y and zoom (eased)
        self._boards()

    # ---------- state ----------
    def set_state(self, st):
        """st: score [h, a], clock text, period text, stats {name: [h, a]}, key events, momentum buckets, mode."""
        self.state = st
        self.dirty = True
        self.dirty_feat = True

    def _setup_lineups(self):
        self.slots = {}
        for i, side in enumerate(("home", "away")):
            L = (self.info.get("lineups") or {}).get(side) or {}
            starters = [p for p in L.get("players", []) if p.get("starter")]
            self.slots[side] = [[p, d, w] for p, d, w in shape(starters, L.get("formation"))]

    def substitute(self, side, on, off):
        for s in self.slots.get(side, []):
            if s[0]["name"] == off:
                bench = next((p for p in (self.info["lineups"][side]["players"]) if p["name"] == on), None)
                s[0] = bench or {"name": on, "last": short_name(on), "no": "", "pos": ""}
                self.dirty = True
                return

    def slot_xy(self, side, d, w):
        cy = PY0 + PH / 2
        if side == "home":
            return PX0 + 28 + d * 0.47 * PW, cy + w * 0.43 * PH
        return PX0 + PW - 28 - d * 0.47 * PW, cy - w * 0.43 * PH

    def spot(self, side, x, y):
        """ESPN spot (0-100, towards the team's attack) -> screen. Home attacks to the right."""
        f = to_field(side, x, y)
        if not f:
            return None
        sx, sy, _ = proj(*f)
        return sx, sy

    # ---------- static parts ----------
    def _pitch_layer(self):
        """The stadium from a high camera: stands at the back, mown stripes, lines and goals in perspective."""
        img = Image.new("RGB", (PW, PH), (10, 36, 26))
        g = ImageDraw.Draw(img, "RGBA")
        # stands behind the far touchline: a dark crowd of small coloured dots, blurred
        stand = Image.new("RGB", (PW, Y_TOP - PY0 + 30), (16, 20, 34))
        sg = ImageDraw.Draw(stand)
        rnd = random.Random(3)
        cols = [self.cols[0], self.cols[1], (200, 200, 210), (60, 70, 90), (230, 230, 235)]
        for _ in range(5200):
            x, y = rnd.randint(0, PW), rnd.randint(0, stand.height)
            c = cols[rnd.randint(0, 4)] if rnd.random() < 0.55 else (40, 46, 66)
            sg.ellipse((x - 2, y - 2, x + 2, y + 2), fill=tuple(int(v * (0.45 + 0.4 * y / stand.height)) for v in c))
        for k in range(1, 4):
            yy = int(stand.height * k / 4)
            sg.line((0, yy, PW, yy), fill=(8, 10, 18), width=3)
        stand = stand.filter(ImageFilter.GaussianBlur(1.2))
        img.paste(stand, (0, 0))
        g.rectangle((0, Y_TOP - PY0 - 34, PW, Y_TOP - PY0 - 6), fill=(12, 16, 30))     # advertising boards
        for i in range(8):
            x0 = i * PW / 8
            g.rectangle((x0 + 4, Y_TOP - PY0 - 30, x0 + PW / 8 - 4, Y_TOP - PY0 - 10), fill=(0, 224, 255, 70) if i % 2 else (255, 255, 255, 40))
            g.text((x0 + PW / 16, Y_TOP - PY0 - 20), BRAND, font=IK(13), fill=(255, 255, 255, 170), anchor="mm")

        def P(fx, fy):
            x, y, _ = proj(fx, fy)
            return x - PX0, y - PY0

        def quad(x0, x1, y0, y1, fill):
            g.polygon([P(x0, y0), P(x1, y0), P(x1, y1), P(x0, y1)], fill=fill)

        quad(-4, FL + 4, -3, FW + 3, (22, 104, 62))
        n = 18
        for i in range(n):
            if i % 2:
                quad(-4 + i * (FL + 8) / n, -4 + (i + 1) * (FL + 8) / n, -3, FW + 3, (26, 116, 70))
        lc = (235, 255, 240, 210)

        def line(pts, w=3):
            g.line([P(*q) for q in pts], fill=lc, width=w)

        def rect(x0, x1, y0, y1):
            line([(x0, y0), (x1, y0), (x1, y1), (x0, y1), (x0, y0)])

        def circle(cx, cy, r, a0=0, a1=360):
            pts = [(cx + r * math.cos(math.radians(a)), cy + r * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 6)]
            line(pts)

        rect(0, FL, 0, FW)
        line([(FL / 2, 0), (FL / 2, FW)])
        circle(FL / 2, FW / 2, 9.15)
        for left in (True, False):
            x0 = 0 if left else FL
            sgn = 1 if left else -1
            rect(min(x0, x0 + sgn * 16.5), max(x0, x0 + sgn * 16.5), FW / 2 - 20.16, FW / 2 + 20.16)
            rect(min(x0, x0 + sgn * 5.5), max(x0, x0 + sgn * 5.5), FW / 2 - 9.16, FW / 2 + 9.16)
            circle(x0 + sgn * 11, FW / 2, 9.15, -53 if left else 127, 53 if left else 233)
            px, py = P(x0 + sgn * 11, FW / 2)
            g.ellipse((px - 3, py - 3, px + 3, py + 3), fill=lc)
        px, py = P(FL / 2, FW / 2)
        g.ellipse((px - 4, py - 3, px + 4, py + 3), fill=lc)
        # goals with a net
        for gx, back in ((0, -2.0), (FL, 2.0)):
            y0, y1 = FW / 2 - 3.66, FW / 2 + 3.66
            a0, a1 = P(gx, y0), P(gx, y1)
            _, _, sc = proj(gx, FW / 2)
            hgt = 2.44 * (WT + (WB - WT) * 0.5) / FL * 1.6
            b0, b1 = P(gx + back, y0), P(gx + back, y1)
            for k in range(7):
                f = k / 6
                g.line((a0[0] + (b0[0] - a0[0]) * f, a0[1] - hgt, a1[0] + (b1[0] - a1[0]) * f, a1[1] - hgt), fill=(255, 255, 255, 60), width=1)
                ya = a0[1] + (a1[1] - a0[1]) * f
                xa = a0[0] + (a1[0] - a0[0]) * f
                xb = b0[0] + (b1[0] - b0[0]) * f
                g.line((xa, ya - hgt, xb, ya), fill=(255, 255, 255, 60), width=1)
            g.line((a0[0], a0[1], a0[0], a0[1] - hgt, a1[0], a1[1] - hgt, a1[0], a1[1]), fill=(255, 255, 255, 255), width=4)
        # light from the floodlights
        sh = Image.new("L", (PW, PH), 0)
        ImageDraw.Draw(sh).ellipse((PW * 0.1, PH * 0.05, PW * 0.9, PH * 1.1), fill=60)
        sh = sh.filter(ImageFilter.GaussianBlur(110))
        img = Image.composite(Image.new("RGB", (PW, PH), (120, 200, 150)), img, sh.point(lambda v: v // 3))
        self.field = img
        self.stage = Image.new("RGB", (PX0 + PW, PY0 + PH), BG)
        self.stage.paste(img, (PX0, PY0))

    def _boards(self):
        """LED advertising boards: a strip that scrolls along the far touchline."""
        items = [(BRAND, CYAN), ("LIVE", RED), (self.teams[0]["name"].upper(), self.acc[0]), ("SUBSCRIBE", GOLD),
                 (self.teams[1]["name"].upper(), self.acc[1]), ((self.info.get("league") or "").upper(), WHITE)]
        f = IK(15)
        w = int(sum(f.getlength(t) + 70 for t, _ in items))
        strip = Image.new("RGB", (w * 2, 20), (6, 10, 22))
        g = ImageDraw.Draw(strip)
        for k in range(2):
            x = k * w + 20
            for t, c in items:
                g.text((x, 10), t, font=f, fill=c, anchor="lm")
                x += f.getlength(t) + 70
        self.board_strip = (strip, w)

    def _scorebug(self, img, g):
        st = self.state
        sc = st.get("score") or [t["score"] for t in self.teams]
        cx = 612
        # score box
        put_glass(img, (cx - 556, 26, cx + 556, 150), 26)
        for i, t in enumerate(self.teams[:2]):
            col = self.cols[i]
            x0, x1 = (cx - 556, cx - 115) if i == 0 else (cx + 115, cx + 556)
            tc = mix(col, (8, 10, 24), 0.35) if lum(col) > 40 else mix(self.acc[i], (8, 10, 24), 0.5)
            put_glass(img, (x0 + 8, 34, x1 - 8, 142), 20, top=mix(tc, WHITE, 0.12), bottom=mix(tc, (0, 0, 0), 0.45),
                      border=mix(tc, WHITE, 0.3))
            c = crest(t, 92)
            ccx = x0 + 80 if i == 0 else x1 - 80
            paste_c(img, c, ccx, 88)
            name = t["name"].upper()
            f = fit(name, BB, 66, 270, 40)
            if f.getlength(name) > 270:
                name = (t.get("short") or t["name"]).upper()
                f = fit(name, BB, 66, 270, 30)
            if i == 0:
                g.text((x0 + 140, 90), name, font=f, fill=WHITE, anchor="lm")
            else:
                g.text((x1 - 140, 90), name, font=f, fill=WHITE, anchor="rm")
        g.rounded_rectangle((cx - 108, 30, cx + 108, 146), 18, fill=(255, 255, 255))
        g.text((cx - 50, 90), str(sc[0] if sc[0] is not None else 0), font=A(92), fill=(10, 14, 30), anchor="mm")
        g.text((cx, 86), "-", font=A(70), fill=(120, 130, 150), anchor="mm")
        g.text((cx + 50, 90), str(sc[1] if sc[1] is not None else 0), font=A(92), fill=(10, 14, 30), anchor="mm")
        # competition + brand
        comp = (self.info.get("league") or "").upper()
        put_glass(img, (RX0 + 20, 34, RX1, 90), 14)
        g.text((RX0 + 44, 62), comp, font=fit(comp, IK, 26, 430), fill=WHITE, anchor="lm")
        put_glass(img, (RX0 + 20, 98, RX1, 146), 14)
        g.text((RX0 + 44, 122), BRAND, font=IK(24), fill=CYAN, anchor="lm")
        venue = self.info.get("venue") or ""
        g.text((RX1 - 20, 122), venue, font=fit(venue, IM, 20, 330), fill=MUTED, anchor="rm")

    def _stats(self, img, g):
        st = self.state.get("stats") or {}
        y0 = CY0
        self._panel(g, "MATCH STATS", img)
        for i, t in enumerate(self.teams[:2]):
            c = crest(t, 40)
            paste_c(img, c, RX1 - 110 + i * 60, y0 + 34)
        rows = [("possession", "Possession"), ("shots", "Shots"), ("on_target", "Shots on target"),
                ("corners", "Corners"), ("fouls", "Fouls"), ("yellow", "Yellow cards")]
        y = y0 + 88
        for key, label in rows:
            a, b = (st.get(key) or [0, 0])[:2]
            fa, fb = _num(a), _num(b)
            tot = fa + fb
            ka = 0.5 if tot == 0 else fa / tot
            sa = f"{a}%" if key == "possession" else str(a)
            sb = f"{b}%" if key == "possession" else str(b)
            g.text((RX0 + 30, y), sa, font=IK(30), fill=WHITE, anchor="lm")
            g.text((RX1 - 30, y), sb, font=IK(30), fill=WHITE, anchor="rm")
            g.text(((RX0 + RX1) / 2, y), label.upper(), font=IB(19), fill=MUTED, anchor="mm")
            bx0, bx1, by = RX0 + 30, RX1 - 30, y + 26
            mid = bx0 + (bx1 - bx0) * ka
            g.rounded_rectangle((bx0, by, bx1, by + 10), 5, fill=(32, 40, 74))
            if tot:
                g.rounded_rectangle((bx0, by, max(bx0 + 10, mid - 3), by + 10), 5, fill=self.acc[0])
                g.rounded_rectangle((min(bx1 - 10, mid + 3), by, bx1, by + 10), 5, fill=self.acc[1])
            y += 64

    def _card(self, draw):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw(canvas, ImageDraw.Draw(canvas))
        return canvas.crop((RX0, CY0, RX1, CY1))

    def _build_cards(self):
        cards = [self._card(self._stats)]
        if len(self.state.get("shots") or []) >= 2:
            cards.append(self._card(self._shotmap))
        if self.info.get("table"):
            cards.append(self._card(self._table))
        if self.info.get("last5"):
            cards.append(self._card(self._form))
        cards.append(self._card(self._lineups_card))
        self.cards = cards

    def _panel(self, g, title, img=None):
        if img is not None:
            put_glass(img, (RX0, CY0, RX1, CY1), 22)
        else:
            g.rounded_rectangle((RX0, CY0, RX1, CY1), 22, fill=PANEL + (255,))
        g.rounded_rectangle((RX0 + 22, CY0 + 20, RX0 + 28, CY0 + 48), 3, fill=CYAN)
        g.text((RX0 + 40, CY0 + 34), title, font=IK(26), fill=WHITE, anchor="lm")

    def _shotmap(self, img, g):
        self._panel(g, "SHOT MAP", img)
        x0, y0, x1, y1 = RX0 + 24, CY0 + 70, RX1 - 24, CY1 - 50
        g.rounded_rectangle((x0, y0, x1, y1), 12, fill=(18, 92, 58))
        g.rectangle((x0 + 8, y0 + 8, x1 - 8, y1 - 8), outline=(235, 255, 240), width=2)
        mx = (x0 + x1) / 2
        g.line((mx, y0 + 8, mx, y1 - 8), fill=(235, 255, 240), width=2)
        my = (y0 + y1) / 2
        bh = (y1 - y0) * 0.6
        bw = (x1 - x0) * 0.16
        g.rectangle((x0 + 8, my - bh / 2, x0 + 8 + bw, my + bh / 2), outline=(235, 255, 240), width=2)
        g.rectangle((x1 - 8 - bw, my - bh / 2, x1 - 8, my + bh / 2), outline=(235, 255, 240), width=2)
        for ev in self.state.get("shots") or []:
            side = ev.get("side")
            fx, fy = float(ev["x"]) / 100, float(ev["y"]) / 100
            if side != "home":
                fx, fy = 1 - fx, 1 - fy
            px, py = x0 + 8 + fx * (x1 - x0 - 16), y0 + 8 + fy * (y1 - y0 - 16)
            c = self.acc[0 if side == "home" else 1]
            if ev["kind"] in GOALS:
                _ball(g, px, py, 12)
                g.ellipse((px - 17, py - 17, px + 17, py + 17), outline=GOLD, width=3)
            elif ev["kind"] == "save":
                g.ellipse((px - 9, py - 9, px + 9, py + 9), fill=c, outline=WHITE, width=2)
            else:
                g.ellipse((px - 8, py - 8, px + 8, py + 8), outline=c, width=3)
        yy = CY1 - 26
        _ball(g, RX0 + 40, yy, 9)
        g.text((RX0 + 56, yy), "Goal", font=IB(18), fill=MUTED, anchor="lm")
        g.ellipse((RX0 + 140, yy - 8, RX0 + 156, yy + 8), fill=WHITE)
        g.text((RX0 + 166, yy), "On target", font=IB(18), fill=MUTED, anchor="lm")
        g.ellipse((RX0 + 290, yy - 8, RX0 + 306, yy + 8), outline=WHITE, width=3)
        g.text((RX0 + 316, yy), "Off target / blocked", font=IB(18), fill=MUTED, anchor="lm")

    def _table(self, img, g):
        live = bool(self.table_now)
        self._panel(g, "TABLE AS IT STANDS" if live else f"{(self.info.get('league') or '').upper()} TABLE", img)
        if live:
            g.ellipse((RX1 - 150, CY0 + 26, RX1 - 136, CY0 + 40), fill=RED)
            g.text((RX1 - 128, CY0 + 34), "LIVE", font=IK(20), fill=RED, anchor="lm")
        rows = self.table_now or self.info.get("table") or []
        ours = {t["name"] for t in self.teams}
        keep = [r for r in rows if r["pos"] <= 4 or r["team"] in ours]
        keep = sorted({r["pos"]: r for r in keep}.values(), key=lambda r: r["pos"])[:7]
        y = CY0 + 80
        cols = [("P", 380), ("W", 430), ("D", 476), ("L", 522), ("GD", 576), ("PTS", 636)]
        for lab, x in cols:
            g.text((RX0 + x, y), lab, font=IB(18), fill=MUTED, anchor="mm")
        y += 44
        prev = None
        for r in keep:
            if prev is not None and r["pos"] - prev > 1:
                g.text((RX0 + 40, y - 14), "...", font=IB(20), fill=MUTED, anchor="lm")
                y += 14
            hi = r["team"] in ours
            if hi:
                i = 0 if r["team"] == self.teams[0]["name"] else 1
                g.rounded_rectangle((RX0 + 16, y - 22, RX1 - 16, y + 22), 10, fill=mix(PANEL, self.acc[i], 0.35))
            g.text((RX0 + 44, y), str(r["pos"]), font=IK(22), fill=WHITE, anchor="mm")
            mv = r.get("move") or 0
            if mv:
                ax = RX0 + 66
                if mv > 0:
                    g.polygon([(ax - 6, y + 4), (ax, y - 5), (ax + 6, y + 4)], fill=GREEN)
                else:
                    g.polygon([(ax - 6, y - 4), (ax, y + 5), (ax + 6, y - 4)], fill=RED)
            g.text((RX0 + 80, y), r["team"], font=fit(r["team"], IB if not hi else IK, 22, 266), fill=WHITE, anchor="lm")
            for (lab, x), key in zip(cols, ("p", "w", "d", "l", "gd", "pts")):
                g.text((RX0 + x, y), str(r.get(key) or ""), font=IK(22) if key == "pts" else IB(21), fill=WHITE, anchor="mm")
            prev = r["pos"]
            y += 46

    def _form(self, img, g):
        self._panel(g, "FORM  ·  LAST 5 MATCHES", img)
        y = CY0 + 100
        for i, t in enumerate(self.teams[:2]):
            rows = (self.info.get("last5") or {}).get(t["name"]) or []
            c = crest(t, 46)
            img.alpha_composite(c, (RX0 + 28, int(y - 23)))
            g.text((RX0 + 88, y - 10), t["name"].upper(), font=fit(t["name"].upper(), BB, 36, 300, 22), fill=WHITE, anchor="lm")
            x = RX0 + 88
            for res, opp, score, at in rows:
                colr = GREEN if res == "W" else (RED if res == "L" else (150, 160, 190))
                g.rounded_rectangle((x, y + 18, x + 98, y + 76), 10, fill=mix(PANEL, colr, 0.25), outline=colr, width=2)
                g.text((x + 49, y + 34), res, font=IK(22), fill=colr, anchor="mm")
                g.text((x + 49, y + 60), score, font=IB(18), fill=WHITE, anchor="mm")
                x += 106
            y += 190

    def _lineups_card(self, img, g):
        self._panel(g, "STARTING LINE-UPS", img)
        for i, side in enumerate(("home", "away")):
            L = (self.info.get("lineups") or {}).get(side) or {}
            x = RX0 + 28 if i == 0 else (RX0 + RX1) / 2 + 12
            c = crest(self.teams[i], 36)
            img.paste(c, (int(x), CY0 + 66), c)
            g.text((x + 46, CY0 + 84), L.get("formation") or "", font=IK(22), fill=self.acc[i], anchor="lm")
            y = CY0 + 124
            for p in [p for p in L.get("players", []) if p.get("starter")][:11]:
                g.text((x, y), str(p.get("no") or ""), font=IK(19), fill=self.acc[i], anchor="lm")
                g.text((x + 38, y), p.get("name") or "", font=fit(p.get("name") or "", IM, 19, 250, 13), fill=WHITE, anchor="lm")
                y += 27

    def _build_ticker(self):
        """One long line of facts that scrolls along the bottom between moments."""
        a, b = self.teams[0], self.teams[1]
        sc = self.state.get("score") or [0, 0]
        st = self.state.get("stats") or {}
        items = [f"{(self.info.get('league') or '').upper()}", f"{a['name']} {sc[0]}-{sc[1]} {b['name']}"]
        if self.info.get("venue"):
            items.append(f"{self.info['venue']}" + (f", {self.info['city']}" if self.info.get("city") else ""))
        goals = [f"{short_name(e.get('player'))} {e.get('minute')}" for e in self.state.get("key") or [] if e["kind"] in GOALS]
        if goals:
            items.append("Goals: " + ", ".join(goals))
        if st.get("shots"):
            items.append(f"Shots {st['shots'][0]}-{st['shots'][1]}  ·  On target {st['on_target'][0]}-{st['on_target'][1]}")
        for t in self.teams:
            sd = (self.info.get("standings") or {}).get(t["name"])
            if sd:
                items.append(f"{t['name']}: {_ordinal(sd.get('pos'))} in the table, {sd.get('pts')} pts")
        for a_, b_, sc_, lab in self.board[:12]:
            items.append(f"{a_} {sc_[0]}-{sc_[1]} {b_} ({lab})" if sc_ else f"{a_} v {b_} ({lab})")
        items.append(f"Subscribe to {BRAND} for every big match live")
        f = IB(28)
        sep = "     ●     "
        text = sep.join(items) + sep
        w = int(f.getlength(text)) + 4
        strip = Image.new("RGB", (w * 2, 62), PANEL)
        g = ImageDraw.Draw(strip)
        for k in range(2):
            g.text((k * w, 31), text, font=f, fill=(225, 230, 245), anchor="lm")
        self.ticker = (strip, w)

    def _events(self, img, g):
        y0, y1 = 616, 896
        put_glass(img, (RX0, y0, RX1, y1), 22)
        g.rounded_rectangle((RX0 + 22, y0 + 18, RX0 + 28, y0 + 46), 3, fill=CYAN)
        g.text((RX0 + 40, y0 + 32), "KEY MOMENTS", font=IK(26), fill=WHITE, anchor="lm")
        evs = (self.state.get("key") or [])[-5:]
        y = y0 + 76
        if not evs:
            g.text((RX0 + 28, y + 6), "Goals, cards and changes appear here", font=IM(22), fill=MUTED, anchor="lm")
        for ev in reversed(evs):
            side = 0 if ev.get("side") == "home" else 1
            g.text((RX0 + 30, y), ev.get("minute") or "", font=IK(24), fill=CYAN, anchor="lm")
            ix = RX0 + 128
            _icon(g, ev["kind"], ix, y)
            txt = _event_line(ev)
            g.text((ix + 30, y), txt, font=fit(txt, IB, 25, RX1 - ix - 110), fill=WHITE, anchor="lm")
            c = crest(self.teams[side], 34)
            paste_c(img, c, RX1 - 36, y)
            y += 46

    def _momentum(self, img, g):
        x0, x1, y0, y1 = PX0, RX1, 912, 992
        put_glass(img, (x0, y0, x1, y1), 16)
        g.text((x0 + 18, (y0 + y1) / 2), "MOMENTUM", font=IK(18), fill=MUTED, anchor="lm")
        gx0, gx1 = x0 + 150, x1 - 20
        cy = (y0 + y1) / 2
        g.line((gx0, cy, gx1, cy), fill=LINE, width=2)
        mom = self.state.get("momentum") or {}
        span = max(95, int(self.state.get("minute") or 0) + 3)
        bw = (gx1 - gx0) / (span / 3.0)
        for b, (h, a) in mom.items():
            bx = gx0 + (b / 3.0) * bw
            if h:
                g.rectangle((bx + 1, cy - min(34, h * 6), bx + bw - 2, cy - 1), fill=self.acc[0])
            if a:
                g.rectangle((bx + 1, cy + 1, bx + bw - 2, cy + min(34, a * 6)), fill=self.acc[1])
        for m in (0, 15, 30, 45, 60, 75, 90):
            mx = gx0 + (m / 3.0) * bw
            g.line((mx, y1 - 10, mx, y1 - 4), fill=MUTED, width=2)
            g.text((mx, y1 - 14), f"{m}'" if m else "", font=IM(14), fill=MUTED, anchor="mb")
        for ev in self.state.get("key") or []:
            if ev["kind"] in GOALS and ev.get("min") is not None:
                mx = gx0 + (min(ev["min"], span) / 3.0) * bw
                yy = cy - 26 if ev.get("side") == "home" else cy + 26
                _ball(g, mx, yy, 10)
        mn = self.state.get("minute")
        if mn is not None:
            mx = gx0 + (min(mn, span) / 3.0) * bw
            g.line((mx, y0 + 6, mx, y1 - 6), fill=CYAN, width=3)

    def set_extra(self, board=None, table=None):
        """Other scores and the table as it stands (from the stream)."""
        changed = False
        if board is not None and board != self.board:
            self.board, changed = board, True
        if table is not None and table != self.table_now:
            self.table_now, changed = table, True
        if changed:
            self.dirty = True

    def _pin(self, name, si, kind):
        """The shooter's shirt number in a circle of the team's colour: gold ring for a goal."""
        key = (name, si, kind in GOALS, kind == "save")
        if key in self._pins:
            return self._pins[key]
        size = 50 if kind in GOALS else 42
        ring = GOLD if kind in GOALS else WHITE
        fill = self.cols[si] if lum(self.cols[si]) > 40 else self.acc[si]
        im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse((1, 1, size - 2, size - 2), fill=fill, outline=ring, width=4 if kind in GOALS else 3)
        no = self._shirt("home" if si == 0 else "away", name) or "?"
        d.text((size / 2, size / 2 + 1), no, font=IK(int(size * 0.48)), fill=ink(fill), anchor="mm")
        self._pins[key] = im
        return im

    def _draw_real(self, img, g, t):
        """Only real data on the pitch: every shot of the match where it was taken, as the shooter's photo."""
        shots = self.state.get("shots") or []
        for i, ev in enumerate(shots):
            p = self.spot(ev.get("side"), ev.get("x"), ev.get("y"))
            if not p:
                continue
            si = 0 if ev.get("side") == "home" else 1
            pin = self._pin(ev.get("player"), si, ev["kind"])
            x, y = int(p[0] - pin.width / 2), int(p[1] - pin.height + 6)
            g.ellipse((p[0] - 10, p[1] - 4, p[0] + 10, p[1] + 4), fill=(0, 0, 0, 120))      # shadow on the grass
            g.line((p[0], p[1], p[0], y + pin.height - 4), fill=WHITE + (200,), width=2)
            img.paste(pin, (x, y - 10), pin)
            if ev["kind"] in GOALS or i >= len(shots) - 3:      # goals and the latest shots get the minute
                tag = ev.get("minute") or ""
                if tag:
                    f = IK(18)
                    w = f.getlength(tag) + 14
                    g.rounded_rectangle((p[0] - w / 2, y - 36, p[0] + w / 2, y - 14), 7,
                                        fill=(GOLD if ev["kind"] in GOALS else (8, 12, 26)) + (230,))
                    g.text((p[0], y - 25), tag, font=f, fill=(10, 14, 30) if ev["kind"] in GOALS else WHITE, anchor="mm")

    def _draw_zone(self, img, g, t):
        """The team on the ball: their colour flows towards the goal they attack, stronger the closer they get."""
        tr = self.tracker
        ph, si = tr.phase(t)
        if ph is None:
            return
        c = self.acc[si]
        bx, _ = tr.ball(t)
        goal = FL if si == 0 else 0.0
        dirn = 1 if si == 0 else -1
        power = {"BALL SAFE": 0.35, "ATTACK": 0.7, "DANGEROUS ATTACK": 1.0}[ph]
        # wash of colour from the ball to the goal
        n = 6
        for k in range(n):
            xa = bx + (goal - bx) * k / n
            xb = bx + (goal - bx) * (k + 1) / n
            a = int((10 + 34 * (k + 1) / n) * power)
            g.polygon([proj(xa, 0)[:2], proj(xb, 0)[:2], proj(xb, FW)[:2], proj(xa, FW)[:2]], fill=c + (a,))
        # chevrons sliding towards goal
        gap = 7.0
        reach = 16 + 18 * power
        off = (t * (8 + 10 * power)) % gap
        x = bx + dirn * (3 + off)
        _, by = tr.ball(t)
        cy = min(max(by * 0.5 + FW / 4, 16), FW - 16)
        while (goal - x) * dirn > 2 and abs(x - bx) < reach:
            dist_left = abs(goal - x)
            fade = min(1.0, abs(x - bx) / 6) * max(0.0, 1 - abs(x - bx) / reach)
            a = int(fade * (90 + 140 * power) * min(1.0, dist_left / 8))
            tip, back = x + dirn * 4.5, x
            for y0, y1 in ((cy - 11, cy), (cy + 11, cy)):
                pts = [proj(back, y0)[:2], proj(tip, y1)[:2], proj(tip - dirn * 2.0, y1)[:2],
                       proj(back - dirn * 2.0, y0)[:2]]
                g.polygon(pts, fill=c + (max(0, a),))
            x += dirn * gap
        if ph == "DANGEROUS ATTACK":            # the box glows
            pul = 0.5 + 0.5 * math.sin(t * 7)
            x0, x1 = (FL - 16.5, FL) if si == 0 else (0, 16.5)
            g.polygon([proj(x0, FW / 2 - 20.16)[:2], proj(x1, FW / 2 - 20.16)[:2], proj(x1, FW / 2 + 20.16)[:2],
                       proj(x0, FW / 2 + 20.16)[:2]], fill=c + (int(30 + 50 * pul),))

    def _draw_ball(self, img, g, t):
        """The tracked ball with its passing trail."""
        tr = self.tracker
        if self.anim and t - self.anim[1] < 3.2 and self.spot(self.anim[0].get("side"), self.anim[0].get("x"),
                                                             self.anim[0].get("y")):
            return                               # a real moment is on screen: its own ball is shown
        bx, by = tr.ball(t)
        h = tr.height(t)
        pts = [(x, y, side) for x, y, _, side in tr.touches[-6:]] + [(bx, by, tr.side)]
        for i in range(len(pts) - 1):
            a, b = proj(pts[i][0], pts[i][1]), proj(pts[i + 1][0], pts[i + 1][1])
            al = int(50 + 160 * (i + 1) / len(pts))
            col = self.acc[pts[i + 1][2]]
            g.line((a[0], a[1], b[0], b[1]), fill=col + (al,), width=3)
            g.ellipse((a[0] - 5, a[1] - 3, a[0] + 5, a[1] + 3), fill=col + (al,))
        sx, sy, sc = proj(bx, by)
        r = 7 * sc + 2
        # shadow on the grass, the ball above it when lofted
        g.ellipse((sx - r * 1.2, sy - r * 0.45, sx + r * 1.2, sy + r * 0.45), fill=(0, 0, 0, 110))
        lx, ly, _ = proj(bx, by, h)
        pul = (t * 1.4) % 1.0
        rr = r + 26 * pul
        g.ellipse((sx - rr, sy - rr * 0.42, sx + rr, sy + rr * 0.42), outline=self.acc[tr.side] + (int(230 * (1 - pul)),),
                  width=3)
        _ball(g, lx, ly - r, r)

    def _draw_stands(self, img, g, t):
        """The crowd is alive: camera flashes, flags waving, LED boards scrolling."""
        top = PY0
        hgt = Y_TOP - PY0 - 34
        rnd = random.Random(int(t * 8))
        for _ in range(16):
            x, y = PX0 + rnd.random() * PW, top + rnd.random() * hgt
            r = rnd.choice((1.5, 2, 3))
            g.ellipse((x - r, y - r, x + r, y + r), fill=(255, 255, 255, rnd.randint(120, 255)))
        for i in range(9):
            fx = PX0 + 60 + i * (PW - 120) / 8
            fy = top + 16 + (i % 3) * 14
            col = self.cols[i % 2] if lum(self.cols[i % 2]) > 40 else self.acc[i % 2]
            pts_top, pts_bot = [], []
            for k in range(7):
                xx = fx + k * 7
                dy = 5 * math.sin(t * 6 + i * 1.7 - k * 0.8) * (k / 6)
                pts_top.append((xx, fy + dy))
                pts_bot.append((xx, fy + 18 + dy))
            g.line((fx, fy - 4, fx, fy + 34), fill=(200, 200, 210, 200), width=2)
            g.polygon(pts_top + pts_bot[::-1], fill=col + (235,))
        strip, w = self.board_strip
        off = int((t * 60) % w)
        by = PY0 + Y_TOP - PY0 - 30
        img.paste(strip.crop((off, 0, off + PW, 20)), (PX0, by))

    def _formations(self, g):
        for i, side in enumerate(("home", "away")):
            L = (self.info.get("lineups") or {}).get(side) or {}
            if L.get("formation"):
                txt = L["formation"]
                txt = f"{self.teams[i].get('abbr') or ''}  {txt}"
                x = PX0 + 20 if i == 0 else PX0 + PW - 20
                g.rounded_rectangle((x - 8 if i == 0 else x - IK(20).getlength(txt) - 12, PY0 + 12,
                                     x + IK(20).getlength(txt) + 12 if i == 0 else x + 8, PY0 + 46), 10, fill=(8, 12, 26, 200))
                g.text((x + 2 if i == 0 else x - 2, PY0 + 29), txt, font=IK(20), fill=self.acc[i], anchor="lm" if i == 0 else "rm")

    def _build(self):
        img = Image.new("RGB", (W, H), BG)
        g = ImageDraw.Draw(img)
        # subtle background glow
        glow = Image.new("RGB", (W, H), BG)
        gg = ImageDraw.Draw(glow)
        gg.ellipse((-300, -400, 1100, 500), fill=mix(BG, self.cols[0], 0.25))
        gg.ellipse((900, -400, 2300, 500), fill=mix(BG, self.cols[1], 0.25))
        img = glow.filter(ImageFilter.GaussianBlur(180))
        bk = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        bg_ = ImageDraw.Draw(bk)
        rnd = random.Random(11)
        for _ in range(70):
            x, y, r = rnd.randint(0, W), rnd.randint(0, H), rnd.randint(6, 26)
            c = (self.acc[rnd.randint(0, 1)] if rnd.random() < 0.5 else (200, 220, 255))
            bg_.ellipse((x - r, y - r, x + r, y + r), fill=c + (rnd.randint(10, 32),))
        bk = bk.filter(ImageFilter.GaussianBlur(6))
        img.paste(bk, (0, 0), bk)
        g = ImageDraw.Draw(img)
        self._scorebug(img, g)
        put_glass(img, (PX0 - 8, PY0 - 8, PX0 + PW + 8, PY0 + PH + 8), 18)
        img.paste(self.field, (PX0, PY0))
        self._events(img, g)
        self._build_cards()
        self._build_ticker()
        self._momentum(img, g)
        put_glass(img, (PX0, 1004, RX1, 1066), 16)
        self.base = img
        self.dirty = False

    # ---------- moments ----------
    def goal_elsewhere(self, game, score, who, minute, team, t):
        """A slide-down banner: GOAL ELSEWHERE, with both badges and the new score."""
        w, h = 1000, 128
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        im.alpha_composite(glass(w, h, 22, top=(40, 30, 6), bottom=(20, 16, 4), border=GOLD))
        g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, 250, h), 22, fill=GOLD)
        g.text((125, 46), "GOAL", font=A(54), fill=(20, 16, 4), anchor="mm")
        g.text((125, 94), "ELSEWHERE", font=IK(24), fill=(20, 16, 4), anchor="mm")
        a, b = game.teams
        x = 290
        for i, tm in enumerate((a, b)):
            c = crest(tm, 54)
            im.alpha_composite(c, (x if i == 0 else w - 90, 16))
        line = f"{(a.get('short') or a['name']).upper()}  {score[0]} - {score[1]}  {(b.get('short') or b['name']).upper()}"
        g.text(((290 + w - 36) / 2 + 20, 44), line, font=fit(line, BB, 52, 520, 30), fill=WHITE, anchor="mm")
        sub = f"{who} {minute}".strip() if who else minute
        g.text(((290 + w - 36) / 2 + 20, 96), sub, font=fit(sub, IB, 28, 520), fill=GOLD, anchor="mm")
        self.banner = (im, t, 6.0)

    def player_card(self, name, si, title, colr, line=""):
        """Lower-left card: the player's photo (free licence) or the club badge, name, club and his match so far."""
        w, h = 640, 210
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        im.alpha_composite(glass(w, h, 22, border=colr))
        g = ImageDraw.Draw(im)
        col = self.cols[si]
        band = Image.new("RGBA", (180, h), col + (255,))
        bm = Image.new("L", (180, h), 0)
        ImageDraw.Draw(bm).rounded_rectangle((0, 0, 200, h), 22, fill=255)
        im.paste(band, (0, 0), bm)
        ph = photos.get(name) if name else None
        if ph is not None:
            p = ph.resize((168, 210))
            fade = Image.new("L", (168, 210), 255)
            ImageDraw.Draw(fade).rectangle((150, 0, 168, 210), fill=120)
            im.paste(p, (6, 0), fade)
        else:
            c = crest(self.teams[si], 130)
            im.alpha_composite(c, (90 - c.width // 2, h // 2 - c.height // 2))
        g.rounded_rectangle((200, 20, 200 + IK(24).getlength(title) + 28, 58), 10, fill=colr)
        g.text((214, 39), title, font=IK(24), fill=ink(colr), anchor="lm")
        nm = (name or "").upper()
        g.text((200, 98), nm, font=fit(nm, BB, 58, w - 230, 30), fill=WHITE, anchor="lm")
        team = self.teams[si]["name"]
        c = crest(self.teams[si], 30)
        im.alpha_composite(c, (200, 128))
        g.text((238, 143), team, font=IB(22), fill=self.acc[si], anchor="lm")
        if line:
            g.text((200, 182), "This match: " + line, font=fit("This match: " + line, IM, 21, w - 220), fill=MUTED, anchor="lm")
        return im

    def _sub_card(self, ev, si):
        w, h = 640, 190
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        im.alpha_composite(glass(w, h, 22, border=self.acc[si]))
        g = ImageDraw.Draw(im)
        ph = photos.get(ev.get("on"))
        if ph is not None:
            im.paste(ph.resize((152, 190)), (0, 0))
        else:
            c = crest(self.teams[si], 110)
            im.alpha_composite(c, (76 - c.width // 2, h // 2 - c.height // 2))
        g.text((180, 34), f"SUBSTITUTION  {ev.get('minute') or ''}", font=IK(26), fill=self.acc[si], anchor="lm")
        g.polygon([(182, 96), (200, 76), (218, 96)], fill=GREEN)
        on = (ev.get("on") or "").upper()
        g.text((232, 88), on, font=fit(on, BB, 48, w - 250, 26), fill=WHITE, anchor="lm")
        g.polygon([(182, 136), (200, 156), (218, 136)], fill=RED)
        g.text((232, 148), ev.get("off") or "", font=fit(ev.get("off") or "", IM, 28, w - 250), fill=MUTED, anchor="lm")
        return im

    def show(self, ev, t, caption=None, line=""):
        """A new event: animate it on the pitch, and pop up the big ones."""
        k = ev["kind"]
        side = ev.get("side")
        si = 0 if side == "home" else 1
        p = self.spot(side, ev.get("x"), ev.get("y")) if side else None
        if k in ("half_time", "full_time"):
            self.tracker.freeze(True)
        else:
            self.tracker.real(k, si if side else None, to_field(side, ev.get("x"), ev.get("y")) if side else None, t,
                              to_field(side, ev.get("x2"), ev.get("y2")) if side else None)
        if side and ev.get("player") and k in GOALS + ("yellow", "red"):
            no = self._shirt(side, ev["player"]) if k != "own_goal" else ""
            self.keys = (self.keys + [(k, si, no, ev.get("minute") or "")])[-12:]
        if p:
            self.anim = (ev, t)
            self.trail = (self.trail + [(p, si, k)])[-7:]
        else:
            self.anim = None
        cap = caption or _caption(ev, self)
        self.caption = (cap, t, self.acc[si] if side else CYAN)
        if side and k in MOMENT_TITLE:
            self.moment = (ev, t, line)
            self.feat.pop("moment", None)
        if k in ("goal", "own_goal", "penalty_goal", "yellow", "red", "sub", "penalty_miss"):
            self.key_t = t
        if k in GOALS:
            self.goal_t = t + 5.5          # the score jumps as the GOAL band leaves
            self.popup = ("goal", self._goal_card(ev), t, 6.0)
        elif k == "red":
            self.popup = ("red", self._card_card(ev, RED, "RED CARD"), t, 4.5)
        elif k in ("half_time", "full_time"):
            self.popup = ("break", None, t, 1e9)
        elif k == "end_regular":
            self.lower = (self._chip("END OF 90 MINUTES", "", CYAN, None), t, 4.0)
        elif k in ("kickoff", "second_half"):
            self.popup = None
            self.lower = (self._chip(ICON[k], "", CYAN, None), t, 4.0)
        elif k == "yellow":
            self.pcard = (self.player_card(ev.get("player"), si, "YELLOW CARD", YELLOW, line), t, 5.0)
        elif k == "sub":
            self.pcard = (self._sub_card(ev, si), t + 3.6, 5.5)
            self.ledboard = (self._led(self._shirt(side, ev.get("on")), self._shirt(side, ev.get("off")), si), t, 3.8)
            self.substitute(side, ev.get("on"), ev.get("off"))
        elif k in ("save", "chance", "blocked", "post", "penalty_miss", "penalty_won", "offside") and ev.get("player"):
            title = {"save": "SHOT ON TARGET", "chance": "SHOT OFF TARGET", "blocked": "SHOT BLOCKED",
                     "post": "OFF THE WOODWORK!", "penalty_miss": "PENALTY MISSED", "penalty_won": "PENALTY!",
                     "offside": "OFFSIDE"}[k]
            colr = GOLD if k in ("post", "penalty_won", "penalty_miss") else (MUTED if k == "offside" else CYAN)
            self.pcard = (self.player_card(ev.get("player"), si, title, colr, line), t + 0.6, 4.6)
        elif k == "var":
            self.var_t = t
        elif k == "added_time" and ev.get("added"):
            self.ledboard = (self._led(f"+{ev['added']}", None, None), t, 5.0)
        call = {"corner": "CORNER", "foul": "FREE KICK", "offside": "OFFSIDE", "penalty_won": "PENALTY!",
                "post": "WOODWORK!", "save": "BIG SAVE"}.get(k)
        if call and side:
            # the foul's team is the one who fouled: the free kick goes to the other side
            ti = 1 - si if k in ("foul", "offside") else si
            self.callout = (call, GOLD if k in ("penalty_won", "post") else self.acc[ti], ti, t)
        if k in GOALS:
            self.pcard = (self.player_card(ev.get("player"), si, "GOAL!" if k != "own_goal" else "OWN GOAL",
                                           GOLD, line), t + 6.0, 6.0)
        if k == "red":
            self.pcard = (self.player_card(ev.get("player"), si, "SENT OFF", RED, line), t + 4.5, 5.0)

    def _shirt(self, side, name):
        for p in ((self.info.get("lineups") or {}).get(side) or {}).get("players", []):
            if p.get("name") == name:
                return str(p.get("no") or "")
        return ""

    def _led(self, top, bottom, si):
        """The fourth official's electronic board: green number on, red number off (or the added minutes)."""
        w, h = 300, 330 if bottom is not None else 200
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, w, h), 22, fill=(18, 18, 22), outline=(70, 74, 84), width=6)
        g.rounded_rectangle((14, 14, w - 14, h - 14), 14, fill=(4, 4, 6))
        rows = [(top, GREEN)] + ([(bottom, RED)] if bottom is not None else [])
        for i, (txt, col) in enumerate(rows):
            cy = 100 + i * 140 if bottom is not None else h / 2
            lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            ImageDraw.Draw(lay).text((w / 2, cy), txt or "?", font=A(130), fill=col + (255,), anchor="mm")
            im.alpha_composite(lay.filter(ImageFilter.GaussianBlur(7)))
            im.alpha_composite(lay)
            if bottom is not None:
                ImageDraw.Draw(im).polygon([(34, cy + (14 if i == 0 else -14)), (52, cy + (-12 if i == 0 else 12)),
                                            (70, cy + (14 if i == 0 else -14))], fill=col)
        dots = ImageDraw.Draw(im, "RGBA")                 # LED dot grid
        for y in range(16, h - 16, 7):
            dots.line((16, y, w - 16, y), fill=(0, 0, 0, 120), width=2)
        for x in range(16, w - 16, 7):
            dots.line((x, 16, x, h - 16), fill=(0, 0, 0, 120), width=2)
        if si is not None:
            c = crest(self.teams[si], 46)
            im.alpha_composite(c, (w - 64, 18))
        mask = Image.new("L", (w, h), 0)                 # a solid board, nothing shows through
        ImageDraw.Draw(mask).rounded_rectangle((0, 0, w, h), 22, fill=255)
        im.putalpha(mask)
        return im

    def _draw_led(self, img, t):
        if not self.ledboard:
            return
        im, t0, dur = self.ledboard
        k = t - t0
        if k > dur:
            self.ledboard = None
            return
        # raised from below the pitch, like the real board
        up = ease(k / 0.45)
        down = ease((k - dur + 0.4) / 0.4) if k > dur - 0.4 else 0.0
        y = int(PY0 + PH - im.height - 40 + (1 - up) * (im.height + 60) + down * (im.height + 60))
        x = PX0 + PW - im.width - 60
        vis = min(im.height, PY0 + PH - y)
        if vis <= 4:
            return
        part = im.crop((0, 0, im.width, vis))
        img.paste(part, (x, y), part)

    def _draw_callout(self, img, g, t):
        if not self.callout:
            return False
        txt, col, ti, t0 = self.callout
        k = t - t0
        if k > 3.2:
            self.callout = None
            return False
        f = A(64)
        name = (self.teams[ti].get("short") or self.teams[ti]["name"]).upper()
        tw = max(f.getlength(txt), IK(24).getlength(name)) + 120
        cx = PX0 + PW / 2
        s_in = ease(k / 0.3)
        s_out = ease((k - 2.8) / 0.4) if k > 2.8 else 0.0
        w = tw * s_in * (1 - s_out)
        if w < 20:
            return True
        y0 = PY0 + 14
        g.polygon([(cx - w / 2 + 24, y0), (cx + w / 2 + 24, y0), (cx + w / 2 - 24, y0 + 104), (cx - w / 2 - 24, y0 + 104)],
                  fill=(8, 12, 26, 235))
        g.polygon([(cx - w / 2 + 24, y0), (cx + w / 2 + 24, y0), (cx + w / 2 + 20, y0 + 8), (cx - w / 2 + 20, y0 + 8)], fill=col)
        if s_in > 0.9 and s_out < 0.2:
            g.text((cx, y0 + 50), txt, font=f, fill=WHITE, anchor="mm")
            g.text((cx, y0 + 90), name, font=IK(22), fill=col, anchor="mm")
        return True

    def _draw_var(self, img, g, t):
        k = t - self.var_t
        if not 0 <= k < 5.5:
            return
        y0, y1 = PY0 + PH / 2 - 90, PY0 + PH / 2 + 90
        a = ease(k / 0.3) * (1 - (ease((k - 5.1) / 0.4) if k > 5.1 else 0))
        g.rectangle((PX0, y0, PX0 + PW, y1), fill=(10, 8, 30, int(225 * a)))
        g.rectangle((PX0, y0, PX0 + PW, y0 + 6), fill=(140, 90, 255, int(255 * a)))
        g.rectangle((PX0, y1 - 6, PX0 + PW, y1), fill=(140, 90, 255, int(255 * a)))
        sx = PX0 + (k * 520) % PW                      # the scan line
        g.rectangle((sx, y0 + 6, sx + 6, y1 - 6), fill=(180, 140, 255, int(200 * a)))
        g.text((PX0 + PW / 2, y0 + 70), "VAR CHECK", font=A(96), fill=(255, 255, 255, int(255 * a)), anchor="mm")
        dots = "." * (1 + int(k * 2) % 3)
        g.text((PX0 + PW / 2, y0 + 140), "CHECKING" + dots, font=IK(28), fill=(190, 170, 255, int(255 * a)), anchor="mm")

    def _stinger(self, g, q, length):
        """The channel's wipe between the pitch and a data scene."""
        for k0 in (0.0, length - 0.6):
            k = q - k0
            if not 0 <= k < 0.6:
                continue
            f = k / 0.6
            x = PX0 - 500 + (PW + 1000) * f
            for dx, col, wd in ((0, CYAN, 160), (180, GOLD, 60), (-120, (12, 18, 40), 120)):
                g.polygon([(x + dx, PY0), (x + dx + wd, PY0), (x + dx + wd - 260, PY0 + PH), (x + dx - 260, PY0 + PH)],
                          fill=col + (235,))
            g.text((x + 40, PY0 + PH / 2), BRAND, font=A(56), fill=(10, 14, 30), anchor="mm")

    def clear_break(self):
        if self.popup and self.popup[0] == "break":
            self.popup = None

    def _goal_card(self, ev):
        si = 0 if ev.get("side") == "home" else 1
        col = self.cols[si]
        im = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
        g = ImageDraw.Draw(im)
        band = Image.new("RGBA", (W, 520), (0, 0, 0, 0))
        bg = ImageDraw.Draw(band)
        bg.polygon([(0, 60), (W, 0), (W, 460), (0, 520)], fill=col + (245,))
        bg.polygon([(0, 60), (W, 0), (W, 26), (0, 86)], fill=GOLD + (255,))
        bg.polygon([(0, 494), (W, 434), (W, 460), (0, 520)], fill=GOLD + (255,))
        im.alpha_composite(band)
        txt_c = ink(col)
        word = "OWN GOAL!" if ev["kind"] == "own_goal" else ("PENALTY GOAL!" if ev["kind"] == "penalty_goal" else "GOAL!")
        g.text((W / 2 + 6, 206), word, font=A(230), fill=(0, 0, 0, 90), anchor="mm")
        g.text((W / 2, 200), word, font=A(230), fill=txt_c, anchor="mm")
        who = (ev.get("player") or "").upper()
        line2 = f"{who}  {ev.get('minute') or ''}"
        g.text((W / 2, 352), line2, font=fit(line2, IK, 64, 1400), fill=txt_c, anchor="mm")
        sc = ev.get("score") or self.state.get("score") or [0, 0]
        a = self.teams[0].get("abbr") or "HOME"
        b = self.teams[1].get("abbr") or "AWAY"
        sub = f"{a} {sc[0]} - {sc[1]} {b}"
        if ev.get("assist"):
            sub += f"   ·   ASSIST: {ev['assist']}"
        g.text((W / 2, 428), sub, font=fit(sub, IB, 40, 1500), fill=txt_c, anchor="mm")
        c = crest(self.teams[si], 250)
        im.alpha_composite(c, (150, 260 - c.height // 2))
        im.alpha_composite(c, (W - 150 - c.width, 230 - c.height // 2))
        return im

    def _card_card(self, ev, colr, word):
        im = Image.new("RGBA", (1100, 300), (0, 0, 0, 0))
        g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, 1100, 300), 30, fill=(10, 12, 26, 240), outline=colr + (255,), width=6)
        g.rounded_rectangle((60, 50, 200, 250), 14, fill=colr)
        g.text((260, 100), word, font=A(110), fill=colr, anchor="lm")
        nm = (ev.get("player") or "").upper()
        g.text((262, 200), f"{nm}  {ev.get('minute') or ''}", font=fit(nm, IK, 54, 780), fill=WHITE, anchor="lm")
        g.text((262, 252), ev.get("team") or "", font=IB(32), fill=MUTED, anchor="lm")
        return im

    def _chip(self, title, text, colr, si):
        w = 860
        im = Image.new("RGBA", (w, 120), (0, 0, 0, 0))
        g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, w, 120), 20, fill=(10, 14, 30, 240), outline=colr + (255,), width=4)
        if title in ("YELLOW CARD", "RED CARD"):
            g.rounded_rectangle((26, 22, 76, 98), 8, fill=colr)
            tx = 100
        else:
            tx = 30
        g.text((tx, 40), title, font=IK(36), fill=colr, anchor="lm")
        if text:
            g.text((tx, 86), text, font=fit(text, IB, 34, w - tx - 120), fill=WHITE, anchor="lm")
        if si is not None:
            c = crest(self.teams[si], 84)
            im.alpha_composite(c, (w - 24 - c.width, 60 - c.height // 2))
        return im

    def _sub_chip(self, ev, si):
        w = 860
        im = Image.new("RGBA", (w, 150), (0, 0, 0, 0))
        g = ImageDraw.Draw(im)
        g.rounded_rectangle((0, 0, w, 150), 20, fill=(10, 14, 30, 240), outline=self.acc[si] + (255,), width=4)
        g.text((30, 34), f"SUBSTITUTION  {ev.get('minute') or ''}", font=IK(32), fill=self.acc[si], anchor="lm")
        g.polygon([(34, 88), (54, 66), (74, 88)], fill=GREEN)
        g.text((90, 78), ev.get("on") or "", font=fit(ev.get("on") or "", IB, 32, 560), fill=WHITE, anchor="lm")
        g.polygon([(34, 112), (54, 134), (74, 112)], fill=RED)
        g.text((90, 124), ev.get("off") or "", font=fit(ev.get("off") or "", IM, 28, 560), fill=MUTED, anchor="lm")
        c = crest(self.teams[si], 96)
        im.alpha_composite(c, (w - 24 - c.width, 75 - c.height // 2))
        return im

    def _break_panel(self, img, t):
        """Half-time / full-time: a big panel with the score, the scorers and the key stats."""
        st = self.state
        ft = st.get("mode") == "full_time"
        ov = Image.new("RGBA", (PW + 16, PH + 16), (6, 9, 22, 236))
        g = ImageDraw.Draw(ov)
        cx = ov.width / 2
        g.text((cx, 70), "FULL-TIME" if ft else "HALF-TIME", font=A(84), fill=GOLD, anchor="mm")
        sc = st.get("score") or [0, 0]
        for i, tm in enumerate(self.teams[:2]):
            c = crest(tm, 170)
            x = cx - 330 if i == 0 else cx + 330
            ov.alpha_composite(c, (int(x - c.width / 2), int(230 - c.height / 2)))
            nm = tm["name"].upper()
            g.text((x, 345), nm, font=fit(nm, BB, 54, 380, 34), fill=WHITE, anchor="mm")
        g.text((cx, 235), f"{sc[0]} - {sc[1]}", font=A(170), fill=WHITE, anchor="mm")
        # scorers under each team
        for i, side in enumerate(("home", "away")):
            x = cx - 330 if i == 0 else cx + 330
            y = 395
            for ev in st.get("key") or []:
                if ev["kind"] in GOALS and ev.get("side") == side:
                    s = f"{short_name(ev.get('player'))} {ev.get('minute')}" + (" (OG)" if ev["kind"] == "own_goal" else "")
                    g.text((x, y), s, font=IM(26), fill=(220, 225, 240), anchor="mm")
                    y += 34
        stt = st.get("stats") or {}
        y = 560
        for key, label in (("possession", "POSSESSION"), ("shots", "SHOTS"), ("on_target", "ON TARGET"), ("corners", "CORNERS")):
            a, b = (stt.get(key) or [0, 0])[:2]
            suf = "%" if key == "possession" else ""
            g.text((cx - 200, y), f"{a}{suf}", font=IK(34), fill=self.acc[0], anchor="mm")
            g.text((cx, y), label, font=IB(22), fill=MUTED, anchor="mm")
            g.text((cx + 200, y), f"{b}{suf}", font=IK(34), fill=self.acc[1], anchor="mm")
            y += 44
        img.paste(ov, (PX0 - 8, PY0 - 8), ov)

    # ---------- per frame ----------
    def frame(self, t, clock_text="", period_text=""):
        if self.base is None or self.dirty:
            self._build()
        img = self.base.copy()
        tr = self.tracker
        st = self.state
        if st.get("mode") in ("half_time", "full_time", "pre"):
            tr.freeze(True)
        elif tr.frozen and st.get("mode") == "live":
            tr.freeze(False)
        ci, strength = st.get("control") or (None, 0.5)
        tr.control(ci, strength)
        tr.update(t)
        # the pitch, drawn on its own stage, then filmed by a slowly moving camera
        stage = self.stage.copy()
        sg = ImageDraw.Draw(stage, "RGBA")
        self._draw_stands(stage, sg, t)
        self._draw_zone(stage, sg, t)
        self._draw_real(stage, sg, t)
        self._draw_ball(stage, sg, t)
        self._draw_pitch_fx(stage, sg, t)
        use3d = self.view3d is not None and self.view3d.ready()
        if use3d:
            # the new look: this match's stadium in 3D, big; the data scenes move into the side box
            try:
                self.view3d.draw(img, (PX0, PY0), t, tr, self.acc, self.anim, self._spot_field, self._shots3d())
            except Exception as e:
                log(f"3d view off: {str(e)[:160]}")
                self.view3d = None
                self._camera(img, stage, t)
            g = ImageDraw.Draw(img, "RGBA")
            self._scenes_small(img, t)
            if not self._draw_callout(img, g, t):
                self._phase_tag(img, g, t, label=LABEL3D)
            self._hook(img, g, t)
        elif LAYOUT == "scenes":
            self._camera(img, stage, t, box=(RX0, CY0, TW, TH))
            g = ImageDraw.Draw(img, "RGBA")
            self._mini_tag(g, t)
            self._scenes(img, g, t)
            if not self._draw_callout(img, g, t):
                pass
        else:
            self._camera(img, stage, t)
            g = ImageDraw.Draw(img, "RGBA")
        scenes = use3d or LAYOUT == "scenes"
        if scenes:
            self._draw_var(img, g, t)
            self._draw_led(img, t)
        else:
            if not self._feature(img, g, t):
                self._formations(g)
                if not self._draw_callout(img, g, t):
                    self._phase_tag(img, g, t)
            self._draw_var(img, g, t)
            self._draw_led(img, t)
        if not scenes:
            self._draw_card(img, t)
        self._draw_score_fx(img, g, t)
        self._draw_momentum_fx(g, t)
        if t - self.key_t < 4 and int((t - self.key_t) * 4) % 2 == 0:
            g.rounded_rectangle((RX0 + 12, 668, RX1 - 12, 716), 10, outline=CYAN, width=3)
        # clock under the score
        cx = 612
        g.rounded_rectangle((cx - 120, 150, cx + 120, 190), 12, fill=(255, 255, 255))
        g.text((cx - 12, 170), clock_text, font=IK(28), fill=(10, 14, 30), anchor="rm")
        g.text((cx + 2, 170), period_text, font=IB(18), fill=(70, 80, 110), anchor="lm")
        # LIVE pill
        a = 0.55 + 0.45 * math.sin(t * 5)
        g.rounded_rectangle((RX1 - 128, 44, RX1 - 14, 80), 10, fill=RED)
        g.ellipse((RX1 - 116, 54, RX1 - 100, 70), fill=(255, 255, 255, int(255 * a)))
        g.text((RX1 - 54, 62), "LIVE", font=IK(22), fill=WHITE, anchor="mm")
        self._runner(g, (RX0, CY0, RX1, CY0 + TH if scenes else CY1), t, 7.0, CYAN)
        self._runner(g, (PX0 - 8, PY0 - 8, PX0 + PW + 8, PY0 + PH + 8), t + 3, 11.0, self.acc[tr.side])
        self._draw_caption(img, g, t)
        if self.lower:
            chip, t0, dur = self.lower
            k = t - t0
            if k > dur:
                self.lower = None
            else:
                x = PX0 + 20 + int((1 - ease(k / 0.35)) * -900) if k < 0.35 else PX0 + 20
                if k > dur - 0.35:
                    x = PX0 + 20 - int(ease((k - dur + 0.35) / 0.35) * 900)
                img.paste(chip, (x, PY0 + PH - chip.height - 20), chip)
        if scenes:
            self.pcard = None              # the big moment scene shows the player instead
        for attr, pos in (("pcard", "card"), ("banner", "banner")):
            item = getattr(self, attr)
            if not item:
                continue
            im, t0, dur = item
            k = t - t0
            if k < 0:
                continue
            if k > dur:
                setattr(self, attr, None)
                continue
            s_in = ease(k / 0.4)
            s_out = ease((k - dur + 0.4) / 0.4) if k > dur - 0.4 else 0.0
            if pos == "card":
                x = int(PX0 + 18 - (1 - s_in) * 700 - s_out * 700)
                img.paste(im, (x, PY0 + PH - im.height - 18), im)
            else:
                y = PY0 + 40                      # drops onto the pitch (never over the score)
                x = int(PX0 + (PW - im.width) / 2 + (1 - s_in) * 1300 - s_out * 1300)
                img.paste(im, (x, y), im)
        if self.popup:
            kind, card, t0, dur = self.popup
            k = t - t0
            if k > dur:
                self.popup = None
            elif kind == "break":
                self._break_panel(img, t)
            elif kind == "goal":
                self._draw_goal(img, card, k, dur)
            else:
                y = 380
                x = int((W - card.width) / 2)
                s = ease(k / 0.3)
                if k > dur - 0.3:
                    s = 1 - ease((k - dur + 0.3) / 0.3)
                yy = int(y + (1 - s) * 80)
                img.paste(card, (x, yy), card)
        return img.tobytes()

    # ---------- feature scenes: every FEAT_EVERY seconds the pitch makes way for a big data scene ----------
    FEAT_EVERY, FEAT_LEN = 42.0, 13.0

    def _feature(self, img, g, t):
        if self.state.get("mode") in ("half_time", "full_time"):
            return False
        if self.anim and t - self.anim[1] < 9:           # a real moment always gets the pitch
            return False
        k = t % self.FEAT_EVERY
        start = self.FEAT_EVERY - self.FEAT_LEN
        if k < start:
            return False
        kinds = [x for x in self.feat_order if self._feat_ok(x)]
        if not kinds:
            return False
        kind = kinds[int(t // self.FEAT_EVERY) % len(kinds)]
        im, built = self.feat.get(kind, (None, -99))
        if im is None or t - built > 5 or self.dirty_feat:
            im = self._feat_build(kind)
            self.feat[kind] = (im, t)
            self.dirty_feat = False
        q = k - start
        s_in = ease(q / 0.5)
        s_out = ease((q - self.FEAT_LEN + 0.5) / 0.5) if q > self.FEAT_LEN - 0.5 else 0.0
        x = int(PX0 + (1 - s_in) * PW - s_out * PW)
        img.paste(im, (x, PY0), im)
        if kind == "stats":
            self._feat_bars(g, x, q)
        self._stinger(g, q, self.FEAT_LEN)
        return s_in > 0.6 and s_out < 0.4

    dirty_feat = False

    def _feat_ok(self, kind):
        if kind == "chat":
            return len(self.chat_lines) >= 2
        if kind == "predict":
            return sum(self._votes().values()) >= 3
        if kind == "lineups":
            return bool((self.info.get("lineups") or {}).get("home"))
        if kind == "form":
            return bool(self.info.get("last5"))
        if kind == "spotlight":
            return bool(self._spot_player())
        if kind == "grounds":
            return len([r for r in self.board if r[2]]) >= 2
        if kind == "table":
            return bool(self.table_now or self.info.get("table"))
        return True

    def _spot_player(self):
        """The player most involved in attack so far (real shots, goals)."""
        tally = {}
        for ev in self.state.get("shots") or []:
            n = ev.get("player")
            if not n:
                continue
            d = tally.setdefault(n, {"goals": 0, "shots": 0, "on": 0, "side": ev.get("side")})
            d["shots"] += 1
            if ev["kind"] in GOALS:
                d["goals"] += 1
            if ev["kind"] in GOALS or ev["kind"] == "save":
                d["on"] += 1
        if not tally:
            return None
        n, d = max(tally.items(), key=lambda x: (x[1]["goals"], x[1]["on"], x[1]["shots"]))
        return n, d

    def _feat_frame(self, title, accent=CYAN):
        im = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
        im.alpha_composite(glass(PW, PH, 18, top=(22, 32, 66), bottom=(6, 9, 22), border=accent))
        g = ImageDraw.Draw(im, "RGBA")
        g.rectangle((0, 0, 14, PH), fill=accent)
        g.text((48, 52), title, font=A(54), fill=WHITE, anchor="lm")
        g.text((PW - 40, 52), BRAND, font=IK(22), fill=CYAN, anchor="rm")
        return im, g

    def _votes(self):
        """Score predictions in the live chat: home win / draw / away win."""
        v = {0: 0, 1: 0, 2: 0}
        names = [{(t.get("abbr") or "").lower(), (t.get("short") or "").lower(), t["name"].lower().split()[0]} - {""}
                 for t in self.teams]
        for _, text in self.chat_lines:
            low = text.lower()
            m = re.search(r"(\d+)\s*[-:]\s*(\d+)", low)
            if m:
                a, b = int(m.group(1)), int(m.group(2))
                if a == b:
                    v[1] += 1
                elif any(n in low for n in names[1]) and not any(n in low for n in names[0]):
                    v[2] += 1                            # "Palace win 3-1": the team named wins
                elif any(n in low for n in names[0]) and not any(n in low for n in names[1]):
                    v[0] += 1
                else:
                    v[0 if a > b else 2] += 1
            elif "draw" in low:
                v[1] += 1
            elif any(n in low for n in names[0]):
                v[0] += 1
            elif any(n in low for n in names[1]):
                v[2] += 1
        return v

    def _feat_build(self, kind):
        if kind == "moment":
            ev, _, line = self.moment
            si = 0 if ev.get("side") == "home" else 1
            k = ev["kind"]
            c = GOLD if k in GOALS else self.acc[si]
            im, g = self._feat_frame(MOMENT_TITLE.get(k, "LIVE"), c)
            glow = Image.new("RGBA", (PW, PH), (0, 0, 0, 0))
            ImageDraw.Draw(glow).ellipse((30, 150, 510, 630), fill=self.cols[si] + (200,))
            im.alpha_composite(glow.filter(ImageFilter.GaussianBlur(40)))
            ph = photos.get(ev.get("player")) if ev.get("player") else None
            if ph is not None:
                p = ph.resize((360, 450))
                m = Image.new("L", p.size, 0)
                ImageDraw.Draw(m).ellipse((0, 45, 360, 405), fill=255)
                im.paste(p, (90, 165), m)
            else:
                paste_c(im, crest(self.teams[si], 300), 270, 390)
            g = ImageDraw.Draw(im, "RGBA")
            nm = (ev.get("player") or self.teams[si]["name"]).upper()
            g.text((540, 200), ev.get("minute") or "", font=A(70), fill=c, anchor="lm")
            g.text((540, 300), nm, font=fit(nm, A, 96, PW - 580, 40), fill=WHITE, anchor="lm")
            paste_c(im, crest(self.teams[si], 54), 570, 380)
            g.text((610, 380), self.teams[si]["name"], font=IB(36), fill=self.acc[si], anchor="lm")
            sub = _event_line(ev) if k in ("sub",) else (f"Assist: {ev['assist']}" if ev.get("assist") else "")
            if sub:
                g.text((540, 450), sub, font=fit(sub, IB, 32, PW - 580), fill=WHITE, anchor="lm")
            if line:
                g.text((540, 520), "This match: " + line, font=fit("This match: " + line, IM, 30, PW - 580), fill=MUTED, anchor="lm")
            sc = self.state.get("score") or [0, 0]
            a_, b_ = self.teams[0].get("abbr") or "HOME", self.teams[1].get("abbr") or "AWAY"
            g.text((540, 610), f"{a_} {sc[0]} - {sc[1]} {b_}", font=A(54), fill=WHITE, anchor="lm")
            return im
        if kind == "lineups":
            im, g = self._feat_frame("STARTING LINE-UPS")
            for i, side in enumerate(("home", "away")):
                L = (self.info.get("lineups") or {}).get(side) or {}
                x = 50 if i == 0 else PW / 2 + 20
                paste_c(im, crest(self.teams[i], 56), x + 28, 135)
                g.text((x + 70, 135), f"{(self.teams[i].get('short') or self.teams[i]['name']).upper()}  {L.get('formation') or ''}",
                       font=IK(26), fill=self.acc[i], anchor="lm")
                y = 195
                for p in [p for p in L.get("players", []) if p.get("starter")][:11]:
                    ph = photos.get(p.get("name"))
                    if ph is not None:
                        im.paste(ph.resize((36, 45)), (int(x), int(y - 22)))
                    g.rounded_rectangle((x + 44, y - 16, x + 84, y + 16), 8, fill=self.acc[i])
                    g.text((x + 64, y), str(p.get("no") or ""), font=IK(20), fill=ink(self.acc[i]), anchor="mm")
                    g.text((x + 96, y), p.get("name") or "", font=fit(p.get("name") or "", IB, 26, PW / 2 - 170, 14), fill=WHITE, anchor="lm")
                    y += 45
            return im
        if kind == "form":
            im, g = self._feat_frame("FORM GUIDE  ·  LAST 5", GOLD)
            y = 170
            for i, t in enumerate(self.teams[:2]):
                rows = (self.info.get("last5") or {}).get(t["name"]) or []
                paste_c(im, crest(t, 90), 110, y + 60)
                g.text((190, y), t["name"].upper(), font=fit(t["name"].upper(), A, 52, 700), fill=WHITE, anchor="lm")
                x = 190
                for res, opp, score, at in rows:
                    colr = GREEN if res == "W" else (RED if res == "L" else (150, 160, 190))
                    g.rounded_rectangle((x, y + 40, x + 165, y + 150), 14, fill=mix(PANEL, colr, 0.3) + (255,), outline=colr, width=3)
                    g.text((x + 82, y + 72), res, font=A(44), fill=colr, anchor="mm")
                    g.text((x + 82, y + 112), score, font=IK(26), fill=WHITE, anchor="mm")
                    g.text((x + 82, y + 138), ("@ " if at == "@" else "v ") + (opp or "")[:12], font=IM(16), fill=MUTED, anchor="mm")
                    x += 178
                y += 250
            return im
        if kind == "chat":
            im, g = self._feat_frame("LIVE CHAT", RED)
            y = 130
            for i, (n, text) in enumerate(self.chat_lines[-6:]):
                col = (CYAN, GOLD, GREEN, (255, 120, 180))[i % 4]
                w = min(PW - 120, IB(30).getlength(text) + 60)
                g.text((60, y), n, font=IK(24), fill=col, anchor="lm")
                g.rounded_rectangle((60, y + 18, 60 + w, y + 74), 18, fill=mix(PANEL, col, 0.18) + (255,))
                g.text((90, y + 46), text, font=fit(text, IB, 30, PW - 180), fill=WHITE, anchor="lm")
                y += 92
            g.text((PW - 40, PH - 34), "Comment to be on screen!", font=IK(24), fill=GOLD, anchor="rm")
            return im
        if kind == "predict":
            im, g = self._feat_frame("FAN PREDICTIONS · FROM YOUR CHAT", GOLD)
            v = self._votes()
            tot = max(1, sum(v.values()))
            labels = [f"{self.teams[0].get('short') or self.teams[0]['name']} WIN", "DRAW",
                      f"{self.teams[1].get('short') or self.teams[1]['name']} WIN"]
            cols = [self.acc[0], MUTED, self.acc[1]]
            y = 200
            for i in range(3):
                pct = round(100 * v[i] / tot)
                g.text((60, y), labels[i].upper(), font=IK(36), fill=WHITE, anchor="lm")
                g.text((PW - 60, y), f"{pct}%", font=A(64), fill=cols[i], anchor="rm")
                g.rounded_rectangle((60, y + 36, PW - 60, y + 66), 14, fill=(40, 50, 90))
                g.rounded_rectangle((60, y + 36, 60 + max(30, (PW - 120) * pct / 100), y + 66), 14, fill=cols[i])
                y += 150
            g.text((60, PH - 40), f"{sum(v.values())} predictions so far. Type your score in the chat!", font=IB(26), fill=MUTED, anchor="lm")
            return im
        if kind == "stats":
            im, g = self._feat_frame("LIVE STATS BATTLE")
            for i, t in enumerate(self.teams[:2]):
                c = crest(t, 120)
                x = 120 if i == 0 else PW - 120
                paste_c(im, c, x, 170)
                g.text((x, 250), (t.get("short") or t["name"]).upper(), font=fit(t["name"], BB, 44, 300), fill=self.acc[i], anchor="mm")
            sc = self.state.get("score") or [0, 0]
            g.text((PW / 2, 175), f"{sc[0]} - {sc[1]}", font=A(110), fill=WHITE, anchor="mm")
            return im
        if kind == "spotlight":
            n, d = self._spot_player()
            si = 0 if d["side"] == "home" else 1
            im, g = self._feat_frame("PLAYER SPOTLIGHT", self.acc[si])
            ph = photos.get(n)
            if ph is not None:
                p = ph.resize((400, 500))
                im.paste(p, (70, 130))
            else:
                paste_c(im, crest(self.teams[si], 300), 270, 380)
            g.text((540, 200), n.upper(), font=fit(n.upper(), A, 84, PW - 580, 40), fill=WHITE, anchor="lm")
            paste_c(im, crest(self.teams[si], 46), 565, 278)
            g.text((600, 278), self.teams[si]["name"], font=IB(32), fill=self.acc[si], anchor="lm")
            y = 380
            for lab, v in (("GOALS", d["goals"]), ("SHOTS", d["shots"]), ("ON TARGET", d["on"])):
                g.rounded_rectangle((540, y - 44, PW - 60, y + 44), 16, fill=mix((14, 20, 42), WHITE, 0.07) + (255,), outline=self.acc[si] + (255,), width=2)
                g.text((580, y), lab, font=IK(32), fill=MUTED, anchor="lm")
                g.text((PW - 100, y), str(v), font=A(64), fill=GOLD if lab == "GOALS" and v else WHITE, anchor="rm")
                y += 110
            g.text((540, PH - 40), "This match so far, from live data", font=IM(22), fill=MUTED, anchor="lm")
            return im
        if kind == "grounds":
            im, g = self._feat_frame("AROUND THE GROUNDS", GOLD)
            rows = [r for r in self.board if r[2]][:9]
            y = 140
            for a_, b_, sc_, lab in rows:
                g.rounded_rectangle((40, y - 26, PW - 40, y + 26), 12, fill=mix((14, 20, 42), WHITE, 0.06) + (255,))
                g.text((PW / 2 - 90, y), a_, font=fit(a_, IK, 30, 380), fill=WHITE, anchor="rm")
                g.rounded_rectangle((PW / 2 - 70, y - 22, PW / 2 + 70, y + 22), 10, fill=(255, 255, 255, 235))
                g.text((PW / 2, y), f"{sc_[0]} - {sc_[1]}", font=IK(30), fill=(10, 14, 30), anchor="mm")
                g.text((PW / 2 + 90, y), b_, font=fit(b_, IK, 30, 300), fill=WHITE, anchor="lm")
                live = lab not in ("FT", "LATER")
                g.text((PW - 60, y), lab, font=IK(24), fill=RED if live else MUTED, anchor="rm")
                y += 60
            return im
        im, g = self._feat_frame("TABLE AS IT STANDS" if self.table_now else "LEAGUE TABLE", GREEN)
        rows = self.table_now or self.info.get("table") or []
        ours = {t["name"] for t in self.teams}
        keep = [r for r in rows if r["pos"] <= 6 or r["team"] in ours]
        keep = sorted({r["pos"]: r for r in keep}.values(), key=lambda r: r["pos"])[:9]
        cols = [("P", 640), ("W", 720), ("D", 790), ("L", 860), ("GD", 950), ("PTS", 1050)]
        y = 125
        for lab, x in cols:
            g.text((x, y), lab, font=IB(24), fill=MUTED, anchor="mm")
        y += 55
        for r in keep:
            hi = r["team"] in ours
            if hi:
                i = 0 if r["team"] == self.teams[0]["name"] else 1
                g.rounded_rectangle((30, y - 27, PW - 30, y + 27), 12, fill=mix((14, 20, 42), self.acc[i], 0.4) + (255,))
            g.text((70, y), str(r["pos"]), font=IK(30), fill=WHITE, anchor="mm")
            mv = r.get("move") or 0
            if mv:
                ax = 108
                g.polygon([(ax - 8, y + 5), (ax, y - 7), (ax + 8, y + 5)] if mv > 0 else
                          [(ax - 8, y - 5), (ax, y + 7), (ax + 8, y - 5)], fill=GREEN if mv > 0 else RED)
            g.text((130, y), r["team"], font=fit(r["team"], IK if hi else IB, 30, 440), fill=WHITE, anchor="lm")
            for (lab, x), key in zip(cols, ("p", "w", "d", "l", "gd", "pts")):
                g.text((x, y), str(r.get(key) or ""), font=IK(30) if key == "pts" else IB(28), fill=WHITE, anchor="mm")
            y += 58
        return im

    def _feat_bars(self, g, x0, q):
        """Stat bars that grow as the scene comes in."""
        st = self.state.get("stats") or {}
        grow = ease((q - 0.3) / 1.2)
        rows = [("possession", "POSSESSION"), ("shots", "SHOTS"), ("on_target", "ON TARGET"), ("corners", "CORNERS"),
                ("fouls", "FOULS"), ("yellow", "YELLOW CARDS")]
        y = PY0 + 318
        for key, label in rows:
            a, b = (st.get(key) or [0, 0])[:2]
            fa, fb = _num(a), _num(b)
            tot = fa + fb
            sa = f"{a}%" if key == "possession" else str(a)
            sb = f"{b}%" if key == "possession" else str(b)
            g.text((x0 + 60, y), sa, font=A(40), fill=WHITE, anchor="lm")
            g.text((x0 + PW - 60, y), sb, font=A(40), fill=WHITE, anchor="rm")
            g.text((x0 + PW / 2, y - 8), label, font=IK(22), fill=MUTED, anchor="mm")
            cx = x0 + PW / 2
            half = PW / 2 - 200
            by = y + 18
            g.rounded_rectangle((cx - half, by, cx + half, by + 12), 6, fill=(40, 50, 90, 255))
            if tot:
                g.rounded_rectangle((cx - half * (fa / tot) * grow, by, cx, by + 12), 6, fill=self.acc[0] + (255,))
                g.rounded_rectangle((cx, by, cx + half * (fb / tot) * grow, by + 12), 6, fill=self.acc[1] + (255,))
            y += 62

    def _camera(self, img, stage, t, box=None):
        """Follows the ball: drifts with play and moves in when an attack gets dangerous."""
        tr = self.tracker
        ph, _ = tr.phase(t)
        bx, by = tr.ball(t)
        sx, sy, _ = proj(bx, by)
        zoom = {"DANGEROUS ATTACK": 1.13, "ATTACK": 1.08}.get(ph, 1.04) + 0.01 * math.sin(t * 0.3)
        if self.anim and t - self.anim[1] < 4 and self.anim[0]["kind"] in GOALS:
            zoom = 1.18
        cam = self.cam
        cam[0] += (sx - cam[0]) * 0.04
        cam[1] += (PY0 + PH * 0.5 + (sy - PY0 - PH * 0.5) * 0.6 - cam[1]) * 0.04
        cam[2] += (zoom - cam[2]) * 0.03
        ww, wh = PW / cam[2], PH / cam[2]
        cx = min(max(cam[0], PX0 + ww / 2), PX0 + PW - ww / 2)
        cy = min(max(cam[1], PY0 + wh / 2), PY0 + PH - wh / 2)
        crop = (cx - ww / 2, cy - wh / 2, cx + ww / 2, cy + wh / 2)
        if box:                                   # the small tracker box
            bx, by, bw, bh = box
            img.paste(stage.resize((bw, bh), Image.BILINEAR, box=crop), (bx, by))
            ImageDraw.Draw(img).rectangle((bx, by, bx + bw - 1, by + bh - 1), outline=(70, 86, 140), width=2)
            return
        view = stage.resize((PW, PH), Image.BILINEAR, box=crop)
        img.paste(view, (PX0, PY0))

    def _mini_tag(self, g, t):
        """Over the small tracker: LIVE TRACKER title and what is happening now."""
        g.rounded_rectangle((RX0 + 12, CY0 + 10, RX0 + 210, CY0 + 44), 10, fill=(8, 12, 26, 220))
        g.ellipse((RX0 + 24, CY0 + 21, RX0 + 36, CY0 + 33), fill=RED + (int(150 + 100 * math.sin(t * 5)),))
        g.text((RX0 + 46, CY0 + 27), "LIVE TRACKER", font=IK(20), fill=WHITE, anchor="lm")
        self._key_chips(g)
        ph, si = self.tracker.phase(t)
        if ph is None:
            return
        c = self.acc[si]
        name = (self.teams[si].get("abbr") or self.teams[si]["name"][:3]).upper()
        txt = f"{name}  {ph}"
        f = IK(22)
        w = f.getlength(txt) + 30
        x0, y0 = RX0 + TW / 2 - w / 2, CY0 + TH - 50
        flash = ph == "DANGEROUS ATTACK" and int(t * 3) % 2 == 0
        g.rounded_rectangle((x0, y0, x0 + w, y0 + 38), 10, fill=(GOLD if flash else c) + (240,))
        g.text((x0 + w / 2, y0 + 19), txt, font=f, fill=ink(GOLD if flash else c), anchor="mm")
        g.text((RX1 - 10, CY0 + TH - 4), "ball movement animated from live data", font=IM(12), fill=(220, 225, 240, 150),
               anchor="rd")

    def _key_chips(self, g):
        """Real data in the tracker box, top right: shirt number, goal ball or card, and minute of the latest goals
        and cards (some feeds, e.g. the Saudi league, give no pitch positions, so shot pins can't be placed)."""
        keys = self.keys[-3:]
        if not keys:
            return
        f, fm = IK(19), IK(16)
        x = RX1 - 12
        for k, si, no, minute in reversed(keys):
            w = 116
            x0 = x - w
            y0 = CY0 + 10
            g.rounded_rectangle((x0, y0, x, y0 + 34), 9, fill=(8, 12, 26, 225), outline=self.acc[si] + (255,), width=2)
            fill = self.cols[si] if lum(self.cols[si]) > 40 else self.acc[si]
            g.ellipse((x0 + 4, y0 + 3, x0 + 32, y0 + 31), fill=fill, outline=WHITE, width=2)
            g.text((x0 + 18, y0 + 17), no or "-", font=f if len(no or "-") < 3 else fm, fill=ink(fill), anchor="mm")
            if k in GOALS:
                _ball(g, x0 + 46, y0 + 17, 9)
            else:
                g.rounded_rectangle((x0 + 40, y0 + 8, x0 + 52, y0 + 26), 2, fill=YELLOW if k == "yellow" else RED)
            g.text((x0 + 58, y0 + 17), minute.replace("'+", "+"), font=fm, fill=WHITE, anchor="lm")
            x = x0 - 6

    # ---------- the big area: nonstop scenes ----------
    SCENES = ["stats", "lineups", "spotlight", "form", "grounds", "chat", "table", "predict"]

    def set_chat(self, lines):
        if lines != self.chat_lines:
            self.chat_lines = list(lines)[-30:]
            self.feat.pop("chat", None)
            self.feat.pop("predict", None)

    def _scenes(self, img, g, t):
        if self.state.get("mode") in ("half_time", "full_time"):
            return
        if self.moment and t - self.moment[1] < 8.5:
            kind, q = "moment", t - self.moment[1]
        else:
            kinds = [x for x in self.SCENES if self._feat_ok(x)] or ["stats"]
            n = int(t // SCENE_LEN)
            kind, q = kinds[n % len(kinds)], t % SCENE_LEN
        im, built = self.feat.get(kind, (None, -99))
        if im is None or (kind != "moment" and (t - built > 5 or self.dirty_feat)):
            im = self._feat_build(kind)
            self.feat[kind] = (im, t)
            self.dirty_feat = False
        s_in = ease(q / 0.45)
        x = int(PX0 + (1 - s_in) * 120)
        if s_in < 1:
            im2 = im.copy()
            im2.putalpha(im.getchannel("A").point(lambda v: int(v * s_in)))
            img.paste(im2, (x, PY0), im2)
        else:
            img.paste(im, (PX0, PY0), im)
        if kind == "stats":
            self._feat_bars(g, x, q)
        if kind == "moment":
            self._moment_fx(g, t, q)
        self._stinger(g, q, 1e9)

    def _moment_fx(self, g, t, q):
        ev = self.moment[0]
        si = 0 if ev.get("side") == "home" else 1
        c = GOLD if ev["kind"] in GOALS else self.acc[si]
        for j in range(3):                                   # rings pulsing out from the photo
            ph = ((q * 0.9) + j / 3) % 1.0
            r = 230 + 160 * ph
            cx, cy = PX0 + 270, PY0 + 390
            g.ellipse((cx - r, cy - r, cx + r, cy + r), outline=c + (int(180 * (1 - ph)),), width=4)

    # ---------- the 3D live view (football/live3d) ----------
    def _spot_field(self, ev):
        return to_field(ev.get("side"), ev.get("x"), ev.get("y"))

    def _shots3d(self):
        out = []
        for ev in self.state.get("shots") or []:
            f = self._spot_field(ev)
            if f:
                si = 0 if ev.get("side") == "home" else 1
                out.append((f[0], f[1], ev["kind"] in GOALS, ev.get("minute") or "", self.acc[si]))
        return out[-8:]

    def _scenes_small(self, img, t):
        """The data scenes (stats, line-ups, table, chat, the real moment...) shrunk into the side box."""
        if self.small is None or t - self.small[1] >= 0.08 or t < self.small[1]:
            tmp = Image.new("RGB", (PX0 + PW, PY0 + PH), (10, 14, 32))
            self._scenes(tmp, ImageDraw.Draw(tmp, "RGBA"), t)
            box = tmp.resize((TW, TH), Image.BILINEAR, box=(PX0, PY0, PX0 + PW, PY0 + PH))
            self.small = (box, t)
        img.paste(self.small[0], (RX0, CY0))
        ImageDraw.Draw(img).rectangle((RX0, CY0, RX0 + TW - 1, CY0 + TH - 1), outline=(70, 86, 140), width=2)

    HOOK_LEN = 6.0

    def _hook_lines(self):
        a, b = [(x.get("abbr") or x["name"][:3]).upper() for x in self.teams]
        lines = [("EVERY GOAL TODAY", "FULL 3D REPLAY RIGHT HERE ON THIS STREAM", GOLD),
                 ("PREDICT THE SCORE", f"TYPE IT IN THE CHAT, E.G. {a} 2-1 {b}", CYAN)]
        if self.chat_lines:
            name, text = self.chat_lines[-1]
            lines.append(("LIVE CHAT", f"{name[:18]}: {text[:46]}", CYAN))
        lines.append(("REAL MATCH", "LIVE DATA FROM THE GROUND · 3D ANIMATION · NO MATCH VIDEO", WHITE))
        return lines

    def _hook(self, img, g, t):
        """A strip at the bottom of the 3D view that keeps telling a new viewer why to stay."""
        if self.lower or self.state.get("mode") in ("half_time", "full_time"):
            return
        lines = self._hook_lines()
        n = int(t // self.HOOK_LEN)
        tag, text, col = lines[n % len(lines)]
        q = t % self.HOOK_LEN
        s_in = ease(min(q / 0.4, 1.0))
        s_out = ease((q - self.HOOK_LEN + 0.4) / 0.4) if q > self.HOOK_LEN - 0.4 else 0.0
        f1, f2 = IK(24), IB(24)
        w1 = f1.getlength(tag) + 30
        w2 = min(f2.getlength(text) + 34, PW - 60 - w1)
        x0 = PX0 + 22 - int((1 - s_in) * 60)
        y0, y1 = PY0 + PH - 76, PY0 + PH - 32
        a = int(235 * s_in * (1 - s_out))
        if a < 8:
            return
        g.rounded_rectangle((x0, y0, x0 + w1 + w2, y1), 12, fill=(8, 12, 26, a), outline=col + (a,), width=2)
        g.rounded_rectangle((x0, y0, x0 + w1, y1), 12, fill=col + (a,))
        g.text((x0 + w1 / 2, (y0 + y1) / 2), tag, font=f1, fill=ink(col) + (a,), anchor="mm")
        g.text((x0 + w1 + 16, (y0 + y1) / 2), text, font=fit(text, IB, 24, w2 - 30) if w2 < f2.getlength(text) + 34 else f2,
               fill=(255, 255, 255, a), anchor="lm")

    def _phase_tag(self, img, g, t, label="LIVE TRACKER · ball movement animated from live data"):
        """What is happening now, like a match tracker: BALL SAFE / ATTACK / DANGEROUS ATTACK, in team colours."""
        ph, si = self.tracker.phase(t)
        if ph is None or (self.banner and self.banner[1] <= t):     # GOAL ELSEWHERE uses that spot
            return
        c = self.acc[si]
        name = (self.teams[si].get("short") or self.teams[si]["name"]).upper()
        f1, f2 = IK(24), IK(30)
        w1, w2 = f1.getlength(name) + 34, f2.getlength(ph) + 40
        x0 = PX0 + PW / 2 - (w1 + w2) / 2
        y0, y1 = PY0 + 12, PY0 + 58                 # top of the pitch: the player cards use the bottom
        flash = ph == "DANGEROUS ATTACK" and int(t * 3) % 2 == 0
        g.rounded_rectangle((x0, y0, x0 + w1 + w2, y1), 14, fill=(8, 12, 26, 225), outline=c + (255,), width=3)
        g.rounded_rectangle((x0, y0, x0 + w1, y1), 14, fill=c + (255,))
        g.text((x0 + w1 / 2, (y0 + y1) / 2), name, font=f1, fill=ink(c), anchor="mm")
        g.text((x0 + w1 + w2 / 2, (y0 + y1) / 2), ph, font=f2, fill=(GOLD if flash else WHITE), anchor="mm")
        g.text((PX0 + PW - 14, PY0 + PH - 8), label, font=IM(14), fill=(200, 210, 230, 170), anchor="rd")

    def _runner(self, g, box, t, period, col):
        """A light running round a panel's edge."""
        x0, y0, x1, y1 = box
        w, h = x1 - x0, y1 - y0
        per = 2 * (w + h)
        for k in range(14):
            d = ((t / period) * per - k * 9) % per
            if d < w:
                x, y = x0 + d, y0
            elif d < w + h:
                x, y = x1, y0 + d - w
            elif d < 2 * w + h:
                x, y = x1 - (d - w - h), y1
            else:
                x, y = x0, y1 - (d - 2 * w - h)
            r = 5 - k * 0.3
            g.ellipse((x - r, y - r, x + r, y + r), fill=col + (int(255 * (1 - k / 14)),))

    def _draw_card(self, img, t):
        """The top-right panel turns over to the next card every few seconds (stats, shot map, table, line-ups)."""
        if not self.cards:
            return
        n = len(self.cards)
        i = int(t // CARD_SECS) % n
        k = t % CARD_SECS
        card = self.cards[i]
        if n > 1 and k < 0.5:                       # flip: the old card folds away, the new one opens
            if k < 0.25:
                card = self.cards[(i - 1) % n]
                h = int(card.height * (1 - ease(k / 0.25)))
            else:
                h = int(card.height * ease((k - 0.25) / 0.25))
            if h < 4:
                return
            sq = card.resize((card.width, h))
            img.paste(sq, (RX0, CY0 + (card.height - h) // 2), sq)
            return
        img.paste(card, (RX0, CY0), card)
        g = ImageDraw.Draw(img, "RGBA")
        if 0.5 <= k < 1.4:                          # a light sweeps over the new card
            f = (k - 0.5) / 0.9
            x = RX0 - 200 + (RX1 - RX0 + 400) * f
            g.polygon([(x, CY0), (x + 120, CY0), (x - 40, CY1), (x - 160, CY1)], fill=(255, 255, 255, 34))
        # progress line: when the next card comes
        g.rectangle((RX0 + 22, CY1 - 8, RX0 + 22 + (RX1 - RX0 - 44) * (k / CARD_SECS), CY1 - 5), fill=CYAN)

    def _draw_score_fx(self, img, g, t):
        cx = 612
        # a shine sweeping across the score bar every few seconds
        ph = (t % 7.0) / 1.2
        if ph < 1.0:
            x = cx - 640 + 1280 * ph
            g.polygon([(x, 26), (x + 70, 26), (x + 10, 150), (x - 60, 150)], fill=(255, 255, 255, 38))
        # the score jumps when a goal goes in
        k = t - self.goal_t
        if 0 <= k < 1.6:
            s = 1 + 0.22 * math.sin(min(1.0, k / 0.9) * math.pi) if k < 0.9 else 1.0
            glow = int(255 * max(0.0, 1 - k / 1.6))
            w2, h2 = 108 * s, 58 * s
            g.rounded_rectangle((cx - w2, 88 - h2, cx + w2, 88 + h2), 18, fill=(255, 255, 255), outline=GOLD + (glow,), width=6)
            sc = self.state.get("score") or [0, 0]
            f = A(int(92 * s))
            g.text((cx - 50 * s, 90), str(sc[0]), font=f, fill=(10, 14, 30), anchor="mm")
            g.text((cx, 86), "-", font=A(int(70 * s)), fill=(120, 130, 150), anchor="mm")
            g.text((cx + 50 * s, 90), str(sc[1]), font=f, fill=(10, 14, 30), anchor="mm")

    def _draw_momentum_fx(self, g, t):
        mn = self.state.get("minute")
        if mn is None:
            return
        x0, x1, y0, y1 = PX0, RX1, 912, 992
        gx0, gx1 = x0 + 150, x1 - 20
        span = max(95, int(mn) + 3)
        mx = gx0 + (min(mn, span) / span) * (gx1 - gx0)
        cy = (y0 + y1) / 2
        r = 8 + 5 * math.sin(t * 4)
        g.ellipse((mx - r - 6, cy - r - 6, mx + r + 6, cy + r + 6), fill=CYAN + (60,))
        g.ellipse((mx - r, cy - r, mx + r, cy + r), fill=CYAN)

    def _draw_goal(self, img, card, k, dur):
        # a flash, then the band slides in, holds, and slides out
        if k < 0.25:
            fl = Image.new("RGB", (W, H), (255, 255, 255))
            img.paste(Image.blend(img, fl, 0.6 * (1 - k / 0.25)))
        x = 0
        if k < 0.45:
            x = int(-W * (1 - ease(k / 0.45)))
        elif k > dur - 0.45:
            x = int(W * ease((k - dur + 0.45) / 0.45))
        img.paste(card, (x, 270), card)
        # confetti in the scoring team's colours

        g = ImageDraw.Draw(img)
        if 0.3 < k < dur - 0.4:
            for i in range(46):
                rx = (i * 97 + int(k * 300) * (1 + i % 3)) % W
                ry = 250 + (i * 53 + int(k * 420) * (1 + i % 2)) % 560
                c = (GOLD, WHITE, self.acc[0], self.acc[1])[i % 4]
                g.rectangle((rx, ry, rx + 8, ry + 14), fill=c)

    def _draw_pitch_fx(self, img, g, t):
        # earlier spots, fading
        for i, (p, si, k) in enumerate(self.trail[:-1]):
            al = int(40 + 120 * (i + 1) / len(self.trail))
            c = self.acc[si]
            g.ellipse((p[0] - 9, p[1] - 4, p[0] + 9, p[1] + 4), fill=c + (al,), outline=(255, 255, 255, al), width=2)
        if not self.anim:
            return
        ev, t0 = self.anim
        k = t - t0
        if k > 5:
            return
        side = ev.get("side")
        si = 0 if side == "home" else 1
        p = self.spot(side, ev.get("x"), ev.get("y"))
        if not p:
            return
        c = self.acc[si]
        if k > 3.2:                       # play goes on: only the label stays a moment
            lab = ICON.get(ev["kind"], ev["kind"].upper())
            nm = short_name(ev.get("player") or "")
            txt = f"{lab}" + (f" · {nm}" if nm and ev["kind"] != "corner" else "")
            f = IK(22)
            tw = f.getlength(txt) + 28
            lx = min(max(p[0] - tw / 2, PX0 + 6), PX0 + PW - tw - 6)
            ly = p[1] - 110 if p[1] > PY0 + 180 else p[1] + 30
            al = int(225 * (1 - (k - 3.2) / 1.8))
            g.rounded_rectangle((lx, ly, lx + tw, ly + 38), 10, fill=(8, 12, 26, al), outline=c + (al,), width=2)
            g.text((lx + tw / 2, ly + 19), txt, font=f, fill=(255, 255, 255, al), anchor="mm")
            return
        # pulse at the spot (flat, on the grass)
        for j in range(2):
            ph = ((k * 1.2) + j * 0.5) % 1.0
            r = 12 + 46 * ph
            g.ellipse((p[0] - r, p[1] - r * 0.42, p[0] + r, p[1] + r * 0.42), outline=c + (int(255 * (1 - ph)),), width=4)
        kind = ev["kind"]
        if kind in SHOTS:
            gx = FL if side == "home" else 0.0
            end = to_field(side, ev.get("x2"), ev.get("y2"))
            ty = FW / 2 if kind in GOALS or not end else end[1]
            if kind in GOALS:
                ty = min(max(ty, FW / 2 - 3), FW / 2 + 3)
            q = proj(gx, ty, 1.2 if kind in GOALS else 0.6) if kind not in ("blocked",) else (
                proj(*end)[:2] if end else proj(gx, ty))
            f = ease(min(1.0, k / 0.6))
            bx, by = p[0] + (q[0] - p[0]) * f, p[1] + (q[1] - p[1]) * f
            g.line((p[0], p[1], bx, by), fill=(255, 255, 255, 210), width=4)
            _ball(g, bx, by, 9)
            if kind in GOALS and k > 0.6:
                fl = int(220 * max(0.0, 1 - (k - 0.6) / 1.5))
                g.ellipse((q[0] - 50, q[1] - 30, q[0] + 50, q[1] + 30), fill=GOLD + (fl // 2,))
        else:
            _ball(g, p[0], p[1] - 6, 9)
        # label next to the spot
        lab = ICON.get(kind, kind.upper())
        nm = short_name(ev.get("player") or "")
        txt = f"{lab}" + (f" · {nm}" if nm and kind not in ("corner",) else "")
        f = IK(22)
        tw = f.getlength(txt) + 28
        lx = min(max(p[0] - tw / 2, PX0 + 6), PX0 + PW - tw - 6)
        ly = p[1] - 110 if p[1] > PY0 + 180 else p[1] + 30
        g.rounded_rectangle((lx, ly, lx + tw, ly + 38), 10, fill=(8, 12, 26, 225), outline=c + (255,), width=2)
        g.text((lx + tw / 2, ly + 19), txt, font=f, fill=WHITE, anchor="mm")

    def _draw_caption(self, img, g, t):
        text, t0, col = self.caption
        y0, y1 = 1004, 1066
        if (not text or t - t0 > 9) and self.ticker:
            strip, w = self.ticker
            off = int((t * 110) % w)
            img.paste(strip.crop((off, 0, off + (RX1 - PX0 - 200), 62)), (PX0 + 190, y0))
            g.rounded_rectangle((PX0, y0, PX0 + 180, y1), 12, fill=RED)
            g.text((PX0 + 90, (y0 + y1) / 2), "LATEST", font=IK(26), fill=WHITE, anchor="mm")
            return
        g.rounded_rectangle((PX0, y0, PX0 + 16, y1), 8, fill=col)
        n = max(0, int((t - t0) * 70))
        shown = text[:n] if n < len(text) else text
        g.text((PX0 + 36, (y0 + y1) / 2), shown, font=fit(text, IB, 32, RX1 - PX0 - 60), fill=WHITE, anchor="lm")


def _num(v):
    try:
        return float(str(v).strip("%"))
    except Exception:
        return 0.0


def _ball(g, x, y, r):
    g.ellipse((x - r, y - r, x + r, y + r), fill=WHITE, outline=(20, 20, 20), width=2)
    g.regular_polygon((x, y, r * 0.45), 5, fill=(20, 20, 20))


def _icon(g, kind, x, y):
    if kind in GOALS:
        _ball(g, x, y, 12)
    elif kind in ("yellow", "red"):
        g.rounded_rectangle((x - 9, y - 13, x + 9, y + 13), 3, fill=YELLOW if kind == "yellow" else RED)
    elif kind == "sub":
        g.polygon([(x - 12, y - 2), (x - 5, y - 12), (x + 2, y - 2)], fill=GREEN)
        g.polygon([(x - 2, y + 2), (x + 5, y + 12), (x + 12, y + 2)], fill=RED)
    else:
        g.ellipse((x - 8, y - 8, x + 8, y + 8), fill=CYAN)


def _event_line(ev):
    k = ev["kind"]
    if k in GOALS:
        s = short_name(ev.get("player"))
        if k == "own_goal":
            s += " (OG)"
        elif k == "penalty_goal":
            s += " (pen)"
        elif ev.get("assist"):
            s += f"  (assist {short_name(ev['assist'])})"
        return s
    if k == "sub":
        return f"{short_name(ev.get('on'))} on, {short_name(ev.get('off'))} off"
    if k in ("yellow", "red"):
        return short_name(ev.get("player"))
    return ICON.get(k, k).title()


def _caption(ev, scr):
    k = ev["kind"]
    p = ev.get("player") or ""
    m = ev.get("minute") or ""
    sc = scr.state.get("score") or [0, 0]
    a = scr.teams[0].get("short") or scr.teams[0]["name"]
    b = scr.teams[1].get("short") or scr.teams[1]["name"]
    if k in GOALS:
        s = ev.get("score") or sc
        return f"GOAL! {p} {m}  ·  {a} {s[0]}-{s[1]} {b}"
    if k == "sub":
        return f"{m}  Substitution, {ev.get('team')}: {ev.get('on')} on for {ev.get('off')}"
    if k in ("yellow", "red"):
        return f"{m}  {'Yellow' if k == 'yellow' else 'RED'} card for {p} ({ev.get('team')})"
    if k == "save":
        return f"{m}  Shot on target from {p}, saved"
    if k == "chance":
        return f"{m}  {p} shoots, off target"
    if k == "blocked":
        return f"{m}  {p}'s shot is blocked"
    if k == "post":
        return f"{m}  {p} hits the woodwork!"
    if k == "corner":
        return f"{m}  Corner to {ev.get('team')}"
    if k == "foul":
        return f"{m}  Foul by {p}" + (f" on {ev['fouled']}" if ev.get("fouled") else "")
    if k == "offside":
        return f"{m}  Offside, {p}"
    if k == "half_time":
        return f"Half-time: {a} {sc[0]}-{sc[1]} {b}"
    if k == "full_time":
        return f"Full-time: {a} {sc[0]}-{sc[1]} {b}"
    if k == "kickoff":
        return f"Kick-off! {a} vs {b} is under way"
    if k == "second_half":
        return "The second half is under way"
    if k == "added_time":
        return f"{m}  Added time"
    return f"{m}  {ICON.get(k, k).title()}"


def _ordinal(n):
    try:
        n = int(n)
    except Exception:
        return str(n)
    return f"{n}{'th' if 10 <= n % 100 <= 20 else {1: 'st', 2: 'nd', 3: 'rd'}.get(n % 10, 'th')}"
