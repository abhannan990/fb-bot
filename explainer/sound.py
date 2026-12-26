"""Music and sound effects, all synthesised here (nothing borrowed, nothing to license).

music(): an upbeat, documentary-style electronic bed (four-on-the-floor kick, claps, ticking hats, pulsing bass,
plucked arpeggios, warm pad) in a minor key. Effects: whoosh (scene change), riser (before a reveal), impact (the
reveal), tick (counters), pop (shapes appearing).
"""
import numpy as np

SR = 48000


def _env(n, a, r):
    e = np.ones(n, np.float32)
    a, r = min(a, n // 2), min(r, n // 2)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def _hz(m):
    return 440.0 * 2 ** ((m - 69) / 12)


def _lp(x, k):
    """Cheap low-pass: moving average of k samples."""
    if k <= 1:
        return x
    c = np.cumsum(np.concatenate([[0.0], x]))
    out = (c[k:] - c[:-k]) / k
    return np.concatenate([out, np.full(k - 1, out[-1] if len(out) else 0)])


def music(seconds, bpm=112, seed=7, key=57):
    rnd = np.random.default_rng(seed)
    beat = 60 / bpm
    n = int(seconds * SR) + SR
    out = np.zeros(n, np.float32)
    st = np.zeros((n, 2), np.float32)
    # i - VI - III - VII in A minor, one bar each
    prog = [(0, [0, 3, 7, 10]), (-4, [0, 4, 7, 11]), (3, [0, 4, 7, 9]), (-2, [0, 4, 7, 10])]
    bars = int(seconds / (4 * beat)) + 2
    for b in range(bars):
        root, chord = prog[b % 4]
        bs = int(b * 4 * beat * SR)
        if bs >= n:
            break
        # pad (detuned saws, filtered), whole bar
        ln = min(int(4 * beat * SR), n - bs)
        t = np.arange(ln) / SR
        pad = np.zeros(ln)
        for iv in chord:
            f = _hz(key + root + iv)
            for det in (-0.12, 0.12):
                ph = 2 * np.pi * f * (1 + det / 100) * t + rnd.random() * 6
                pad += (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph))
        pad = _lp(pad, 6) * _env(ln, int(SR * 0.25), int(SR * 0.3)) * 0.018
        st[bs:bs + ln, 0] += pad
        st[bs:bs + ln, 1] += np.roll(pad, 300)
        # pulsing bass on the 8ths
        for e in range(8):
            es = bs + int(e * beat / 2 * SR)
            ln = int(beat / 2 * SR * 0.85)
            if es + ln >= n:
                break
            t = np.arange(ln) / SR
            f = _hz(key + root - 24)
            x = np.sin(2 * np.pi * f * t) + 0.3 * np.sign(np.sin(2 * np.pi * f * t))
            out[es:es + ln] += _lp(x, 20) * _env(ln, 200, ln // 2) * (0.16 if e % 2 else 0.2)
        # plucked arpeggio on the 16ths (two octaves, pattern up/down)
        pat = [0, 1, 2, 3, 2, 1, 2, 3, 0, 2, 1, 3, 2, 3, 1, 2]
        for s in range(16):
            ss = bs + int(s * beat / 4 * SR)
            ln = int(SR * 0.22)
            if ss + ln >= n:
                break
            m = key + 12 + root + chord[pat[s] % len(chord)] + (12 if s % 8 >= 6 else 0)
            t = np.arange(ln) / SR
            x = np.sin(2 * np.pi * _hz(m) * t) + 0.25 * np.sin(4 * np.pi * _hz(m) * t)
            x *= np.exp(-t * 22) * (0.05 if s % 4 else 0.065)
            pan = 0.5 + 0.35 * np.sin(s)
            st[ss:ss + ln, 0] += x * (1 - pan) * 1.4
            st[ss:ss + ln, 1] += x * pan * 1.4
    # drums
    beats = int(seconds / beat) + 2
    for k in range(beats):
        s0 = int(k * beat * SR)
        if s0 >= n:
            break
        ln = min(int(SR * 0.3), n - s0)
        t = np.arange(ln) / SR
        f = 48 + 110 * np.exp(-t * 32)
        out[s0:s0 + ln] += np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 12) * 0.42
        if k % 2 == 1:      # clap
            ln = min(int(SR * 0.16), n - s0)
            t = np.arange(ln) / SR
            nz = rnd.standard_normal(ln)
            clap = (nz - _lp(nz, 8)) * (np.exp(-t * 28) + 0.6 * np.exp(-np.abs(t - 0.012) * 300)) * 0.09
            st[s0:s0 + ln, 0] += clap
            st[s0:s0 + ln, 1] += clap
        for h in range(4):  # hats
            hs = s0 + int(h * beat / 4 * SR)
            ln = int(SR * 0.04)
            if hs + ln >= n:
                break
            nz = rnd.standard_normal(ln)
            hat = (nz - _lp(nz, 3)) * np.exp(-np.arange(ln) / SR * 120) * (0.035 if h % 2 else 0.02)
            st[hs:hs + ln, 0] += hat * 0.8
            st[hs:hs + ln, 1] += hat * 1.2
    st += out[:, None]
    st = np.tanh(st * 1.6) / 1.6
    st /= np.sqrt(np.mean(st ** 2)) + 1e-9
    return (st * 10 ** (-21 / 20)).astype(np.float32)


def whoosh(n=int(SR * 0.5)):
    rnd = np.random.default_rng(5)
    x = rnd.standard_normal(n)
    out = np.zeros(n)
    for i, k in enumerate((40, 20, 10, 5)):
        w = np.clip(1 - abs(np.linspace(0, 3, n) - i), 0, 1)
        out += _lp(x, k) * w
    out *= np.sin(np.linspace(0, np.pi, n)) ** 2
    return (out * 0.3).astype(np.float32)


def riser(sec=1.2):
    n = int(SR * sec)
    t = np.arange(n) / SR
    f = 200 * (8 ** (t / sec))
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.4 + np.random.default_rng(2).standard_normal(n) * 0.25
    return (x * (t / sec) ** 2 * 0.22).astype(np.float32)


def impact(sec=1.0):
    n = int(SR * sec)
    t = np.arange(n) / SR
    f = 40 + 120 * np.exp(-t * 18)
    boom = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.5)
    nz = np.random.default_rng(9).standard_normal(n)
    crack = (nz - _lp(nz, 4)) * np.exp(-t * 30)
    return ((boom * 0.75 + crack * 0.25) * 0.75).astype(np.float32)


def tick():
    n = int(SR * 0.03)
    t = np.arange(n) / SR
    return (np.sin(2 * np.pi * 2400 * t) * np.exp(-t * 260) * 0.12).astype(np.float32)


def pop():
    n = int(SR * 0.12)
    t = np.arange(n) / SR
    f = 500 + 900 * np.exp(-t * 40)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * 0.22).astype(np.float32)
