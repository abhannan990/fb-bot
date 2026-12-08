"""Live match tracker: the ball is always moving on our pitch, like the trackers on betting and score sites.

Every real moment from the feed (shot, corner, foul, goal...) puts the ball exactly where it happened.
Between moments the ball is passed around by the team on the ball (who that is comes from the last real
moment), so the screen never stands still. That part is an animation and the screen says so.
Field metres: 105 x 68, home attacks towards x = 105.
"""
import math
import random

FL, FW = 105.0, 68.0


def ease(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


class Tracker:
    def __init__(self, seed=7):
        self.rnd = random.Random(seed)
        self.pos = (FL / 2, FW / 2)
        self.seg = None              # (from, to, start, duration, lofted)
        self.side = 0                # team on the ball: 0 home (attacks +x), 1 away (attacks -x)
        self.strength = 0.5          # how much the team on top controls the game (0-1)
        self.top = None              # team on top over the last minutes
        self.hold = 0.0              # real moment on screen: the ball stays put until then
        self.after = None            # what happens after the hold: (side, spot)
        self.frozen = False          # half-time / full-time
        self.touches = []            # recent passes [(x, y, t, side)]
        self.attack_t = 0.0          # when the current attack started

    # ---------- inputs ----------
    def control(self, side_idx, strength):
        self.top, self.strength = side_idx, max(0.2, min(1.0, strength or 0.5))

    def freeze(self, on=True):
        self.frozen = on
        if on:
            self.seg = None
            self.pos = (FL / 2, FW / 2)

    def real(self, kind, side_idx, spot, t, end=None):
        """A real moment: the ball goes there now, stays while it is on screen, then play goes on."""
        self.frozen = False
        att = side_idx if side_idx is not None else self.side
        if spot:
            self._move(spot, t, 0.45)
        hold = 3.2
        if kind in ("goal", "own_goal", "penalty_goal"):
            self.after = (1 - att, (FL / 2, FW / 2))           # kick-off for the team that conceded
            hold = 7.0
        elif kind in ("save", "chance", "post", "penalty_miss"):
            gx = FL - 6 if att == 0 else 6                      # the keeper has it
            self.after = (1 - att, (gx, FW / 2 + self.rnd.uniform(-6, 6)))
        elif kind == "blocked":
            self.after = (1 - att if self.rnd.random() < 0.6 else att, end or spot)
        elif kind == "corner":
            cx = FL - 0.5 if att == 0 else 0.5
            self.after = (att, (cx, 0.8 if (spot or (0, 0))[1] < FW / 2 else FW - 0.8))
        elif kind in ("foul", "penalty_won"):
            self.after = (1 - att, spot)                        # the fouled team takes the free kick
        elif kind == "offside":
            self.after = (1 - att, spot)
        elif kind in ("kickoff", "second_half"):
            self.after = (att, (FL / 2, FW / 2))
            self._move((FL / 2, FW / 2), t, 0.3)
            hold = 1.0
        else:
            self.after = (att, spot) if spot else None
            hold = 1.5 if spot else 0.0
        self.hold = t + hold

    # ---------- motion ----------
    def _move(self, to, t, dur, lofted=False):
        self.seg = (self.ball(t), to, t, max(0.15, dur), lofted)

    def _fwd(self, x):
        """Distance up the pitch for the team on the ball (0 own goal line, 105 the goal they attack)."""
        return x if self.side == 0 else FL - x

    def _from_fwd(self, f):
        return f if self.side == 0 else FL - f

    def _next(self, t):
        x, y = self.pos
        on_top = self.top == self.side
        keep = 0.9 if on_top else 0.8 - 0.2 * self.strength
        if self.rnd.random() > keep:                           # lost it: the other team takes over here
            self.side = 1 - self.side
            self.attack_t = t
        f = self._fwd(x)
        push = 0.55 + (0.25 * self.strength if self.top == self.side else -0.15)
        r = self.rnd.random()
        if f > 88:                                             # we never invent shots: deep, so play it back
            df = -self.rnd.uniform(6, 18)
        elif r < push:
            df = self.rnd.uniform(5, 20)
        elif r < push + 0.25:
            df = self.rnd.uniform(-3, 4)
        else:
            df = -self.rnd.uniform(4, 15)
        nf = max(4.0, min(90.0, f + df))
        lofted = abs(df) > 17 or self.rnd.random() < 0.08
        if self.rnd.random() < 0.18:                           # switch of play
            ny = FW - y + self.rnd.uniform(-6, 6)
            lofted = True
        else:
            ny = y + self.rnd.uniform(-14, 14)
        if nf > 75:                                            # near goal: the ball goes inside, not to the flag
            ny = ny * 0.7 + FW / 2 * 0.3
        ny = max(3.0, min(FW - 3.0, ny))
        to = (self._from_fwd(nf), ny)
        d = math.dist((x, y), to)
        self.touches = (self.touches + [(x, y, t, self.side)])[-7:]
        self._move(to, t + self.rnd.uniform(0.15, 0.7), d / (17.0 if lofted else 13.0) + 0.25, lofted)

    def update(self, t):
        if self.frozen:
            return
        if t < self.hold:
            return
        if self.after:
            side, spot = self.after
            self.after = None
            self.side = side
            self.attack_t = t
            if spot:
                self._move(spot, t, 0.5)
                return
        if self.seg is None or t >= self.seg[2] + self.seg[3]:
            if self.seg is not None:
                self.pos = self.seg[1]
            self._next(t)

    def ball(self, t):
        """(x, y, height in metres) now."""
        if not self.seg:
            return self.pos
        a, b, t0, dur, lofted = self.seg
        if t < t0:
            return a
        k = ease((t - t0) / dur)
        x, y = a[0] + (b[0] - a[0]) * k, a[1] + (b[1] - a[1]) * k
        if t >= t0 + dur:
            self.pos = b
        return x, y

    def height(self, t):
        if not self.seg or not self.seg[4]:
            return 0.0
        a, b, t0, dur, _ = self.seg
        k = (t - t0) / dur
        if not 0 <= k <= 1:
            return 0.0
        return math.sin(k * math.pi) * min(6.0, math.dist(a, b) / 6)

    def phase(self, t):
        """('SAFE' | 'ATTACK' | 'DANGEROUS ATTACK', team index) for the team on the ball."""
        if self.frozen:
            return None, None
        x, _ = self.ball(t)
        f = self._fwd(x)
        if f > 75:
            return "DANGEROUS ATTACK", self.side
        if f > 52:
            return "ATTACK", self.side
        return "BALL SAFE", self.side
