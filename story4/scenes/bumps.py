"""Pure-python copy of the tank ride physics in stab.py (no bpy), so the sound step can put a beep on every bump."""
import math

V, L_WB = 14.0, 5.0
X0 = {'gunner2': {11: -200.0}}          # beat -> where the tank starts (must match gunner2.py)


def h(x, y=0.0):
    z = 0.5 * math.sin(x * 0.45) + 0.35 * math.sin(x * 0.27 + 1.3) + 0.06 * math.sin(x * 1.9 + 0.4)
    off = max(0.0, abs(y) - 3.0)
    return z + min(off, 30) * 0.02 * math.sin(x * 0.11 + y * 0.3) + 0.2 * math.sin(y * 0.9 + x * 0.35) * min(off / 4, 1)


def pitch(t, x0):
    x = x0 - V * t; return math.atan2(h(x - L_WB / 2) - h(x + L_WB / 2), L_WB)


def times(scene, i, dur):
    """seconds into the beat where the hull pitch turns (top or bottom of a bump)"""
    x0 = X0.get(scene, {}).get(i, 0.0); out = []; dt = 1 / 48
    prev = pitch(dt, x0) - pitch(0, x0); t = dt
    while t < dur:
        d = pitch(t + dt, x0) - pitch(t, x0)
        if (d > 0) != (prev > 0) and (not out or t - out[-1] > 0.25): out.append(round(t, 3))
        prev = d; t += dt
    return out
