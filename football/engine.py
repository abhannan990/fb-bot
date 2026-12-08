"""A 2D match animation driven by the live data: 22 players and the ball move, pass, press and run all the time,
and every real moment (shot, save, goal, corner, foul, offside, card, change) is played out where it really happened.

No free feed has the real positions of players (live tracking is sold only to clubs and broadcasters), so the play
between real moments is an animation: it follows who is on top (momentum and possession), and the screen says so.
Field coordinates: metres, x 0..105 (home attacks towards 105), y 0..68.
"""
import math
import random

FL, FW = 105.0, 68.0
GOALS = ("goal", "own_goal", "penalty_goal")
SHOTS = GOALS + ("save", "chance", "blocked", "post", "penalty_miss")


def field(side, x, y):
    """ESPN spot (0-100 towards the team's attack) -> field metres."""
    if x is None or y is None:
        return None
    x, y = float(x) / 100, float(y) / 100
    if side != "home":
        x, y = 1 - x, 1 - y
    return x * FL, y * FW


class P:
    def __init__(self, team, p, d, w, gk):
        self.team, self.p, self.gk = team, p, gk
        sign = 1 if team == 0 else -1
        bx = 3 + d * 47 if team == 0 else FL - 3 - d * 47
        by = FW / 2 + sign * w * 28
        self.home = (bx, by)
        self.x, self.y = bx, by
        self.vx = self.vy = 0.0
        self.off = False          # sent off
        self.ph = random.random() * 6.28


class Engine:
    def __init__(self, slots, seed=7):
        self.rnd = random.Random(seed)
        self.players = []
        for team, side in enumerate(("home", "away")):
            for p, d, w in slots.get(side, []):
                self.players.append(P(team, p, d, w, d < 0.1))
        self.bx, self.by, self.bz = FL / 2, FW / 2, 0.0
        self.carrier = None
        self.poss = 0
        self.flight = None        # (x0, y0, x1, y1, t0, dur, height, after)
        self.mode = "play"        # play / dead / corner / celebrate / break
        self.mode_until = 0.0
        self.hold_until = 0.0
        self.t = 0.0
        self.bias = (None, 0.0)   # (team on top, strength)
        self.goal_hint = None     # replay: (team, fx, fy, when)
        self.celebrate = None
        self.kickoff(0)

    # ---------- set pieces ----------
    def kickoff(self, team):
        for pl in self.players:
            hx, hy = pl.home
            if pl.team == 0:
                hx = min(hx * 0.9, FL / 2 - 1.5)
            else:
                hx = max(FL - (FL - hx) * 0.9, FL / 2 + 1.5)
            pl.x, pl.y = hx, hy
        self.bx, self.by, self.bz = FL / 2, FW / 2, 0.0
        self.flight = None
        self.poss = team
        fw = self._team(team)
        self.carrier = min(fw, key=lambda p: (p.x - FL / 2) ** 2 + (p.y - FW / 2) ** 2) if fw else None
        if self.carrier:
            self.carrier.x, self.carrier.y = FL / 2 - (1 if team == 0 else -1), FW / 2
        self.mode = "dead"
        self.mode_until = self.t + 1.5

    def substitute(self, team, on_player, off_name):
        for pl in self.players:
            if pl.team == team and pl.p.get("name") == off_name:
                pl.p = on_player
                return

    def sent_off(self, team, name):
        for pl in self.players:
            if pl.team == team and pl.p.get("name") == name:
                pl.off = True
                if self.carrier is pl:
                    self.carrier = None

    # ---------- helpers ----------
    def _team(self, team):
        return [p for p in self.players if p.team == team and not p.off]

    def _find(self, team, name):
        for p in self._team(team):
            if name and p.p.get("name") == name:
                return p
        return None

    def _nearest(self, team, x, y, outfield=True):
        c = [p for p in self._team(team) if not (outfield and p.gk)]
        return min(c, key=lambda p: (p.x - x) ** 2 + (p.y - y) ** 2) if c else None

    def _goal_x(self, team):
        return FL if team == 0 else 0.0

    def kick(self, x1, y1, dur, height=0.0, after=None):
        self.flight = (self.bx, self.by, x1, y1, self.t, max(0.2, dur), height, after)
        self.carrier = None

    # ---------- the real moments ----------
    def event(self, ev, team):
        """team: 0 home, 1 away (the team of the event). Plays the moment out on the pitch."""
        k = ev.get("kind")
        spot = field(ev.get("side"), ev.get("x"), ev.get("y")) if ev.get("side") else None
        if k in ("kickoff", "second_half"):
            self.kickoff(0 if k == "kickoff" else 1)
            return
        if k in ("half_time", "full_time"):
            self.mode = "break"
            self.flight = None
            return
        if team is None:
            return
        if k in SHOTS and spot:
            pl = self._find(team, ev.get("player")) or self._nearest(team, *spot)
            if pl:
                pl.x, pl.y = spot[0] - (1.2 if team == 0 else -1.2), spot[1]
            self.bx, self.by, self.bz = spot[0], spot[1], 0.0
            self.poss, self.carrier = team, None
            gx = self._goal_x(team)
            end = field(ev.get("side"), ev.get("x2"), ev.get("y2"))
            if k in GOALS:
                ty = FW / 2 + self.rnd.uniform(-3, 3)
                self.kick(gx + (1.5 if team == 0 else -1.5), ty, 0.55, 1.2, ("goal", team, pl))
            elif k == "save":
                ty = (end[1] if end else FW / 2 + self.rnd.uniform(-2, 2))
                self.kick(gx - (1 if team == 0 else -1), ty, 0.5, 0.8, ("save", 1 - team))
            elif k == "blocked":
                ex, ey = spot[0] + (3 if team == 0 else -3), spot[1] + self.rnd.uniform(-2, 2)
                self.kick(ex, ey, 0.25, 0.3, ("loose", None))
            elif k == "post":
                self.kick(gx, FW / 2 + 3.6, 0.5, 1.5, ("loose", None))
            else:                                   # off target
                ty = FW / 2 + self.rnd.choice((-1, 1)) * self.rnd.uniform(5, 9)
                self.kick(gx + (2 if team == 0 else -2), ty, 0.6, 2.0, ("goalkick", 1 - team))
            self.mode = "play"
            return
        if k == "corner":
            gx = self._goal_x(team)
            cy = 0.5 if (spot[1] if spot else self.rnd.random() * FW) < FW / 2 else FW - 0.5
            self.flight = None
            self.bx, self.by, self.bz = gx, cy, 0.0
            taker = self._nearest(team, gx, cy)
            if taker:
                taker.x, taker.y = gx + (0.8 if team == 1 else -0.8), cy
            self.carrier, self.poss = taker, team
            self.mode, self.mode_until = "corner", self.t + 2.2
            return
        if k in ("foul", "offside", "yellow", "red", "sub", "var", "penalty_won"):
            if spot:
                self.flight = None
                (self.bx, self.by), self.bz = spot, 0.0
            # the free kick goes to the other team (a foul by `team`, or `team` caught offside)
            if k in ("foul", "offside"):
                self.poss = 1 - team
            self.carrier = None
            self.mode, self.mode_until = "dead", self.t + (1.6 if k in ("foul", "offside") else 2.5)
            if k == "red":
                self.sent_off(team, ev.get("player"))

    def hint(self, team, spot, eta):
        """Replay: the next real moment is known, so the play builds towards it."""
        self.goal_hint = (team, spot, self.t + eta) if spot else None

    # ---------- every frame ----------
    def step(self, dt, t):
        self.t = t
        if self.mode == "break":
            self._move_all(lambda p: p.home, 2.0, dt)
            return
        if self.mode == "celebrate":
            team, sx, sy = self.celebrate
            for p in self.players:
                if p.off:
                    continue
                tgt = (sx + math.cos(p.ph) * 3, sy + math.sin(p.ph) * 3) if p.team == team else (p.home[0] * 0.5 + FL / 4, p.home[1])
                self._run(p, tgt, 7 if p.team == team else 2, dt)
            if t > self.mode_until:
                self.kickoff(1 - team)
            return
        self._ball(dt)
        if self.mode in ("dead", "corner") and t > self.mode_until:
            if self.mode == "corner":
                self._cross()
            else:
                self.mode = "play"
                if self.carrier is None:
                    taker = self._nearest(self.poss, self.bx, self.by, outfield=False)
                    if taker:
                        taker.x, taker.y = self.bx - (0.8 if self.poss == 0 else -0.8), self.by
                        self.carrier = taker
                self.hold_until = t + 0.6
        self._decide(t)
        self._shape(dt)

    def _ball(self, dt):
        if self.flight:
            x0, y0, x1, y1, t0, dur, hgt, after = self.flight
            f = min(1.0, (self.t - t0) / dur)
            e = 1 - (1 - f) ** 2
            self.bx, self.by = x0 + (x1 - x0) * e, y0 + (y1 - y0) * e
            self.bz = hgt * 4 * f * (1 - f)
            if f >= 1.0:
                self.flight = None
                self.bz = 0.0
                self._land(after)
        elif self.carrier:
            c = self.carrier
            d = 1 if c.team == 0 else -1
            self.bx += (c.x + 0.7 * d - self.bx) * 0.5
            self.by += (c.y + 0.3 - self.by) * 0.5
            self.bz = 0.0

    def _land(self, after):
        kind, team = (after or (None, None))[:2]
        if kind == "goal":
            scorer = after[2]
            gx = self._goal_x(team)
            cx = gx - (12 if team == 0 else -12)
            cy = scorer.y if scorer else FW / 2
            self.celebrate = (team, cx, min(max(cy, 6), FW - 6))
            self.mode, self.mode_until = "celebrate", self.t + 5.2
            self.carrier = None
            return
        if kind == "save":
            gk = next((p for p in self._team(team) if p.gk), None)
            self.poss = team
            if gk:
                gk.x, gk.y = self.bx, self.by
                self.carrier = gk
            self.hold_until = self.t + 1.4
            return
        if kind == "goalkick":
            gk = next((p for p in self._team(team) if p.gk), None)
            self.poss = team
            self.bx = 5.5 if team == 0 else FL - 5.5
            self.by = FW / 2 + self.rnd.uniform(-6, 6)
            if gk:
                gk.x, gk.y = self.bx, self.by
                self.carrier = gk
            self.mode, self.mode_until = "dead", self.t + 1.8
            return
        if kind == "pass":
            rec = after[2]
            # sometimes the other team steps in
            if self.rnd.random() < self._turnover_chance():
                opp = self._nearest(1 - self.poss, self.bx, self.by)
                if opp:
                    self.poss, rec = 1 - self.poss, opp
            if rec:
                rec.x, rec.y = rec.x + (self.bx - rec.x) * 0.7, rec.y + (self.by - rec.y) * 0.7
                self.carrier = rec
                self.hold_until = self.t + self.rnd.uniform(0.6, 1.8)
            return
        # loose ball: nearest player of either team picks it up
        both = [p for p in self.players if not p.off and not p.gk]
        if both:
            pl = min(both, key=lambda p: (p.x - self.bx) ** 2 + (p.y - self.by) ** 2)
            self.poss, self.carrier = pl.team, pl
            self.hold_until = self.t + 0.8

    def _turnover_chance(self):
        team, s = self.bias
        base = 0.16
        if team is None:
            return base
        return base - 0.08 * s if team == self.poss else base + 0.12 * s

    def _cross(self):
        team = self.poss
        gx = self._goal_x(team)
        tx = gx - (8 if team == 0 else -8) + self.rnd.uniform(-2, 3) * (1 if team == 0 else -1)
        ty = FW / 2 + self.rnd.uniform(-7, 7)
        self.mode = "play"
        self.kick(tx, ty, 1.1, 4.5, ("loose", None))

    def _decide(self, t):
        """The player on the ball carries it, then passes (mostly forwards, more when his team is on top)."""
        if self.flight or self.mode != "play":
            return
        c = self.carrier
        if c is None:
            pl = self._nearest(self.poss, self.bx, self.by, outfield=False)
            if pl and (pl.x - self.bx) ** 2 + (pl.y - self.by) ** 2 < 2.0:
                self.carrier = pl
                self.hold_until = t + 0.7
            return
        if t < self.hold_until:
            return
        d = 1 if c.team == 0 else -1
        mates = [p for p in self._team(c.team) if p is not c]
        if not mates:
            return
        hint = self.goal_hint if self.goal_hint and self.goal_hint[0] == c.team else None
        top, s = self.bias
        fwd = 0.5 + (0.6 * s if top == c.team else -0.3 * s)

        def score(p):
            dx = (p.x - c.x) * d
            dist = math.hypot(p.x - c.x, p.y - c.y)
            v = -abs(dist - 18) * 0.12 + dx * 0.06 * fwd + self.rnd.random() * 1.2
            if p.gk:
                v -= 2.5
            if hint:
                v -= math.hypot(p.x - hint[1][0], p.y - hint[1][1]) * 0.08
            return v
        rec = max(mates, key=score)
        lead = 2.0 * d
        tx, ty = rec.x + lead, rec.y
        dist = math.hypot(tx - c.x, ty - c.y)
        self.kick(tx, ty, 0.25 + dist / 20.0, 2.5 if dist > 28 else 0.0, ("pass", c.team, rec))

    def _shape(self, dt):
        """Each team keeps its shape around the ball: the side in possession pushes up, the other presses."""
        top, s = self.bias
        tx = self.goal_hint[1][0] if self.goal_hint else None
        for team in (0, 1):
            d = 1 if team == 0 else -1
            att = team == self.poss
            shift_x = (self.bx - FL / 2) * 0.55 + d * (9 if att else -5)
            if top == team:
                shift_x += d * 5 * s
            mates = self._team(team)
            chasers = []
            if not att:
                chasers = sorted([p for p in mates if not p.gk],
                                 key=lambda p: (p.x - self.bx) ** 2 + (p.y - self.by) ** 2)[:2]
            for p in mates:
                if p is self.carrier:
                    gx = self._goal_x(team)
                    goal_dir = (gx - p.x) / max(1.0, abs(gx - p.x))
                    tgt = (p.x + goal_dir * 4, p.y + (FW / 2 - p.y) * 0.05)
                    if tx is not None and self.goal_hint[0] == team:
                        tgt = (p.x + (tx - p.x) * 0.15, p.y + (self.goal_hint[1][1] - p.y) * 0.15)
                    self._run(p, tgt, 5.5, dt)
                    continue
                if p in chasers:
                    k = 0.9 if p is chasers[0] else 0.5
                    tgt = (p.x + (self.bx - p.x) * k, p.y + (self.by - p.y) * k)
                    self._run(p, tgt, 7.5 if p is chasers[0] else 5.5, dt)
                    continue
                hx, hy = p.home
                if p.gk:
                    tgt = (hx + (self.bx - hx) * 0.06, FW / 2 + (self.by - FW / 2) * 0.15)
                else:
                    tgt = (hx + shift_x, hy + (self.by - FW / 2) * 0.32)
                    tgt = (tgt[0] + 1.6 * math.sin(self.t * 0.7 + p.ph), tgt[1] + 1.4 * math.cos(self.t * 0.5 + p.ph))
                self._run(p, (min(max(tgt[0], 1), FL - 1), min(max(tgt[1], 1), FW - 1)), 4.5, dt)

    def _move_all(self, fn, speed, dt):
        for p in self.players:
            self._run(p, fn(p), speed, dt)

    def _run(self, p, tgt, vmax, dt):
        dx, dy = tgt[0] - p.x, tgt[1] - p.y
        dist = math.hypot(dx, dy)
        want = min(vmax, dist * 1.6)
        vx, vy = (dx / dist * want, dy / dist * want) if dist > 1e-3 else (0.0, 0.0)
        k = min(1.0, dt * 3.0)
        p.vx += (vx - p.vx) * k
        p.vy += (vy - p.vy) * k
        p.x += p.vx * dt
        p.y += p.vy * dt
