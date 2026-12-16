"""Score + sound design for the hiccup reel -> reels3/hiccup/audio/mix.wav
Music feel: sparse pentatonic plucks over a light shuffle (country-morning, curious) - differs from the knuckle marimba groove.
Every on-screen HIC gets a hiccup sound (pop + click + soft whoomp). python3 reels3/hiccup/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/hiccup/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
def hc(t, g=1.0): return [[t, 'pop', 0.45 * g], [t + 0.03, 'click', 0.35 * g], [t, 'whoomp', 0.12 * g, 0.25]]
def every(t0, t1, per, at, g=1.0):
    out = []; t = t0 + at
    while t < t1: out += hc(t, g); t += per
    return out
foley = [[c - 0.1, 'whoosh', 0.16, 0.24] for c in B[1:]]
foley += every(B[0], B[0] + 1.2, 0.6, 0.05, 1.2) + every(B[0] + 1.2, B[0] + 2.3, 1.0, 0.1)        # hook spasms, kitchen hic
foley += [[B[0] + 2.35 + i * 0.07, 'rustle', 0.06, 0.06] for i in range(int((DU[0] - 2.5) / 0.07))]   # calendar pages flip
foley += [[B[1] + 2.45, 'rip', 0.3], [B[1] + 2.85, 'thud', 0.6], [B[1] + 2.85, 'whoomp', 0.3, 0.6]]   # rope snaps, the hog lands on him
foley += every(B[2], B[3], 0.9, 0.2)
foley += every(B[3], B[4], 0.45, 0.05, 0.7) + [[B[3] + i * 0.12, 'click', 0.12] for i in range(int(DU[3] / 0.12))]   # counter
foley += [[B[4] + 0.4 + i * 0.09, 'rustle', 0.08, 0.1] for i in range(int(DU[4] / 0.09) - 4)]       # letters landing
foley += every(B[5], B[5] + DU[5] * 0.5, 0.8, 0.1) + every(B[5] + DU[5] * 0.5, B[6], 0.8, 0.15, 1.2)
foley += [[B[6] + 0.1, 'ding', 0.25]]
foley += [[B[7] + DU[7] * 0.5 + 0.25, 'rustle', 0.12, 0.1]] + hc(B[8] + DU[8] - 0.12, 1.0)   # calendar to 1991; one hic right at the loop point
PL = [[0.0, B[3], 104, 0.05, 294], [B[3], B[6], 112, 0.055, 330], [B[6], END, 96, 0.05, 294]]
G = [[0.0, B[6], 104, 0.018, 147, 'major', 1], [B[6], END, 96, 0.014, 147, 'major', 0]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': PL, 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [], 'silence': [[B[6] + 0.4, B[6] + 0.9]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/hiccup/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
