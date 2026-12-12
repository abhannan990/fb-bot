"""Music that follows the story (synthesised here: nothing borrowed, nothing to license).

Each beat names a section in "mus"; the score changes with it instead of one flat loop under the whole reel:
  drive    tense 104 bpm ostinato: pulsing low strings-bass on 8ths, war toms, ticking hats
  tension  drop: low drone + heartbeat kick + high thin tremolo (room for the danger line)
  silence  nothing at all (the beat of silence before the shot)
  build    drive pattern climbing, toms doubling, a riser into the next section
  reveal   lighter: soft pulse + plucked arpeggio in a brighter key (the answer)
  hit      sub drop + big low hit at "hit", then a ringing low chord that decays
  resolve  wide warm chord pad + slow pluck, fading out (the payoff)
Sections crossfade over 0.12 s; "hit" (seconds into a beat) adds an impact; "cut_music_at" (<0) silences the end of a beat.
"""
import numpy as np

SR = 48000
RNG = np.random.default_rng(21)
KEY = 38            # D: low and dark


def _hz(m): return 440.0 * 2 ** ((m - 69) / 12)


def _t(n): return np.arange(n) / SR


def _lp(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4)
    return np.fft.irfft(X, len(x)).astype(np.float32)


def _saw(f, t, det=0.0): ph = f * (1 + det) * t; return 2 * (ph % 1) - 1


def _note(n, f, decay, kind='saw'):
    t = _t(n)
    if kind == 'saw': x = (_saw(f, t, -0.003) + _saw(f, t, 0.003)) / 2
    elif kind == 'sine': x = np.sin(2 * np.pi * f * t)
    else: x = np.sin(2 * np.pi * f * t) + 0.3 * np.sin(4 * np.pi * f * t)
    a = min(n, int(0.004 * SR)); env = np.exp(-t / decay); env[:a] *= np.linspace(0, 1, a)
    return (x * env).astype(np.float32)


def _tom(n, f0=90):
    t = _t(n); f = f0 + 60 * np.exp(-t * 25)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7) + 0.25 * RNG.standard_normal(n) * np.exp(-t * 40)).astype(np.float32)


def _kick(n):
    t = _t(n); f = 45 + 120 * np.exp(-t * 35)
    return (np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 9)).astype(np.float32)


def _hat(n):
    t = _t(n); x = RNG.standard_normal(n); x = x - np.convolve(x, np.ones(3) / 3, 'same')
    return (x * np.exp(-t * 90)).astype(np.float32)


def _drive(n, t0, bpm=104, build=0.0):
    """t0 = absolute time (keeps the grid continuous across beats)"""
    out = np.zeros(n, np.float32); beat = 60 / bpm; e8 = beat / 2
    prog = [0, 0, -2, 1]                                    # i i bVII bII : dark, military
    k = int(np.ceil(t0 / (e8 / 2)))
    while True:
        at = k * e8 / 2 - t0; i = int(at * SR)
        if i >= n: break
        bar = int(k / 16); root = KEY + prog[bar % 4]; s16 = k % 16
        if s16 % 2 == 0:                                    # pulsing bass on 8ths, accent on beats
            ln = int(e8 * SR * 0.9); x = _note(ln, _hz(root), 0.18) * (0.55 if s16 % 4 else 0.75)
            out[max(0, i):i + ln] += x[max(0, -i):n - i] if i < n else 0
            hi = _note(ln, _hz(root + 12), 0.12) * 0.18; out[max(0, i):i + ln] += hi[max(0, -i):n - i]
        if s16 in (0, 6, 10) or (build > 0.5 and s16 in (12, 14)):    # war toms
            ln = int(0.5 * SR); x = _tom(ln, 80 if s16 == 0 else 110) * 0.6; out[max(0, i):i + ln] += x[max(0, -i):n - i]
        ln = int(0.05 * SR); x = _hat(ln) * (0.07 if s16 % 2 else 0.04) * (1 + build); out[max(0, i):i + ln] += x[max(0, -i):n - i]
        k += 1
    if build > 0:                                           # climbing filter noise inside a build
        out += _lp(RNG.standard_normal(n).astype(np.float32), 800 + 3000 * build) * 0.05 * np.linspace(0.2, 1, n)
    return out


def _tension(n, t0):
    out = np.zeros(n, np.float32); t = _t(n) + t0
    out += (np.sin(2 * np.pi * _hz(KEY - 12) * t) * 0.35 + np.sin(2 * np.pi * _hz(KEY - 5) * t) * 0.12).astype(np.float32)
    trem = 0.5 + 0.5 * np.sin(2 * np.pi * 9 * t)
    out += (np.sin(2 * np.pi * _hz(KEY + 37) * t) * trem * 0.035).astype(np.float32)
    k = int(np.ceil(t0 / 0.86))                             # heartbeat: lub-dub at 70 bpm
    while True:
        for d, g in ((0.0, 0.8), (0.18, 0.55)):
            i = int((k * 0.86 + d - t0) * SR)
            if 0 <= i < n: ln = int(0.3 * SR); x = _kick(ln) * g; out[i:i + ln] += x[:n - i]
        if (k * 0.86 - t0) * SR > n: break
        k += 1
    return out


def _reveal(n, t0, bpm=104):
    out = np.zeros(n, np.float32); e16 = 60 / bpm / 4; pat = [0, 7, 12, 7, 3, 7, 12, 15]
    k = int(np.ceil(t0 / e16))
    while True:
        i = int((k * e16 - t0) * SR)
        if i >= n: break
        ln = int(0.25 * SR); x = _note(ln, _hz(KEY + 24 + pat[k % 8]), 0.09, 'pluck') * 0.12; out[i:i + ln] += x[:n - i]
        if k % 4 == 0: ln = int(e16 * 4 * SR); x = _note(ln, _hz(KEY), 0.25) * 0.35; out[i:i + ln] += x[:n - i]
        k += 1
    t = _t(n) + t0
    out += (np.sin(2 * np.pi * _hz(KEY + 12) * t) + np.sin(2 * np.pi * _hz(KEY + 19) * t)).astype(np.float32) * 0.03
    return out


def _resolve(n, t0):
    t = _t(n); out = np.zeros(n, np.float32)
    for m in (0, 7, 12, 16, 19):                            # D major: the win
        out += ((_saw(_hz(KEY + 12 + m), t, -0.002) + _saw(_hz(KEY + 12 + m), t, 0.002)) * 0.03).astype(np.float32)
    out = _lp(out, 1600) * np.minimum(1, t / 0.4).astype(np.float32)
    out += np.sin(2 * np.pi * _hz(KEY) * t).astype(np.float32) * 0.25 * np.exp(-t / 3)
    return out


def impact(n=None):
    n = n or int(2.5 * SR); t = _t(n); f = 30 + 70 * np.exp(-t * 12)
    x = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 1.6) * 1.2
    x += _lp(RNG.standard_normal(n).astype(np.float32), 400) * np.exp(-t * 6) * 2.0
    x += (_saw(_hz(KEY), t) + _saw(_hz(KEY + 7), t)) * np.exp(-t * 1.2) * 0.12
    return np.tanh(x).astype(np.float32)


def score(tl, total, n):
    out = np.zeros(n, np.float32)
    fade = int(0.12 * SR)
    for b in tl:
        i0 = int(b['start'] * SR); m = int(b['dur'] * SR) + fade; m = min(m, n - i0)
        if m <= 0: continue
        sec = b.get('mus', 'drive'); t0 = b['start']
        if sec == 'drive': x = _drive(m, t0)
        elif sec == 'build': x = _drive(m, t0, build=1.0) * np.linspace(0.7, 1.15, m).astype(np.float32)
        elif sec == 'tension': x = _tension(m, t0)
        elif sec == 'reveal': x = _reveal(m, t0)
        elif sec == 'resolve': x = _resolve(m, t0)
        elif sec == 'hit': x = _tension(m, t0) * 0.0
        else: x = np.zeros(m, np.float32)
        env = np.ones(m, np.float32); env[:fade] = np.linspace(0, 1, fade); env[-fade:] *= np.linspace(1, 0, fade)
        if b.get('cut_music_at'):
            c = int((b['dur'] + float(b['cut_music_at'])) * SR)
            if 0 < c < m: env[c:] = 0; env[max(0, c - fade // 2):c] *= np.linspace(1, 0, c - max(0, c - fade // 2))
        out[i0:i0 + m] += x * env
        if 'hit' in b and b['hit'] is not None:
            j = int((b['start'] + float(b['hit'])) * SR)
            if 0 <= j < n: y = impact(); out[j:j + len(y)] += y[:n - j] * 0.8
    out = np.tanh(out * 1.2) / 1.2
    st = np.stack([out, np.roll(out, 240)], 1)              # a little width
    rms = np.sqrt(np.mean(st ** 2)) + 1e-9
    return (st / rms * 10 ** (-24 / 20)).astype(np.float32)
