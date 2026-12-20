"""Music + sound effects for the nine reel -> reels3/nine/audio/mix.wav
python3 reels3/nine/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/nine/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/nine/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [0.8], 1: [0.5], 6: [0.5], 9: [0.45], 10: [0.5], 11: [0.5]}   # same as src/shots.js CUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.1, 'rustle', 0.3, 0.6], [0.55, 'whoosh', 0.25, 0.3], [0.7, 'ding', 0.35], [0.75, 'kaching', 0.3]]
foley += [[B[0] + DU[0] * 0.8 + 0.02 + k * 0.1, 'thud', 0.18] for k in range(5)]          # running steps
foley += [[B[1] + 0.3, 'rustle', 0.3, 0.8]] + [[B[1] + 0.6 + k * 0.25, 'click', 0.12] for k in range(6)]
for i in range(3):
    foley += [[B[2 + i] + 0.3, 'riser', 0.0], [B[2 + i] + 0.3, 'whoosh', 0.2, 0.9], [B[2 + i] + 1.2, 'ding' if i != 1 else 'kaching', 0.35]]
foley += [[w('third@l4', 3), 'pop', 0.3], [w('better@l5', 4), 'thud', 0.3]]
foley += [[B[5] + 0.05, 'pop', 0.3], [w('nine@l6', 5), 'ding', 0.35]]
foley += [[B[6] + 0.2, 'zap', 0.15, 1.6], [B[6] + 0.3, 'whoosh', 0.15, 1.4]]
foley += [[w('like@l8', 7), 'whoomp', 0.2, 0.6], [w('four@l8', 7), 'ding', 0.3], [w('five@l8', 7), 'stamp', 0.4]]
foley += [[w('digit@l9', 8), 'ding', 0.3]] + [[B[8] + 0.2 + k * 0.35, 'pop', 0.12] for k in range(5)]
foley += [[B[9] + 0.6, 'click', 0.5], [B[9] + 0.75, 'click', 0.3], [B[9] + 0.85, 'whoosh', 0.2, 0.3], [w('bargain@l10', 9), 'kaching', 0.35]]
foley += [[B[10] + 0.3 + k * 0.33, 'click', 0.25] for k in range(5)] + [[B[10] + DU[10] * 0.55, 'kaching', 0.45]]
foley += [[B[11] + DU[11] * 0.5 + 0.3, 'whoosh', 0.2, 0.3], [w('round@l12', 11), 'pop', 0.3], [w('up@l12', 11, 0.85), 'ding', 0.35]]
foley = [f for f in foley if f[1] != 'riser']
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 124, 0.036, 262, 'major', 2],          # price up, people rush
    [B[1], B[5], 108, 0.032, 247, 'major', 1],         # the experiment
    [B[5], B[6], 96, 0.03, 220, 'minor', 0],           # why 9? hush
    [B[6], B[9], 116, 0.034, 220, 'minor', 1],         # brain
    [B[9], B[10], 120, 0.036, 294, 'major', 2],        # bargain
    [B[10], B[11], 100, 0.032, 196, 'major', 1],       # old times
    [B[11], END, 124, 0.036, 262, 'major', 2],         # round it up
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[3] - 0.6, B[3] + 0.05, 0.1], [B[6] - 0.5, B[6], 0.08]],
    'braams': [[w('five@l8', 7), 0.18]], 'hit': w('five@l8', 7), 'hit_amp': 0.1,
    'heart': [], 'silence': [[B[5] - 0.1, B[5] + 0.05]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/nine/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
