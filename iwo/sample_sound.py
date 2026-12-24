"""Sound design for the chapter-2 sample (24 Dec v2, abdul: "don't know what is missing ... average"): every cut, number and action has a sound.
python3 iwo/sample_sound.py OUT.wav   (reads reels3/iwolong/src/timing.js) -> 48 kHz stereo effects bed, no voice, no music."""
import json, os, subprocess, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SR = 48000
txt = open(os.path.join(REPO, 'reels3/iwolong/src/timing.js')).read()
ST = json.loads(txt.split('STARTS = ')[1].split(';')[0]); DUR = float(txt.split('DUR = ')[1].split(';')[0]); HIT = json.loads(txt.split('HITS = ')[1].split(';')[0])
N = int(DUR * SR) + SR; out = np.zeros((N, 2), np.float32); rng = np.random.default_rng(3)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
REC, OGA = os.path.join(REPO, 'vb/sfx_rec'), os.path.join(REPO, 'reels3/sfx_oga')
S = {k: load(os.path.join(d, f)) for k, d, f in [('bing', REC, 'bing.wav'), ('dexp', REC, 'distant_expl.wav'), ('expl', REC, 'explosion.wav'), ('fire', REC, 'fire.ogg'),
     ('mg', OGA, 'lmg_fire01.mp3'), ('wind', OGA, 'wind_0.ogg'), ('wood', OGA, 'wood_hits.mp3'), ('walk', OGA, 'SnowWalk.ogg'), ('slam', OGA, 'metal_slam_01.ogg'), ('eng', REC, 'engine_heavy.wav')]}
db = lambda d: 10 ** (d / 20)
def put(x, t, g=0.0, fade_in=0.0, fade_out=0.0):
    x = x.copy(); n = len(x)
    if fade_in: k = min(n, int(fade_in * SR)); x[:k] *= np.linspace(0, 1, k)[:, None]
    if fade_out: k = min(n, int(fade_out * SR)); x[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * SR); j = min(N, i + n)
    if i < N: out[i:j] += x[:j - i] * db(g)
def seg(x, a, d): return x[int(a * SR):int((a + d) * SR)]
def loop(x, d): r = int(d * SR); return np.tile(x, (r // len(x) + 1, 1))[:r]
def lp(x, f):   # one-pole low-pass, applied twice
    a = np.exp(-2 * np.pi * f / SR); y = x.copy()
    for _ in range(2):
        z = np.zeros(x.shape[1], np.float32); o = np.empty_like(y)
        for c in range(0, len(y), 4800):
            blk = y[c:c + 4800]; ob = np.empty_like(blk)
            for k in range(len(blk)): z = (1 - a) * blk[k] + a * z; ob[k] = z
            o[c:c + 4800] = ob
        y = o
    return y
def noise(d): return rng.standard_normal((int(d * SR), 2)).astype(np.float32)
def ffl(x, af):   # filter through ffmpeg (fast)
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def whoosh(d=0.6):
    x = noise(d); e = np.sin(np.linspace(0, np.pi, len(x))) ** 2.5; x *= e[:, None]
    return ffl(x, 'bandpass=f=900:w=1400,highpass=f=200,volume=0.5')
def boom(d=2.2, f=48):
    t = np.arange(int(d * SR)) / SR; s = np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 6)) / 6)) * np.exp(-t * 2.2)
    x = np.stack([s, s], 1).astype(np.float32) + ffl(noise(d) * np.exp(-t * 9)[:, None], 'lowpass=f=300') * 0.6; return x
def drum(f=62):
    t = np.arange(int(0.9 * SR)) / SR; s = np.sin(2 * np.pi * f * t * (1 + 0.6 * np.exp(-t * 30))) * np.exp(-t * 6); return np.stack([s, s], 1).astype(np.float32)
def rumble(d): return ffl(noise(d), 'lowpass=f=90,lowpass=f=90,volume=6')
def tick(): t = np.arange(int(0.05 * SR)) / SR; s = np.sin(2 * np.pi * 1800 * t) * np.exp(-t * 120); return np.stack([s, s], 1).astype(np.float32)
def drip(): t = np.arange(int(0.25 * SR)) / SR; f = 1400 + 900 * np.exp(-t * 40); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 25); return np.stack([s, s * 0.7], 1).astype(np.float32)
E = ST + [DUR]
# whoosh into every cut, a soft one under the photo
for i, t in enumerate(ST[1:], 1): put(whoosh(0.7), t - 0.45, -14 if i not in (2,) else -20)
# 0 map: deep pad, a plane crossing the ocean, pings on the labels, a hit on IWO JIMA
put(ffl(loop(S['wind'], E[1]), 'lowpass=f=500'), 0, -22, 1.0, 1.5); put(rumble(E[1]), 0, -16, 1.5, 1.0)
put(ffl(seg(S['eng'], 0, 3.0), 'lowpass=f=700,asetrate=48000*0.8,aresample=48000'), 0.5, -26, 0.8, 1.2)
for t in (0.3, 1.0, 2.6): put(S['bing'], t, -20)
put(boom(2.4, 44), ST[1] - 1.05, -8)
# 1 airfield film: wind and a fighter's engine
put(loop(S['wind'], E[2] - E[1]), E[1], -20, 0.2, 0.4); put(ffl(seg(S['eng'], 1.0, E[2] - E[1]), 'highpass=f=120,volume=1'), E[1], -24, 0.3, 0.5)
put(tick(), HIT['airfields'] - 0.2, -18)
# 2 photo: quiet room tone + one low note on "sent"
put(rumble(E[3] - E[2]), E[2], -24, 0.5, 0.5); put(drum(55), HIT['sent'], -14)
# 3 beach film: surf + wind, slam on "beaches"
surf = ffl(noise(E[4] - E[3]) * (0.6 + 0.4 * np.sin(np.linspace(0, 6, int((E[4] - E[3]) * SR))))[:, None], 'lowpass=f=900,highpass=f=80')
put(surf, E[3], -24, 0.3, 0.5); put(loop(S['wind'], E[4] - E[3]), E[3], -22); put(ffl(S['slam'], 'lowpass=f=1500'), HIT['beaches'], -10); put(boom(1.5, 50), HIT['beaches'], -12)
# 4 shore: wind over the island, a low thud as the line pulls back
put(loop(S['wind'], E[5] - E[4]), E[4], -18, 0.3, 0.4); put(drum(48), E[4] + 1.0, -12)
# 5 men: rumble rising, counter ticks, hit on "thousand"
d = E[6] - E[5]; r = rumble(d) * np.linspace(0.3, 1.2, int(d * SR))[:, None]; put(r, E[5], -10, 0.2, 0.4)
for t in np.arange(E[5] + 0.25, HIT['thousand'], 0.09): put(tick(), t, -30)
put(boom(1.8, 46), HIT['thousand'], -9)
# 6 dig film: shovels in rock, heat
for k, t in enumerate(np.arange(E[6] + 0.2, E[7] - 0.2, 0.62)): put(seg(S['wood'], (k * 0.37) % 2.0, 0.25), t, -16, 0.005, 0.05); put(ffl(seg(S['walk'], (k * 0.5) % 3, 0.3), 'highpass=f=300'), t + 0.05, -18)
put(ffl(loop(S['fire'], E[7] - E[6]), 'lowpass=f=1200'), E[6], -28, 0.3, 0.3)
# 7 tunnels: rumble + hit on "eleven"
put(rumble(E[8] - E[7]), E[7], -12, 0.3, 0.3); put(boom(1.8, 42), HIT['eleven'], -9)
# 8 inside the cave: hum, lantern hiss, drips, a gust under every exit, hit on "eight"
d = E[9] - E[8]; put(rumble(d), E[8], -14, 0.2, 0.3); put(ffl(loop(S['fire'], d), 'highpass=f=2000'), E[8], -32)
for t in (E[8] + 0.4, E[8] + 1.3, E[8] + 2.4, E[8] + 3.1): put(drip(), t, -22)
for t in np.linspace(E[8] + 0.6, HIT['exits'] + 0.4, 7): put(whoosh(0.5), t, -24)
put(drum(52), HIT['eight'], -12)
# 9 Suribachi: one deep drum per floor, the last on "seven"
st0 = max(0.3, (HIT['seven'] - ST[9]) - 2.0); hs = HIT['seven'] - ST[9]
for i in range(7): put(drum(70 - i * 3), ST[9] + st0 + (6 - i) * (hs - st0) / 6.5, -13 + i * 0.5)
put(boom(2.0, 40), HIT['seven'], -10); put(rumble(E[10] - E[9]), E[9], -16, 0.3, 0.3)
# 10 hills film: distant guns and bursts along the arcs
put(loop(S['wind'], E[11] - E[10]), E[10], -22)
for t in (E[10] + 0.3, HIT['fire'] - 0.6, HIT['fire'] + 0.1, HIT['fire'] + 0.8): put(S['dexp'], t, -16)
put(ffl(seg(S['mg'], 0, 1.2), 'lowpass=f=2500'), HIT['fire'] - 0.2, -22, 0.02, 0.2)
# 11 vow: heartbeat drums, a tick per tally mark, a final boom, then the tail
for t in np.arange(E[11] + 0.3, HIT['kill'] - 0.2, 0.85): put(drum(50), t, -14); put(drum(46), t + 0.22, -18)
for k in range(10): put(drum(80), HIT['kill'] - 0.2 + (HIT['enemy'] + 0.8 - HIT['kill']) * k / 10, -16)
put(boom(3.0, 38), HIT['enemy'] + 0.9, -7); put(rumble(DUR - E[11]), E[11], -14, 0.5, 2.0)
out = out[:int(DUR * SR)]; out /= max(1.0, np.abs(out).max() / 0.95)
import soundfile as sf; sf.write(sys.argv[1], out, SR); print('fx', sys.argv[1], round(DUR, 2))
