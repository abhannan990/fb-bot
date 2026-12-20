"""Synthesised sound design for WITNESS (no sample libraries: every sound is made here, so it is ours to use commercially).
python -m witness.sfx SHOTS.json VOICE.(flac|wav) OUT.wav
Layers: engine drone + fan whine (drop out one by one at each flame-out), air rush, St Elmo crackle, flame-out bangs,
alert chime, PA ding-dong, low score (drone pad, pulse, final hit). Voice on top with ducking; whole mix -> -14 LUFS."""
import json, sys, subprocess, os
import numpy as np

SR = 48000


def t_axis(n): return np.arange(n) / SR


def lowpass(x, fc):
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); s = 0.0
    for i in range(0, len(x), 4096):          # vectorised enough: one-pole via lfilter-free cumulative trick per block
        blk = x[i:i + 4096]; out = np.empty_like(blk)
        for j, v in enumerate(blk): s = (1 - a) * v + a * s; out[j] = s
        y[i:i + 4096] = out
    return y


def lp(x, fc):
    try:
        from scipy.signal import butter, sosfilt
        return sosfilt(butter(4, fc, 'low', fs=SR, output='sos'), x)
    except Exception:
        return lowpass(x, fc)


def bp(x, lo, hi):
    try:
        from scipy.signal import butter, sosfilt
        return sosfilt(butter(2, [lo, hi], 'band', fs=SR, output='sos'), x)
    except Exception:
        return lowpass(x, hi) - lowpass(x, lo)


def env(n, pts):
    """piecewise-linear envelope from [(t, v)]"""
    t = t_axis(n); ts, vs = zip(*pts); return np.interp(t, ts, vs)


def build(shots, total, dies, rng=np.random.default_rng(3), cue=None):
    """cue (shots.json 'sfx'): optional timings; defaults are the ba9t pilot's"""
    cue = cue or {}
    n = int(total * SR); t = t_axis(n); out = np.zeros((n, 2))
    cut = [b['start'] for b in shots['beats']]
    # engines: four rumbles + whines, each spooling down from its flame-out; optional relight/shutdown per engine
    eng_of = cue.get('dies_eng', [1, 2, 3, 4])          # engine number of each flame-out, in time order
    rel = {e: tr for tr, e in cue.get('relight', [])}
    sd = {e: ts for ts, e in cue.get('shutdown', [])}
    for k, td in enumerate(sorted(dies)):
        e = eng_of[k] if k < len(eng_of) else k + 1
        g = np.ones(n); s = int(td * SR); dec = np.exp(-np.maximum(t - td, 0) / 1.6); g[s:] = dec[s:]
        if e in rel:
            up = 1 - np.exp(-np.maximum(t - rel[e], 0) / 2.2); g = np.maximum(g, up * (t >= rel[e]))
        if e in sd:
            g = np.where(t >= sd[e], g * np.exp(-(t - sd[e]) / 1.8), g)
        rum = lp(rng.normal(0, 1, n), 140) * 0.5 + lp(rng.normal(0, 1, n), 420) * 0.12
        f = (950 + 40 * e) * (0.35 + 0.65 * g)
        ph = 2 * np.pi * np.cumsum(f) / SR
        whine = 0.035 * np.sin(ph) + 0.015 * np.sin(2.01 * ph)
        lay = (rum + whine) * g * 0.22
        pan = (-0.6, -0.2, 0.2, 0.6)[(e - 1) % 4]
        out[:, 0] += lay * (1 - pan) / 2 * 2; out[:, 1] += lay * (1 + pan) / 2 * 2
    # relight: catch thump + roar burst as the fire comes back
    for tr, e in cue.get('relight', []):
        i = int(tr * SR); L = min(int(2.5 * SR), n - i)
        if L > 0:
            tt = np.arange(L) / SR
            y = np.sin(2 * np.pi * (48 + 30 * tt) * tt) * np.exp(-tt * 2.5) * 0.45 + lp(rng.normal(0, 1, L), 1400) * np.minimum(1, tt / 0.15) * np.exp(-tt * 1.4) * 0.3
            out[i:i + L] += y[:, None]
    # starter cranking that does not catch: rising starter whine with a stutter
    for c0, cd in cue.get('crank', []):
        i = int(c0 * SR); L = min(int(cd * SR), n - i)
        if L > 0:
            tt = np.arange(L) / SR; u = tt / cd
            f = 300 + 900 * np.sqrt(u); ph = 2 * np.pi * np.cumsum(f) / SR
            y = (np.sin(ph) * 0.05 + bp(rng.normal(0, 1, L), 600, 3000) * 0.03) * (0.6 + 0.4 * np.sin(2 * np.pi * 7 * tt) ** 2)
            y *= np.minimum(1, tt / 0.3) * np.minimum(1, (cd - tt) / 0.8)
            out[i:i + L] += y[:, None]
    # compressor surge: three sharp bangs with flame roar
    for sg in cue.get('surge', []):
        for j, off in enumerate((0.0, 0.55, 1.25)):
            i = int((sg + off) * SR); L = min(int(0.9 * SR), n - i)
            if L > 0:
                tt = np.arange(L) / SR
                y = (lp(rng.normal(0, 1, L), 2500) * np.exp(-tt * 9) * 0.9 + np.sin(2 * np.pi * 42 * tt) * np.exp(-tt * 5) * 0.6) * (1 - 0.15 * j)
                out[i:i + L, 0] += y * 0.8; out[i:i + L, 1] += y * 0.45
    # radial piston engines (WWII bombers): [[t0, t1, amp]] low firing pulse + exhaust crackle
    for r0, r1, ra in cue.get('radial', []):
        i0, i1 = int(r0 * SR), min(int(r1 * SR), n)
        if i1 <= i0: continue
        tt = np.arange(i1 - i0) / SR; nz = rng.normal(0, 1, i1 - i0)
        fire = 0.5 + 0.5 * np.sin(2 * np.pi * 37 * tt + 0.4 * np.sin(2 * np.pi * 0.3 * tt))
        y = (lp(nz, 260) * fire ** 3 * 1.4 + np.sin(2 * np.pi * 74 * tt) * 0.18 + bp(nz, 900, 2600) * fire ** 6 * 0.12)
        y *= np.minimum(1, tt / 0.3) * np.minimum(1, (tt[-1] - tt) / 0.3) * ra
        out[i0:i1] += y[:, None]
    # air rush: always there, louder and lonelier after the engines go quiet
    air = bp(rng.normal(0, 1, n), 300, 2400) * 0.05
    air *= env(n, [tuple(p) for p in cue.get('air', [(0, 0.7), (30, 0.8), (35, 1.25)])] + [(total, 1.25)])
    out += air[:, None]
    # St Elmo's fire: dry electric crackle (cockpit shot loudest)
    ce = [tuple(p) for p in cue.get('crackle', [(0, 0), (19.9, 0), (21, 0.5), (22.6, 1.0), (24.1, 0.35), (26.2, 0.6), (29.6, 0.5), (30.5, 0)])]
    cr = np.zeros(n); t0, t1 = ce[0][0], ce[-1][0]
    for _ in range(1400):
        c = rng.uniform(t0, t1); i = int(c * SR); L = rng.integers(40, 400)
        if i + L < n: cr[i:i + L] += rng.normal(0, 1, L) * np.exp(-np.arange(L) / (L / 4)) * rng.uniform(0.2, 1.0)
    cr = bp(cr, 1500, 9000) * env(n, ce)
    out[:, 0] += cr * 0.16; out[:, 1] += np.roll(cr, 37) * 0.16
    # flame-outs: deep thud + short roar burst
    for td in dies:
        i = int(td * SR); L = int(1.4 * SR); tt = np.arange(L) / SR
        boom = np.sin(2 * np.pi * (55 - 20 * tt) * tt) * np.exp(-tt * 3.5) * 0.5
        burst = lp(rng.normal(0, 1, L), 900) * np.exp(-tt * 5) * 0.35
        if i + L < n: out[i:i + L] += (boom + burst)[:, None]
    # warning chime (engineer's panel) and PA ding-dong
    def tone(at, f, dur, amp):
        i = int(at * SR); L = int(dur * SR); tt = np.arange(L) / SR
        s = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 2 * f * tt)) * np.exp(-tt * 3.0) * amp
        if i + L < n: out[i:i + L] += s[:, None]
    for at in cue.get('chimes', [35.95 + k * 0.9 for k in range(5)]): tone(at, 1150, 0.7, 0.07)
    pa = cue.get('pa', 40.55); tone(pa, 784, 1.4, 0.09); tone(pa + 0.45, 622, 1.8, 0.09)
    # fire bell (cue 'bell': [[start, end, amp]]): electric bell hammer ~15 strikes/s on an inharmonic metal tone
    for b0, b1, ba in cue.get('bell', []):
        i0, i1 = int(b0 * SR), min(n, int(b1 * SR)); tt = np.arange(i1 - i0) / SR
        ring = sum(a * np.sin(2 * np.pi * 1180 * r * tt) for r, a in ((1.0, 1.0), (2.76, 0.5), (5.4, 0.25)))
        strike = np.exp(-((tt * 15.0) % 1.0) / 15.0 * 40)
        out[i0:i1] += (ring * strike * ba * np.minimum(1, (i1 - i0 - np.arange(i1 - i0)) / (0.05 * SR)))[:, None]
    # score: low drone pad that builds, cut to near silence on "I don't believe it", pulse under the PA, sad chord + hit at the end
    def pad(freqs, a_env):
        s = sum(np.sin(2 * np.pi * f * t + rng.uniform(0, 6)) * (0.6 if f < 100 else 0.25) for f in freqs)
        s *= 1 + 0.15 * np.sin(2 * np.pi * 0.13 * t)
        return lp(s, 900) * env(n, a_env)
    E = lambda k, d: [tuple(p) for p in cue.get(k, d)]
    score = pad([55, 82.4, 110, 130.8], E('score', [(0, 0), (2, 0.05), (18, 0.07), (29.6, 0.12), (35.5, 0.16), (35.9, 0.0), (41, 0.0), (46, 0.06), (53, 0.0)]))
    p0 = cue.get('pulse_from', 41)
    pulse = np.sin(2 * np.pi * 46 * t) * (np.maximum(0, np.sin(2 * np.pi * 0.9 * (t - p0))) ** 12) * env(n, E('pulse', [(0, 0), (41, 0), (42, 0.22), (52.5, 0.22), (53, 0)]))
    sad = pad([65.4, 98, 130.8, 155.6, 196], E('sad', [(0, 0), (52.8, 0), (54, 0.1)]) + [(total - 3, cue.get('sad_end', 0.12)), (total, 0)])
    hit_i = int(cue.get('hit', 55.2) * SR); L = int(4 * SR); tt = np.arange(L) / SR
    hit = (np.sin(2 * np.pi * 41 * tt) * 0.6 + lp(rng.normal(0, 1, L), 200) * 0.4) * np.exp(-tt * 1.2) * cue.get('hit_amp', 0.45)
    score[hit_i:hit_i + L] += hit[:max(0, min(L, n - hit_i))]
    out += (score + pulse + sad)[:, None]
    # trailer suspense: BRAAAM hits (low brass-like chord, slow swell, long tail), heartbeat, riser, silence drops
    def saw(f, tt): return 2 * ((f * tt) % 1.0) - 1
    for bt, ba in cue.get('braams', []):
        i = int(bt * SR); L = min(int(4.5 * SR), n - i)
        if L <= 0: continue
        tt = np.arange(L) / SR
        ch = sum(w * saw(f * (1 + 0.003 * np.sin(tt * 5 + k)), tt) for k, (f, w) in enumerate(((36.7, 1.0), (55.0, 0.7), (73.4, 0.6), (110.0, 0.3), (146.8, 0.15))))
        ch = np.tanh(lp(ch, 700) * 2.2)
        e = np.minimum(1, tt / 0.06) * np.exp(-tt / 1.6)
        sub = np.sin(2 * np.pi * 36.7 * tt) * np.exp(-tt / 2.2)
        y = (ch * 0.75 + sub * 0.6) * e * ba
        out[i:i + L, 0] += y; out[i:i + L, 1] += lp(y, 650)
    for h0, h1, bpm in cue.get('heart', []):
        per = 60.0 / bpm; tb = h0
        while tb < h1 - 0.3:
            for off, a in ((0.0, 1.0), (0.24, 0.7)):
                i = int((tb + off) * SR); L = min(int(0.22 * SR), n - i)
                if L > 0:
                    tt = np.arange(L) / SR; out[i:i + L] += (np.sin(2 * np.pi * 48 * tt) * np.exp(-tt / 0.06) * 0.35 * a)[:, None]
            tb += per
    for r0, r1, ra in cue.get('riser', []):
        i0, i1 = int(r0 * SR), min(n, int(r1 * SR)); tt = np.arange(i1 - i0) / SR; D = max(r1 - r0, 0.1); u = tt / D
        f = 120 * (2 ** (u * 4)); ph = 2 * np.pi * np.cumsum(f) / SR
        nz = bp(rng.normal(0, 1, i1 - i0), 900, 6000)
        y = (np.sin(ph) * 0.4 + np.sin(ph * 1.5) * 0.2 + nz * 0.6 * u) * (u ** 2.2) * ra
        out[i0:i1, 0] += y; out[i0:i1, 1] += y * 0.9
    # hope: major pad after the engines come back
    if cue.get('hope'):
        out += pad([65.4, 98, 130.8, 164.8, 196], E('hope', [(0, 0)]))[:, None]
    # touchdown: main-gear thump, tyre chirp, rumble of the roll-out (+ reverse-thrust roar)
    if cue.get('touchdown') is not None:
        td = cue['touchdown']; i = int(td * SR); L = min(int(14 * SR), n - i)
        if L > 0:
            tt = np.arange(L) / SR
            y = np.sin(2 * np.pi * (60 - 25 * tt) * tt) * np.exp(-tt * 4) * 0.7
            for off in (0.0, 0.18):
                j = int(off * SR); m = int(0.35 * SR)
                ch = bp(rng.normal(0, 1, m), 1800, 5200) * np.exp(-np.arange(m) / SR * 9) * 0.5
                y[j:j + m] += ch[:max(0, min(m, L - j))]
            y += lp(rng.normal(0, 1, L), 260) * np.minimum(1, tt / 0.2) * np.exp(-tt / 6) * 0.5
            y += bp(rng.normal(0, 1, L), 150, 1400) * env(L, [(0, 0), (1.2, 0), (2.2, 0.45), (7, 0.3), (10, 0), (L / SR + 1, 0)]) * 0.6
            out[i:i + L] += y[:, None]
    # crowd: cheer (roaring vowel-ish noise with swells) and applause (many random claps)
    for c0, c1, ca in cue.get('cheer', []):
        i0, i1 = int(c0 * SR), min(n, int(c1 * SR)); L = i1 - i0
        if L <= 0: continue
        tt = np.arange(L) / SR; D = c1 - c0
        y = sum(bp(rng.normal(0, 1, L), lo, hi) * w for lo, hi, w in ((350, 900, 1.0), (900, 2200, 0.6), (2400, 3600, 0.25)))
        y *= (1 + 0.5 * np.sin(2 * np.pi * 1.3 * tt) * np.sin(2 * np.pi * 0.37 * tt)) * np.minimum(1, tt / 0.35) * np.minimum(1, (D - tt) / 1.2) * ca
        out[i0:i1, 0] += y; out[i0:i1, 1] += np.roll(y, 211)
    for a0, a1, aa in cue.get('applause', []):
        i0, i1 = int(a0 * SR), min(n, int(a1 * SR)); L = i1 - i0
        if L <= 0: continue
        y = np.zeros((L, 2)); D = a1 - a0
        for _ in range(int(D * 45)):
            c = rng.uniform(0, D); j = int(c * SR); m = int(rng.uniform(0.008, 0.02) * SR)
            if j + m >= L: continue
            fc = rng.uniform(900, 2600); cl = bp(rng.normal(0, 1, m + 64), fc * 0.6, fc * 1.6)[:m] * np.exp(-np.arange(m) / (m / 3))
            sh = min(1, c / 0.8) * min(1, (D - c) / 1.5) * rng.uniform(0.4, 1.0); pn = rng.uniform(0.2, 0.8)
            y[j:j + m, 0] += cl * sh * (1 - pn); y[j:j + m, 1] += cl * sh * pn
        out[i0:i1] += y * aa
    # playful music: marimba-like plucks on a pentatonic scale (Zack-style curious/playful bed); [t0, t1, bpm, amp, root_hz]
    for m0, m1, bpm, ma, root in cue.get('pluck', []):
        st_ = 60.0 / bpm / 2; tb = m0; k = 0; prng = np.random.default_rng(int(m0 * 100) + 1)
        scale = [1, 9 / 8, 5 / 4, 3 / 2, 5 / 3, 2, 9 / 4, 5 / 2]
        while tb < m1:
            if k % 8 in (0, 2, 3, 5, 6) or prng.random() < 0.3:
                f = root * scale[int(prng.integers(0, len(scale)))]; i = int(tb * SR); L = min(int(0.45 * SR), n - i)
                if L > 0:
                    tt = np.arange(L) / SR
                    y = (np.sin(2 * np.pi * f * tt) + 0.35 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 30)) * np.exp(-tt * 9) * ma * (1.0 if k % 4 == 0 else 0.7)
                    pn = 0.5 + 0.3 * np.sin(k); out[i:i + L, 0] += y * (1 - pn) * 2; out[i:i + L, 1] += y * pn * 2
            tb += st_; k += 1
        # soft bass on every beat
        tb = m0
        while tb < m1:
            i = int(tb * SR); L = min(int(0.3 * SR), n - i)
            if L > 0:
                tt = np.arange(L) / SR; out[i:i + L] += (np.sin(2 * np.pi * root / 4 * tt) * np.exp(-tt * 10) * ma * 0.9)[:, None]
            tb += 2 * st_
    # groove: real background music with sections [t0, t1, bpm, amp, root_hz, mode, energy]
    #   mode 'major' (playful) / 'minor' (tense); energy 0 = plucks only, 1 = + bass + hats, 2 = + kick + clap
    PROG = {'major': [(0, [0, 4, 7]), (9, [9, 12, 16]), (5, [5, 9, 12]), (7, [7, 11, 14])],
            'minor': [(0, [0, 3, 7]), (8, [8, 12, 15]), (3, [3, 7, 10]), (10, [10, 14, 17])]}
    for g0, g1, bpm, ga, root, mode, en in cue.get('groove', []):
        beat = 60.0 / bpm; i0 = int(g0 * SR); i1 = min(n, int(g1 * SR)); seg = np.zeros((i1 - i0, 2))
        nb = int((g1 - g0) / beat) + 1; prng = np.random.default_rng(int(g0 * 10) + 7)
        def put(t_rel, y, pan=0.5):
            j = int(t_rel * SR); L = min(len(y), len(seg) - j)
            if j < 0 or L <= 0: return
            seg[j:j + L, 0] += y[:L] * (1 - pan) * 2; seg[j:j + L, 1] += y[:L] * pan * 2
        for b in range(nb):
            tb = b * beat; bar = b // 4; br, ch = PROG[mode][bar % 4]
            hz = lambda semi, o=0: root * 2 ** ((semi + 12 * o) / 12.0)
            # arpeggio: 2 notes per beat, chord tones up an octave, marimba-ish
            for h in range(2):
                if h == 1 and prng.random() < 0.35: continue
                note = ch[(b * 2 + h) % 3] + (12 if (b + h) % 5 == 0 else 0)
                f = hz(note, 1); L = int(0.4 * SR); tt = np.arange(L) / SR
                y = (np.sin(2 * np.pi * f * tt) + 0.3 * np.sin(2 * np.pi * 4 * f * tt) * np.exp(-tt * 30)) * np.exp(-tt * (10 if mode == 'major' else 7))
                put(tb + h * beat / 2, y * ga * (1.0 if h == 0 else 0.7), 0.35 + 0.3 * ((b + h) % 2))
            if en >= 1:
                # bass on 1 and the "and" of 2, hats on off-beats
                for off, semi in ((0, br), (1.5 * beat, br + (7 if b % 4 == 3 else 0))):
                    if b % 2 == 0 or off == 0:
                        L = int(0.32 * SR); tt = np.arange(L) / SR; f = hz(semi, -1)
                        y = np.tanh(2.2 * np.sin(2 * np.pi * f * tt)) * np.exp(-tt * 6) * 0.9
                        put(tb + off, y * ga, 0.5)
                L = int(0.05 * SR); nz = rng.normal(0, 1, L); hat = bp(nz, 6000, 12000) * np.exp(-np.arange(L) / SR * 90)
                put(tb + beat / 2, hat * ga * 0.5, 0.65)
            if en >= 2:
                L = int(0.25 * SR); tt = np.arange(L) / SR
                kick = np.sin(2 * np.pi * np.cumsum(50 + 110 * np.exp(-tt * 35)) / SR) * np.exp(-tt * 9)
                put(tb, kick * ga * 1.6, 0.5)
                if b % 2 == 1:
                    L = int(0.14 * SR); nz = rng.normal(0, 1, L); clap = bp(nz, 900, 4000) * np.exp(-np.arange(L) / SR * 28)
                    put(tb, clap * ga * 0.8, 0.5)
        # fade the section edges a little so cuts between moods are clean
        fe = env(len(seg), [(0, 0), (0.04, 1), (len(seg) / SR - 0.08, 1), (len(seg) / SR, 0)])
        out[i0:i1] += seg * fe[:, None]
    # taiko: sparse cinematic score (war-film feel, not a groove) [t0, t1, bpm, amp, root_hz, energy 0-2]
    #   drone pad (always), koto-like plucks on the in-scale (energy>=1), taiko drum hits (energy>=1, heavy at 2)
    INSEN = [0, 1, 5, 7, 10, 12, 13, 17]
    for g0, g1, bpm, ga, root, en in cue.get('taiko', []):
        beat = 60.0 / bpm; i0 = int(g0 * SR); i1 = min(n, int(g1 * SR)); L0 = i1 - i0
        if L0 <= 0: continue
        seg = np.zeros((L0, 2)); tt = np.arange(L0) / SR; prng = np.random.default_rng(int(g0 * 10) + 11)
        dr = (np.sin(2 * np.pi * root / 2 * tt) + 0.6 * np.sin(2 * np.pi * root / 2 * 1.003 * tt + 1) + 0.35 * np.sin(2 * np.pi * root * 1.5 * tt)) * (0.75 + 0.25 * np.sin(2 * np.pi * 0.25 * tt))
        dr = lp(dr, 900) * ga * 0.55
        seg[:, 0] += dr; seg[:, 1] += np.roll(dr, 240)
        def put(t_rel, y, pan=0.5):
            j = int(t_rel * SR); L = min(len(y), len(seg) - j)
            if j < 0 or L <= 0: return
            seg[j:j + L, 0] += y[:L] * (1 - pan) * 2; seg[j:j + L, 1] += y[:L] * pan * 2
        nb = int((g1 - g0) / beat) + 1
        for b in range(nb):
            tb = b * beat
            if en >= 1 and (b % 2 == 0 or prng.random() < 0.3):
                f = root * 2 ** (INSEN[int(prng.integers(0, len(INSEN)))] / 12) * 2; L = int(1.2 * SR); t2 = np.arange(L) / SR
                y = (np.sin(2 * np.pi * f * t2) + 0.5 * np.sin(2 * np.pi * 2 * f * t2) * np.exp(-t2 * 6) + 0.25 * np.sin(2 * np.pi * 3 * f * t2) * np.exp(-t2 * 12))
                y *= np.exp(-t2 * 3.2) * (1 - np.exp(-t2 * 400)) * (1 + 0.004 * np.sin(2 * np.pi * 5 * t2))
                put(tb + prng.uniform(0, 0.03), y * ga * 0.8, 0.3 + 0.4 * prng.random())
            hit = (en >= 2 and b % 2 == 0) or (en >= 1 and b % 4 == 0)
            if hit:
                L = int(0.9 * SR); t2 = np.arange(L) / SR
                body = np.sin(2 * np.pi * np.cumsum(55 + 70 * np.exp(-t2 * 18)) / SR) * np.exp(-t2 * 4.5)
                skin = lp(rng.normal(0, 1, L), 1500) * np.exp(-t2 * 30) * 0.5
                put(tb, (body + skin) * ga * (2.2 if b % 4 == 0 else 1.4), 0.5)
                if en >= 2 and b % 4 == 3: put(tb + beat / 2, (body + skin) * ga * 1.0, 0.5)
        fe = env(L0, [(0, 0), (0.06, 1), (L0 / SR - 0.1, 1), (L0 / SR, 0)])
        out[i0:i1] += seg * fe[:, None]
    # cinematic string ostinato (adventure/air-combat feel): [t0, t1, bpm, amp, root, energy 0-2]
    # staccato saw 16ths over a minor arpeggio, sustained low pad, snare rolls at energy 2
    for o0, o1, bpm, oa, root, en in cue.get('ostinato', []):
        i0, i1 = int(o0 * SR), min(n, int(o1 * SR)); L0 = i1 - i0
        if L0 <= 0: continue
        seg = np.zeros(L0); st = 60.0 / bpm / 4; nsteps = int((o1 - o0) / st) + 1
        pat = [0, 7, 12, 7, 3, 7, 12, 15] if en < 2 else [0, 7, 12, 15, 12, 7, 3, 7]
        chords = [0, 0, -4, -2]   # i - i - VI - VII
        for k in range(nsteps):
            bar = int(k // 16) % 4; semi = pat[k % 8] + chords[bar]; f = root * 2 ** (semi / 12.0)
            j = int(k * st * SR); Ln = min(int(st * 0.8 * SR), L0 - j)
            if Ln <= 0: continue
            tt = np.arange(Ln) / SR; saw = 2 * ((tt * f) % 1) - 1 + 0.5 * (2 * ((tt * f * 1.003) % 1) - 1)
            acc = 1.0 if k % 4 == 0 else 0.65
            seg[j:j + Ln] += lp(saw, 1800 + 900 * en) * np.exp(-tt * 14) * acc * 0.5
        tt = np.arange(L0) / SR; bar_len = st * 16
        bari = (tt // bar_len).astype(int) % 4; fpad = root / 2 * 2 ** (np.array(chords)[bari] / 12.0)
        pad = np.sin(2 * np.pi * np.cumsum(fpad) / SR) * 0.6 + np.sin(2 * np.pi * np.cumsum(fpad * 1.5) / SR) * 0.25
        seg += lp(pad, 600) * (0.35 + 0.15 * en)
        if en >= 1:   # timpani on each bar
            for b in range(int((o1 - o0) / bar_len) + 1):
                j = int(b * bar_len * SR); Ln = min(int(0.8 * SR), L0 - j)
                if Ln <= 0: continue
                t2 = np.arange(Ln) / SR; seg[j:j + Ln] += np.sin(2 * np.pi * (root / 2) * t2 * (1 + 0.1 * np.exp(-t2 * 20))) * np.exp(-t2 * 4) * 0.9
        if en >= 2:   # snare roll swelling into each bar
            nz = rng.normal(0, 1, L0); ph = (tt % bar_len) / bar_len
            seg += bp(nz, 1500, 6000) * (0.5 + 0.5 * np.sin(2 * np.pi * 24 * tt)) * ph ** 2 * 0.25
        fe = np.minimum(1, np.minimum(tt / 0.25, (tt[-1] - tt) / 0.25 + 0.001))
        out[i0:i1] += (seg * fe * oa)[:, None]
    # jungle ambience: insect drone + random bird chirps [t0, t1, amp]
    for j0, j1, ja in cue.get('jungle', []):
        i0, i1 = int(j0 * SR), min(n, int(j1 * SR)); L0 = i1 - i0
        if L0 <= 0: continue
        tt = np.arange(L0) / SR; prng = np.random.default_rng(int(j0 * 10) + 3)
        ins = bp(rng.normal(0, 1, L0), 3800, 5200) * (0.6 + 0.4 * np.sin(2 * np.pi * 9 * tt) ** 2) * 0.35
        y = np.zeros((L0, 2)); y[:, 0] += ins; y[:, 1] += np.roll(ins, 900)
        for _ in range(int((j1 - j0) * 1.6)):
            c = prng.uniform(0, j1 - j0); k = int(c * SR); m = int(prng.uniform(0.08, 0.22) * SR)
            if k + m >= L0: continue
            t2 = np.arange(m) / SR; f0 = prng.uniform(2200, 4200); sw = prng.uniform(-0.5, 0.6)
            ch = np.sin(2 * np.pi * np.cumsum(f0 * (1 + sw * t2 / t2[-1]) + 300 * np.sin(2 * np.pi * 28 * t2)) / SR) * np.sin(np.pi * t2 / t2[-1]) ** 2
            pn = prng.random(); y[k:k + m, 0] += ch * (1 - pn) * 0.6; y[k:k + m, 1] += ch * pn * 0.6
        fe = env(L0, [(0, 0), (0.3, 1), (L0 / SR - 0.3, 1), (L0 / SR, 0)])
        out[i0:i1] += y * fe[:, None] * ja
    # pressure: submarine-thriller score [t0, t1, bpm, amp, root_hz, energy 0-2]
    #   low detuned drone + filtered pulse on every beat (energy>=1) + high tense string cluster that swells (energy 2)
    for g0, g1, bpm, ga, root, en in cue.get('pressure', []):
        i0 = int(g0 * SR); i1 = min(n, int(g1 * SR)); L0 = i1 - i0
        if L0 <= 0: continue
        tt = np.arange(L0) / SR; seg = np.zeros((L0, 2)); beat = 60.0 / bpm
        dr = sum(np.sign(np.sin(2 * np.pi * root / 2 * f * tt + ph)) for f, ph in ((1, 0), (1.004, 1.3), (0.996, 2.1))) / 3
        dr = lp(dr, 220) * ga * 0.9
        seg[:, 0] += dr; seg[:, 1] += np.roll(dr, 300)
        if en >= 1:
            ph = (tt % beat) / beat; pulse = np.sin(2 * np.pi * root / 4 * tt) * np.exp(-ph * 7) * ga * 1.6
            seg += pulse[:, None]
        if en >= 2:
            sw = np.clip(tt / max(0.5, (g1 - g0)), 0, 1) ** 1.5
            st = sum(np.sin(2 * np.pi * root * 4 * r_ * tt + r_) for r_ in (1, 1.059, 1.122, 1.189)) / 4
            st = st * (0.6 + 0.4 * np.sin(2 * np.pi * 6 * tt)) * sw * ga * 0.5
            seg[:, 0] += st; seg[:, 1] += np.roll(st, 120)
        fe = env(L0, [(0, 0), (0.05, 1), (L0 / SR - 0.08, 1), (L0 / SR, 0)])
        out[i0:i1] += seg * fe[:, None]
    # sonar pings [t, amp] and klaxon alarm [t0, t1, amp]
    for pt, pa in cue.get('sonar', []):
        i = int(pt * SR); L = min(int(2.2 * SR), n - i)
        if L <= 0: continue
        t2 = np.arange(L) / SR; y = np.sin(2 * np.pi * 1180 * t2) * np.exp(-t2 * 2.2) * (1 - np.exp(-t2 * 300))
        ech = np.zeros(L); d = int(0.35 * SR); ech[d:] = y[:-d] * 0.35
        out[i:i + L, 0] += (y + ech) * pa; out[i:i + L, 1] += (y * 0.8 + ech * 1.2) * pa
    for k0, k1, ka in cue.get('klaxon', []):
        i0, i1 = int(k0 * SR), min(n, int(k1 * SR)); L0 = i1 - i0
        if L0 <= 0: continue
        t2 = np.arange(L0) / SR; on = (np.sin(2 * np.pi * 1.6 * t2) > 0).astype(float)
        y = np.tanh(3 * np.sign(np.sin(2 * np.pi * 440 * t2)) * 0.4 + np.sin(2 * np.pi * 554 * t2) * 0.4) * on
        y = bp(y, 300, 2500) * ka
        out[i0:i1, 0] += y; out[i0:i1, 1] += y
    # foley: a sound on every action [t, kind, gain, len]
    for fx in cue.get('foley', []):
        ft, kind, g = fx[0], fx[1], fx[2]; ln = fx[3] if len(fx) > 3 else None
        i = int(ft * SR)
        if i >= n: continue
        D = ln or dict(kick=0.3, whistle=0.9, thud=0.4, gulp=0.35, plop=0.35, fizz=1.5, squelch=0.6, whoosh=0.45, pop=0.12, flush=1.6, stretch=0.7, ding=0.8,
                       whoomp=1.4, roar=2.0, boom=2.5, hiss=1.2, pour=1.0, click=0.08, clank=0.9, tick=1.5, beep=1.5, crack=2.6, zap=0.6, ekg=0.14, flat=1.6, rain=3.0, slam=0.5, sizzle=1.2,
                       rip=0.45, chomp=0.2, tape=0.5, burp=0.6, kaching=1.2, woof=0.3, rustle=0.6, stamp=0.25, meow=0.7, purr=2.0).get(kind, 0.4)
        L = min(int(D * SR), n - i); tt = np.arange(L) / SR; nz = rng.normal(0, 1, L)
        if kind == 'gulp':
            f = 260 * np.exp(-tt * 6) + 70; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 7) + lp(nz, 300) * np.exp(-tt * 12) * 0.6
        elif kind == 'plop':
            f = 380 + 900 * np.minimum(1, tt / 0.07); y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 18) + bp(nz, 1500, 6000) * np.exp(-tt * 14) * 0.25
        elif kind == 'fizz':
            y = bp(nz, 3000, 9000) * (0.6 + 0.4 * (rng.random(L) > 0.995)) * np.minimum(1, tt / 0.05) * np.minimum(1, (D - tt) / 0.4) * 0.8
        elif kind == 'squelch':
            y = lp(nz, 900) * (0.5 + 0.5 * np.sin(2 * np.pi * (18 + 10 * tt) * tt)) * np.exp(-tt * 3) * 1.6
        elif kind == 'whoosh':
            u = tt / D; y = bp(nz, 400, 3500) * np.sin(np.pi * u) ** 2 * 0.9
        elif kind == 'pop':
            y = np.sin(2 * np.pi * 900 * tt) * np.exp(-tt * 40) + nz * np.exp(-tt * 300) * 0.3
        elif kind == 'flush':
            y = lp(nz, 1400) * (0.6 + 0.4 * np.sin(2 * np.pi * 3 * tt)) * np.minimum(1, tt / 0.1) * np.exp(-tt * 1.2)
        elif kind == 'stretch':
            f = 90 + 60 * tt / D + 6 * np.sin(2 * np.pi * 7 * tt); ph = 2 * np.pi * np.cumsum(f) / SR
            y = (2 * ((ph / (2 * np.pi)) % 1.0) - 1) * np.sin(np.pi * tt / D) * 0.35
            y = lp(y, 1200)
        elif kind == 'kick':          # boot on a football: low thump + leather slap
            y = np.sin(2 * np.pi * (60 + 140 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 18) * 1.2 + bp(nz, 800, 4000) * np.exp(-tt * 60) * 0.5
        elif kind == 'whistle':       # referee whistle: trilled ~2.7 kHz
            tr = 0.75 + 0.25 * np.sign(np.sin(2 * np.pi * 26 * tt))
            y = np.sin(2 * np.pi * 2750 * tt + 3 * np.sin(2 * np.pi * 26 * tt)) * tr * np.minimum(1, tt / 0.02) * np.minimum(1, (D - tt) / 0.05) * 0.35
        elif kind == 'thud':          # body hitting the grass / net rope
            y = lp(nz, 250) * np.exp(-tt * 14) * 1.8
        elif kind == 'gun':      # machine-gun burst: ~13 rounds/s, each a sharp crack + low thump
            y = np.zeros(L)
            for k in range(int(D * 13)):
                j = int(k / 13 * SR)
                if j >= L: break
                m = L - j; q = tt[:m]
                y[j:] += (lp(nz[j:], 3500) * np.exp(-q * 70) * 0.9 + np.sin(2 * np.pi * 70 * q) * np.exp(-q * 30) * 0.8)
        elif kind == 'ncrack':   # supersonic bullet crack: N-wave (sharp rise, ramp down, sharp return) + short slap echo
            nw = np.where(tt < 0.0012, 1 - 2 * tt / 0.0012, 0.0) * np.minimum(1, tt / 0.00004)
            y = (nw - lp(nw, 300)) * 1.4 + bp(nz, 2500, 9000) * np.exp(-tt * 160) * 0.6
            d = int(0.045 * SR); e = np.zeros(L); e[d:] = y[:-d] * 0.35; d2 = int(0.11 * SR); e[d2:] += y[:-d2] * 0.15; y = y + lp(e, 4000)
        elif kind == 'thump':    # distant rifle report: dull low boom + rolling tail
            y = lp(nz, 260) * np.exp(-tt * 9) * 1.6 + np.sin(2 * np.pi * 55 * tt) * np.exp(-tt * 14) * 0.9 + lp(nz, 600) * np.exp(-tt * 2.2) * 0.25
        elif kind == 'scrape':   # metal grinding on concrete
            y = bp(nz, 700, 5000) * (0.6 + 0.4 * np.sin(2 * np.pi * 23 * tt)) * np.minimum(1, tt / 0.03) * np.exp(-tt * 1.3) * 1.2 + lp(nz, 150) * np.exp(-tt * 3) * 0.8
        elif kind == 'motor':    # electric turret motor whir
            f = 180 + 120 * np.sin(np.pi * tt / D); y = (np.sin(2 * np.pi * np.cumsum(f) / SR) * 0.3 + bp(nz, 1500, 4000) * 0.15) * np.sin(np.pi * tt / D)
        elif kind == 'ding':
            y = (np.sin(2 * np.pi * 1320 * tt) + 0.5 * np.sin(2 * np.pi * 1980 * tt)) * np.exp(-tt * 5) * 0.5
        # kitchen kit (grease-fire reel): whoomp = fire flaring up, roar = steady fire bed, boom = fireball, hiss = steam,
        # pour = tap water, click = stove knob, clank = metal lid, tick = timer, beep = smoke alarm
        elif kind == 'whoomp':
            y = (lp(nz, 260) * 2.2 + bp(nz, 300, 2500) * np.minimum(1, tt / 0.08) * 0.6) * np.minimum(1, tt / 0.03) * np.exp(-tt * 2.2)
        elif kind == 'roar':
            y = (lp(nz, 500) * 1.3 + bp(nz, 1500, 6000) * (rng.random(L) > 0.985) * 1.5) * np.minimum(1, tt / 0.2) * np.minimum(1, (D - tt) / 0.3)
        elif kind == 'boom':
            f = 55 * np.exp(-tt * 1.5) + 30; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 1.4) * 1.2 + lp(nz, 700) * np.exp(-tt * 1.8) * 1.8
        elif kind == 'hiss':
            y = bp(nz, 2500, 10000) * np.minimum(1, tt / 0.02) * np.exp(-tt * 1.6) * 1.1
        elif kind == 'pour':
            y = bp(nz, 600, 5000) * (0.7 + 0.3 * np.sin(2 * np.pi * 11 * tt)) * np.minimum(1, tt / 0.05) * np.minimum(1, (D - tt) / 0.15) * 0.7
        elif kind == 'click':
            y = (np.sin(2 * np.pi * 2400 * tt) * np.exp(-tt * 120) + nz * np.exp(-tt * 400) * 0.5) * 0.9
        elif kind == 'clank':
            y = sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((523, 6), (1210, 9), (2270, 14), (3390, 20))) * 0.35 + nz * np.exp(-tt * 200) * 0.4
        elif kind == 'tick':
            y = sum(np.where((tt >= k * 0.125) & (tt < k * 0.125 + 0.01), np.sin(2 * np.pi * 3200 * (tt - k * 0.125)), 0) for k in range(int(D / 0.125) + 1)) * 0.5
        elif kind == 'beep':
            y = np.sin(2 * np.pi * 3100 * tt) * ((tt * 4) % 1 < 0.5) * 0.35
        elif kind == 'crack':      # thunder: sharp crack then long rolling rumble
            y = bp(nz, 1500, 9000) * np.exp(-tt * 25) * 1.4 + lp(nz, 180) * (0.5 + 0.5 * np.sin(2 * np.pi * 3 * tt + np.sin(2 * np.pi * 0.7 * tt))) * np.minimum(1, tt / 0.04) * np.exp(-tt * 1.3) * 2.4
        elif kind == 'zap':        # electric buzz / arc
            ph = 2 * np.pi * np.cumsum(120 + 40 * np.sin(2 * np.pi * 9 * tt)) / SR
            y = np.sign(np.sin(ph)) * 0.35 * (0.5 + 0.5 * (rng.random(L) > 0.6)) + bp(nz, 2500, 8000) * 0.4
            y = y * np.minimum(1, tt / 0.01) * np.minimum(1, (D - tt) / 0.1)
        elif kind == 'ekg':        # heart monitor beep
            y = np.sin(2 * np.pi * 1000 * tt) * np.minimum(1, tt / 0.005) * np.minimum(1, (D - tt) / 0.02) * 0.5
        elif kind == 'flat':       # flatline tone
            y = np.sin(2 * np.pi * 1000 * tt) * np.minimum(1, tt / 0.01) * np.minimum(1, (D - tt) / 0.2) * 0.45
        elif kind == 'rain':       # rain bed
            y = bp(nz, 1200, 7000) * 0.5 * np.minimum(1, tt / 0.3) * np.minimum(1, (D - tt) / 0.3) + (rng.random(L) > 0.9985) * 1.0 * 0.4
        elif kind == 'thud':
            f = 120 * np.exp(-tt * 10) + 45; y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9) + lp(nz, 400) * np.exp(-tt * 20) * 0.5
        elif kind == 'slam':
            y = lp(nz, 900) * np.exp(-tt * 18) * 1.6 + np.sin(2 * np.pi * 70 * tt) * np.exp(-tt * 12)
        elif kind == 'sizzle':
            y = bp(nz, 4000, 11000) * (0.4 + 0.6 * (rng.random(L) > 0.97)) * np.minimum(1, tt / 0.02) * np.exp(-tt * 1.8) * 0.9
        # money kit (AH MARKETS cash reel): rip = paper tearing, chomp = dog bite, tape = sticky tape pulled, burp = dog burp,
        # kaching = cash register, woof = big dog bark, rustle = bills shuffled, stamp = rubber stamp on paper
        elif kind == 'rip':
            cr = (rng.random(L) > 0.93) * 1.0; y = bp(nz * (0.4 + cr), 1200, 7000) * np.minimum(1, tt / 0.01) * np.minimum(1, (D - tt) / 0.05) * 1.1
        elif kind == 'chomp':
            y = (lp(nz, 700) * np.exp(-tt * 25) * 1.6 + np.sin(2 * np.pi * 140 * tt) * np.exp(-tt * 30) * 0.8 + bp(nz, 2500, 6000) * np.exp(-tt * 60) * 0.4)
        elif kind == 'tape':
            cr = (rng.random(L) > 0.85) * 1.0; y = bp(nz * cr, 2000, 9000) * np.minimum(1, tt / 0.02) * np.minimum(1, (D - tt) / 0.04) * 0.9
        elif kind == 'burp':
            f = 85 + 25 * np.sin(2 * np.pi * 6 * tt) - 20 * tt / D; ph = 2 * np.pi * np.cumsum(f) / SR
            y = lp(np.tanh(3 * np.sin(ph)) + lp(nz, 400) * 0.6, 900) * np.minimum(1, tt / 0.04) * np.sin(np.pi * np.minimum(1, tt / D)) * 1.4
        elif kind == 'kaching':
            y = (sum(np.sin(2 * np.pi * f * tt) * np.exp(-tt * d) for f, d in ((2093, 3), (2637, 4), (3136, 5))) * 0.35 +
                 np.where(tt < 0.08, nz * np.exp(-tt * 60), 0) * 0.5)
        elif kind == 'woof':
            env1 = np.exp(-((tt - 0.06) / 0.05) ** 2); f = 220 + 160 * np.exp(-tt * 12); ph = 2 * np.pi * np.cumsum(f) / SR
            y = lp(np.tanh(4 * np.sin(ph)) * 0.8 + bp(nz, 500, 2500) * 0.5, 2500) * env1 * 1.5
        elif kind == 'rustle':
            y = bp(nz, 1800, 8000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 9 * tt))) * np.sin(np.pi * tt / D) * 0.7
        elif kind == 'stamp':
            y = lp(nz, 400) * np.exp(-tt * 30) * 1.8 + np.sin(2 * np.pi * 110 * tt) * np.exp(-tt * 25) * 0.8
        elif kind == 'meow':          # cartoon cat: pitch rises then falls, nasal harmonics
            u = tt / D; f = 480 + 380 * np.sin(np.pi * np.minimum(1, u * 1.3)) ** 1.5 - 120 * u; ph = 2 * np.pi * np.cumsum(f) / SR
            y = sum(np.sin(k * ph) / k ** 0.9 for k in range(1, 7)); y = bp(y, 500, 3500) * np.sin(np.pi * u) ** 0.6 * 0.45
        elif kind == 'purr':          # ~26 Hz rumble pulses
            y = lp(nz, 180) * (0.5 + 0.5 * np.sin(2 * np.pi * 26 * tt)) ** 2 * np.minimum(1, tt / 0.2) * np.minimum(1, (D - tt) / 0.3) * 2.2
        else:
            y = nz * 0
        out[i:i + L, 0] += y * g; out[i:i + L, 1] += y * g
    for q0, q1 in cue.get('silence', []):
        out *= env(n, [(0, 1), (q0 - 0.03, 1), (q0, 0.0), (q1, 0.0), (q1 + 0.02, 1), (total, 1)])[:, None]
    # everything outside the final fade
    fi = cue.get('fade_in', 0.6)
    fo = cue.get('fade_out', 2.4)   # loop reels: small fade_out so the end runs straight into frame 1
    out *= env(n, [(0, 0), (fi, 1), (total - fo, 1), (total - min(0.2, fo / 2), 0), (total, 0)])[:, None]
    return out


def main(shots_p, voice, out_wav, dies_p=None):
    shots = json.load(open(shots_p))
    total = sum(b['dur'] for b in shots['beats']) + shots.get('end_card', 0)
    cue = shots.get('sfx')
    if cue and 'dies' in cue: dies = cue['dies']
    else:
        s6 = next(b for b in shots['beats'] if b['shot'] == 6)['start']
        dies = [s6 + v for v in (1.2, 2.9, 3.8, 4.6)]
    bed = build(shots, total, dies, cue=cue)
    bed = np.clip(bed, -1, 1)
    import wave
    tmp = '/tmp/witness_bed.wav'
    with wave.open(tmp, 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((bed * 32767 * 0.8).astype('<i2').tobytes())
    # bed -7 dB, voice ducks the bed hard (10:1), voice compressed + lifted; then the whole mix to -14 LUFS
    fc = ('[1:a]aresample=48000,pan=stereo|c0=c0|c1=c0,apad=whole_dur=%.2f,asplit=2[v][vk];'
          '[0:a]volume=0.45[b0];[b0][vk]sidechaincompress=threshold=0.015:ratio=10:attack=8:release=350[bd];'
          '[v]acompressor=threshold=0.1:ratio=3:attack=5:release=120:makeup=1.6[v2];'
          '[bd][v2]amix=inputs=2:normalize=0:weights=1 1,loudnorm=I=-14:TP=-1.5:LRA=9[o]') % total   # person 20 Dec: voice must sit clearly above music/sfx
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmp, '-i', voice, '-filter_complex', fc, '-map', '[o]',
                    '-ar', '48000', '-t', '%.2f' % total, out_wav], check=True)
    print('wrote', out_wav, round(total, 2), 's')


if __name__ == '__main__':
    main(*sys.argv[1:4])
