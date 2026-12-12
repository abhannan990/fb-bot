"""The 3D replay's moves, worked out from one real event (pure Python: used by the Blender render and the overlay).

Coordinates are metres on a 105 x 68 pitch centred at 0: the scoring team always attacks towards +x (goal line
x = 52.5), so the TV camera can stay on the same side. The real facts (where the shot was taken, who scored, who
assisted, which corner, header or penalty) come from the live data feed; the run-up between them is animated."""
import math

FPS = 25
GOAL_X = 52.5


def sm(a, b, t):
    if b <= a:
        return 1.0 if t >= b else 0.0
    x = min(max((t - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def cr(ws, t):
    """Catmull-Rom through waypoints [(t, x, y), ...]."""
    if t <= ws[0][0]:
        return ws[0][1:]
    if t >= ws[-1][0]:
        return ws[-1][1:]
    i = 0
    for i in range(len(ws) - 1):
        if ws[i][0] <= t <= ws[i + 1][0]:
            break
    p0, p1, p2, p3 = ws[max(i - 1, 0)], ws[i], ws[i + 1], ws[min(i + 2, len(ws) - 1)]
    u = (t - p1[0]) / max(1e-6, p2[0] - p1[0])
    out = []
    for k in range(1, len(p1)):
        a, b, c, d = p0[k], p1[k], p2[k], p3[k]
        m1, m2 = (c - a) / 2, (d - b) / 2
        out.append((2 * u ** 3 - 3 * u ** 2 + 1) * b + (u ** 3 - 2 * u ** 2 + u) * m1 + (-2 * u ** 3 + 3 * u ** 2) * c
                   + (u ** 3 - u ** 2) * m2)
    return tuple(out)


def clamp(v, a, b):
    return max(a, min(b, v))


def espn_to_m(x, y):
    """ESPN spot (0-100 towards the team's attack) -> metres, attacking +x."""
    return float(x) / 100 * 105 - 52.5, 34 - float(y) / 100 * 68


def target_from_text(text, header=False):
    """'... to the bottom left corner' -> (y, z) in the goal mouth (shooter's left = +y)."""
    t = (text or "").lower()
    z = 1.05
    if "top" in t or "high" in t or "roof" in t:
        z = 2.0
    elif "bottom" in t or "low" in t:
        z = 0.3
    elif header:
        z = 1.4
    y = 0.0
    if "left" in t:
        y = 2.9
    elif "right" in t:
        y = -2.9
    elif "centre" in t or "center" in t or "middle" in t:
        y = 0.7
    else:
        y = 2.4
    return y, z


class Plan:
    """spec -> where everybody and the ball are at time t, and where the camera looks."""

    def __init__(self, spec):
        self.spec = spec
        kind = spec.get("kind", "goal")
        self.pen = kind == "penalty_goal"
        self.header = bool(spec.get("header")) and not self.pen
        sx, sy = spec.get("shot") or (36.0, -6.0)
        sx = clamp(sx, 20.0, 50.5)
        sy = clamp(sy, -26.0, 26.0)
        if self.pen:
            sx, sy = GOAL_X - 11, 0.0
        self.S = (sx, sy)
        ty, tz = spec.get("target") or (2.4, 1.0)
        self.T = (GOAL_X, clamp(ty, -3.2, 3.2), clamp(tz, 0.2, 2.15))
        self.has_assist = bool(spec.get("assist_no")) and not self.pen
        self.wing = 1.0 if sy > 0 else -1.0
        self._times()
        self._people()

    # ---------- timing ----------
    def _times(self):
        S, T = self.S, self.T
        dist = math.hypot(T[0] - S[0], T[1] - S[1])
        self.flight = clamp(dist / 24.0, 0.42, 1.15)
        if self.pen:
            self.t_pass = self.t_recv = 0.0
            self.t_shot = 3.0
        elif self.header:
            self.t_pass = 2.0
            self.t_recv = self.t_pass + 1.15
            self.t_shot = self.t_recv
        else:
            w = self.wing
            R = (S[0] - 7.5, clamp(S[1] + w * 5.5, -31, 31)) if abs(S[1]) > 4 else (S[0] - 8.5, S[1] - 3.0)
            self.R = R
            if self.has_assist:
                self.t_pass = 2.0
                self.P = (R[0] - 13.0, clamp(R[1] - w * 7.0, -31, 31))
                self.t_recv = self.t_pass + clamp(math.hypot(R[0] - self.P[0], R[1] - self.P[1]) / 17.0, 0.6, 1.4)
            else:
                self.t_pass = self.t_recv = 0.8
            dr = clamp(math.hypot(S[0] - R[0], S[1] - R[1]) / 5.5, 1.3, 2.8)
            self.t_shot = self.t_recv + dr
        self.t_goal = self.t_shot + self.flight
        self.dur = self.t_goal + 2.9
        self.nframes = int(self.dur * FPS)

    # ---------- people ----------
    def _people(self):
        sp = self.spec
        S = self.S
        self.people = []      # dicts: id, team A/D/R, no, kit, look, base (x, y) or path
        att, dfn = sp["att"], sp["def"]
        scorer, assist = str(sp.get("scorer_no") or ""), str(sp.get("assist_no") or "")
        for i, p in enumerate(att["players"]):
            if p.get("gk"):
                base = (-41.0, 0.0)
            else:
                base = (-52.5 + 105 * (0.30 + 0.58 * p["d"]), p["w"] * 27)
            self.people.append({"id": f"A{i}", "team": "A", "no": str(p.get("no") or ""), "gk": bool(p.get("gk")),
                                "base": base, "name": p.get("short", ""), "look": i})
        for i, p in enumerate(dfn["players"]):
            if p.get("gk"):
                base = (GOAL_X - 1.6, 0.0)
            else:
                base = (GOAL_X - 105 * (0.05 + 0.40 * p["d"]), -p["w"] * 27)
            self.people.append({"id": f"D{i}", "team": "D", "no": str(p.get("no") or ""), "gk": bool(p.get("gk")),
                                "base": base, "name": p.get("short", ""), "look": 11 + i})
        self.people.append({"id": "R", "team": "R", "no": "", "gk": False, "base": (S[0] - 22, S[1] * 0.3 + 6), "look": 30})
        A = [p for p in self.people if p["team"] == "A"]
        D = [p for p in self.people if p["team"] == "D"]
        self.scorer = next((p for p in A if p["no"] == scorer and scorer), None) or \
            max((p for p in A if not p["gk"]), key=lambda p: p["base"][0])
        self.assister = None
        if self.has_assist or self.header:
            self.assister = next((p for p in A if p["no"] == assist and assist and p is not self.scorer), None) or \
                sorted((p for p in A if not p["gk"] and p is not self.scorer), key=lambda p: -p["base"][0])[0]
        self.keeper = next((p for p in D if p["gk"]), None)
        # outfield shapes slide over towards the ball side and squeeze into the box
        for p in self.people:
            if p["gk"] or p["team"] == "R":
                continue
            x, y = p["base"]
            y += 0.28 * (S[1] - y)
            if p["team"] == "D":
                x = max(x, GOAL_X - 30) if x > 0 else x
            p["base"] = (x, clamp(y, -31, 31))
        # the two defenders nearest the shot chase the scorer
        outD = [p for p in D if not p["gk"]]
        outD.sort(key=lambda p: math.hypot(p["base"][0] - S[0], p["base"][1] - S[1]))
        self.chasers = outD[:2]
        self._paths()

    def _paths(self):
        S, w, sc = self.S, self.wing, self.scorer
        self.path = {}
        corner = (GOAL_X - 5.0, clamp(-30.0 * (w if abs(S[1]) > 3 else -1), -30, 30))
        tc = self.t_goal
        if self.pen:
            self.path[sc["id"]] = [(0, S[0] - 4.5, -3.0), (1.6, S[0] - 4.2, -2.6), (2.95, S[0] - 0.3, -0.25),
                                   (3.4, S[0] + 0.8, 0.0), (tc + 0.6, S[0] + 4, -6), (self.dur, corner[0], corner[1])]
            # everyone else waits outside the box
            k = 0
            for p in self.people:
                if p is sc or p["gk"] or p["team"] == "R":
                    continue
                ang = math.radians(-70 + 140 * ((k * 37) % 21) / 20.0)
                r = 19.5 + (k % 3) * 1.7
                x, y = GOAL_X - 11 - r * math.cos(ang) * 0.5, r * math.sin(ang)
                if x > GOAL_X - 17:
                    x = GOAL_X - 17.5 - (k % 3)
                p["base"] = (x, clamp(y, -30, 30))
                k += 1
        elif self.header:
            side = w if abs(S[1]) > 1 else 1.0
            C = (GOAL_X - 13.0, side * 29.0)
            self.C = C
            a = self.assister
            self.path[a["id"]] = [(0, C[0] - 9, side * 26), (self.t_pass - 0.1, C[0] - 0.6, C[1]), (self.t_pass + 0.5, C[0] + 1.5, C[1] - side * 0.5),
                                  (self.dur, C[0] + 5, C[1] - side * 6)]
            self.path[sc["id"]] = [(0, S[0] - 9, S[1] - side * 6), (self.t_pass, S[0] - 5, S[1] - side * 3), (self.t_recv, S[0], S[1]),
                                   (self.t_recv + 0.6, S[0] + 2.2, S[1] + side * 0.6), (self.dur, corner[0], corner[1])]
        else:
            R = self.R
            mid = ((R[0] + S[0]) / 2 + 0.6, (R[1] + S[1]) / 2 + (w * 1.4 if abs(S[1]) > 4 else -1.0))
            self.path[sc["id"]] = [(0, R[0] - 4.0, R[1] + w * 1.2), (self.t_recv, R[0], R[1]), ((self.t_recv + self.t_shot) / 2, mid[0], mid[1]),
                                   (self.t_shot, S[0], S[1]), (self.t_shot + 0.5, S[0] + 1.6, S[1] - w * 0.6), (tc + 0.6, S[0] + 4.5, (S[1] + corner[1]) / 2),
                                   (self.dur, corner[0], corner[1])]
            if self.assister:
                P = self.P
                self.path[self.assister["id"]] = [(0, P[0] - 4.5, P[1] - w * 1.0), (self.t_pass, P[0], P[1]), (self.t_pass + 1.0, P[0] + 4.5, P[1] + w * 1.5),
                                                  (self.dur, P[0] + 16, (P[1] + corner[1]) / 2)]
        # chasers follow the scorer a step behind
        for k, d in enumerate(self.chasers):
            pts = []
            for j in range(0, int(self.dur * 4) + 1):
                t = j / 4.0
                lag = max(0.0, t - 0.55 - 0.2 * k)
                sx_, sy_ = self.pos_raw(sc, lag)
                bx, by = d["base"]
                f = sm(0.0, 2.2, t) * (0.85 if k == 0 else 0.6)
                pts.append((t, bx + (sx_ + 1.4 - bx) * f, by + (sy_ - w * (1.2 + k) - by) * f))
            if self.pen:
                pts = [(0, d["base"][0], d["base"][1]), (self.t_shot + 0.2, d["base"][0] + 1.5, d["base"][1] * 0.8), (self.dur, d["base"][0] + 3, d["base"][1] * 0.8)]
            self.path[d["id"]] = pts
        if self.keeper:
            gx = GOAL_X - (0.4 if self.pen else 1.4)
            ty = self.T[1]
            self.dive_side = 1.0 if ty >= 0 else -1.0
            gk = [(0, gx, S[1] * 0.12), (self.t_shot, gx, S[1] * 0.18 + (0 if not self.pen else -self.dive_side * 0.1)),
                  (self.t_shot + 0.15, gx, S[1] * 0.18)]
            if self.pen:      # he guesses the other way
                gk += [(self.t_shot + 0.55, gx, -self.dive_side * 1.9), (self.dur, gx, -self.dive_side * 2.0)]
                self.dive_side = -self.dive_side
            else:
                gk += [(self.t_goal, gx + 0.3, ty - self.dive_side * (0.7 if self.T[2] < 1.6 else 0.4)),
                       (self.t_goal + 0.5, gx + 0.4, ty - self.dive_side * 0.5), (self.dur, gx + 0.2, ty * 0.6)]
            self.path[self.keeper["id"]] = gk
        self._phase_tables()

    # ---------- positions ----------
    def pos_raw(self, p, t):
        if p["id"] in self.path:
            return cr(self.path[p["id"]], t)
        seed = p["look"] * 1.37
        j = 0.45 * math.sin(t * 0.9 + seed) + 0.25 * math.sin(t * 1.7 + seed * 2)
        x0, y0 = p["base"]
        if self.pen:
            return (x0 + 0.15 * math.sin(t * 0.7 + seed), y0 + 0.15 * math.cos(t * 0.6 + seed))
        if p["team"] == "A":
            dx = 6.5 * sm(0, self.t_shot + 0.5, t) + j
            dx += 2.5 * sm(self.t_goal, self.dur, t)
        elif p["team"] == "D":
            dx = 3.0 * sm(0, self.t_shot, t) + j
        else:
            dx = 6 * sm(0, self.dur, t)
        dy = 0.25 * (self.S[1] - y0) * sm(0, self.t_shot, t) + 0.5 * math.cos(t * 0.8 + seed)
        return (x0 + dx, clamp(y0 + dy, -33, 33))

    def _phase_tables(self):
        self.ph = {}
        step = 0.04
        n = int(self.dur / step) + 3
        for p in self.people:
            acc, prev, tab = 0.0, self.pos_raw(p, 0), [0.0]
            for k in range(1, n):
                q = self.pos_raw(p, k * step)
                acc += math.hypot(q[0] - prev[0], q[1] - prev[1])
                prev = q
                tab.append(acc)
            self.ph[p["id"]] = tab

    def pose(self, p, t):
        """-> dict x, y, face (deg), run 0..1.2, phase, roll, pitch, z for one person at time t."""
        x, y = self.pos_raw(p, t)
        q = self.pos_raw(p, min(t + 0.08, self.dur + 1))
        r = self.pos_raw(p, max(t - 0.08, 0))
        vx, vy = (q[0] - r[0]) / 0.16, (q[1] - r[1]) / 0.16
        spd = math.hypot(vx, vy)
        bx, by, _ = self.ball(t)
        face = math.degrees(math.atan2(vy, vx)) if spd > 1.0 else math.degrees(math.atan2(by - y, bx - x))
        if p["gk"]:
            face = math.degrees(math.atan2(by - y, bx - x))
        tab = self.ph[p["id"]]
        dist = tab[min(int(t / 0.04), len(tab) - 1)]
        out = {"x": x, "y": y, "face": face, "run": clamp(spd / 6.5, 0.12, 1.15),
               "phase": dist * math.pi / 1.15 + p["look"], "roll": 0.0, "pitch": 0.0, "z": 0.0}
        if p is self.scorer and self.t_shot - 0.25 < t < self.t_shot + 0.35 and not self.header:
            out["phase"] = 1.6 + 2.6 * sm(self.t_shot - 0.25, self.t_shot + 0.2, t)
            out["run"] = 1.2
        if p is self.scorer and self.header:
            out["z"] = 0.45 * math.sin(math.pi * sm(self.t_recv - 0.3, self.t_recv + 0.25, t)) if self.t_recv - 0.3 < t < self.t_recv + 0.3 else 0.0
        if p is self.keeper:
            a = self.t_shot + (0.05 if self.pen else self.flight * 0.25)
            b = a + 0.4
            dv = sm(a, b, t) * (1 - sm(self.dur - 1.0, self.dur, t))
            out["roll"] = -78 * dv * self.dive_side
            out["z"] = 0.55 * math.sin(math.pi * sm(a, b + 0.15, t)) * (1 - sm(b + 0.15, b + 0.8, t)) + 0.15 * dv
        return out

    # ---------- ball ----------
    def _carry(self, p, t, base_k=0.45):
        x, y = self.pos_raw(p, t)
        q = self.pos_raw(p, t + 0.05)
        dx, dy = q[0] - x, q[1] - y
        n = math.hypot(dx, dy)
        dx, dy = (dx / n, dy / n) if n > 1e-4 else (1.0, 0.0)
        k = base_k + 0.4 * abs(math.sin(math.pi * t * 1.45))
        if self.t_shot - 0.3 < t < self.t_shot:
            k = 0.55
        return (x + dx * k, y + dy * k, 0.11)

    def ball(self, t):
        S, T = self.S, self.T
        if t >= self.t_goal:
            f = min((t - self.t_goal) / 0.6, 1.0)
            z = 0.11 + (T[2] - 0.11) * (1 - f) ** 2 + 0.3 * abs(math.sin(math.pi * 2 * f)) * (1 - f)
            return (T[0] + 1.3 * f, T[1] - 0.25 * f, z)
        if t >= self.t_shot:
            f = (t - self.t_shot) / self.flight
            a = (S[0] + 0.5, S[1], 1.9) if self.header else (self.pen and (S[0], S[1], 0.11)) or self._carry(self.scorer, self.t_shot - 1e-3)
            lift = 0.25 if T[2] < 0.7 else min(1.3, self.flight * 1.4)
            bend = 0.0 if self.pen or self.header else 1.4 * (1 if T[1] > a[1] else -1)
            return (a[0] + (T[0] - a[0]) * f, a[1] + (T[1] - a[1]) * f + bend * math.sin(math.pi * f),
                    a[2] + (T[2] - a[2]) * f + lift * math.sin(math.pi * f))
        if self.pen:
            return (S[0], S[1], 0.11)
        if self.header:
            if t < self.t_pass:
                return self._carry(self.assister, t)
            a = self._carry(self.assister, self.t_pass - 1e-3)
            f = (t - self.t_pass) / (self.t_recv - self.t_pass)
            e = (S[0] + 0.5, S[1], 1.9)
            return (a[0] + (e[0] - a[0]) * f, a[1] + (e[1] - a[1]) * f, a[2] + (e[2] - a[2]) * f + 4.5 * math.sin(math.pi * f))
        if t < self.t_pass and self.assister:
            return self._carry(self.assister, t)
        if t < self.t_recv and self.assister:
            a = self._carry(self.assister, self.t_pass - 1e-3)
            R = self.R
            u = (t - self.t_pass) / (self.t_recv - self.t_pass)
            u = 1 - (1 - u) ** 1.6
            return (a[0] + (R[0] + 0.6 - a[0]) * u, a[1] + (R[1] - a[1]) * u, 0.11)
        return self._carry(self.scorer, t)

    # ---------- camera ----------
    def camera(self, t):
        """-> (position, look-at, lens mm)."""
        if self.pen:
            push = sm(0, self.t_shot, t)
            pos = (self.S[0] - 12 + 3 * push, -2.0, 3.0)
            at = (GOAL_X, 0.0, 1.2)
            lens = 34 + 8 * push - 6 * sm(self.t_goal + 0.4, self.dur, t)
            return pos, at, lens
        xs, ys = [], []
        for k in range(6):
            b = self.ball(max(t - k * 0.08, 0))
            xs.append(b[0])
            ys.append(b[1])
        bx, by = sum(xs) / 6, sum(ys) / 6
        if t > self.t_shot:
            g = sm(self.t_shot, self.t_goal + 0.3, t)
            bx, by = bx * (1 - g) + (GOAL_X - 6.5) * g, by * (1 - g) + (self.T[1] - 4) * g
        if t > self.t_goal + 0.6:
            g = sm(self.t_goal + 0.6, self.dur - 0.3, t)
            s = self.pos_raw(self.scorer, t)
            bx, by = bx * (1 - g) + s[0] * g, by * (1 - g) + s[1] * g
        a, s_, g_ = self.t_recv, self.t_shot, self.t_goal
        lens = 42 + 14 * sm(a - 0.9, a + 1.1, t) - 12 * sm(s_ - 0.5, s_ + 0.4, t) + 14 * sm(g_ + 0.3, self.dur, t)
        camx = clamp(self.S[0] - 5, 8, 34)
        return (camx, -53.0, 12.5), (bx, by * 0.85 - 1.5, 0.6), lens
