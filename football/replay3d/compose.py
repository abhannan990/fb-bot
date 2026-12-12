"""Rendered 3D frames + the real facts on top -> the replay clip (1920x1080, 25 fps, no sound: the live mixer adds
the crowd). Every fact on screen comes from the live data feed and is labelled so; the movement is labelled animated.

    python -m football.replay3d.compose SPEC.json FRAMES_DIR OUT.mp4
"""
import json
import math
import os
import random
import subprocess
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFont

from football.replay3d.choreo import FPS, Plan

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
F = os.path.join(ROOT, "assets", "fonts")
A = lambda s: ImageFont.truetype(os.path.join(F, "Anton-Regular.ttf"), s)
B = lambda s: ImageFont.truetype(os.path.join(F, "Inter-Black.otf"), s)
M_ = lambda s: ImageFont.truetype(os.path.join(F, "Inter-Bold.otf"), s)
W, H = 1920, 1080
GOLD, CYAN, NAVY, WHITE, GREEN = (255, 214, 0), (0, 220, 255), (8, 12, 30), (255, 255, 255), (40, 170, 90)
HOLD = int(1.2 * FPS)
LABEL = "3D replay · real line-ups, spot of the shot and score from the live data feed · player movement animated"


def cl(x):
    return max(0.0, min(1.0, x))


def back(x):
    c = 1.70158
    x -= 1
    return 1 + (c + 1) * x ** 3 + c * x ** 2


def proj(c):
    inv = np.linalg.inv(np.array(c["mw"]))
    k = c["lens"] / c["sensor"]
    rx, ry = c["res"]
    s = W / rx

    def P(x, y, z=0.0):
        v = inv @ [x, y, z, 1]
        zz = -v[2] if v[2] < -1e-3 else 1e-3
        return (rx / 2 + k * v[0] / zz * rx) * s, (ry / 2 - k * v[1] / zz * rx) * s
    return P


def surname(n):
    n = (n or "").strip()
    return (n.split()[-1] if n else "").upper()


class Clip:
    def __init__(self, spec):
        self.s = spec
        self.p = Plan(spec)
        att = spec["home"] if spec["att_side"] == "home" else spec["away"]
        self.acol = tuple(att["color"])
        if sum(self.acol) < 120:
            self.acol = (230, 30, 45)
        random.seed(3)
        self.conf = [(random.random(), random.random(), random.random(), random.choice([GOLD, WHITE, self.acol, CYAN])) for _ in range(170)]
        p = self.p
        sc, asst = spec.get("scorer") or "", spec.get("assist") or ""
        kind = "PENALTY" if p.pen else "HEADER" if p.header else "SHOT"
        detail = " · ".join(x for x in (surname(sc).title() or "", spec.get("foot", ""), spec.get("where", "")) if x)
        self.events = []
        if asst and not p.pen:
            self.events.append((p.t_pass, "PASS" if not p.header else "CROSS", f"{asst}  →  {sc}", (230, 230, 240)))
        self.events.append((p.t_shot, kind, detail or sc, GOLD))
        self.events.append((p.t_goal, "GOAL", " · ".join(x for x in (sc, spec.get("corner", "")) if x), GOLD))

    # ---------- pieces ----------
    def bug(self, d, t):
        s = self.s
        goal = t >= self.p.t_goal + 0.5
        sc = s["score_after"] if goal else s["score_before"]
        hc = tuple(s["home"]["color"])
        d.rounded_rectangle((40, 36, 660, 112), 14, fill=NAVY + (235,))
        d.rectangle((40, 36, 52, 112), fill=hc if sum(hc) > 120 else (230, 30, 45))
        d.text((70, 74), s["home"]["abbr"][:4], font=A(46), fill=WHITE, anchor="lm")
        pop = 1 + 0.35 * max(0.0, 1 - (t - self.p.t_goal - 0.5) / 0.4) if goal else 1
        flash = goal and t < self.p.t_goal + 2.5 and int(t * 4) % 2 == 0
        d.rounded_rectangle((190, 48, 340, 100), 10, fill=WHITE if flash else GOLD)
        d.text((265, 74), f"{sc[0]} - {sc[1]}", font=A(int(42 * pop)), fill=NAVY, anchor="mm")
        d.text((360, 74), s["away"]["abbr"][:4], font=A(46), fill=WHITE, anchor="lm")
        d.text((500, 74), s.get("minute") or "", font=A(40), fill=CYAN, anchor="lm")
        d.rounded_rectangle((40, 118, 660, 150), 8, fill=GREEN + (235,))
        d.text((350, 134), "REAL MATCH  ·  LIVE DATA  ·  3D ANIMATION", font=A(22), fill=WHITE, anchor="mm")
        d.rounded_rectangle((1620, 40, 1880, 96), 12, fill=(30, 40, 80, 240), outline=CYAN, width=2)
        d.text((1750, 68), "3D REPLAY", font=A(34), fill=CYAN, anchor="mm")

    def phase_tag(self, d, t):
        p = self.p
        if t >= p.t_goal:
            return
        ab = self.s["att"]["abbr"]
        if p.pen:
            txt, col = ("PENALTY", (230, 30, 45)) if t < p.t_shot else ("SHOT!", GOLD)
        elif t < p.t_recv - 0.3:
            txt, col = f"{ab}  ATTACK", (200, 30, 40)
        elif t < p.t_shot:
            txt, col = f"{ab}  DANGEROUS ATTACK", (230, 30, 45) if int(t * 3) % 2 else (255, 70, 60)
        else:
            txt, col = ("HEADER!" if p.header else "SHOT!"), GOLD
        f = A(36)
        w = f.getlength(txt) + 70
        d.rounded_rectangle((W / 2 - w / 2, 40, W / 2 + w / 2, 100), 14, fill=col + (240,))
        d.text((W / 2, 70), txt, font=f, fill=NAVY if col == GOLD else WHITE, anchor="mm")

    def nametag(self, d, P, pos, t):
        p = self.p
        t0 = 0.4 if p.pen else max(0.3, p.t_recv - 0.5)
        a = cl((t - t0) / 0.25) * cl((p.t_shot + 0.3 - t) / 0.2)
        if a <= 0:
            return
        hx, hy = P(pos[0], pos[1], 2.25)
        fx, fy = P(pos[0], pos[1], 0)
        sc = max(0.8, min(1.35, (fy - hy) / 95))
        name = surname(self.s.get("scorer")) or "SCORER"
        no = self.p.scorer["no"]
        f = A(int(30 * sc))
        w = f.getlength(name) + (70 if no else 36) * sc
        h = 44 * sc
        al = int(235 * a)
        col = self.acol
        d.rounded_rectangle((hx - w / 2, hy - h - 14 * sc, hx + w / 2, hy - 14 * sc), 10, fill=NAVY + (al,), outline=col + (al,), width=3)
        if no:
            d.ellipse((hx - w / 2 + 6 * sc, hy - h - 8 * sc, hx - w / 2 + 38 * sc, hy - 20 * sc), fill=col + (al,))
            d.text((hx - w / 2 + 22 * sc, hy - h / 2 - 14 * sc), no, font=A(int(20 * sc)), fill=WHITE + (al,), anchor="mm")
        d.text((hx + (16 if no else 0) * sc, hy - h / 2 - 14 * sc), name, font=f, fill=WHITE + (al,), anchor="mm")
        d.polygon([(hx - 9, hy - 14 * sc), (hx + 9, hy - 14 * sc), (hx, hy - 2)], fill=col + (al,))
        rw = 44 * sc
        d.ellipse((fx - rw, fy - rw * 0.3, fx + rw, fy + rw * 0.3), outline=GOLD + (int(230 * a),), width=4)

    def trail(self, d, P, t):
        p = self.p
        if not (p.t_shot - 0.05 <= t <= p.t_goal + 0.8):
            return
        pts = [p.ball(p.t_shot + k * 0.03) for k in range(int((min(t, p.t_goal) - p.t_shot) / 0.03) + 1)]
        if len(pts) < 2:
            return
        fade = cl(1 - (t - p.t_goal) / 0.8) if t > p.t_goal else 1
        xy = [P(*q) for q in pts]
        for k in range(len(xy) - 1):
            f = (k + 1) / len(xy)
            d.line([xy[k], xy[k + 1]], fill=GOLD + (int((60 + 180 * f) * fade),), width=int(3 + 9 * f))

    def event_cards(self, d, t):
        shown = [e for e in self.events if e[0] <= t][-2:]
        for k, (t0, kind, txt, col) in enumerate(reversed(shown)):
            a = cl((t - t0) / 0.25)
            x = 40 - 560 * (1 - a) ** 2
            y = 160 + k * 92
            f = M_(25)
            w = max(480, f.getlength(txt) + 40)
            d.rounded_rectangle((x, y, x + w, y + 80), 12, fill=NAVY + (int(230 * (1 if k == 0 else 0.75)),))
            d.rectangle((x, y, x + 8, y + 80), fill=col)
            d.text((x + 22, y + 22), self.s.get("minute") or "", font=A(26), fill=CYAN, anchor="lm")
            d.text((x + 100, y + 22), kind, font=A(26), fill=col, anchor="lm")
            d.rounded_rectangle((x + w - 205, y + 9, x + w - 12, y + 35), 8, fill=GREEN)
            d.text((x + w - 108, y + 22), "REAL EVENT · FEED", font=M_(15), fill=WHITE, anchor="mm")
            d.text((x + 22, y + 56), txt, font=f, fill=WHITE, anchor="lm")

    def minimap(self, d, t):
        if not self.s.get("shot") and not self.p.pen:
            return
        a = cl((t - (self.p.t_shot - 0.2)) / 0.3)
        if a <= 0:
            return
        x0, y0, w, h = 40 - 420 * (1 - a) ** 2, 700, 330, 214
        sx, sy = w / 105, h / 68
        d.rounded_rectangle((x0 - 10, y0 - 44, x0 + w + 10, y0 + h + 10), 12, fill=NAVY + (230,))
        d.text((x0, y0 - 24), "WHERE IT REALLY HAPPENED", font=A(22), fill=GOLD, anchor="lm")
        d.rectangle((x0, y0, x0 + w, y0 + h), fill=(30, 110, 50), outline=WHITE, width=2)
        d.line((x0 + w / 2, y0, x0 + w / 2, y0 + h), fill=WHITE, width=2)
        d.ellipse((x0 + w / 2 - 28, y0 + h / 2 - 28, x0 + w / 2 + 28, y0 + h / 2 + 28), outline=WHITE, width=2)
        for side in (0, 1):
            bx = x0 if side == 0 else x0 + w - 16.5 * sx
            d.rectangle((bx, y0 + h / 2 - 20.15 * sy, bx + 16.5 * sx, y0 + h / 2 + 20.15 * sy), outline=WHITE, width=2)
        P = lambda x, y: (x0 + (x + 52.5) * sx, y0 + h / 2 - y * sy)
        sx_, sy_ = P(*self.p.S)
        gx, gy = P(52.5, self.p.T[1])
        d.line((sx_, sy_, gx, gy), fill=GOLD, width=4)
        r = 9 + 3 * math.sin(t * 7)
        d.ellipse((sx_ - r, sy_ - r, sx_ + r, sy_ + r), fill=self.acol, outline=WHITE, width=2)
        if self.p.scorer["no"]:
            d.text((sx_, sy_), self.p.scorer["no"], font=A(13), fill=WHITE, anchor="mm")
        d.text((x0 + w / 2, y0 + h - 12), "penalty spot" if self.p.pen else "spot of the shot from the live data feed", font=M_(14), fill=(220, 230, 240), anchor="mm")

    def confetti(self, d, dt):
        for (a, b, c, k) in self.conf:
            x = a * W + math.sin(dt * 3 + c * 9) * 40
            y = -40 + (b * 300 + dt * (420 + 300 * c)) % (H + 80)
            s = 8 + 8 * c
            ang = dt * 6 + c * 9
            d.polygon([(x + s * math.cos(ang + q), y + s * 0.5 * math.sin(ang + q)) for q in (0, 1.6, 3.1, 4.7)], fill=k + (230,))

    def banner(self, d, dt):
        g = back(cl(dt / 0.35)) if dt < 0.35 else 1.0
        if dt > 2.6:
            g = max(0.0, 1 - (dt - 2.6) / 0.3)
        if g <= 0:
            return
        s = self.s
        sc = s["score_after"]
        hgt, y = 190 * g, 120
        d.rectangle((0, y + 105 - hgt / 2, W, y + 105 + hgt / 2), fill=GOLD + (245,))
        if 0.15 < dt < 2.6:
            z = 1 + 0.25 * (1 - cl((dt - 0.15) / 0.25))
            d.text((W / 2, y + 90), "GOAL!", font=A(int(170 * z)), fill=NAVY, anchor="mm")
            sub = f"{surname(s.get('scorer'))}  ·  {s['home']['name'].upper()} {sc[0]}-{sc[1]} {s['away']['name'].upper()}  ·  {s.get('minute', '')}"
            d.text((W / 2, y + 185), sub, font=B(34), fill=NAVY, anchor="mm")

    def sting(self, d, t):
        if t > 0.9:
            return
        a = cl(t / 0.25) * cl((0.9 - t) / 0.25)
        d.rectangle((0, 470, W, 610), fill=NAVY + (int(220 * a),))
        d.text((W / 2, 540), f"3D REPLAY  ·  {self.s.get('minute', '')}", font=A(78), fill=CYAN + (int(255 * a),), anchor="mm")

    def frame(self, img, cam, t, scorer_xy):
        p = self.p
        im = img.convert("RGB").resize((W, H), Image.LANCZOS).convert("RGBA")
        if p.t_goal <= t < p.t_goal + 0.12:
            im = Image.blend(im, Image.new("RGBA", (W, H), (255, 255, 255, 255)), 0.55)
        ov = Image.new("RGBA", (W, H))
        d = ImageDraw.Draw(ov)
        P = proj(cam)
        self.trail(d, P, t)
        self.nametag(d, P, scorer_xy, t)
        self.bug(d, t)
        self.phase_tag(d, t)
        self.event_cards(d, t)
        self.minimap(d, t)
        if t >= p.t_goal + 0.15:
            self.confetti(d, t - p.t_goal - 0.15)
            self.banner(d, t - p.t_goal - 0.15)
        self.sting(d, t)
        d.text((W - 40, H - 18), LABEL, font=M_(19), fill=(235, 240, 250, 190), anchor="rd")
        return Image.alpha_composite(im, ov).convert("RGB")


def compose(spec, frames, out):
    c = Clip(spec)
    n = c.p.nframes
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21",
                            "-pix_fmt", "yuv420p", "-movflags", "+faststart", out], stdin=subprocess.PIPE)
    last = None
    for i in range(n + HOLD):
        src = min(i, n - 1)
        t = i / FPS
        png = os.path.join(frames, f"f{src:04d}.png")
        if os.path.exists(png):
            info = json.load(open(png[:-4] + ".json"))
            last = (Image.open(png), info)
        if last is None:
            continue
        img, info = last
        if i >= n:
            z = 1 + 0.05 * (i - n) / HOLD
            cw, ch = img.width / z, img.height / z
            img = img.crop(((img.width - cw) / 2, (img.height - ch) / 2, (img.width + cw) / 2, (img.height + ch) / 2))
        sxy = info["players"].get(c.p.scorer["id"]) or [0, 0]
        enc.stdin.write(c.frame(img, info, t, sxy).tobytes())
    enc.stdin.close()
    enc.wait()
    meta = {"id": spec["id"], "dur": (n + HOLD) / FPS, "goal_t": c.p.t_goal, "minute": spec.get("minute"),
            "scorer": spec.get("scorer")}
    json.dump(meta, open(os.path.splitext(out)[0] + ".json", "w"))
    return meta


if __name__ == "__main__":
    print(compose(json.load(open(sys.argv[1])), sys.argv[2], sys.argv[3]))
