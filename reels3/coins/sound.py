"""Music + sound effects for the coins reel -> reels3/coins/audio/mix.wav
python3 reels3/coins/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/coins/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/coins/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [1.3 / DU[0]], 1: [0.5], 4: [0.5], 7: [0.9 / DU[7], (W.get('quarter@l8', B[7] + 3.4) - B[7] - 0.1) / DU[7]], 9: [0.5]}   # same as src/shots.js CUTF
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [[0.05, 'hiss', 0.05, 2.0], [0.33, 'click', 0.4], [0.95, 'click', 0.4], [1.15, 'clank', 0.2], [1.6, 'ding', 0.12]]   # shears snip, sliver drops
foley += [[B[1] + 0.1, 'clank', 0.2], [B[1] + 0.7, 'ding', 0.2], [B[1] + 0.9, 'ding', 0.14]]                  # gold coin lands on the pile
foley += [[B[2] + 0.05 + i * 0.22, 'scrape', 0.18, 0.18] for i in range(12)]                                      # filing
foley += [[B[3] + 0.0, 'sizzle', 0.25, DU[3]], [B[3] + 0.2, 'fizz', 0.2, 1.0], [w('rich@l4', 3), 'kaching', 0.4]]
foley += [[B[4] + 0.1, 'stamp', 0.3], [B[4] + 1.2, 'rustle', 0.15, 0.5]]
foley += [[B[5] + 0.1, 'whoosh', 0.25, 0.6], [B[5] + 0.45, 'tick', 0.2, 0.6], [w('ridges@l6', 5), 'ding', 0.35]]
foley += [[B[6] + 0.3, 'scrape', 0.25, 0.4], [w('see@l7', 6), 'slam', 0.3]]
foley += [[B[7] + 0.5, 'pop', 0.3], [w('quarter@l8', 7), 'pop', 0.3]]
foley += [[B[8] + 0.1, 'motor', 0.06, 0.9], [B[8] + 0.9, 'ding', 0.2], [B[8] + 1.2, 'ding', 0.2]]                # coins roll in
foley += [[B[9] + 0.3, 'tick', 0.12, 1.0]]
foley += [[B[10] + 1.6, 'pop', 0.3]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  heist-y minor in the 1600s workshop, bright major for the modern coins
    [0.0, B[1], 92, 0.03, 147, 'minor', 1],
    [B[1], B[4], 100, 0.034, 147, 'minor', 2],          # crooks + melt
    [B[4], B[5], 92, 0.03, 165, 'minor', 1],            # Newton
    [B[5], B[7], 116, 0.038, 196, 'major', 2],          # the fix
    [B[7], B[9], 120, 0.036, 220, 'major', 1],          # modern coins
    [B[9], END, 104, 0.03, 196, 'major', 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[5] - 0.9, B[5] + 0.05, 0.1]],
    'braams': [[B[5] + 0.05, 0.2]], 'hit': B[5] + 0.05, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/coins/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
