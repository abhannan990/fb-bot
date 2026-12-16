# Sound for "CRICKET": dialogue + night ambience (wind, real crickets), C-47 drone, flak, MG burst, bush rustle,
# brass clicker click-clacks, footsteps, low tension score that resolves at the end.  usage: python3 -I sound_movie.py MV_DIR OUT.wav
import sys, os, json
import numpy as np, soundfile as sf
MV, OUTW = sys.argv[1], sys.argv[2]
MT = json.load(open(os.path.join(MV, 'mt.json'))); DUR = MT['dur']; SH = {s[2]: s[0] for s in MT['shots']}
SR = 48000; n = int(DUR * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(11)
L = np.zeros(n); R = np.zeros(n)
def lp(x, k):
    k = max(1, int(k)); c = np.cumsum(np.r_[0, x]); y = (c[k:] - c[:-k]) / k; return np.r_[y, np.zeros(len(x) - len(y))]
def add(t0, sig, g=1.0, pan=0.0):
    s = int(t0 * SR)
    if s >= n: return
    if s < 0: sig = sig[-s:]; s = 0
    m = min(len(sig), n - s); L[s:s + m] += sig[:m] * g * (1 - pan) ; R[s:s + m] += sig[:m] * g * (1 + pan)
def env(m, a=0.01, r=0.2):
    e = np.ones(m); ka, kr = int(a * SR), int(r * SR); e[:ka] = np.linspace(0, 1, ka) if ka else 1; e[-kr:] *= np.linspace(1, 0, kr) if kr else 1; return e

# dialogue (centre)
vo, vsr = sf.read(os.path.join(MV, 'vo_full.wav'))
if vo.ndim > 1: vo = vo.mean(1)
vo = np.interp(tt, np.arange(len(vo)) / vsr, vo); L += vo * 1.0; R += vo * 1.0

# night bed: wind (slow filtered noise) + field crickets (4.6 kHz chirp trains), lower under dialogue
wind = lp(rng.normal(0, 1, n), 900) * 6 * (0.6 + 0.4 * np.sin(tt * 0.23)); add(0, wind, 0.10, -0.2); add(0, np.roll(wind, 30000), 0.10, 0.2)
for k in range(260):
    t0 = rng.uniform(4, DUR); f = rng.uniform(4300, 5000); pan = rng.uniform(-0.8, 0.8); g = rng.uniform(0.004, 0.012)
    m = int(0.012 * SR); ch = np.sin(2 * np.pi * f * np.arange(m) / SR) * np.hanning(m)
    for j in range(rng.integers(2, 5)): add(t0 + j * 0.045, ch, g, pan)

# C-47 drone in the sky shot (beating radial engines) fading as the planes pass
d = int(13 * SR); td = np.arange(d) / SR
eng = sum(np.sign(np.sin(2 * np.pi * f * td)) * w for f, w in [(38, 0.5), (38.7, 0.5), (76, 0.25)])
eng = lp(eng, 40) * np.clip(np.minimum(td / 1.5, (13 - td) / 4), 0, 1) * (0.6 + 0.4 * np.sin(td * 0.9))
add(0, eng, 0.22, -0.5); add(0.4, eng, 0.16, 0.5)
for b in [3.2, 5.1, 6.0, 8.4, 9.9, 15.5]:   # distant flak thumps
    m = int(1.5 * SR); x = lp(rng.normal(0, 1, m), 120) * np.exp(-np.arange(m) / SR * 3) * 14; add(b, x, 0.35, rng.uniform(-0.6, 0.6))
add(12.0, lp(rng.normal(0, 1, int(4 * SR)), 25) * np.sin(np.linspace(0, np.pi, int(4 * SR))) * 2, 0.12)   # canopy flutter on the way down
m = int(0.7 * SR); add(16.8, lp(rng.normal(0, 1, m), 8) * np.exp(-np.arange(m) / SR * 6) * 1.5, 0.35)        # landing in the branches

# flak shot: MG42 burst (very fast) + close flak hit
f0 = SH['flak']
for j in range(22):
    m = int(0.05 * SR); x = rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 90) + lp(rng.normal(0, 1, m), 20) * np.exp(-np.arange(m) / SR * 30) * 3
    add(f0 + 0.55 + j * 0.05, x, 0.35, 0.4)
m = int(2.5 * SR); add(f0 + 2.8, lp(rng.normal(0, 1, m), 160) * np.exp(-np.arange(m) / SR * 2.2) * 18 + rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 25) * 0.6, 0.5, -0.3)

# bush rustle (field shot at ~2.2 s), a softer one in field2
def rustle(t0, d, g):
    m = int(d * SR); x = rng.normal(0, 1, m) - lp(rng.normal(0, 1, m), 6); x *= np.abs(np.sin(np.arange(m) / SR * 2 * np.pi * 7)) * np.hanning(m); add(t0, x, g, 0.15)
rustle(SH['field'] + 1.6, 1.4, 0.16); rustle(SH['field2'] + 2.0, 0.6, 0.05); rustle(SH['stranger'] + 0.2, 1.4, 0.12)

# the brass cricket: click (press) + clack (release) = two sharp tinny transients
def clack(t0, g, pan=0.0):
    for dt, f in [(0, 3200), (0.05, 2600)]:
        m = int(0.03 * SR); a = np.arange(m) / SR; x = (np.sin(2 * np.pi * f * a) + 0.6 * np.sin(2 * np.pi * f * 2.7 * a) + rng.normal(0, 0.5, m)) * np.exp(-a * 220)
        add(t0 + dt, x, g, pan)
clack(SH['click1'] + 0.7, 0.55)
c2 = SH['click2']; clack(c2 + 1.0, 0.25, 0.2); clack(c2 + 1.32, 0.25, 0.2)   # two answers, from the field
clack(SH['toy'] + 3.4, 0.06)                                                  # thumb fidget
# footsteps of the stranger in wet grass
for j in range(9): m = int(0.12 * SR); add(SH['stranger'] + 1.4 + j * 0.55, lp(rng.normal(0, 1, m), 10) * np.hanning(m) * 2, 0.10, 0.1)
# rifle bolt/grip rattle when the private aims
m = int(0.08 * SR); add(SH['pvtRifle'] + 0.3, rng.normal(0, 1, m) * np.exp(-np.arange(m) / SR * 60), 0.10, -0.2)

# score: low string-like drone that tightens until the two clicks, then a warm major chord over the crane
def tone(f, d, g, t0, a=2.0, r=3.0):
    m = int(d * SR); x = np.arange(m) / SR; s = sum(np.sin(2 * np.pi * f * h * x + h) / h for h in (1, 2, 3)) * (1 + 0.004 * np.sin(x * 5))
    add(t0, s * env(m, a, r), g)
tone(55, 40, 0.035, 0, 6, 4); tone(82.4, 40, 0.02, 2, 6, 4)
tone(55, 42, 0.04, 40, 1, 3); tone(58.3, 40, 0.025, 46, 4, 2)                 # minor second: tension
tone(110, 18, 0.015, 66, 3, 2); tone(116.5, 16, 0.015, 68, 3, 1)
for f, g in [(65.4, 0.04), (98, 0.03), (130.8, 0.025), (164.8, 0.02), (196, 0.015)]: tone(f, DUR - SH['crane'] + 4, g, SH['crane'] - 4, 3, 2.5)   # C major lift
tone(61.7, 24, 0.03, 84, 2, 6)

mix = np.stack([L, R], 1); mix /= np.max(np.abs(mix)) * 1.05
fo = np.clip((DUR - tt) / 1.0, 0, 1)[:, None]; mix *= fo
sf.write(OUTW, mix, SR); print('ok', OUTW, mix.shape)
