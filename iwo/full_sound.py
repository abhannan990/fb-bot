"""Sound design for our 3D shots and graphics in the full v2 video (24 Dec 2026) -> WORK/fx3d.wav (48 kHz stereo, no voice/music).
python3 iwo/full_sound.py WORK   (needs WORK/plan_t.json + reels3/iwolong/src/timing.js from iwo/full.py timing,
                                 and WORK/fx_ch2.wav = iwo/sample_sound.py run on the chapter-2 sample timing, placed by its offset)
Every cut into or out of a 3D shot gets a whoosh, every number lands with a hit, every action on screen has its sound."""
import json, os, re, subprocess, sys
import numpy as np
REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); W = sys.argv[1]; SR = 48000
P = json.load(open(os.path.join(W, 'plan_t.json'))); M = json.load(open(os.path.join(W, 'master.json'))); END = M['end']
txt = open(os.path.join(REPO, 'reels3/iwolong/src/timing.js')).read(); H = json.loads(re.search(r'HITS = (\{.*?\});', txt).group(1))
N = int((END + 1) * SR); out = np.zeros((N, 2), np.float32); rng = np.random.default_rng(5)
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True)
    a = np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy(); return a / (np.abs(a).max() or 1)
REC, OGA = os.path.join(REPO, 'vb/sfx_rec'), os.path.join(REPO, 'reels3/sfx_oga')
S = {k: load(os.path.join(d, f)) for k, d, f in [('bing', REC, 'bing.wav'), ('dexp', REC, 'distant_expl.wav'), ('expl', REC, 'explosion.wav'), ('fire', REC, 'fire.ogg'),
     ('can', REC, 'cannon_fire.ogg'), ('chit', REC, 'cannon_hit.ogg'), ('clink', REC, 'clink.wav'), ('eng', REC, 'engine_heavy.wav'),
     ('mg', OGA, 'lmg_fire01.mp3'), ('wind', OGA, 'wind_0.ogg'), ('wood', OGA, 'wood_hits.mp3'), ('walk', OGA, 'SnowWalk.ogg'), ('slam', OGA, 'metal_slam_01.ogg')] +
     [(f'mh{i}', OGA, f'metal_hit_0{i}.ogg') for i in (1, 2, 3, 4, 5)]}
db = lambda d: 10 ** (d / 20)
def put(x, t, g=0.0, fi=0.005, fo=0.05):
    if x is None or len(x) == 0: return
    x = x.copy(); n = len(x); k = min(n // 2, max(1, int(fi * SR))); x[:k] *= np.linspace(0, 1, k)[:, None]; k = min(n // 2, max(1, int(fo * SR))); x[-k:] *= np.linspace(1, 0, k)[:, None]
    i = int(t * SR)
    if i < 0: x = x[-i:]; i = 0
    j = min(N, i + len(x))
    if i < N: out[i:j] += x[:j - i] * db(g)
def seg(x, a, d): return x[int(a * SR):int((a + d) * SR)]
def loop(x, d): r = max(1, int(d * SR)); return np.tile(x, (r // len(x) + 1, 1))[:r]
def ffl(x, af):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '2', '-i', '-', '-af', af, '-f', 'f32le', '-'], input=x.astype(np.float32).tobytes(), capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def noise(d): return rng.standard_normal((max(1, int(d * SR)), 2)).astype(np.float32)
def whoosh(d=0.6): x = noise(d) * (np.sin(np.linspace(0, np.pi, int(d * SR))) ** 2.5)[:, None]; return ffl(x, 'bandpass=f=900:w=1400,highpass=f=200,volume=0.5')
def boom(d=2.2, f=46):
    t = np.arange(int(d * SR)) / SR; s = np.sin(2 * np.pi * (f * t + 30 * (1 - np.exp(-t * 6)) / 6)) * np.exp(-t * 2.2)
    return np.stack([s, s], 1).astype(np.float32) + ffl(noise(d) * np.exp(-t * 9)[:, None], 'lowpass=f=300') * 0.6
def drum(f=60): t = np.arange(int(0.9 * SR)) / SR; s = np.sin(2 * np.pi * f * t * (1 + 0.6 * np.exp(-t * 30))) * np.exp(-t * 6); return np.stack([s, s], 1).astype(np.float32)
def rumble(d): return ffl(noise(d), 'lowpass=f=90,lowpass=f=90,volume=6')
def tick(f=1800): t = np.arange(int(0.05 * SR)) / SR; s = np.sin(2 * np.pi * f * t) * np.exp(-t * 120); return np.stack([s, s], 1).astype(np.float32)
def roar(d):
    x = ffl(noise(d), 'lowpass=f=700,volume=3') + ffl(noise(d), 'bandpass=f=2500:w=2000,volume=0.6') * (0.5 + 0.5 * np.sin(np.arange(int(d * SR)) / SR * 37))[:, None]
    e = np.minimum(1, np.arange(len(x)) / (0.12 * SR)); return x * e[:, None]
def riser(d): t = np.arange(int(d * SR)) / SR; x = ffl(noise(d), 'bandpass=f=1200:w=1800'); return x * ((t / d) ** 2)[:, None] * 0.8
h = lambda n: H[n]
# whoosh into and out of every 3D shot
prev = 'film'
for s in P:
    if (s['kind'] != 'film') != (prev != 'film') or (s['kind'] != 'film' and prev != 'film'): put(whoosh(0.7), s['start'] - 0.45, -15)
    prev = s['kind']
for s in P:
    k, w, a, b = s['kind'], s['which'], s['start'], s['end']; d = b - a
    if k == 'row8':
        n0 = a + 0.15; he = h('iwo01.l6@eight')
        for i in range(8): put(S[f'mh{1 + i % 5}'], n0 + i * (max(0.8, he - a - 0.1) - 0.15) / 7, -13)
        put(boom(2.0, 44), he, -8); put(rumble(d), a, -18, 0.3, 0.4)
    elif k == 'dive': put(riser(d - 0.3), a, -14, 0.3, 0.05); put(rumble(d), a, -12, 1.0, 0.3); put(boom(2.6, 40), b - 0.35, -8)
    elif k == 'shelling':
        for i in range(12): put(S['can'], a + 0.2 + i * 0.47 + rng.random() * 0.1, -16 - rng.random() * 4); put(S['dexp'], a + 0.5 + i * 0.47, -14 - rng.random() * 5)
        put(boom(2.0, 44), h('iwo03.l1@three'), -9); put(ffl(loop(S['wind'], d), 'lowpass=f=900'), a, -22, 0.3, 0.4)
    elif k == 'untouched':
        put(rumble(d), a, -12, 0.2, 0.4)
        for i in range(5): put(ffl(S['dexp'], 'lowpass=f=250'), a + 0.2 + i * 0.5, -12)
        put(drum(52), h('iwo03.l3@touched'), -10)
    elif k == 'openfire':
        hf = h('iwo03.l9@fire'); put(riser(hf - a), a, -16, 0.3, 0.02); put(ffl(loop(S['wind'], d), 'lowpass=f=800'), a, -20, 0.3, 0.3)
        put(boom(2.6, 40), hf, -6); put(S['expl'], hf + 0.05, -9)
        for i in range(8): put(S['dexp'], hf + 0.1 + i * 0.22, -12); put(S['can'], hf + 0.05 + i * 0.31, -16)
        put(seg(S['mg'], 0, 1.4), hf + 0.2, -15, 0.02, 0.2)
    elif k == 'cavecut' and w == 'shell':
        he = h('iwo04.l2@explode'); put(S['can'], he - 0.4, -8); put(S['expl'], he, -7); put(boom(1.8, 50), he, -10)
        hd, hc = h('iwo04.l3@deeper'), h('iwo04.l3@came')
        for t in np.arange(hd - 0.3, hd + 1.0, 0.18): put(seg(S['walk'], (t * 3) % 3, 0.16), t, -20)
        for t in np.arange(hc, hc + 1.4, 0.2): put(seg(S['walk'], (t * 5) % 3, 0.16), t, -21)
        put(S['clink'], h('iwo04.l3@gun'), -14); put(ffl(loop(S['wind'], d), 'lowpass=f=900'), a, -24, 0.3, 0.3)
    elif k == 'cavecut' and w == 'man':
        put(ffl(loop(S['wind'], d), 'lowpass=f=1200'), a, -20, 0.3, 0.3); hf, hk = h('iwo04.l8@fired'), h('iwo04.l8@knew')
        for t in np.arange(a + 0.3, hf - 0.4, 0.45): put(ffl(seg(S['walk'], (t * 7) % 3, 0.3), 'lowpass=f=1500'), t, -18)
        put(roar(2.0), hf, -10, 0.05, 0.4); put(drum(55), hk - 0.1, -8); put(seg(S['mg'], 0.2, 1.6), hk + 0.1, -12, 0.02, 0.3); put(S['dexp'], hk + 0.4, -12)
    elif k == 'cavecut' and w == 'need':
        put(riser(h('iwo04.l10@far') - a + 0.2), a, -16, 0.2, 0.02); put(drum(58), h('iwo04.l10@far'), -10); put(S['slam'], h('iwo04.l11@armour'), -12); put(drum(48), h('iwo04.l11@armour'), -10)
    elif k == 'range':
        h0, hh = h('iwo05.l8'), h('iwo05.l8@hundred'); put(roar(hh - h0 + 1.6), h0, -8, 0.05, 0.6); put(ffl(loop(S['fire'], 3.0), 'volume=1'), hh, -14, 0.2, 0.6)
        for i in range(11): put(tick(1500 + i * 60), h0 + (hh + 0.2 - h0) * i / 11, -20)
        put(boom(1.8, 46), hh, -9)
    elif k == 'cavecut' and w == 'flame':
        h0 = h('iwo05.l9'); put(roar(d - 0.2), h0 - 0.2, -9, 0.05, 0.5); put(whoosh(0.8), h('iwo05.l9@mouth') - 0.3, -10); put(rumble(2.5), h('iwo05.l9@deep') - 0.4, -8, 0.3, 0.6)
        put(ffl(loop(S['fire'], 2.5), 'lowpass=f=2000'), h('iwo05.l9@deep'), -12, 0.3, 0.5)
    elif k == 'eight':
        he, hf = h('iwo06.l1@Eight'), h('iwo06.l1@Four')
        for i in range(8): put(S['bing'], a + 0.2 + i * (max(0.6, he - a + 0.1) - 0.2) / 8, -22)
        put(drum(52), he, -9); put(drum(60), hf, -11); put(drum(60), hf + 0.4, -12); put(ffl(loop(S['wind'], d), 'lowpass=f=900'), a, -24, 0.3, 0.3)
    elif k == 'team':
        h5, h6, h7, hr, hfi = h('iwo06.l5'), h('iwo06.l6'), h('iwo06.l7'), h('iwo06.l7@rolled'), h('iwo06.l7@fired')
        put(ffl(loop(S['eng'], d), 'lowpass=f=600'), a, -22, 0.4, 0.4)
        for t in np.arange(h5, h7 - 0.3, 0.45): put(S['can'], t + rng.random() * 0.1, -14); put(ffl(S['chit'], 'lowpass=f=2500'), t + 0.35, -16)
        put(seg(S['mg'], 0, 0.8), h6 + 1.6, -16, 0.02, 0.2); put(S['mh2'], h6 + 1.95, -18)
        put(seg(S['eng'], 0.5, hfi - hr + 0.6), hr - 0.1, -13, 0.2, 0.3); put(roar(max(1.0, b - hfi)), hfi, -8, 0.05, 0.4); put(ffl(loop(S['fire'], 2.0), 'volume=1'), hfi + 0.4, -12, 0.2, 0.4)
    elif k == 'threats':
        hs, h3, hb, h4 = h('iwo07.l2@side'), h('iwo07.l3'), h('iwo07.l3@bayonets'), h('iwo07.l4')
        put(S['can'], hs - 0.32, -9); put(S['chit'], hs, -8); put(S['mh3'], hs + 0.05, -12)
        for i in range(7): put(S['bing'], h3 + 0.3 + i * 0.12, -24)
        for t in np.arange(hb - 0.3, h4 - 0.3, 0.32): put(ffl(seg(S['walk'], (t * 3) % 3, 0.12), 'highpass=f=400'), t, -18)
        for t in np.arange(h4 + 0.1, b, 0.85): put(drum(50), t, -14); put(drum(46), t + 0.22, -18)
        for t in np.arange(h4, b - 0.2, 0.5): put(ffl(seg(S['walk'], (t * 7) % 3, 0.35), 'lowpass=f=1200'), t, -20)
        put(ffl(loop(S['wind'], d), 'lowpass=f=1000'), a, -22, 0.3, 0.3)
    elif k == 'armour':
        h6, h7, h8, h8b = h('iwo07.l6@planks'), h('iwo07.l7@concrete'), h('iwo07.l8@sandbags'), h('iwo07.l8@tracks')
        for i in range(5): put(seg(S['wood'], (i * 0.41) % 2, 0.3), h6 - 0.3 + i * 0.08 + 0.35, -12)
        put(ffl(S['slam'], 'lowpass=f=600'), h7, -8); put(boom(1.2, 60), h7 + 0.15, -14)
        for i in range(0, 15, 2): put(ffl(seg(S['walk'], i * 0.2, 0.25), 'lowpass=f=900'), h8 - 0.3 + i * 0.04 + 0.25, -12)
        for i in range(6): put(S['clink'], h8b - 0.2 + i * 0.05 + 0.3, -16)
        put(rumble(d), a, -22, 0.3, 0.3)
    elif k == 'grinder':
        put(rumble(d), a, -14, 0.3, 0.4); put(boom(2.2, 42), h('iwo08.l2@Meat'), -8)
        for n in ('iwo08.l3', 'iwo08.l3@Turkey', 'iwo08.l3@Amphitheater'): put(S['bing'], H[n] - 0.05, -18)
        for i in range(4): put(S['dexp'], a + 0.8 + i * 2.1, -20)
    elif k == 'force':
        put(ffl(loop(S['eng'], d), 'lowpass=f=700'), a, -16, 0.8, 0.5); ht = h('iwo08.l4@together'); put(drum(50), ht, -9); put(drum(50), ht + 0.45, -11); put(riser(ht - a), a, -20, 0.3, 0.02)
    elif k == 'fuel':
        hg = h('iwo08.l9@gallons')
        for i in range(60): put(S[f'mh{1 + i % 5}'], a + 0.2 + (hg - a - 0.6) * i / 60 + 0.3, -22 - rng.random() * 5)
        put(boom(2.0, 44), hg, -8)
    elif k == 'dots':
        put(rumble(d), a, -18, 0.6, 0.6); put(drum(46), h('iwo09.l5@twenty'), -12); put(boom(3.0, 36), h('iwo09.l5@two'), -9)
    elif k == 'film' and w == 'items':
        for it in s['p']['items']:
            if not (a <= it['at'] < b): continue
            if it['type'] == 'count':
                for t in np.arange(it['at'], it['hit'], 0.07): put(tick(), t, -30)
                put(drum(55), it['hit'], -10)
            elif it['type'] in ('big', 'title'): put(boom(2.2, 42), it['at'] + 0.05, -10)
            elif it['type'] == 'quote': put(drum(48), it['at'], -14)
            elif it['type'] == 'lower': put(whoosh(0.35), it['at'] - 0.1, -26)
# chapter 2: the sample's own sound bed, placed at its offset
c2 = os.path.join(W, 'fx_ch2.wav'); off = float(open(os.path.join(W, 'fx_ch2.off')).read()) if os.path.exists(c2) else None
if off is not None:
    x = load(c2) * 0.95; ch3 = min(l['start'] for l in M['lines'] if l['ch'] == 'iwo03') - 0.3; n = int((ch3 - off) * SR); x = x[:n]; k = int(0.8 * SR); x[-k:] *= np.linspace(1, 0, k)[:, None]; put(x, off, -1)
out[-int(2 * SR):] *= np.linspace(1, 0, int(2 * SR))[:, None]
out /= max(1.0, np.abs(out).max() / 0.95)
import soundfile as sf; sf.write(os.path.join(W, 'fx3d.wav'), out[:int(END * SR)], SR); print('fx3d', round(END, 1))
