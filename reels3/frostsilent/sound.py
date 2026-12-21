"""Sound for the FROZEN no-narration Military Short sample (Russia, winter 1941) -> reels3/frostsilent/audio/mix.wav  (21 Dec 2026)
python3 reels3/frostsilent/sound.py
No voice: the story is told by sound. Recordings: vb/sfx_rec (engine, fire, explosions) + reels3/sfx_oga (wind "Breeze" by Sharm CC-BY 3.0,
snow steps CC0, metal hits CC0, music "November Snow" by cynicmusic CC0). Credits in CREDITS.txt there. Crank whine is synthesised.
"""
import os, re, subprocess
import numpy as np
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
SR = 44100
src = open(os.path.join(ROOT, 'src/timing.js')).read(); BE = eval(re.search(r'BEATS = (\[.*?\]);', src, re.S).group(1))
B = [b[0] for b in BE]; DU = [b[1] - b[0] for b in BE]; END = BE[-1][1]
REC, OGA = os.path.join(REPO, 'vb/sfx_rec'), os.path.join(REPO, 'reels3/sfx_oga')
def load(p, start=0.0, dur=None):
    cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(start), '-i', p] + (['-t', str(dur)] if dur else []) + ['-ac', '2', '-ar', str(SR), '-f', 'f32le', '-']
    a = np.frombuffer(subprocess.run(cmd, capture_output=True, check=True).stdout, np.float32).reshape(-1, 2).copy(); pk = np.abs(a).max() or 1.0; return a / pk
N = int((END + 0.4) * SR); fx = np.zeros((N, 2), np.float32); mus = np.zeros((N, 2), np.float32)
def put(buf, a, at, gain=1.0, fade=0.01, length=None):
    i = int(at * SR); a = a if length is None else a[:int(length * SR)]
    if i >= N or len(a) == 0: return
    a = a[:N - i].copy(); f = max(1, int(fade * SR)); a[-f:] *= np.linspace(1, 0, min(f, len(a)))[:, None]; buf[i:i + len(a)] += a * gain
def loop(buf, a, t0, t1, gain, fade=0.3):
    n = int((t1 - t0) * SR); rep = np.tile(a, (n // len(a) + 2, 1))[:n].copy(); f = int(fade * SR)
    if f and n > 2 * f: rep[:f] *= np.linspace(0, 1, f)[:, None]; rep[-f:] *= np.linspace(1, 0, f)[:, None]
    put(buf, rep, t0, gain, fade=0.01)
def env(buf, t0, t1, g0, g1):   # gain ramp on a region already written
    i0, i1 = int(t0 * SR), min(N, int(t1 * SR)); buf[i0:i1] *= np.linspace(g0, g1, i1 - i0)[:, None]
eng, expl, dexp, fire = (load(os.path.join(REC, f)) for f in ['engine_heavy.wav', 'explosion.wav', 'distant_expl.wav', 'fire.ogg'])
wind = load(os.path.join(OGA, 'wind_0.ogg')); step = load(os.path.join(OGA, 'SnowWalk.ogg'))
mh = [load(os.path.join(OGA, f'metal_hit_0{i}.ogg')) for i in (1, 2, 3, 4, 5)]; slam = load(os.path.join(OGA, 'metal_slam_01.ogg'))
rng = np.random.default_rng(3)
def whine(dur, f0, f1, gain=0.25):   # inertia starter: flywheel whine rising with the crank, plus gear rasp
    n = int(dur * SR); t = np.arange(n) / SR; f = f0 + (f1 - f0) * (t / dur) ** 1.3; ph = 2 * np.pi * np.cumsum(f) / SR
    s = 0.6 * np.sin(ph) + 0.25 * np.sin(2 * ph + 0.3) + 0.12 * np.sin(3.01 * ph); s += 0.25 * rng.standard_normal(n) * (0.5 + 0.5 * np.sin(ph * 0.25))
    a = np.clip(t / 0.15, 0, 1) * gain; s = (s * a).astype(np.float32); return np.stack([s, s], 1)

# wind under everything, gusting harder in the wide shots; fire crackle whenever we are near the straw
loop(fx, wind, 0, END, 0.5, 0.4); env(fx, 0, END, 1, 1)
put(fx, dexp, 0.02, 0.35)                          # whump: the straw catches
loop(fx, fire, 0, B[1] + 0.3, 0.55, 0.15); loop(fx, fire, B[1], B[2], 0.15, 0.2); loop(fx, fire, B[2], B[3] + 0.2, 0.5, 0.2)
loop(fx, fire, B[7], END, 0.45, 0.4)
for k in range(8): put(fx, step, B[1] + 0.2 + k * 0.33, 0.35, length=0.25)   # stamping in the snow
# crank 1: whine rises, clicks each turn; 2: cough - one bark from the engine, then dead silence; 3: faster, catches, roars
put(fx, whine(DU[3] + 0.9, 70, 260, 0.22), B[3])
for k in range(int((DU[3] + 0.8) / 1.14)): put(fx, mh[k % 5], B[3] + 0.3 + k * 1.14, 0.12)
put(fx, eng, B[4] + 0.35, 0.95, fade=0.25, length=0.55); put(fx, slam, B[4] + 0.36, 0.3); put(fx, eng, B[4] + 0.75, 0.35, fade=0.2, length=0.25)
put(fx, whine(1.75, 120, 520, 0.26), B[5] - 0.05)
tR = B[5] + 1.7; put(fx, expl, tR, 0.35); put(fx, slam, tR + 0.02, 0.4)
loop(fx, eng, tR, END + 0.3, 0.9, 0.05); env(fx, tR + 2.0, END, 1, 0.55)
for k in range(6): put(fx, mh[(k + 2) % 5], tR + 0.05 + k * 0.09, 0.08)   # snow and loose kit rattling off the deck
# music: November Snow (CC0) low and lonely, lifts when the engine catches, fades at the loop point
m = load(os.path.join(OGA, 'november_snow.ogg'), 0.0, END + 1); f0 = int(1.0 * SR); m[:f0] *= np.linspace(0, 1, f0)[:, None]; put(mus, m, 0, 0.55, fade=1.5, length=END)
env(mus, B[3], B[5], 1, 0.55); env(mus, B[5], tR, 0.55, 0.55); env(mus, tR, tR + 1.5, 0.55, 1.1); env(mus, tR + 1.5, END, 1.1, 1.1)
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True); out = os.path.join(ROOT, 'audio', 'mix.wav')
mix = fx * 0.8 + mus * 0.5
subprocess.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000', '-t', f'{END:.3f}', out],
               input=np.clip(mix, -1, 1).astype(np.float32).tobytes(), check=True)
print('mix', round(END, 2))
