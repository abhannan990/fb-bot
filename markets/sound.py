"""Sound for the markets stream, all made here (no borrowed audio, nothing to license):

- a soft, looping background beat (warm chords, sub bass, light kick and shaker), kept low under the voice
- a news sting for BIG MOVE alerts (rising swoosh + two bright tones)
- the Mixer: music + voice + stings, one video frame of audio at a time, the music ducking under the voice
"""
import os

import numpy as np

SR = 48000
FPS = 25
SPF = SR // FPS
MUSIC_DB = float(os.environ.get("MARKETS_MUSIC_DB", "-27"))


def _env(n, a, r):
    e = np.ones(n)
    a, r = min(a, n // 2), min(r, n // 2)
    if a:
        e[:a] = np.linspace(0, 1, a)
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e


def music(bpm=88, seed=3):
    """A 4-chord loop (Am9 - Fmaj7 - C6/9 - G6), 2 bars each: about 22 seconds, seamless."""
    rnd = np.random.default_rng(seed)
    beat = 60 / bpm
    bar = 4 * beat
    chords = [(57, [57, 60, 64, 67, 71]), (53, [53, 57, 60, 64, 69]), (48, [55, 60, 64, 67, 74]), (55, [55, 59, 62, 64, 71])]
    total = int(SR * bar * 2 * len(chords))
    out = np.zeros(total)
    hz = lambda m: 440 * 2 ** ((m - 69) / 12)
    seg = int(SR * bar * 2)
    t = np.arange(seg) / SR
    for i, (root, notes) in enumerate(chords):
        s = i * seg
        pad = np.zeros(seg)
        for m in notes:
            for det in (-0.07, 0.0, 0.07):
                f = hz(m) * (1 + det / 100)
                pad += np.sin(2 * np.pi * f * t + rnd.random() * 6) * 0.5 + 0.12 * np.sin(4 * np.pi * f * t)
        pad *= _env(seg, int(SR * 0.6), int(SR * 0.6)) * (0.85 + 0.15 * np.sin(2 * np.pi * t / beat))
        out[s:s + seg] += pad * 0.05
        # sub bass on each beat, gently
        for b in range(8):
            bs = int(b * beat * SR)
            n = int(beat * SR * 0.9)
            tt = np.arange(n) / SR
            note = root - 12 if b % 4 != 3 else root - 5
            out[s + bs:s + bs + n] += np.sin(2 * np.pi * hz(note) * tt) * _env(n, 400, n // 2) * 0.16
    # drums: kick on 1 and 3, shaker on the 8ths
    n_beats = int(total / (beat * SR))
    for b in range(n_beats):
        bs = int(b * beat * SR)
        if b % 2 == 0:
            n = int(SR * 0.28)
            tt = np.arange(n) / SR
            f = 50 + 70 * np.exp(-tt * 30)
            k = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 14)
            out[bs:bs + n] += k[:max(0, min(n, total - bs))] * 0.38
        for h in (0, 0.5):
            hs = int((b + h) * beat * SR)
            n = int(SR * 0.05)
            if hs + n < total:
                out[hs:hs + n] += rnd.standard_normal(n) * np.exp(-np.arange(n) / SR * 90) * (0.05 if h else 0.03)
    # high-pass the shaker a little and smooth: simple one-pole filters
    out -= np.convolve(out, np.ones(64) / 64, mode="same") * 0.15
    x = 2048
    out[:x] = out[:x] * np.linspace(0, 1, x) + out[-x:] * np.linspace(1, 0, x)
    out = out[:-x]
    out /= np.sqrt(np.mean(out ** 2)) + 1e-9
    out *= 10 ** (MUSIC_DB / 20) * 32767
    st = np.stack([out, np.roll(out, 240)], axis=1)
    return st.astype(np.float32)


def sting(up=True):
    """Alert sound: a 0.6 s rising swoosh, then two bright tones (up: rising, down: falling)."""
    rnd = np.random.default_rng(5)
    n = int(SR * 0.6)
    t = np.arange(n) / SR
    noise = rnd.standard_normal(n)
    sweep = np.convolve(noise, np.ones(8) / 8, mode="same") * (t / t[-1]) ** 2 * 0.5
    parts = [sweep]
    for f in ((880, 1320) if up else (1320, 880)):
        m = int(SR * 0.22)
        tt = np.arange(m) / SR
        tone = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(4 * np.pi * f * tt)) * np.exp(-tt * 9)
        parts.append(tone)
    x = np.concatenate(parts)
    x = x / (np.abs(x).max() + 1e-9) * 9000
    return np.stack([x, x], axis=1).astype(np.float32)


class Mixer:
    def __init__(self):
        self.bed = music()
        self.pos = 0
        self.clips = []
        self.fx = []
        self.duck = 1.0

    def add_voice(self, pcm):
        if not pcm:
            return 0.0
        a = np.frombuffer(pcm, dtype=np.int16).astype(np.float32).reshape(-1, 2)
        self.clips.append([a, 0])
        return len(a) / SR

    def add_fx(self, arr):
        self.fx.append([arr, 0])

    def busy(self):
        return bool(self.clips)

    def frame(self):
        n = SPF
        idx = (np.arange(n) + self.pos) % len(self.bed)
        self.pos = (self.pos + n) % len(self.bed)
        target = 0.45 if self.clips else 1.0
        self.duck += (target - self.duck) * 0.12
        out = self.bed[idx] * self.duck
        for lst in (self.clips, self.fx):
            keep = []
            for c in lst:
                part = c[0][c[1]:c[1] + n]
                out[:len(part)] += part
                c[1] += n
                if c[1] < len(c[0]):
                    keep.append(c)
            lst[:] = keep
        return np.clip(out, -32767, 32767).astype(np.int16).tobytes()
