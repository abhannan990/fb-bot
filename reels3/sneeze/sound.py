"""Music + sound effects for the three.js sneeze reel -> reels3/sneeze/audio/mix.wav
python3 reels3/bolt/sound.py   (uses witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/sneeze/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/sneeze/timeline.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault((w['w'].strip('.,?!').lower(), l['id']), w['s'])
W = lambda word, lid, i, frac=0.4: WT.get((word, lid), B[i] + DU[i] * frac)

sn_t = W('elbow', 'l12', 11, 0.6) - 0.25
cuts = sorted(B[1:])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    *[[0.3 + k * 0.28, 'fizz', 0.08, 0.12] for k in range(4)],                         # tickly sniffs
    [W('hold', 'l1', 0, 0.75), 'pop', 0.3],                                              # pinch
    [B[1] + 0.1, 'stretch', 0.35, 1.2], [B[1] + 0.2, 'squelch', 0.2],                   # face swells
    [B[2] + 0.25, 'whoosh', 0.6, 1.0], [B[2] + 0.3, 'roar', 0.15, 1.0],                  # air blast
    *[[B[3] + h, 'thud', 0.5] for h in (0.35, 0.85, 1.3, 1.7)],                          # slams into nose/mouth
    [B[4] + 0.1, 'stretch', 0.3, 1.6], [W('twenty', 'l5', 4, 0.6), 'ding', 0.3], [W('twenty', 'l5', 4, 0.6) + 0.05, 'clank', 0.25],
    [B[5] + 0.1, 'whoosh', 0.3, 0.9], [B[5] + 1.0, 'pop', 0.4],                          # eardrum
    [B[6] + 0.3, 'sizzle', 0.12, 1.4],                                                   # vessels
    [W('held', 'l8', 7, 0.6), 'pop', 0.25], [W('held', 'l8', 7, 0.6) + 0.3, 'stretch', 0.3, 1.0],
    [W('tore', 'l9', 8, 0.3), 'pop', 0.7], [W('tore', 'l9', 8, 0.3) + 0.02, 'squelch', 0.5], [W('tore', 'l9', 8, 0.3) + 0.05, 'thud', 0.5],
    *[[B[9] + k * 0.83, 'ekg', 0.25] for k in range(4)],
    [B[10] + 0.3, 'whoosh', 0.15, 1.2],                                                  # inhale "ah-"
    [sn_t, 'pop', 0.5], [sn_t, 'whoosh', 0.7, 0.45], [sn_t + 0.03, 'fizz', 0.3, 0.5], [sn_t + 0.8, 'ding', 0.25],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 104, 0.032, 262, 'major', 1],          # playful
    [B[1], B[5], 120, 0.036, 220, 'minor', 2],         # pressure builds
    [B[5], B[7], 120, 0.036, 196, 'minor', 2],
    [B[7], B[10], 96, 0.034, 196, 'minor', 1],         # true story, hospital
    [B[10], END, 112, 0.034, 262, 'major', 1],         # let it out: relief
]
sfx = {
    'dies': [], 'dies_eng': [], 'air': [[0, 0], [END, 0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
    'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[1], 0.04], [B[5], 0.06], [B[7], 0.0], [END, 0.0]],
    'riser': [[B[1], B[4] + 0.8, 0.12], [B[10], sn_t, 0.1]],
    'braams': [[W('tore', 'l9', 8, 0.3), 0.3]], 'hit': W('tore', 'l9', 8, 0.3), 'hit_amp': 0.18,
    'heart': [], 'silence': [],
}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/sneeze/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
