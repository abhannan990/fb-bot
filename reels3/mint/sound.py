"""Music + sound effects for the mint reel -> reels3/mint/audio/mix.wav
python3 reels3/mint/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/mint/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/mint/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [0.5], 1: [1.0 / DU[1]], 4: [0.5], 9: [0.5], 10: [0.5], 11: [0.4]}   # same as src/shots.js CUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.2, 'clank', 0.5], [0.25, 'boom', 0.3, 1.4], [0.27, 'zap', 0.15, 0.4], [0.9, 'ding', 0.3]]                       # hook strike
foley += [[B[1] + 0.2, 'rustle', 0.15, 1.5], [w('232@l2', 1), 'ding', 0.3]]
foley += [[B[2] + 0.1 + i * 0.25, 'clank', 0.25] for i in range(4)] + [[B[2] + 0.15, 'motor', 0.2, DU[2]]]                    # lights clunk on
foley += [[B[3] + 0.1, 'motor', 0.25, DU[3]], [B[3] + 0.3, 'scrape', 0.12, 1.5], [w('fifteen@l4', 3), 'ding', 0.25]]
foley += [[B[4] + k / 6, 'clank', 0.18] for k in range(int(DU[4] * 6))] + [[B[4] + 0.2, 'pour', 0.25, DU[4] - 0.2]]
foley += [[B[5] + 0.05, 'roar', 0.35, DU[5]], [B[5] + 0.1, 'sizzle', 0.2, 1.0], [w('sixteen@l6', 5), 'whoomp', 0.25, 0.8]]
foley += [[B[6] + 0.1, 'motor', 0.25, DU[6]], [B[6] + DU[6] * 0.5, 'stretch', 0.2], [w('rim@l7', 6), 'ding', 0.3]]
foley += [[w('bang@l8', 7) + 0.05, 'boom', 0.55, 2.0], [w('bang@l8', 7) + 0.05, 'clank', 0.6], [w('bang@l8', 7) + 0.06, 'zap', 0.2, 0.5], [w('design@l8', 7), 'ding', 0.3]]
foley += [[B[8] + k / 12, 'click', 0.12] for k in range(int(DU[8] * 12))] + [[B[8] + 0.2, 'pour', 0.2, DU[8] - 0.2], [w('minute@l9', 8), 'kaching', 0.35]]
foley += [[B[9] + 0.1, 'motor', 0.3, DU[9]], [B[9] + DU[9] * 0.5, 'scrape', 0.35, 0.7], [B[9] + DU[9] * 0.5, 'clank', 0.4], [w('waffler@l10', 9), 'stamp', 0.4]]
foley += [[B[10] + 0.4 + i * 0.25, 'click', 0.35] for i in range(4)] + [[w('four@l11', 10), 'stamp', 0.45]]
foley += [[B[11] + DU[11] * 0.4 + 0.25, 'plop', 0.4], [B[11] + DU[11] * 0.4 + 0.3, 'ding', 0.3], [w('real@l12', 11), 'kaching', 0.35]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  industrial, low and heavy
    [0.0, B[1], 92, 0.036, 147, 'minor', 2],           # the last strike
    [B[1], B[2], 80, 0.03, 131, 'minor', 0],           # 232 years: hush
    [B[2], B[7], 128, 0.036, 165, 'minor', 2],         # factory drive
    [B[7], B[9], 132, 0.04, 147, 'minor', 2],          # bang + speed
    [B[9], B[10], 110, 0.034, 131, 'minor', 1],        # waffler
    [B[10], B[11], 96, 0.03, 175, 'minor', 1],         # why stop
    [B[11], END, 112, 0.034, 196, 'major', 1],         # still real money: warm
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[2] - 0.4, B[2] + 0.05, 0.1], [B[7] - 0.7, B[7] + 0.4, 0.12]],
    'braams': [[0.25, 0.25], [w('bang@l8', 7) + 0.05, 0.3]], 'hit': w('bang@l8', 7) + 0.05, 'hit_amp': 0.15,
    'heart': [], 'silence': [[B[1] - 0.05, B[1] + 0.15]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/mint/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
