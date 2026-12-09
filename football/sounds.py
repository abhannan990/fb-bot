"""Referee whistle, made here (no borrowed audio): a pea whistle is a bright tone with a fast rattle."""
import numpy as np

SR = 48000


def whistle(length=0.45, level=5200.0, seed=1):
    rnd = np.random.default_rng(seed)
    n = int(SR * length)
    t = np.arange(n) / SR
    f = 2950 + 60 * np.sin(2 * np.pi * 5 * t)
    phase = 2 * np.cumsum(np.pi * f / SR)
    rattle = 0.65 + 0.35 * np.sign(np.sin(2 * np.pi * 42 * t + rnd.random()))
    tone = (np.sin(phase) + 0.25 * np.sin(2 * phase)) * rattle
    env = np.minimum(1, t / 0.02) * np.minimum(1, (length - t) / 0.06)
    x = tone * env * level
    return np.stack([x, x * 0.92], axis=1).astype(np.float32)


def blows(kind):
    """foul/offside: one short; half-time: two; full-time: three, the last one long; kick-off: one long."""
    if kind in ("foul", "offside", "penalty_won"):
        return [whistle(0.38)]
    if kind in ("kickoff", "second_half"):
        return [whistle(0.9, seed=2)]
    if kind == "half_time":
        return [_seq([0.45, 0.9])]
    if kind == "full_time":
        return [_seq([0.45, 0.45, 1.3])]
    return []


def _seq(lengths, gap=0.22):
    parts = []
    for i, ln in enumerate(lengths):
        parts.append(whistle(ln, seed=i + 3))
        parts.append(np.zeros((int(SR * gap), 2), np.float32))
    return np.concatenate(parts[:-1])
