"""Sound design for story4 reels (rule since 12 Dec: every reel has real sound effects, not just voice + music).
All synthesised in code (no sample packs, no Freesound). A story beat may carry
    "sfx": [[name, offset_s, gain, length_s or null (= rest of the beat), arg], ...]
and story.common.mix() lays them under the voice. Names: engine, tracks, blast, whizz, boom_far, gyro, servo, sonar,
klaxon, hiss, bubbles, creak, rumble, radio (arg = the line, spoken by a crew voice through a radio filter)."""
import numpy as np

SR = 48000
RNG = np.random.default_rng(11)


def _t(sec): return np.arange(int(sec * SR)) / SR


def _lpf(x, fc):
    """fast FFT low-pass for long beds"""
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x)).astype(np.float32)


def _bpf(x, lo, hi):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR)
    X *= (1 / (1 + (lo / np.maximum(f, 1)) ** 4)) * (1 / (1 + (f / hi) ** 4)); return np.fft.irfft(X, len(x)).astype(np.float32)


def _norm(x, peak=1.0):
    m = np.abs(x).max() or 1.0; return (x / m * peak).astype(np.float32)


def _fade(x, a=0.02, r=0.05):
    n = len(x); ia, ir = min(n, int(a * SR)), min(n, int(r * SR))
    if ia: x[:ia] *= np.linspace(0, 1, ia)
    if ir: x[-ir:] *= np.linspace(1, 0, ir)
    return x


def _noise(sec): return RNG.standard_normal(int(sec * SR)).astype(np.float32)


# ------------------------------------------------------------------ machines
def engine(sec, f0=36.0, bump=1.5):
    """big diesel at full throttle: firing pulses + harmonics + low rumble, swelling with every bump"""
    t = _t(sec); f = f0 * (1 + 0.05 * np.sin(2 * np.pi * 0.3 * t) + 0.03 * RNG.standard_normal() )
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k ** 0.8 for k in range(1, 9)) + 0.6 * np.sign(np.sin(ph * 0.5)) * 0.4
    x = x + 1.5 * _lpf(_noise(sec), 220)
    x *= 0.75 + 0.25 * np.sin(2 * np.pi * bump * t) ** 2
    return _fade(_norm(_lpf(x.astype(np.float32), 900), 0.9), 0.15, 0.15)


def tracks(sec, rate=11.0):
    """steel track links slapping the drive wheels: a fast irregular metal clatter"""
    n = int(sec * SR); x = np.zeros(n, np.float32); i = 0.0
    click = _bpf(_noise(0.05), 900, 5000) * np.exp(-np.arange(int(0.05 * SR)) / (0.006 * SR))
    while i < n:
        j = int(i); m = min(len(click), n - j); x[j:j + m] += click[:m] * RNG.uniform(0.4, 1.0)
        i += SR / rate * RNG.uniform(0.6, 1.4)
    x += 0.25 * _bpf(_noise(sec), 2000, 7000) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * 3.1 * _t(sec))))
    return _fade(_norm(x, 0.8), 0.05, 0.1)


def blast():
    """main gun: hard crack + chest thump + rolling echo off the hills"""
    sec = 3.0; t = _t(sec)
    crack = _noise(sec) * np.exp(-t / 0.035)
    thump = np.sin(2 * np.pi * (55 * np.exp(-t / 0.4) + 28) * t) * np.exp(-t / 0.35)
    body = _lpf(_noise(sec), 500) * np.exp(-t / 0.5) * 4
    x = crack * 0.9 + thump * 1.4 + body
    y = x.copy(); dark = _lpf(x.astype(np.float32), 1500)
    for d, g in ((0.32, 0.35), (0.71, 0.22), (1.25, 0.12)):          # echoes off the hills
        k = int(d * SR); y[k:] += dark[:len(x) - k] * g
    x = y
    return _fade(_norm(np.tanh(x * 1.5).astype(np.float32), 1.0), 0.0, 0.4)


def whizz(sec=0.45):
    """shell tearing past: rising-then-falling high noise band"""
    t = _t(sec); x = _bpf(_noise(sec), 1500, 6500) * np.sin(np.pi * t / sec) ** 2
    return _fade(_norm(x, 0.7))


def boom_far():
    sec = 2.5; t = _t(sec); x = _lpf(_noise(sec), 300) * np.exp(-t / 0.55) * 3 + np.sin(2 * np.pi * 38 * t) * np.exp(-t / 0.6)
    return _fade(_norm(x.astype(np.float32), 0.9), 0.005, 0.4)


def gyro(sec):
    """gyroscope spinning up to a high whine with a slight wobble"""
    t = _t(sec); f = 520 + 380 * (1 - np.exp(-t / 0.35)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3.01 * ph)) * (0.85 + 0.15 * np.sin(2 * np.pi * 7 * t))
    return _fade(_norm(x.astype(np.float32), 0.5), 0.1, 0.2)


def servo(sec, rate=1.6):
    """gun drive motors whirring back and forth with the bumps"""
    t = _t(sec); f = 210 + 70 * np.sin(2 * np.pi * rate * t); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (2 * ((ph / (2 * np.pi)) % 1) - 1) * (0.5 + 0.5 * np.abs(np.sin(2 * np.pi * rate * t)))
    return _fade(_norm(_lpf(x.astype(np.float32), 1800), 0.6), 0.05, 0.1)


def rumble(sec):
    return _fade(_norm(_lpf(_noise(sec), 120), 0.8), 0.3, 0.3)


# ------------------------------------------------------------------ submarine
def sonar():
    sec = 3.0; t = _t(sec); x = np.sin(2 * np.pi * 1480 * t) * np.exp(-t / 0.08)
    for d, g in ((0.45, 0.5), (0.95, 0.3), (1.6, 0.18)):
        k = int(d * SR); x[k:] += x[:len(x) - k] * g
    return _fade(_norm(x.astype(np.float32), 0.6), 0.002, 0.5)


def klaxon(times=2):
    """dive alarm: two-tone 'ah-oo-gah' horn"""
    out = []
    for _ in range(times):
        t = _t(0.9); f = np.interp(t, [0, 0.25, 0.7, 0.9], [300, 520, 560, 380]); ph = 2 * np.pi * np.cumsum(f) / SR
        x = np.sign(np.sin(ph)) * 0.6 + np.sin(2 * ph) * 0.3; out += [_fade(_lpf(x.astype(np.float32), 2500), 0.03, 0.08), np.zeros(int(0.2 * SR), np.float32)]
    return _norm(np.concatenate(out), 0.7)


def hiss(sec):
    t = _t(sec); x = _bpf(_noise(sec), 2500, 12000) * (1 - np.exp(-t / 0.08)) * (0.7 + 0.3 * np.exp(-t / 1.0))
    return _fade(_norm(x, 0.7), 0.01, 0.3)


def bubbles(sec, rate=25):
    n = int(sec * SR); x = np.zeros(n, np.float32); i = 0.0
    while i < n:
        d = RNG.uniform(0.02, 0.07); t = _t(d); f0 = RNG.uniform(300, 900)
        b = np.sin(2 * np.pi * f0 * (1 + 2.5 * t / d) * t) * np.exp(-t / (d / 3))
        j = int(i); m = min(len(b), n - j); x[j:j + m] += b[:m] * RNG.uniform(0.3, 1.0); i += SR / rate * RNG.uniform(0.3, 1.7)
    return _fade(_norm(x, 0.6), 0.05, 0.2)


def creak(sec=1.6):
    """steel hull groaning under pressure"""
    t = _t(sec); f = 70 + 25 * np.sin(2 * np.pi * 0.7 * t); ph = 2 * np.pi * np.cumsum(f) / SR
    x = (2 * ((ph / (2 * np.pi)) % 1) - 1) * (0.5 + 0.5 * np.sin(np.pi * t / sec)) + 0.4 * _lpf(_noise(sec), 200)
    return _fade(_norm(_bpf(x.astype(np.float32), 60, 900), 0.6), 0.2, 0.3)


# ------------------------------------------------------------------ crew voice
def radio(text, voice='am_michael', speed=1.15):
    """crew line through an intercom: Kokoro voice, telephone band, a little grit, squelch clicks"""
    from explainer import voice as V
    k = V._kokoro()
    a, sr = k.create(text, voice=voice, speed=speed, lang='en-us')
    a = np.asarray(a, np.float32)
    if sr != SR: a = np.interp(np.arange(int(len(a) * SR / sr)) * sr / SR, np.arange(len(a)), a).astype(np.float32)
    a = np.tanh(_bpf(a, 320, 3400) * 3.5) * 0.8
    click = _bpf(_noise(0.03), 1000, 6000) * 0.4
    return _norm(np.concatenate([click, np.zeros(int(0.03 * SR), np.float32), a, click]), 0.9)


MAKE = {'engine': engine, 'tracks': tracks, 'gyro': gyro, 'servo': servo, 'rumble': rumble, 'hiss': hiss, 'bubbles': bubbles}
ONE = {'blast': blast, 'whizz': whizz, 'boom_far': boom_far, 'sonar': sonar, 'klaxon': klaxon, 'creak': creak}


def apply(add, tl, total):
    """add(mono_signal, at_seconds, gain) for every 'sfx' cue in the timeline beats"""
    for x in tl:
        for cue in x.get('sfx') or []:
            name, off, g = cue[0], float(cue[1]), float(cue[2])
            length = cue[3] if len(cue) > 3 and cue[3] else max(0.2, x['dur'] - off)
            try:
                if name in MAKE: sig = MAKE[name](length)
                elif name in ONE: sig = ONE[name]()
                elif name == 'radio': sig = radio(cue[4], *(cue[5:6] or []))
                else: continue
                add(sig, x['start'] + off, g); print('sfx', name, round(x['start'] + off, 2), flush=True)
            except Exception as e:
                print('sfx failed', name, e, flush=True)


# ------------------------------------------------------------------ edit hits (story4/edit.py)
def clank(sec=0.5):
    """steel hull slamming on a bump: metal knock + low thud"""
    t = _t(sec); x = _bpf(_noise(sec), 400, 3500) * np.exp(-t / 0.04)
    for f in (310, 523, 887): x += np.sin(2 * np.pi * f * t) * np.exp(-t / 0.12) * 0.3
    x += np.sin(2 * np.pi * (60 + 80 * np.exp(-t * 30)) * t) * np.exp(-t / 0.15) * 1.2
    return _fade(_norm(x.astype(np.float32), 0.9), 0.001, 0.1)


def whoosh(sec=0.45):
    t = _t(sec); x = _bpf(_noise(sec), 300, 4000) * np.sin(np.pi * t / sec) ** 3
    return _fade(_norm(x, 0.8))


def passby(sec=2.0):
    """tank roaring past the camera: engine swell + doppler drop + track clatter"""
    t = _t(sec); c = sec * 0.4; g = 1 / (1 + ((t - c) / 0.25) ** 2)
    f = 42 * np.where(t < c, 1.08, 0.92); ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph) / k for k in range(1, 7)) * g + _lpf(_noise(sec), 700) * g * 2
    x += tracks(sec, 14) * g * 0.8
    return _fade(_norm(x.astype(np.float32), 1.0), 0.05, 0.3)


def heart(sec):
    n = int(sec * SR); x = np.zeros(n, np.float32); k = 0.0
    while k * SR < n:
        for d, g in ((0, 1.0), (0.17, 0.6)):
            i = int((k + d) * SR); ln = int(0.25 * SR); tt = _t(0.25)
            b = np.sin(2 * np.pi * (40 + 40 * np.exp(-tt * 30)) * tt) * np.exp(-tt * 14) * g
            if i < n: x[i:i + ln] += b[:n - i]
        k += 0.8
    return _norm(x, 0.9)


def clunk(sec=0.6):
    """turret stopping: heavy mechanical clunk"""
    t = _t(sec); x = np.sin(2 * np.pi * (90 + 60 * np.exp(-t * 40)) * t) * np.exp(-t / 0.12) + _bpf(_noise(sec), 200, 1500) * np.exp(-t / 0.03)
    return _fade(_norm(x.astype(np.float32), 0.9), 0.001, 0.1)


def riser(sec):
    sec = min(max(sec, 0.6), 3.0); t = _t(sec); f = 180 * (6 ** (t / sec)); ph = 2 * np.pi * np.cumsum(f) / SR
    x = np.sin(ph) * 0.4 + _bpf(_noise(sec), 500, 6000) * 0.5
    return _norm((x * (t / sec) ** 2).astype(np.float32), 0.7)


def beep(sec=0.12):
    t = _t(0.12); x = np.sin(2 * np.pi * 1760 * t) * (t < 0.09)
    return _fade(_norm(x.astype(np.float32), 0.5), 0.003, 0.02)


def debris(sec=1.5):
    n = int(sec * SR); x = np.zeros(n, np.float32)
    for _ in range(18):
        i = int(RNG.uniform(0, sec - 0.1) * SR); c = clank(0.15) * RNG.uniform(0.1, 0.5); x[i:i + len(c)] += c[:n - i]
    return _norm(x, 0.7)


def make(name, length):
    """one cue -> mono signal (None for unknown names)"""
    if name in MAKE or name in ('heart', 'riser'): return {'heart': heart, 'riser': riser}.get(name, MAKE.get(name))(length)
    if name in ONE: return ONE[name]()
    f = {'clank': clank, 'whoosh': whoosh, 'passby': passby, 'clunk': clunk, 'beep': beep, 'debris': debris}.get(name)
    return f() if f else None
