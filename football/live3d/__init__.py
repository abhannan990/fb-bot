"""The live 3D pitch: this match's stadium, rendered in 3D before kick-off (football/live3d/plates.py), with the live
ball, the team on the attack and the real moments drawn onto it every frame. The camera cuts between a wide view
and the two ends as play moves, and drifts all the time so the picture never stands still.

Ball movement between real moments is animated from the live data (labelled on screen)."""
import json
import math
import os
import time

import numpy as np
from PIL import Image, ImageDraw

SIZE = (1110, 700)                 # the big area of the live screen
SCALE = 2                          # plates are rendered at SCALE x SIZE so the camera can move in on the play
ZOOM = {"wide": (1.75, 1.9, 2.05), "left": (1.2, 1.3, 1.4), "right": (1.2, 1.3, 1.4)}   # safe / attack / danger
# camera (position, look at, lens mm) per view; pitch metres centred on the centre spot, home attacks +x
VIEWS = {
    "wide": ((0.0, -70.0, 36.0), (0.0, 2.0, 0.0), 21.0),
    "left": ((-24.0, -44.0, 17.0), (-40.0, 3.0, 0.0), 28.0),
    "right": ((24.0, -44.0, 17.0), (40.0, 3.0, 0.0), 28.0),
}


_FONTS = {}


def _font(size):
    if size not in _FONTS:
        from PIL import ImageFont
        path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "assets", "fonts", "Inter-Black.otf")
        try:
            _FONTS[size] = ImageFont.truetype(path, size)
        except Exception:
            _FONTS[size] = ImageFont.load_default()
    return _FONTS[size]


def to3d(fx, fy):
    """Field metres (0..105 towards the home team's attack, 0..68) -> 3D pitch metres."""
    return fx - 52.5, 34.0 - fy


class Cam:
    def __init__(self, c):
        self.inv = np.linalg.inv(np.array(c["mw"]))
        self.k = c["lens"] / c["sensor"]
        self.rx, self.ry = c["res"]

    def __call__(self, x, y, z=0.0):
        v = self.inv @ [x, y, z, 1]
        d = max(1e-3, -v[2])
        return self.rx / 2 + self.k * v[0] / d * self.rx, self.ry / 2 - self.k * v[1] / d * self.rx, d


FL, FW = 105.0, 68.0


class Players:
    """22 little 3D footballers (sprites rendered before kick-off in the match kits) that keep the team shape around
    the live ball: the team on the ball pushes up and spreads, the other side drops and squeezes, the nearest man
    presses. Their movement is animated from the live data, not tracked."""

    def __init__(self, folder, slots):
        meta = json.load(open(os.path.join(folder, "sprites.json")))
        self.dirs, self.phases = meta["dirs"], meta["phases"]
        self.sheets, self.cells = {}, {}
        for k, cells in meta["kits"].items():
            sheet = Image.open(os.path.join(folder, f"kit_{k}.png")).convert("RGBA")
            out = []
            for x0, y0, w, h, ax, ay in cells:
                im = sheet.crop((x0, y0, x0 + w, y0 + h))
                bb = im.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox() or (0, 0, w, h)
                out.append((im.crop(bb), ax - bb[0], ay - bb[1]))
            self.cells[k] = out
        self.pxm = meta["pxm"]
        self.cache = {}
        self.men = []                       # [side index, keeper?, d, w, seed, pos [x, y], phase, dir, moving]
        for i, side in enumerate(("home", "away")):
            sl = slots.get(side) or []
            shape = [(d, w) for _, d, w in sl][:11]
            if len(shape) < 11:
                rows = [(0.04, [0.0]), (0.2, [-0.76, -0.25, 0.25, 0.76]), (0.56, [-0.56, 0.0, 0.56]), (0.92, [-0.56, 0.0, 0.56])]
                shape = [(d, w) for d, ws in rows for w in ws]
            for j, (d, w) in enumerate(shape):
                f, y = self._fwd_to_field(i, 10 + d * 40, 34 + w * 24)
                self.men.append([i, d < 0.1, d, w, j * 1.7 + i * 5.3, [f, y], 0.0, 0 if i == 0 else 4, False])
        self.last_t = None

    @staticmethod
    def _fwd_to_field(i, f, lat):
        """Team-relative (metres towards its attack, lateral) -> field metres (home attacks +x)."""
        return (f, lat) if i == 0 else (FL - f, FW - lat)

    def update(self, t, ball, poss, frozen=False):
        dt = 0.04 if self.last_t is None else min(max(t - self.last_t, 0.0), 0.2)
        self.last_t = t
        bx, by = ball
        targets = []
        for m in self.men:
            i, gk, d, w, seed = m[:5]
            bf = bx if i == 0 else FL - bx
            bl = by if i == 0 else FW - by
            on = poss == i
            if gk:
                f = 4.0 + min(max((bf - 25) * 0.1, 0), 9)
                lat = 34 + 0.18 * (bl - 34)
            else:
                span = 34.0 if on else 25.0
                c = min(max(0.62 * bf + 0.38 * 52.5 + (7 if on else -7), 24), 82)
                rel = (d - 0.2) / 0.72
                f = c + (rel - 0.5) * span + 1.6 * math.sin(t * 0.37 + seed)
                lat = 34 + w * (27 if on else 19) + 0.38 * (bl - 34) + 1.8 * math.cos(t * 0.29 + seed * 1.3)
            targets.append(list(self._fwd_to_field(i, min(max(f, 2), 103), min(max(lat, 2), 66))))
        # the man on the ball and the nearest opponent closing him down
        for side, off in ((poss, 0.0), (None if poss is None else 1 - poss, 1.6)):
            if side is None:
                continue
            cand = [k for k, m in enumerate(self.men) if m[0] == side and not m[1]]
            if not cand:
                continue
            k = min(cand, key=lambda k: (self.men[k][5][0] - bx) ** 2 + (self.men[k][5][1] - by) ** 2)
            back = -1 if side == 0 else 1
            targets[k] = [bx + back * (0.5 + off), by + 0.3 * off]
        for m, tg in zip(self.men, targets):
            if frozen:
                tg = m[5]
            dx, dy = tg[0] - m[5][0], tg[1] - m[5][1]
            dist = math.hypot(dx, dy)
            sp = min(dist * 1.4, 8.0)
            if dist > 1e-3:
                m[5][0] += dx / dist * sp * dt
                m[5][1] += dy / dist * sp * dt
            m[8] = sp > 0.9
            if m[8]:
                ang = math.degrees(math.atan2(-dy, dx))           # 3D frame: Y = 34 - field y
                m[6] += sp * dt * 2 * math.pi / 2.3
            else:
                ang = math.degrees(math.atan2(-(by - m[5][1]), bx - m[5][0]))
            m[7] = int(round(ang / (360 / self.dirs))) % self.dirs

    def _sprite(self, kit, idx, scale):
        q = max(0.06, round(scale / 0.04) * 0.04)
        key = (kit, idx, q)
        sp = self.cache.get(key)
        if sp is None:
            im, ax, ay = self.cells[kit][idx]
            w, h = max(1, int(im.width * q)), max(1, int(im.height * q))
            sp = (im.resize((w, h), Image.LANCZOS), ax * q, ay * q)
            if len(self.cache) > 4000:
                self.cache.clear()
            self.cache[key] = sp
        return sp

    def draw(self, ov, g, P, ball_depth):
        """Shadows on the grass, then the players far to near. Returns the men nearer than the ball (drawn after it)."""
        items = []
        for m in self.men:
            X, Y = to3d(*m[5])
            u, v, dep = P(X, Y, 0)
            u2, v2, _ = P(X, Y, 1.0)
            items.append((dep, u, v, max(0.5, v - v2), m))
        for dep, u, v, ppm, m in items:
            g.ellipse((u - ppm * 0.55, v - ppm * 0.16, u + ppm * 0.55, v + ppm * 0.16), fill=(0, 0, 0, 95))
        items.sort(key=lambda it: -it[0])
        later = []
        for it in items:
            (later if it[0] < ball_depth else []).append(it)
        for it in items:
            if it[0] >= ball_depth:
                self._paste(ov, *it)
        return later

    def _paste(self, ov, dep, u, v, ppm, m):
        kit = ("home" if m[0] == 0 else "away") + ("_gk" if m[1] else "")
        row = 0 if not m[8] else 1 + int(m[6] / (2 * math.pi) * self.phases) % self.phases
        im, ax, ay = self._sprite(kit, row * self.dirs + m[7], ppm / self.pxm)
        x, y = int(u - ax), int(v - ay)
        if -im.width < x < ov.width and -im.height < y < ov.height:
            ov.alpha_composite(im, (max(x, 0), max(y, 0)), (max(-x, 0), max(-y, 0)))


class View:
    def __init__(self, folder, slots=None):
        self.dir = folder
        self.slots = slots or {}
        self.players = None
        self.plates = {}
        self.checked = 0.0
        self.cur, self.prev, self.cut_t = "wide", None, -9.0
        self.focus = None
        self.zoom = None
        self.old_focus = None
        self.trail = []

    def ready(self):
        if not self.dir:
            return False
        if (len(self.plates) < len(VIEWS) or self.players is None) and time.time() - self.checked > 5:
            self.checked = time.time()
            for name in VIEWS:
                p, j = os.path.join(self.dir, f"{name}.png"), os.path.join(self.dir, f"{name}.json")
                if name not in self.plates and os.path.exists(p) and os.path.exists(j):
                    try:
                        im = Image.open(p).convert("RGB")
                        self.plates[name] = (im, Cam(json.load(open(j))))
                    except Exception:
                        pass
            if self.players is None and os.path.exists(os.path.join(self.dir, "sprites.json")):
                try:
                    self.players = Players(self.dir, self.slots)
                except Exception as e:
                    print("3D players not loaded:", e, flush=True)
                    self.players = False
        return "wide" in self.plates

    # ---------- which camera ----------
    def _choose(self, fx, t):
        want = "wide"
        if fx < 33 and "left" in self.plates:
            want = "left"
        elif fx > 72 and "right" in self.plates:
            want = "right"
        if self.cur == "left" and fx < 40 and "left" in self.plates:
            want = "left"
        if self.cur == "right" and fx > 65 and "right" in self.plates:
            want = "right"
        if want != self.cur and t - self.cut_t > 3.0:
            self.prev, self.cur, self.cut_t = self.cur, want, t

    def _frame(self, name, focus, t, zoom):
        """The plate, cropped round the play with a slow drift (a TV camera following the ball) -> (image, projector)."""
        im, cam = self.plates[name]
        PWp, PHp = im.size
        W, H = SIZE
        z = zoom * (1 + 0.02 * math.sin(t * 0.21))
        cw, ch = PWp / z, PHp / z
        cx = min(max(focus[0], cw / 2), PWp - cw / 2)
        cy = min(max(focus[1], ch / 2), PHp - ch / 2)
        x0, y0 = cx - cw / 2, cy - ch / 2
        out = im.resize(SIZE, Image.BILINEAR, box=(x0, y0, x0 + cw, y0 + ch))
        kx, ky = W / cw, H / ch

        def P(x, y, h=0.0):
            u, v, d = cam(x, y, h)
            return (u - x0) * kx, (v - y0) * ky, d
        return out, P

    def draw(self, img, box, t, tr, colours, anim=None, spot_of=None, shots=()):
        """Paints the 3D view into img at box=(x, y). tr = the Tracker, colours = team colours [home, away]."""
        fx, fy = tr.ball(t)[:2]
        h = tr.height(t)
        X, Y = to3d(fx, fy)
        cur0 = self.cur
        self._choose(fx, t)
        ph, si = tr.phase(t)
        _, cam = self.plates[self.cur]
        u, v, _ = cam(X, Y, 0)
        if self.focus is None or self.cur != cur0:
            if self.focus is not None:
                self.old_focus = (list(self.focus), self.zoom)
            self.focus = [u, v]
        self.focus[0] += (u - self.focus[0]) * 0.06
        self.focus[1] += (v - self.focus[1]) * 0.06
        zs = ZOOM.get(self.cur, (1.3, 1.4, 1.5))
        want = zs[2] if ph == "DANGEROUS ATTACK" else zs[1] if ph == "ATTACK" else zs[0]
        if self.zoom is None or self.cur != cur0:
            self.zoom = want
        self.zoom += (want - self.zoom) * 0.02
        frame, P = self._frame(self.cur, self.focus, t, self.zoom)
        k = t - self.cut_t
        if self.prev and k < 0.5 and self.prev in self.plates and self.old_focus:
            old, _ = self._frame(self.prev, self.old_focus[0], t, self.old_focus[1])
            frame = Image.blend(old, frame, k / 0.5)
        frame = frame.convert("RGBA")
        ov = Image.new("RGBA", SIZE)
        g = ImageDraw.Draw(ov)
        col = colours[si] if si is not None else (255, 255, 255)
        # the team on the ball: a glow on the grass around the ball, and chevrons towards the goal it attacks
        pulse = 0.5 + 0.5 * math.sin(t * (6 if ph == "DANGEROUS ATTACK" else 3))
        ring = [P(X + 7 * math.cos(a), Y + 4.5 * math.sin(a))[:2] for a in np.linspace(0, 2 * math.pi, 40)]
        g.polygon(ring, fill=col + (int(40 + 40 * pulse),))
        if ph in ("ATTACK", "DANGEROUS ATTACK") and si is not None:
            d = 1 if si == 0 else -1
            for j in range(3):
                off = ((t * 1.6 + j / 3) % 1.0) * 9 + 4
                cxp = X + d * off
                pts = [P(cxp - d * 1.3, Y - 2.4), P(cxp + d * 0.8, Y), P(cxp - d * 1.3, Y + 2.4)]
                g.line([p[:2] for p in pts], fill=col + (int(200 * (1 - j * 0.25)),), width=6)
        # every shot of the match where it really was taken (live data): a little flag, gold with the minute for goals
        for sxf, syf, goal, minute, c in shots:
            sx, sy = to3d(sxf, syf)
            bx0, by0, _ = P(sx, sy, 0)
            tx0, ty0, _ = P(sx, sy, 2.4 if goal else 1.6)
            fc = (255, 214, 0) if goal else c
            g.ellipse((bx0 - 6, by0 - 2.5, bx0 + 6, by0 + 2.5), fill=(0, 0, 0, 110))
            g.line((bx0, by0, tx0, ty0), fill=(240, 240, 240, 220), width=2)
            g.polygon([(tx0, ty0), (tx0 + 16, ty0 + 5), (tx0, ty0 + 10)], fill=fc + (235,))
            if goal and minute:
                g.rounded_rectangle((tx0 - 2, ty0 - 24, tx0 + 9 * len(minute) + 12, ty0 - 4), 6, fill=(255, 214, 0, 235))
                g.text((tx0 + 5, ty0 - 14), minute, fill=(10, 14, 30, 255), anchor="lm", font=_font(16))
        # where the last real moment happened (from the live data)
        if anim and spot_of:
            ev, t0 = anim
            sp = spot_of(ev)
            if sp and t - t0 < 7:
                sx, sy = to3d(*sp)
                a = max(0.0, 1 - (t - t0) / 7)
                bx, by, _ = P(sx, sy, 0)
                tx, ty, _ = P(sx, sy, 3.2)
                for j in range(2):
                    q = ((t - t0) * 0.8 + j / 2) % 1.0
                    rr = [P(sx + (1 + 5 * q) * math.cos(b), sy + (1 + 5 * q) * math.sin(b))[:2] for b in np.linspace(0, 6.3, 30)]
                    g.line(rr + [rr[0]], fill=(255, 214, 0, int(220 * (1 - q) * a)), width=3)
                g.line((bx, by, tx, ty), fill=(255, 255, 255, int(230 * a)), width=3)
                g.ellipse((tx - 16, ty - 16, tx + 16, ty + 16), fill=(255, 214, 0, int(255 * a)), outline=(8, 12, 26, int(255 * a)), width=3)
        # the ball, its shadow and a short trail
        self.trail = [(tt, p) for tt, p in self.trail if t - tt < 1.0] + [(t, (X, Y, h))]
        pts = [P(*p) for _, p in self.trail]
        for i in range(1, len(pts)):
            a = i / len(pts)
            g.line((pts[i - 1][:2], pts[i][:2]), fill=(255, 255, 255, int(150 * a)), width=max(2, int(7 * a)))
        sx_, sy_, dist = P(X, Y, 0)
        later = []
        if self.players:
            self.players.update(t, (fx, fy), si if ph is not None else None, frozen=getattr(tr, "frozen", False))
            later = self.players.draw(ov, g, P, dist)
        r = max(4.0, 0.35 * 900 / dist)
        g.ellipse((sx_ - r * 1.3, sy_ - r * 0.45, sx_ + r * 1.3, sy_ + r * 0.45), fill=(0, 0, 0, 120))
        bx_, by_, _ = P(X, Y, 0.11 + h)
        g.ellipse((bx_ - r, by_ - r, bx_ + r, by_ + r), fill=(255, 255, 255, 255), outline=(20, 20, 20, 255), width=2)
        g.ellipse((bx_ - r * 0.45, by_ - r * 0.45, bx_ + r * 0.1, by_ + r * 0.1), fill=(30, 30, 30, 200))
        for it in later:
            self.players._paste(ov, *it)
        frame = Image.alpha_composite(frame, ov)
        img.paste(frame.convert("RGB"), box)
