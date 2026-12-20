# Sound for "TWO CLICKS": never silent. Dialogue + per-shot beds (water, plane interior, wind, fire, dawn birds) + hits
# (flak, splash, flare pop, MG42 bursts, wrong click, two clicks, shell whistle + blast, struggle splashes) + score.
# usage: python3 -I sound_movie.py MV_DIR OUT.wav
import sys, os, json
import numpy as np, soundfile as sf
MV, OUTW = sys.argv[1], sys.argv[2]
MT = json.load(open(os.path.join(MV, 'mt.json'))); DUR = MT['dur']; SH = {s[2]: (s[0], s[1]) for s in MT['shots']}
SR = 48000; n = int(DUR * SR); tt = np.arange(n) / SR; rng = np.random.default_rng(11)
L = np.zeros(n); R = np.zeros(n)
def lp(x, k):
    k = max(1, int(k)); c = np.cumsum(np.r_[0, x]); y = (c[k:] - c[:-k]) / k; return np.r_[y, np.zeros(len(x) - len(y))]
def hp(x, k): return x - lp(x, k)
def add(t0, sig, g=1.0, pan=0.0):
    s = int(t0 * SR)
    if s >= n: return
    if s < 0: sig = sig[-s:]; s = 0
    m = min(len(sig), n - s); L[s:s + m] += sig[:m] * g * (1 - pan); R[s:s + m] += sig[:m] * g * (1 + pan)
def seg(name, a=0.0, b=0.0): s, e = SH[name]; return s + a, e + b
def bed(t0, t1, sig_fn, g, fade=0.15):
    m = int((t1 - t0) * SR)
    if m <= 0: return
    x = sig_fn(m); e = np.ones(m); k = int(fade * SR); k = min(k, m // 2); e[:k] = np.linspace(0, 1, k); e[-k:] = np.linspace(1, 0, k); add(t0, x * e, g)
noise = lambda m: rng.normal(0, 1, m)
def boom(t0, g=1.0, dec=2.5, pan=0.0, lo=160):
    m = int(3 * SR); a = np.arange(m) / SR; x = lp(noise(m), lo) * np.exp(-a * dec) * 18 + noise(m) * np.exp(-a * 30) * 0.8 + np.sin(2 * np.pi * 42 * a) * np.exp(-a * 3) * 0.8
    add(t0, x, g, pan)
def splash(t0, g=0.5, d=0.7, pan=0.0):
    m = int(d * SR); a = np.arange(m) / SR; x = hp(noise(m), 4) * np.exp(-a * 6) * (1 + 0.5 * np.sin(a * 90)); add(t0, x + lp(noise(m), 60) * np.exp(-a * 8) * 4, g, pan)
def click(t0, g, f=3200, pan=0.0):
    for dt, ff in [(0, f), (0.05, f * 0.8)]:
        m = int(0.03 * SR); a = np.arange(m) / SR; x = (np.sin(2 * np.pi * ff * a) + 0.6 * np.sin(2 * np.pi * ff * 2.7 * a) + noise(m) * 0.5) * np.exp(-a * 220); add(t0 + dt, x, g, pan)

# dialogue
vo, vsr = sf.read(os.path.join(MV, 'vo_full.wav'))
if vo.ndim > 1: vo = vo.mean(1)
vo = np.interp(tt, np.arange(len(vo)) / vsr, vo); L += vo; R += vo

# --- cold open: underwater muffle + heartbeat + water lap + boots wading
a, b = 0, SH['planeA'][0]
bed(a, b, lambda m: lp(noise(m), 300) * 5, 0.25)
for k in range(int(b / 0.75)): m = int(0.12 * SR); x = np.sin(2 * np.pi * 50 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * 25); add(0.3 + k * 0.75, x, 0.5); add(0.45 + k * 0.75, x, 0.3)
for k, t0 in enumerate([2.2, 3.4, 4.0]): splash(t0, 0.25, 0.5, 0.3)
# --- plane: engine roar + rattle, flak, hit, door wind
a, b = SH['planeA'][0], SH['fall'][0]
bed(a, b, lambda m: (lp(np.sign(np.sin(2 * np.pi * 38 * np.arange(m) / SR)) + 0.6 * np.sign(np.sin(2 * np.pi * 38.9 * np.arange(m) / SR)), 30) + lp(noise(m), 20) * 3), 0.35)
for t0 in [a + 1.2, a + 2.9, a + 4.1, a + 6.3]: boom(t0, 0.45, 3.5, rng.uniform(-0.5, 0.5))
boom(SH['planeHit'][0] + 0.7, 1.0, 2.0); m = int(1.2 * SR); add(SH['planeHit'][0] + 0.7, hp(noise(m), 3) * np.exp(-np.arange(m) / SR * 4) * 0.8, 0.6)   # metal shrapnel
bed(SH['planeDoor'][0] + 1.4, SH['fall'][0] + 0.3, lambda m: hp(lp(noise(m), 4), 60) * 3, 0.5)                                                       # door blast of wind
# --- falling: wind + canopy flutter + tracers zip + plane passing
a, b = SH['fall']; bed(a, SH['drop'][1], lambda m: lp(noise(m), 25) * 2.5, 0.35)
for k in range(14): m = int(0.25 * SR); x = hp(noise(m), 3) * np.hanning(m); add(a + 0.3 + k * 0.37, x, 0.18, rng.uniform(-0.8, 0.8))
m = int(5 * SR); add(a, lp(np.sign(np.sin(2 * np.pi * 36 * np.arange(m) / SR)), 25) * np.hanning(m), 0.4)
# --- church fire crackle (church .. drop) and later around the shell fire
def crackle(m):
    x = lp(noise(m), 40) * 2; idx = rng.integers(0, m, m // 900)
    for i in idx: x[i:i + 200] += noise(min(200, m - i)) * np.exp(-np.arange(min(200, m - i)) / 40) * 3
    return x
bed(SH['church'][0], SH['drop'][1], crackle, 0.35)
add(SH['church'][0] + 3.0, lp(noise(int(0.5 * SR)), 10) * np.exp(-np.arange(int(0.5 * SR)) / SR * 6) * 3, 0.5)   # snag
splash(SH['drop'][0] + 1.25, 1.0, 1.2)
# --- field night bed (water lap + crickets-like insects) from flare to dawn
a, b = SH['flare'][0], SH['dawn'][0]
bed(a, b, lambda m: lp(noise(m), 700) * 6 * (0.7 + 0.3 * np.sin(np.arange(m) / SR * 0.7)), 0.2)
# flare: pop + hiss
f0 = SH['flare'][0] + 0.6; add(f0, noise(int(0.08 * SR)) * 0.8, 0.6); bed(f0, SH['mgRun'][1], lambda m: hp(noise(m), 2) * 0.6, 0.12)
# MG42 bursts (very fast ripping) + bullet splashes walking
a = SH['mgRun'][0]
for burst in [(a + 0.1, 1.4), (a + 2.0, 1.2), (a + 3.7, 1.5)]:
    for j in range(int(burst[1] * 20)):
        m = int(0.045 * SR); x = noise(m) * np.exp(-np.arange(m) / SR * 80) + lp(noise(m), 25) * np.exp(-np.arange(m) / SR * 25) * 3; add(burst[0] + j / 20, x, 0.4, -0.3)
        if j % 2: splash(burst[0] + j / 20 + 0.15, 0.15, 0.3, rng.uniform(-0.4, 0.4))
for k in range(9): splash(a + 0.2 + k * 0.6, 0.25, 0.35, 0.2)   # his running steps in water
bed(a, SH['surface'][1], lambda m: hp(lp(noise(m), 3), 80) * (1 + np.sin(np.arange(m) / SR * 7)) * 0.5, 0.15)   # panting
splash(SH['dive'][0] + 0.75, 0.9, 1.0)
bed(SH['dive'][0] + 0.9, SH['surface'][0] + 0.5, lambda m: lp(noise(m), 400) * 8, 0.3)   # underwater
for k in range(6): splash(SH['beamOver'][0] + 0.3 + k * 0.7, 0.18, 0.4, 0.5)                # patrol wading
add(SH['surface'][0] + 0.6, hp(noise(int(0.6 * SR)), 2) * np.hanning(int(0.6 * SR)), 0.4)     # gasp
# clicks: his one click, the WRONG single answer (lower, harsher), standoff breathing
click(SH['click1'][0] + 1.2, 0.6)
click(SH['answer'][0] + 0.35, 0.45, 2500, 0.4)
bed(SH['standoff'][0], SH['shell'][0], lambda m: hp(lp(noise(m), 3), 80) * (1 + np.sin(np.arange(m) / SR * 9)) * 0.35, 0.2)
# fight: grunts (filtered noise bursts) + splashes
f0 = SH['fight'][0]
for k in range(10): splash(f0 + 0.5 + k * 0.35, 0.45, 0.5, rng.uniform(-0.5, 0.5))
for k in range(6): m = int(0.18 * SR); add(f0 + 0.4 + k * 0.65, lp(noise(m), 18) * np.hanning(m) * 4, 0.35)
splash(f0 + 1.5, 0.6, 0.8)   # rifle goes under
# shell: whistle (from gerFace) + blast + water column + ringing
s0 = SH['shell'][0]; m = int(2.6 * SR); a2 = np.arange(m) / SR; add(s0 - 2.35, np.sin(2 * np.pi * np.cumsum(np.linspace(1900, 600, m)) / SR) * np.linspace(0.05, 0.4, m), 0.4)
boom(s0 + 0.25, 1.4, 1.6); splash(s0 + 0.3, 1.0, 2.0)
m = int(5 * SR); add(s0 + 0.4, np.sin(2 * np.pi * 3100 * np.arange(m) / SR) * np.exp(-np.arange(m) / SR * 0.6) * 0.05, 1.0)   # ear ringing
bed(SH['drag'][0], SH['walkAway'][1], crackle, 0.25)
for k in range(6): splash(SH['drag'][0] + 1.6 + k * 0.5, 0.2, 0.4)
click(SH['gerClick'][0] + 0.8, 0.6); click(SH['gerClick'][0] + 1.25, 0.6)
for k in range(6): splash(SH['walkAway'][0] + 0.3 + k * 0.6, 0.15, 0.4, 0.4)
splash(SH['walkAway'][0] + 1.4, 0.1, 0.3)   # the photo lands
# dawn: birds + soft water; his click, two answers
a = SH['dawn'][0]; bed(a, DUR, lambda m: lp(noise(m), 900) * 5, 0.25, 1.0)
for k in range(40):
    t0 = a + rng.uniform(0, DUR - a); m = int(0.15 * SR); f = rng.uniform(2500, 4200); x = np.sin(2 * np.pi * np.cumsum(f + 600 * np.sin(np.arange(m) / SR * 60)) / SR) * np.hanning(m)
    add(t0, x, 0.03, rng.uniform(-0.8, 0.8))
click(a + 3.4, 0.5); click(SH['dawnAnswer'][0] + 0.4, 0.35, 3200, -0.3); click(SH['dawnAnswer'][0] + 0.75, 0.35, 3200, -0.3)
# score: low pulse under the danger, a held chord through the standoff, warm resolve at dawn
def tone(f, d, g, t0, a=2.0, r=3.0, trem=0.0):
    m = int(d * SR); x = np.arange(m) / SR; s = sum(np.sin(2 * np.pi * f * h * x + h) / h for h in (1, 2, 3)) * (1 + trem * np.sin(x * 2 * np.pi * 2))
    e = np.ones(m); ka, kr = int(a * SR), int(r * SR); e[:ka] = np.linspace(0, 1, ka); e[-kr:] *= np.linspace(1, 0, kr); add(t0, s * e, g)
tone(55, SH['dawn'][0], 0.03, 0, 3, 2)
tone(58.3, SH['shell'][0] - SH['answer'][0], 0.03, SH['answer'][0], 1, 0.3, 0.3); tone(110, SH['shell'][0] - SH['answer'][0], 0.015, SH['answer'][0], 2, 0.3)
for f, g in [(65.4, 0.04), (98, 0.03), (130.8, 0.025), (164.8, 0.02), (196, 0.015)]: tone(f, DUR - SH['gerClick'][0], g, SH['gerClick'][0], 3, 3)
mix = np.stack([L, R], 1); mix /= np.max(np.abs(mix)) * 1.05
mix *= np.clip((DUR - tt) / 1.0, 0, 1)[:, None]
sf.write(OUTW, mix, SR); print('ok', OUTW, mix.shape)
