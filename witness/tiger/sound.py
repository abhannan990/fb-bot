# Music + sound design for "How the Tiger Tank Actually Worked" (all synthesised, no samples, no AI).
# python3 sound.py OUT.wav [duration]  -> stereo 48 kHz music+sfx stem (voice is mixed later with ffmpeg)
import json, sys, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve

SR = 48000
HERE = os.path.dirname(os.path.abspath(__file__))
L = json.load(open(os.path.join(HERE, 'lines.json')))
T = lambda i: L[i]['t0']
E = lambda i: L[i]['t1']
DUR = float(sys.argv[2]) if len(sys.argv) > 2 else 490.6
N = int(DUR * SR)
mus = np.zeros((N, 2)); sfx = np.zeros((N, 2)); amb = np.zeros((N, 2))
rng = np.random.default_rng(7)

def lp(x, f, o=2): return sosfilt(butter(o, f, 'low', fs=SR, output='sos'), x, axis=0)
def hp(x, f, o=2): return sosfilt(butter(o, f, 'high', fs=SR, output='sos'), x, axis=0)
def bp(x, a, b, o=2): return sosfilt(butter(o, [a, b], 'band', fs=SR, output='sos'), x, axis=0)
def noise(n): return rng.standard_normal(n)
def env(n, a, d):
    t = np.arange(n) / SR
    return np.minimum(1, t / max(a, 1e-4)) * np.exp(-t / d)
def put(buf, t, x, g=1.0, pan=0.0):
    i = int(t * SR)
    if i >= N: return
    if x.ndim == 1: x = np.stack([x * (1 - max(0, pan)), x * (1 + min(0, pan))], 1)
    j = min(N, i + len(x)); buf[max(0, i):j] += g * x[max(0, -i):j - i]
IR = None
def reverb(x, sec=2.2, mix=0.35):
    global IR
    n = int(sec * SR); ir = noise(n) * np.exp(-np.arange(n) / SR / (sec / 5))
    ir = np.stack([lp(ir, 5000), lp(np.roll(ir, 997), 5000)], 1); ir /= np.abs(ir).sum(0) ** 0.5 * 4
    if x.ndim == 1: x = np.stack([x, x], 1)
    w = np.stack([fftconvolve(x[:, k], ir[:, k])[:len(x) + n] for k in range(2)], 1)
    out = np.zeros_like(w); out[:len(x)] = x * (1 - mix); return out + w * mix

# ---------------- sound effects ----------------
def cannon(big=1.0, far=0.0):
    n = int(3.5 * SR); t = np.arange(n) / SR
    thump = np.sin(2 * np.pi * (38 + 60 * np.exp(-t * 18)) * t) * np.exp(-t * 4.5)
    crack = hp(noise(n), 300) * env(n, 0.0005, 0.04 * big)
    body = lp(noise(n), 900 - 500 * far) * env(n, 0.002, 0.35 * big)
    x = 1.0 * thump + 0.5 * crack * (1 - far) + 0.9 * body
    x = reverb(x, 3.0 if far else 2.4, 0.3 + 0.3 * far); return x * big
def ricochet():
    n = int(1.3 * SR); t = np.arange(n) / SR
    f = 3200 * np.exp(-t * 1.6) + 700
    ping = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 3.2)
    clang = sum(np.sin(2 * np.pi * fr * t) * np.exp(-t * dk) for fr, dk in [(523, 6), (1180, 9), (2290, 12)])
    hit = bp(noise(n), 1500, 7000) * env(n, 0.0003, 0.03)
    return reverb(0.35 * ping + 0.5 * clang + 1.2 * hit, 1.8, 0.3)
def explosion(size=1.0):
    n = int(5 * SR); t = np.arange(n) / SR
    rumble = lp(noise(n), 160, 4) * env(n, 0.01, 1.2 * size) * 3
    blast = lp(noise(n), 2500) * env(n, 0.001, 0.25)
    sub = np.sin(2 * np.pi * (30 + 40 * np.exp(-t * 6)) * t) * np.exp(-t * 2.5)
    crackle = (rng.random(n) > 0.9985) * rng.standard_normal(n) * 6 * np.exp(-t * 0.9)
    return reverb(rumble + 0.7 * blast + 1.2 * sub + hp(crackle, 1500) * 0.4, 3.0, 0.3) * size
def engine(dur, f0=28, f1=None, rough=0.4):
    n = int(dur * SR); t = np.arange(n) / SR
    f = np.full(n, f0) if f1 is None else np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = sum(np.sin(k * ph + k) / k ** 0.8 for k in range(1, 12))
    x *= 1 + rough * lp(noise(n), 25)
    x = lp(x, 500) + 0.15 * lp(noise(n), 300) * (1 + np.sin(ph * 0.5))
    fade = np.minimum(1, np.minimum(t / 0.8, (dur - t) / 0.8)); return x * fade * 0.5
def whine(dur, f0=420, f1=520):
    n = int(dur * SR); t = np.arange(n) / SR; f = np.linspace(f0, f1, n)
    ph = 2 * np.pi * np.cumsum(f) / SR
    x = 0.4 * np.sin(ph) + 0.2 * np.sin(2.01 * ph) + 0.25 * bp(noise(n), 900, 2500) * (1 + np.sin(ph / 12)) ** 2 / 4
    fade = np.minimum(1, np.minimum(t / 0.3, (dur - t) / 0.3)); return x * fade
def whoosh(dur=1.0, rise=True):
    n = int(dur * SR); t = np.arange(n) / SR; out = np.zeros(n); k = 0
    for i in range(0, n, 2400):
        fr = 300 + 3000 * ((i / n) if rise else (1 - i / n)); seg_ = noise(2400 + 1200)
        s = bp(seg_, fr * 0.7, fr * 1.3)[1200:]; j = min(n, i + 2400); out[i:j] = s[:j - i]
    shape = np.sin(np.pi * np.clip(t / dur, 0, 1)) ** 2; return out * shape * 0.8
def boom_hit():
    n = int(4 * SR); t = np.arange(n) / SR
    x = np.sin(2 * np.pi * (45 + 50 * np.exp(-t * 10)) * t) * np.exp(-t * 1.8) + 0.3 * lp(noise(n), 400) * env(n, 0.002, 0.3)
    return reverb(x, 3.5, 0.4)
def tick():
    n = int(0.03 * SR); return hp(noise(n), 3000) * env(n, 0.0002, 0.004)
def ding():
    n = int(2 * SR); t = np.arange(n) / SR
    return reverb(sum(np.sin(2 * np.pi * f * t) * np.exp(-t * d) for f, d in [(1320, 2.5), (1760, 3), (2640, 4)]) * 0.3, 1.5, 0.3)
def clack():
    n = int(0.35 * SR); t = np.arange(n) / SR
    return (lp(noise(n), 1800) * env(n, 0.0005, 0.03) + np.sin(2 * np.pi * 180 * t) * np.exp(-t * 30)) * 0.8
def pop():
    n = int(0.12 * SR); t = np.arange(n) / SR; f = 500 + 900 * np.exp(-t * 40)
    return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 35) * 0.5
def bubble():
    n = int(0.25 * SR); t = np.arange(n) / SR; f0 = rng.uniform(300, 900)
    return np.sin(2 * np.pi * np.cumsum(f0 * (1 + 2 * t)) / SR) * np.exp(-t * 25) * 0.4
def scratch(dur):
    n = int(dur * SR); x = bp(noise(n), 2500, 7000) * (0.5 + 0.5 * np.abs(np.sin(np.arange(n) / SR * 2 * np.pi * 3.3)))
    return x * 0.12
def clunk():
    n = int(0.6 * SR); t = np.arange(n) / SR
    return reverb(np.sin(2 * np.pi * 90 * t) * np.exp(-t * 18) + 0.6 * lp(noise(n), 1200) * env(n, 0.0005, 0.02), 0.8, 0.2)

def wind(dur, c=500, g=0.3):
    n = int(dur * SR); w = lp(noise(n), c) * (0.6 + 0.4 * lp(noise(n), 0.4) * 8).clip(0.2, 1.6)
    t = np.arange(n) / SR; fade = np.minimum(1, np.minimum(t / 2, (dur - t) / 2))
    return np.stack([w, np.roll(w, 4000)], 1) * fade[:, None] * g
def room(dur, g=0.06):
    n = int(dur * SR); x = lp(noise(n), 220) + 0.3 * np.sin(2 * np.pi * 50 * np.arange(n) / SR) * 0.1
    t = np.arange(n) / SR; fade = np.minimum(1, np.minimum(t / 1, (dur - t) / 1)); return x * fade * g

CH = [0, 38.8, 85.2, 130.5, 172.7, 224.5, 280.7, 314.1, 353.4, 390.2, 417.9, 464.4, DUR]

# ---- chapter transitions: whoosh into a low hit on each title card
for c in CH[1:12]:
    put(sfx, c - 0.9, whoosh(1.0), 0.35); put(sfx, c + 0.05, boom_hit(), 0.55)

# ---- teaser 0-2.9 s: slow-motion shell (deep whoosh + low whine), cut to silence-hit at 2.9
put(sfx, 0.0, whoosh(2.9, rise=False) * 1.2, 0.5); put(sfx, 0.0, whine(2.9, 140, 95), 0.25); put(sfx, 2.85, boom_hit(), 0.5)
# ---- ch1 cold open
amb_ = wind(CH[1] + 1, 400, 0.18); put(amb, 0, amb_)
put(sfx, 0, engine(CH[1] - 1, 26), 0.2, -0.2)
FIRE_S = T(1) - 0.75; HIT = T(1) + 0.3; TURN0 = T(2); TURN1 = E(2) + 0.2; FIRE_T = E(3) + 0.25
put(sfx, FIRE_S, cannon(0.7, 0.4), 0.7, 0.4); put(sfx, HIT, ricochet(), 0.9)
put(sfx, TURN0, whine(TURN1 - TURN0, 380, 440), 0.25)
put(sfx, FIRE_T, cannon(1.3), 1.0); put(sfx, FIRE_T + 0.1, explosion(1.2), 0.9, 0.4)
put(sfx, FIRE_T + 0.4, wind(14, 1500, 0.06))  # fire crackle bed
# ---- ch2 1941 snow
put(amb, CH[1], wind(CH[2] - CH[1], 700, 0.22))
for h in [T(8) + 1.4, T(8) + 2.6, T(8) + 3.7]:
    put(sfx, h - 0.5, cannon(0.6, 1.0), 0.5, -0.5); put(sfx, h, ricochet(), 0.7, 0.2)
put(sfx, T(9) - 1, engine(E(9) + 3 - T(9), 34, 40, 0.6), 0.45, 0.3)
put(sfx, T(13) - 0.2, engine(E(13) - T(13) + 2, 27), 0.3)
# ---- ch3 armour
put(amb, CH[2], np.stack([room(CH[3] - CH[2])] * 2, 1))
for s in [E(21) - 5.6, E(21) - 4.2, T(22) - 0.2, T(22) + 1.3]:
    put(sfx, s, ricochet(), 0.75, rng.uniform(-0.4, 0.4))
for i in range(15, 23): put(sfx, T(i), pop(), 0.5)
# ---- ch4 the gun
put(amb, CH[3], np.stack([room(CH[4] - CH[3])] * 2, 1))
FIRE = T(27) + 4.2; IMP = FIRE + 1.2
put(sfx, FIRE, cannon(1.3), 1.0); put(sfx, IMP, explosion(0.8), 0.6, 0.3)
put(sfx, T(28) + 1.0, clunk(), 0.6); put(sfx, T(28) + 2.2, clunk(), 0.5)
# ---- ch5 engine + steering
put(sfx, T(31) - 0.5, engine(T(37) - T(31) + 0.5, 22, 30, 0.3), 0.18)
for k in range(4): put(sfx, T(33) + 0.8 + k * 1.1, clunk(), 0.45)
put(sfx, T(37) - 0.2, engine(CH[5] - T(37) + 0.2, 30, 42, 0.5), 0.28)
put(amb, T(37), wind(CH[5] - T(37), 900, 0.12))
# ---- ch6 wheels + rail
put(amb, CH[5], wind(CH[6] - CH[5], 600, 0.14))
put(sfx, T(42) - 0.1, engine(CH[6] - T(42), 20, 20, 0.2), 0.12)
t = T(42); k = 0
while t < CH[6] - 0.5:
    put(sfx, t, clack(), 0.35, 0.3 if k % 2 else -0.3); t += 0.28 if k % 2 == 0 else 0.95; k += 1
for i in range(45, 47): put(sfx, T(i) + 0.4, clunk(), 0.5)
# ---- ch7 underwater
n7 = CH[7] - CH[6]; water = lp(noise(int(n7 * SR)), 350) * 0.25
put(amb, CH[6], np.stack([water, np.roll(water, 3000)], 1))
for t in np.arange(T(49), E(50), 0.18): put(sfx, t + rng.uniform(0, 0.15), bubble(), 0.5, rng.uniform(-0.5, 0.5))
put(sfx, T(48), engine(E(50) - T(48), 24, 24, 0.3), 0.3)
# ---- ch8 crew + slow turret
put(amb, CH[7], np.stack([room(CH[8] - CH[7], 0.08)] * 2, 1))
for i in range(52, 56): put(sfx, T(i), pop(), 0.4)
put(sfx, T(56), whine(E(58) - T(56), 300, 330), 0.22)
put(sfx, T(57), engine(E(58) - T(57) + 1, 36, 40, 0.6), 0.35, 0.6)
for k in range(int(E(58) - T(57))): put(sfx, T(57) + k, tick() * 3, 0.5)
# ---- ch9 price
put(amb, CH[8], np.stack([room(CH[9] - CH[8])] * 2, 1))
for t in np.arange(T(60) + 0.3, T(60) + 3.0, 0.05): put(sfx, t, tick(), 0.6)
put(sfx, T(60) + 3.0, ding(), 0.6)
for k in range(3): put(sfx, T(61) + 0.3 + k * 0.6, engine(2.5, 30, 30), 0.15)
for t in np.arange(T(63) + 2.2, T(63) + 5.5, 0.04): put(sfx, t, tick(), 0.25)
for k in range(3): put(sfx, T(63) + 0.3 + k * 0.25, pop(), 0.5)
# ---- ch10 manual
put(amb, CH[9], np.stack([room(CH[10] - CH[9], 0.05)] * 2, 1))
put(sfx, CH[9] + 1, scratch(CH[10] - CH[9] - 2), 0.6)
for i in range(65, 68): put(sfx, T(i) + 0.5, pop(), 0.4)
# ---- ch11 Tiger 131
put(amb, CH[10], wind(T(72) - CH[10], 800, 0.18))
SH = T(70) + 4.2
put(sfx, SH - 0.25, cannon(0.9, 0.5), 0.8, -0.5); put(sfx, SH, ricochet(), 1.0); put(sfx, SH + 0.05, clunk(), 0.9)
put(amb, T(72), np.stack([room(CH[11] - T(72), 0.07)] * 2, 1))
put(sfx, T(73) + 1.0, engine(E(73) - T(73) + 1, 22, 30, 0.4), 0.25)
# ---- ch12 dusk
put(amb, CH[11], wind(DUR - CH[11], 450, 0.14))
put(sfx, CH[11] + 1, engine(E(77) - CH[11] + 1, 24, 24, 0.3), 0.25, -0.4)
put(sfx, T(76) + 2.0, boom_hit(), 0.7)

# ---------------- music: dark low strings pad + pulse ----------------
def saw(f, n):
    ph = np.cumsum(np.full(n, f)) / SR; return 2 * (ph % 1) - 1
def pad(notes, dur, g=0.1):
    n = int(dur * SR); t = np.arange(n) / SR; x = np.zeros(n)
    for f in notes:
        for d in (-0.12, 0.0, 0.13): x += saw(f * 2 ** (d / 12), n)
    x = lp(x, 700) * (1 + 0.15 * np.sin(2 * np.pi * 0.2 * t))
    a = np.minimum(1, np.minimum(t / 1.5, (dur - t) / 1.5)).clip(0); return x * a * g
def drum(g=1.0):
    n = int(1.2 * SR); t = np.arange(n) / SR
    return (np.sin(2 * np.pi * (55 + 40 * np.exp(-t * 25)) * t) * np.exp(-t * 6) + 0.3 * lp(noise(n), 300) * env(n, 0.001, 0.05)) * g
NOTE = lambda s: 440 * 2 ** ((s - 69) / 12)
# progressions (midi roots, minor triads in low register)
prog_dark = [[38, 45, 50, 53], [34, 41, 46, 50], [41, 48, 53, 57], [36, 43, 48, 52]]  # Dm Bb F C
prog_wonder = [[41, 48, 53, 57], [36, 43, 48, 55], [38, 45, 50, 53], [34, 41, 46, 53]]
moods = {1: ('dark', 1.0, True), 2: ('dark', 0.8, False), 3: ('wonder', 0.7, False), 4: ('dark', 0.8, True), 5: ('wonder', 0.7, True),
         6: ('wonder', 0.6, False), 7: ('wonder', 0.7, False), 8: ('dark', 0.7, True), 9: ('dark', 0.6, False), 10: ('wonder', 0.5, False),
         11: ('dark', 0.8, True), 12: ('wonder', 0.9, True)}
BAR = 4.0
for c in range(1, 13):
    a, b = CH[c - 1], CH[c]
    kind, lvl, pulse = moods[c]; prog = prog_dark if kind == 'dark' else prog_wonder
    t = a; k = 0
    while t < b - 0.5:
        d = min(BAR + 1.5, b - t + 1.0)
        put(mus, t, reverb(pad([NOTE(m) for m in prog[k % 4]], d, 0.05 * lvl), 2.5, 0.4))
        if pulse:
            for q in range(8):
                tq = t + q * 0.5
                if tq < b - 0.6: put(mus, tq, drum(0.25 * lvl * (1.3 if q % 4 == 0 else 0.7)))
        t += BAR; k += 1
# ending swell
put(mus, CH[11] + 9, reverb(pad([NOTE(m) for m in [38, 45, 50, 57, 62]], DUR - CH[11] - 9, 0.07), 3, 0.5))

# duck music + ambience under the voice
duck = np.ones(N)
for l in L:
    i0, i1 = int((l['t0'] - 0.15) * SR), int((l['t1'] + 0.25) * SR); duck[max(0, i0):min(N, i1)] = 0.55
duck = lp(duck, 3)
mix = mus * duck[:, None] + amb * (0.6 + 0.4 * duck[:, None]) + sfx * 0.9
# soft clip and normalise to -3 dBFS peak
mix = np.tanh(mix * 1.2) / 1.2; mix /= np.abs(mix).max() / 0.7
import wave
out = sys.argv[1]
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
w.writeframes((mix * 32767).astype('<i2').tobytes()); w.close(); print('wrote', out, DUR)
