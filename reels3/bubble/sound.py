"""Music + sound effects for the bubble reel -> reels3/bubble/audio/mix.wav
python3 reels3/bubble/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/bubble/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/bubble/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [0.45]}   # same as src/shots.js CUTF
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.05, 'motor', 0.12, 1.2], [0.25, 'rustle', 0.25, 0.6]] + [[0.3 + i * 0.35, 'plop', 0.12] for i in range(4)]   # bubbleer winding down, drips
foley += [[w('ruined@l1', 0), 'stretch', 0.18]]
foley += [[B[1] + 0.05, 'motor', 0.25, DU[1]], [B[1] + 0.2, 'pour', 0.2, 1.2], [B[1] + 0.9, 'squelch', 0.3], [B[1] + 1.5, 'fizz', 0.15, 0.6]]  # drum + mush
foley += [[B[2] + 0.1, 'rustle', 0.2, 0.5], [B[2] + 0.85, 'ding', 0.35]]                                         # clean bill + check
foley += [[B[3] + 0.2, 'whoomp', 0.2, 0.8], [w('cotton@l4', 3), 'pop', 0.3], [w('linen@l4', 3), 'pop', 0.3]]  # donut fills
foley += [[B[4] + 0.1, 'rustle', 0.25, 0.6], [w('fabric@l5', 4), 'stamp', 0.35]]
foley += [[B[5] + 0.1, 'zap', 0.1, 0.4], [B[5] + 1.0, 'ding', 0.2], [B[5] + 1.2, 'ding', 0.15]]               # macro, fibres glow
foley += [[B[6] + 0.05 + 0.6 * (i / 9) ** 0.7 * DU[6], 'rustle', 0.12, 0.12] for i in range(10)] + [[w('tear@l7', 6), 'rip', 0.25, 0.3]]
foley += [[B[7] + 0.2, 'rustle', 0.2, 0.6], [B[7] + 0.9, 'hiss', 0.08, 1.0]]                                  # laid flat, drying
foley += [[B[8] + 0.3, 'stretch', 0.15], [B[8] + 0.5, 'kaching', 0.4], [B[8] + 0.6, 'ding', 0.25]]
foley += [[B[9] + 0.2, 'click', 0.3], [w('laundering@l10', 9), 'pop', 0.3]]
foley += [[B[10] + 1.6, 'pop', 0.3]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  bubbly, playful, bouncy
    [0.0, B[1], 96, 0.03, 233, 'minor', 1],             # uh-oh
    [B[1], B[2], 96, 0.032, 233, 'minor', 1],
    [B[2], B[5], 124, 0.038, 262, 'major', 2],          # money isn't paper! bright
    [B[5], B[7], 124, 0.036, 294, 'major', 1],
    [B[7], B[8], 110, 0.028, 262, 'major', 0],          # drying, quiet
    [B[8], B[10], 128, 0.042, 262, 'major', 2],         # still $20 + joke
    [B[10], END, 112, 0.032, 262, 'major', 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[8] - 0.9, B[8] + 0.05, 0.1]],
    'braams': [], 'hit': B[8] + 0.05, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/bubble/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
