"""Earth & Space Today: the pictures. Every scene is drawn from the day's real numbers on the NASA Blue Marble globe.

Scenes (the script picks them, see today_make.SCENES):
  hook      the globe spins in from space and flies to the event (an asteroid streaks past for asteroid stories)
  where     close-up globe on the spot: the storm's real track, earthquake ripples, the launch pad, the aurora oval
  stat      one big real number counting up over a satellite view of the place
  gauge     a dial: storm category, earthquake magnitude, aurora Kp index
  swirl     the storm's spiral turning over the real ocean
  orbit     Earth and the Moon's orbit to scale, with the asteroid's pass drawn at its true distance
  size      the asteroid next to things people know (a person, a bus, a house ...)
  countdown a launch clock counting to lift-off with the rocket on the pad
  outro     the globe turns slowly; one question for the comments
"""
import datetime as dt
import math

import cv2
import numpy as np
from PIL import Image

from explainer import render as R
from explainer.render import (WHITE, YELLOW, VIS_Y, LABEL_Y, BADGE_Y, HEAD_Y, W, H, back, clamp, ease_io, ease_out,
                              fit_text, put, text_img, wrap)

ACCENT = {"storm": (90, 200, 255), "asteroid": (255, 150, 60), "launch": (255, 210, 70), "quake": (255, 90, 80),
          "aurora": (80, 255, 170), "volcano": (255, 110, 40)}
KIND_LABEL = {"storm": "TROPICAL CYCLONE", "asteroid": "ASTEROID FLYBY", "launch": "LAUNCH WATCH",
              "quake": "EARTHQUAKE", "aurora": "AURORA ALERT", "volcano": "VOLCANO"}


class TodayVideo(R.Video):
    LAND = 99

    def __init__(self, story, facts, script, timeline, total):
        self.st, self.f, self.s = story, facts, script
        self.tl, self.total = timeline, total
        self.kind = story["kind"]
        self.acc = ACCENT.get(self.kind, YELLOW)
        self.earth = R.E.Earth()
        self.space = R.Space()
        lon = story.get("lon")
        lat = story.get("lat")
        if lon is None:          # asteroids and aurora: look at the night side / the north
            lon, lat = (-100.0, 62.0) if self.kind == "aurora" else (20.0, 15.0)
        self.loc = (float(lon), float(lat))
        self.mid = self.loc
        self.back = R.Backdrop(self.earth, lon, lat, dark=0.4)
        self.back_dark = R.Backdrop(self.earth, lon, lat, dark=0.18)
        self.particles = np.random.default_rng(4).random((60, 4))
        self.track = [(float(a), float(b)) for a, b in (story.get("track") or [])]
        self.hl = ()
        self._chunks = self._make_chunks()
        stamp = dt.datetime.now(dt.timezone.utc).strftime("%d %b %Y").upper()
        self.head = fit_text(f"{KIND_LABEL.get(self.kind, 'TODAY')}  ·  {stamp}", "Anton-Regular.ttf", 50, 900,
                             fill=self.acc, stroke=3)

    # ---------- shared ----------
    def header(self, img, t, live=True):
        put(img, self.head, 540, HEAD_Y - 10 + 3 * math.sin(t * 2))
        if live:
            dot = 0.5 + 0.5 * math.sin(t * 5)
            lab = text_img("LIVE DATA", "Anton-Regular.ttf", 36, fill=WHITE, stroke=2)
            layer = Image.new("RGBA", (lab.width + 40, lab.height), (0, 0, 0, 0))
            layer.alpha_composite(lab, (40, 0))
            from PIL import ImageDraw
            ImageDraw.Draw(layer).ellipse((6, lab.height / 2 - 11, 28, lab.height / 2 + 11),
                                          fill=(255, int(40 + 90 * dot), 50, 255))
            put(img, layer, 540, HEAD_Y + 46)

    # ---------- a zoomed satellite map around the event ----------
    def map_frame(self, lon0, lat0, span):
        """Bright satellite map, `span` degrees wide, centred on lon0/lat0 -> (rgb array, to_px function)."""
        k = max(math.cos(math.radians(lat0)), 0.3)
        sw, sh = W // 2, H // 2
        xs = lon0 + (np.arange(sw) / sw - 0.5) * span / k
        ys = lat0 - (np.arange(sh) / sh - 0.5) * span * H / W
        LON, LAT = np.meshgrid(xs, np.clip(ys, -89, 89))
        img = cv2.resize(self.earth.sample(LON, LAT), (W, H), interpolation=cv2.INTER_LINEAR).astype(np.float32)
        yy, xx = np.mgrid[0:H:4, 0:W:4]
        vig = 1 - 0.5 * (((xx - W / 2) / W) ** 2 + ((yy - H / 2) / H) ** 2) * 2.4
        vig = cv2.resize(vig.astype(np.float32), (W, H))
        img = np.clip(img * 0.92 * vig[..., None] + 6, 0, 255).astype(np.uint8)

        def to_px(lon, lat):
            return (W / 2 + (np.asarray(lon) - lon0) * k / span * W, H / 2 - (np.asarray(lat) - lat0) / (span * H / W) * H)
        return img, to_px

    def _xy(self, lon, lat, lon0, lat0, Rr, cx, cy):
        x, y, cc = self.earth.project(np.radians(np.asarray(lon, float)), np.radians(np.asarray(lat, float)), lon0, lat0)
        return cx + x * Rr, cy - y * Rr, cc

    def _pulse(self, arr, x, y, t, col, base=16):
        for k in range(3):
            ph = (t * 0.9 + k / 3) % 1
            cv2.circle(arr, (int(x), int(y)), int(base + ph * 90), col, max(1, int(5 * (1 - ph))), cv2.LINE_AA)
        cv2.circle(arr, (int(x), int(y)), base // 2 + 3, WHITE, -1, cv2.LINE_AA)
        cv2.circle(arr, (int(x), int(y)), base // 2 + 3, col, 3, cv2.LINE_AA)

    def _stat(self, key):
        return (self.f.get("stats") or {}).get(key) or next(iter((self.f.get("stats") or {}).values()), ("", ""))

    # ---------- scenes ----------
    def sc_flyby(self, arr, sc, lt, d, t):
        """A big Earth with the asteroid streaking past (no headline)."""
        Rr = 560 + 25 * ease_out(lt / 2)
        self.earth.globe(arr, 540, VIS_Y + 120, Rr, self.loc[0] + lt * 10, 12, border_alpha=0.12)
        q = clamp(lt / max(d, 1.5))
        x0, y0 = 1250 - q * 1600, 260 + q * 380
        for i in range(34):
            a = 1 - i / 34
            cv2.circle(arr, (int(x0 + i * 18), int(y0 - i * 4.3)), max(1, int(14 * a)), tuple(int(c * a) for c in self.acc), -1, cv2.LINE_AA)
        cv2.circle(arr, (int(x0), int(y0)), 15, WHITE, -1, cv2.LINE_AA)
        return lambda img: None

    def sc_hook(self, arr, sc, lt, d, t):
        lon0, lat0 = self.loc
        p = ease_io(lt / 1.9)
        lon = lon0 - 160 * (1 - p) ** 1.5 + 5 * clamp((lt - 1.9) / max(1, d - 1.9))
        lat = lat0 * p + 8 * (1 - p)
        Rr = 330 + 170 * ease_out(lt / 2.1) + 6 * lt
        cx, cy = 540, VIS_Y + 50
        self.earth.globe(arr, cx, cy, Rr, lon, lat, border_alpha=0.16)
        if self.kind == "asteroid":
            q = (lt * 0.45) % 1.4
            x0, y0 = 1180 - q * 1500, 330 + q * 520
            for i in range(26):
                a = 1 - i / 26
                cv2.circle(arr, (int(x0 + i * 16), int(y0 - i * 5.5)), max(1, int(11 * a)),
                           tuple(int(c * a) for c in self.acc), -1, cv2.LINE_AA)
            cv2.circle(arr, (int(x0), int(y0)), 12, WHITE, -1, cv2.LINE_AA)
        elif lt > 1.2:
            x, y, cc = self._xy(lon0, lat0, lon, lat, Rr, cx, cy)
            if cc > 0:
                self._pulse(arr, x, y, t, self.acc)

        def text(img):
            head = (sc.get("headline") or self.s.get("headline") or KIND_LABEL.get(self.kind, "")).upper()
            for i, ln in enumerate(wrap(head, 16)[:2]):
                im = fit_text(ln, "Anton-Regular.ttf", 120, 1000, fill=WHITE if i == 0 else self.acc, stroke=7)
                put(img, im, 540, 300 + i * 130, scale=max(0.01, back((lt - 0.15 - i * 0.12) / 0.4)))
        return text

    def sc_where(self, arr, sc, lt, d, t):
        lon0, lat0 = self.loc
        if self.kind == "aurora":
            Rr, cx, cy = 640, 540, VIS_Y + 120
            lon, lat = lon0 + lt * 6, 58.0
            self.earth.globe(arr, cx, cy, Rr, lon, lat, border_alpha=0.3)
            self._oval(arr, lon, lat, Rr, cx, cy, t)
        else:
            span = 70 * (1 - ease_io(lt / max(2.0, d * 0.7))) + 16       # zooms in from far out
            if sc.get("zoom"):
                span = 14 - 4 * ease_io(lt / max(d, 1))
            clon, clat = lon0, lat0
            if self.kind == "storm" and len(self.track) > 1:
                tr = np.array(self.track)
                clon, clat = float(tr[:, 0].mean()), float(tr[:, 1].mean())
                if sc.get("zoom"):
                    clon, clat = self.track[-1]
                else:
                    span = max(span, (np.ptp(tr[:, 0]) + np.ptp(tr[:, 1])) * 1.6 + 6)
            img, to_px = self.map_frame(clon, clat, span)
            arr[:] = img
            if self.kind == "storm" and len(self.track) > 1:
                xs, ys = to_px(tr[:, 0], tr[:, 1])
                q = ease_out((lt - 0.2) / 1.8)
                n = max(2, int(len(tr) * q))
                for i in range(n - 1):
                    a, b = (int(xs[i]), int(ys[i])), (int(xs[i + 1]), int(ys[i + 1]))
                    cv2.line(arr, a, b, (20, 20, 30), 11, cv2.LINE_AA)
                    cv2.line(arr, a, b, self.acc, 6, cv2.LINE_AA)
                for i in range(0, n, 3):
                    cv2.circle(arr, (int(xs[i]), int(ys[i])), 7, WHITE, -1, cv2.LINE_AA)
                self._spiral(arr, xs[n - 1], ys[n - 1], 150, t)
            else:
                x, y = to_px(lon0, lat0)
                if self.kind == "quake":
                    for k in range(5):
                        ph = (lt * 0.6 + k / 5) % 1
                        cv2.circle(arr, (int(x), int(y)), int(20 + ph * 380), self.acc, max(1, int(8 * (1 - ph))), cv2.LINE_AA)
                if self.kind == "launch":
                    q = clamp((lt - 0.8) / 2.5)
                    pts = [(x + 380 * s_ * s_, y - 620 * s_) for s_ in np.linspace(0, q, 40)]
                    for a, b in zip(pts, pts[1:]):
                        cv2.line(arr, (int(a[0]), int(a[1])), (int(b[0]), int(b[1])), self.acc, 7, cv2.LINE_AA)
                self._pulse(arr, x, y, t, self.acc, 22)
        place = (sc.get("label") or self.f.get("place_short") or "").upper()
        near = self.f.get("nearest_land")

        def text(img):
            if place:
                put(img, fit_text(place, "Anton-Regular.ttf", 84, 980, fill=WHITE, stroke=6), 540, LABEL_Y - 60,
                    scale=max(0.01, back((lt - 0.3) / 0.4)))
            if near and self.kind == "storm":
                put(img, fit_text(f"NEAREST LAND: {near.upper()}  {self._stat('land_km')[0]}", "Anton-Regular.ttf", 52,
                                  980, fill=YELLOW, stroke=4), 540, LABEL_Y + 25, alpha=ease_out((lt - 1.0) / 0.4))
        return text

    def _spiral(self, arr, x, y, r, t, alpha=1.0):
        """A turning cloud spiral (southern-hemisphere storms turn clockwise, northern ones anticlockwise)."""
        sgn = -1 if self.loc[1] < 0 else 1
        pad = int(r * 2.2)
        x0, y0 = int(x) - pad, int(y) - pad
        size = pad * 2
        cl = np.zeros((size, size), np.float32)
        for arm in range(7):
            pts = []
            for s_ in np.linspace(0, 1, 70):
                a = sgn * (t * 1.6 + arm * 2 * math.pi / 7 + s_ * 4.6)
                rr = r * (0.18 + 1.75 * s_)
                pts.append((pad + math.cos(a) * rr, pad - math.sin(a) * rr))
            pts = np.array(pts)
            for i in range(len(pts) - 1):
                w = max(2, int(r * 0.32 * (1 - i / len(pts)) ** 0.7))
                cv2.line(cl, tuple(int(v) for v in pts[i]), tuple(int(v) for v in pts[i + 1]), 0.75, w, cv2.LINE_AA)
        cv2.circle(cl, (pad, pad), int(r * 0.55), 1.0, -1, cv2.LINE_AA)            # the dense central clouds
        cl = cv2.GaussianBlur(cl, (0, 0), max(2, r / 9))
        rng = np.random.default_rng(3)
        noise = cv2.GaussianBlur(rng.random((size // 8 + 1, size // 8 + 1)).astype(np.float32), (0, 0), 1.2)
        noise = cv2.resize(noise, (size, size))
        cl = np.clip(cl * (0.65 + 0.7 * noise), 0, 1)
        cv2.circle(cl, (pad, pad), max(3, int(r * 0.09)), 0.0, -1, cv2.LINE_AA)    # the eye
        cl = cv2.GaussianBlur(cl, (0, 0), 1.5) * alpha
        ys0, ys1 = max(0, y0), min(arr.shape[0], y0 + size)
        xs0, xs1 = max(0, x0), min(arr.shape[1], x0 + size)
        if ys1 <= ys0 or xs1 <= xs0:
            return
        m = cl[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0, None]
        reg = arr[ys0:ys1, xs0:xs1].astype(np.float32)
        arr[ys0:ys1, xs0:xs1] = (reg * (1 - m) + np.array([238, 242, 250]) * m).astype(np.uint8)

    def _oval(self, arr, lon, lat, Rr, cx, cy, t):
        kp = float(self.st.get("kp") or 5)
        edge = 66 - 2.2 * kp               # how far south the aurora reaches (magnetic latitude, rough)
        mp = (-72.7, 80.7)                 # north geomagnetic pole (approx.)
        glow = np.zeros_like(arr)
        for band, col in ((edge + 6, (60, 255, 150)), (edge + 2, (40, 210, 120)), (edge + 10, (170, 90, 255))):
            ring = []
            for b in np.linspace(0, 2 * math.pi, 180):
                c = math.radians(90 - band)
                p = math.radians(mp[1])
                la = math.asin(math.sin(p) * math.cos(c) + math.cos(p) * math.sin(c) * math.cos(b))
                lo = math.radians(mp[0]) + math.atan2(math.sin(b) * math.sin(c) * math.cos(p),
                                                      math.cos(c) - math.sin(p) * math.sin(la))
                ring.append((math.degrees(lo), math.degrees(la)))
            ring = np.array(ring)
            xs, ys, cc = self._xy(ring[:, 0], ring[:, 1], lon, lat, Rr, cx, cy)
            for i in range(len(ring) - 1):
                if cc[i] > 0 and cc[i + 1] > 0:
                    w = int(26 + 10 * math.sin(t * 2 + i * 0.2))
                    cv2.line(glow, (int(xs[i]), int(ys[i])), (int(xs[i + 1]), int(ys[i + 1])), col, w, cv2.LINE_AA)
        glow = cv2.GaussianBlur(glow, (0, 0), 14)
        arr[:] = np.clip(arr.astype(np.int16) + glow, 0, 255).astype(np.uint8)

    def sc_stat(self, arr, sc, lt, d, t):
        val, label = self._stat(sc.get("stat"))
        if self.kind == "storm":
            x, y = W / 2 + 40 * math.sin(t * 0.3), VIS_Y - 20
            self._spiral(arr, x, y, 190, t, alpha=0.55)

        def text(img):
            put(img, fit_text(label.upper(), "Anton-Regular.ttf", 72, 980, fill=self.acc, stroke=4), 540, BADGE_Y + 40,
                scale=max(0.01, back(lt / 0.35)))
            shown = _count(val, ease_out((lt - 0.25) / 1.3))
            put(img, fit_text(shown, "Anton-Regular.ttf", 190, 1000, fill=WHITE, stroke=9), 540, VIS_Y + 60,
                scale=max(0.01, back((lt - 0.2) / 0.4)) * (1 + 0.02 * math.sin(t * 6)))
            sub = sc.get("sub") or (self.f.get("subs") or {}).get(sc.get("stat"))
            if sub:
                put(img, fit_text(sub.upper(), "Anton-Regular.ttf", 64, 980, fill=YELLOW, stroke=4), 540,
                    VIS_Y + 250, alpha=ease_out((lt - 0.9) / 0.4))
        return text

    def sc_gauge(self, arr, sc, lt, d, t):
        g = self.f.get("gauge") or {}
        lo, hi, v = g.get("min", 0), g.get("max", 10), g.get("value", 0)
        ticks = g.get("ticks") or []
        cx, cy, rad = 540, VIS_Y + 180, 380
        p = ease_out((lt - 0.2) / 1.6)
        cur = lo + (v - lo) * p
        for i in range(120):
            a0 = math.pi + math.pi * i / 120
            a1 = math.pi + math.pi * (i + 1) / 120
            frac = i / 120
            col = tuple(int(c) for c in np.array((80, 220, 120)) * (1 - frac) + np.array((255, 60, 60)) * frac)
            on = lo + (hi - lo) * frac <= cur
            col = col if on else (45, 55, 80)
            cv2.ellipse(arr, (cx, cy), (rad, rad), 0, math.degrees(a0), math.degrees(a1) + 0.6, col, 46, cv2.LINE_AA)
        ang = math.pi + math.pi * clamp((cur - lo) / (hi - lo))
        nx, ny = cx + math.cos(ang) * (rad - 70), cy + math.sin(ang) * (rad - 70)
        cv2.line(arr, (cx, cy), (int(nx), int(ny)), WHITE, 12, cv2.LINE_AA)
        cv2.circle(arr, (cx, cy), 26, WHITE, -1, cv2.LINE_AA)

        def text(img):
            put(img, fit_text(g.get("label", "").upper(), "Anton-Regular.ttf", 74, 980, fill=self.acc, stroke=4), 540,
                BADGE_Y + 40, scale=max(0.01, back(lt / 0.35)))
            for tv, tl in ticks:
                a = math.pi + math.pi * clamp((tv - lo) / (hi - lo))
                put(img, text_img(str(tl), "Anton-Regular.ttf", 44, fill=WHITE, stroke=3),
                    cx + math.cos(a) * (rad + 62), cy + math.sin(a) * (rad + 62))
            put(img, fit_text(g.get("show", f"{v}"), "Anton-Regular.ttf", 150, 900, fill=WHITE, stroke=8), 540, cy + 130,
                alpha=ease_out((lt - 1.2) / 0.4), scale=max(0.01, back((lt - 1.2) / 0.4)))
        return text

    def sc_swirl(self, arr, sc, lt, d, t):
        img, to_px = self.map_frame(self.loc[0], self.loc[1], 22 - 4 * ease_out(lt / max(d, 1)))
        arr[:] = img
        r = 330 + 30 * ease_out(lt / 2) + 10 * math.sin(t)
        self._spiral(arr, 540, VIS_Y - 20, r, t)
        val, label = self._stat("wind_kmh")

        def text(img):
            put(img, fit_text(f"{val} {label}".upper(), "Anton-Regular.ttf", 80, 980, fill=WHITE, stroke=6), 540,
                LABEL_Y - 20, alpha=ease_out((lt - 0.4) / 0.4))
        return text

    def sc_orbit(self, arr, sc, lt, d, t):
        """Earth and the Moon's orbit to scale (1 px = 1,000 km at this zoom), the asteroid's line at its true distance."""
        dist = float(self.st.get("dist_km") or 300000)
        full = 420 / max(384400, dist * 1.08)
        z = ease_io(clamp(lt / 2.6))
        scale = math.exp(math.log(110 / 6371) * (1 - z) + math.log(full) * z)      # from Earth close-up to the whole orbit
        cx, cy = 540, VIS_Y + 40
        re = max(10, int(6371 * scale / 2.2))
        moon_r = 384400 * scale
        cv2.circle(arr, (cx, cy), int(moon_r), (120, 140, 190), 2, cv2.LINE_AA)
        ma = t * 0.15
        mx, my = cx + math.cos(ma) * moon_r, cy + math.sin(ma) * moon_r
        cv2.circle(arr, (int(mx), int(my)), max(4, int(1737 * scale) + 3), (210, 210, 220), -1, cv2.LINE_AA)
        self.earth.globe(arr, cx, cy, re * 2.2, self.loc[0] + t * 20, 10, border_alpha=0.0, res=1.0, glow=False)
        dy = dist * scale
        p = clamp((lt - 0.3) / max(1.5, d - 0.6))
        x = -560 + 1680 * p
        y = cy - dy
        trail = np.linspace(max(-560, x - 520), x, 30)
        for i, xx in enumerate(trail):
            a = i / len(trail)
            cv2.circle(arr, (int(cx + xx), int(y + (xx / 1000) ** 2 * 60)), max(1, int(9 * a)),
                       tuple(int(c * a) for c in self.acc), -1, cv2.LINE_AA)
        hx, hy = int(cx + x), int(y + (x / 1000) ** 2 * 60)
        cv2.circle(arr, (hx, hy), 11, WHITE, -1, cv2.LINE_AA)
        cv2.line(arr, (cx, cy), (cx, int(y)), YELLOW, 2, cv2.LINE_AA)
        val, label = self._stat("dist_km")

        def text(img):
            put(img, text_img("MOON'S ORBIT", "Anton-Regular.ttf", 40, fill=(170, 185, 225), stroke=2), cx,
                cy + moon_r + 34)
            put(img, text_img("EARTH", "Anton-Regular.ttf", 38, fill=WHITE, stroke=3), cx, cy + re * 2.2 + 34)
            put(img, text_img("MOON", "Anton-Regular.ttf", 34, fill=(210, 210, 220), stroke=2), mx, my + 34)
            put(img, fit_text(f"{val} {label}".upper(), "Anton-Regular.ttf", 70, 980, fill=YELLOW, stroke=4), 540,
                LABEL_Y - 10, scale=max(0.01, back((lt - 0.5) / 0.4)))
        return text

    def sc_size(self, arr, sc, lt, d, t):
        size = float(self.st.get("size_m") or 10)
        # (name, width m, height m, shape)
        things = [("PERSON", 0.5, 1.8, "person"), ("CAR", 4.5, 1.5, "car"), ("BUS", 12, 3.2, "car"),
                  ("HOUSE", 10, 8, "house"), ("BLUE WHALE", 30, 5, "whale"), ("JUMBO JET", 70, 19, "car"),
                  ("FOOTBALL PITCH", 105, 2, "pitch"), ("EIFFEL TOWER", 125, 330, "tower")]
        near = sorted(things, key=lambda x: abs(math.log(max(x[1], x[2]) / size)))[:2]
        span = sum(max(a[1], 0.6) for a in near) + size + 4
        tall = max([a[2] for a in near] + [size])
        sc_px = min(820 / span, 640 / tall)
        base = VIS_Y + 330
        x = 540 - span * sc_px / 2
        items = [(near[0], "thing"), ((("ASTEROID", size, size, "rock")), "rock"), (near[1], "thing")]
        labels = []
        for i, ((name, w, h, shape), _) in enumerate(items):
            g = ease_out((lt - 0.2 - i * 0.2) / 0.6)
            wpx, hpx = max(w, 0.6) * sc_px, h * sc_px * g
            cx_ = x + wpx / 2
            col = (130, 160, 220)
            if shape == "rock":
                r = max(4, int(size * sc_px / 2 * g))
                pts = [(cx_ + math.cos(a) * r * (0.85 + 0.15 * math.sin(a * 5 + 1)), base - r - math.sin(a) * r * (0.9 + 0.1 * math.cos(a * 3)))
                       for a in np.linspace(0, 2 * math.pi, 40)]
                cv2.fillPoly(arr, [np.array(pts, np.int32)], (120, 100, 90), cv2.LINE_AA)
                cv2.polylines(arr, [np.array(pts, np.int32)], True, self.acc, 5, cv2.LINE_AA)
            elif shape == "person":
                hr = hpx * 0.12
                cv2.circle(arr, (int(cx_), int(base - hpx + hr)), max(2, int(hr)), col, -1, cv2.LINE_AA)
                cv2.rectangle(arr, (int(cx_ - wpx / 2), int(base - hpx + 2 * hr)), (int(cx_ + wpx / 2), base), col, -1)
            elif shape == "house":
                cv2.rectangle(arr, (int(x), int(base - hpx * 0.6)), (int(x + wpx), base), col, -1)
                roof = np.array([(x - 6, base - hpx * 0.6), (x + wpx + 6, base - hpx * 0.6), (cx_, base - hpx)], np.int32)
                cv2.fillPoly(arr, [roof], (100, 130, 200), cv2.LINE_AA)
            elif shape == "whale":
                cv2.ellipse(arr, (int(cx_), int(base - hpx / 2)), (int(wpx / 2), max(1, int(hpx / 2))), 0, 0, 360, col, -1, cv2.LINE_AA)
            elif shape == "tower":
                tri = np.array([(x, base), (x + wpx, base), (cx_, base - hpx)], np.int32)
                cv2.fillPoly(arr, [tri], col, cv2.LINE_AA)
            else:
                cv2.rectangle(arr, (int(x), int(base - hpx)), (int(x + wpx), base), col, -1)
            labels.append((name, w if shape != "person" else h, cx_, shape))
            x += wpx + 2 * sc_px
        cv2.line(arr, (60, base), (1020, base), WHITE, 3)

        def text(img):
            put(img, fit_text("HOW BIG IS IT?", "Anton-Regular.ttf", 80, 980, fill=self.acc, stroke=4), 540, BADGE_Y + 40)
            for name, m, cx_, shape in labels:
                put(img, fit_text(name, "Anton-Regular.ttf", 46, 300, fill=YELLOW if shape == "rock" else WHITE, stroke=3),
                    cx_, base + 45)
                put(img, text_img(f"~{m:g} M", "Anton-Regular.ttf", 40, fill=YELLOW, stroke=3), cx_, base + 95)
        return text

    def sc_countdown(self, arr, sc, lt, d, t):
        when = dt.datetime.fromisoformat(str(self.st.get("when")).replace("Z", "+00:00"))
        left = max(0, (when - dt.datetime.now(dt.timezone.utc)).total_seconds() - lt)
        cx, base = 540, VIS_Y + 330
        cv2.rectangle(arr, (cx - 18, base - 430), (cx + 18, base), (230, 230, 240), -1)
        pts = np.array([(cx - 18, base - 430), (cx + 18, base - 430), (cx, base - 500)], np.int32)
        cv2.fillPoly(arr, [pts], (230, 230, 240), cv2.LINE_AA)
        cv2.rectangle(arr, (cx - 160, base), (cx + 160, base + 30), (90, 100, 130), -1)
        for i in range(10):
            a = (t * 1.5 + i / 10) % 1
            cv2.circle(arr, (int(cx - 120 + i * 26), int(base + 10 - a * 50)), int(16 * (1 - a)) + 2, (200, 200, 210),
                       -1, cv2.LINE_AA)
        h, m, s = int(left // 3600), int(left % 3600 // 60), int(left % 60)

        def text(img):
            put(img, fit_text("LIFT-OFF IN", "Anton-Regular.ttf", 70, 980, fill=self.acc, stroke=4), 540, BADGE_Y + 40)
            put(img, text_img(f"T-{h:02d}:{m:02d}:{s:02d}", "Anton-Regular.ttf", 140, fill=WHITE, stroke=8), 540,
                LABEL_Y - 40)
        return text

    def sc_outro(self, arr, sc, lt, d, t):
        return super().sc_outro(arr, sc, lt, d, t)

    # ---------- frame ----------
    def render(self, t, cover=None):
        sc = self.scene_at(t)
        lt, d = t - sc["start"], sc["dur"]
        typ = sc["type"]
        if typ in ("hook", "outro", "orbit", "where", "size", "countdown", "gauge", "swirl", "flyby"):
            arr = self.space.frame(t)
        elif typ == "swirl":
            arr = self.back.frame(t, self.total)
        else:
            arr = self.back_dark.frame(t, self.total)
        text = getattr(self, "sc_" + typ)(arr, sc, lt, d, t)
        arr = self.camera(arr, sc, lt, t)
        if lt < 0.12 and sc is not self.tl[0] and cover is None:
            a = 0.4 * (1 - lt / 0.12)
            arr = np.clip(arr.astype(np.float32) * (1 - a) + 255 * a, 0, 255).astype(np.uint8)
        if cover is None:
            self.progress(arr, t)
        img = Image.fromarray(arr).convert("RGBA")
        if typ != "hook":
            self.header(img, t, live=typ != "outro")
        if not cover:
            text(img)
        if cover:
            band = np.zeros((img.height, img.width, 4), np.uint8)
            ys = np.arange(img.height)[:, None]
            band[..., 3] = (np.clip(1 - np.abs(ys - 1470) / 330, 0, 1) ** 0.6 * 225).astype(np.uint8)
            img.alpha_composite(Image.fromarray(band))
            for i, ln in enumerate(cover):
                put(img, fit_text(ln, "Anton-Regular.ttf", 150, 1010, fill=self.acc if i else WHITE, stroke=10), 540,
                    1390 + i * 160)
        elif typ != "outro":
            self.captions(img, t)
        return img.convert("RGB")


def _count(val, p):
    """Count a shown value like "230 KM/H" or "270,406 KM" up from zero."""
    import re
    m = re.search(r"[\d,]+(\.\d+)?", val)
    if not m or p >= 1:
        return val
    num = float(m.group(0).replace(",", ""))
    dec = len(m.group(1) or "") - 1 if m.group(1) else 0
    cur = num * p
    s = f"{cur:,.{max(dec, 0)}f}" if "," in m.group(0) or num >= 1000 else f"{cur:.{max(dec, 0)}f}"
    return val[:m.start()] + s + val[m.end():]
