"""Music + sound effects for the shred reel -> reels3/shred/audio/mix.wav
python3 reels3/shred/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/shred/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/shred/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [0.45], 2: [0.55], 4: [0.45], 5: [0.45], 6: [0.5], 7: [0.5], 8: [0.45], 9: [0.5], 10: [0.45]}   # same as src/shots.js CUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
# hook: shredder motor + ripping paper + shreds pouring
foley += [[0.0, 'motor', 0.35, DU[0]], [0.05, 'whoomp', 0.3, 1.0]]
foley += [[0.1 + k * 0.19, 'rip', 0.3, 0.3] for k in range(int(DU[0] / 0.19))] + [[0.2, 'pour', 0.25, DU[0] - 0.2]]
foley += [[B[1] + 0.15, 'rustle', 0.35, 0.6], [w('old@l2', 1), 'squelch', 0.12]]
foley += [[B[2] + 0.1, 'motor', 0.2, DU[2]]] + [[B[2] + 0.2 + k * 0.12, 'click', 0.1] for k in range(int(DU[2] / 0.12) - 2)]
foley += [[B[3] + 0.05, 'zap', 0.12, 0.4]] + [[w(x, 3, 0.2 + i * 0.2), 'ding', 0.22] for i, x in enumerate(['tears@l4', 'holes@l4', 'dirt@l4', 'writing@l4'])]
foley += [[B[4] + DU[4] * 0.25, 'beep', 0.3, 0.6], [B[4] + DU[4] * 0.4, 'clank', 0.2], [w('fake@l5', 4), 'stamp', 0.4]]
foley += [[B[5] + 0.1, 'motor', 0.3, DU[5]], [B[5] + DU[5] * 0.4, 'rip', 0.55, 0.5], [B[5] + DU[5] * 0.45, 'pour', 0.25, 1.2]]
foley += [[w('six@l7', 6), 'ding', 0.3], [w('fifteen@l7', 6), 'kaching', 0.3]]
foley += [[B[7] + 0.3 + k * 1.1, 'thud', 0.25] for k in range(3)] + [[B[7] + 0.4 + k * 1.1, 'pour', 0.15, 0.4] for k in range(3)] + [[w('gardens@l8', 7), 'pop', 0.2]]
foley += [[B[8] + 0.05, 'roar', 0.3, DU[8]], [B[8] + DU[8] * 0.45, 'zap', 0.3, 0.6], [B[8] + DU[8] * 0.47, 'ding', 0.3]]
foley += [[B[9] + 0.05, 'motor', 0.25, DU[9]], [B[9] + 0.1, 'roar', 0.12, DU[9] * 0.5], [w('cement@l10', 9), 'clank', 0.25]]
foley += [[B[10] + 0.3, 'pop', 0.3], [w('dies@l11', 10), 'ding', 0.3], [w('tomatoes@l11', 10), 'kaching', 0.25]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 124, 0.036, 220, 'minor', 2],          # shredder hook
    [B[1], B[2], 104, 0.03, 262, 'major', 1],          # your old dollar
    [B[2], B[5], 116, 0.034, 247, 'minor', 1],         # machine room: busy
    [B[5], B[6], 96, 0.036, 196, 'minor', 2],          # shredded
    [B[6], B[7], 108, 0.032, 262, 'major', 1],         # lifespan
    [B[7], END, 120, 0.036, 294, 'major', 2],          # second lives: upbeat
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[5] - 0.6, B[5] + 0.05, 0.1], [B[7] - 0.6, B[7], 0.1]],
    'braams': [[B[5] + DU[5] * 0.4, 0.2]], 'hit': B[5] + DU[5] * 0.4, 'hit_amp': 0.12,
    'heart': [], 'silence': [[B[7] - 0.15, B[7] + 0.05]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/shred/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
