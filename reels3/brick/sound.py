"""Music + sound effects for the brick reel -> reels3/brick/audio/mix.wav
python3 reels3/brick/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/brick/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/brick/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {i: ([0.34, 0.68] if DU[i] > 2.6 else [0.5]) for i in range(len(B)) if DU[i] > 1.5}   # same rule as src/shots.js CUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.05, 'whoosh', 0.35, 0.8]]                                                                            # spinning brick
foley += [[B[1] + 0.4, 'thud', 0.7], [B[1] + 0.42, 'clank', 0.2]]                                                  # solid brick lands on the scale
foley += [[B[2] + 0.3, 'tick', 0.15, 0.6], [B[2] + 0.9, 'clank', 0.15]]                                           # balance tips
foley += [[B[3] + 0.1, 'roar', 0.12, DU[3] - 0.2], [B[3] + 0.2, 'sizzle', 0.1, DU[3] - 0.4]]                      # kiln
foley += [[B[4] + 0.1, 'roar', 0.12, DU[4] - 0.2], [w('evenly@l5', 4, 0.8), 'ding', 0.3]]                         # even bake
foley += [[B[5] + 0.5, 'squelch', 0.4], [B[5] + 1.0, 'squelch', 0.25]]                                            # mortar squeezes
foley += [[B[6] + 0.45, 'boom', 0.5], [B[6] + 0.47, 'thud', 0.6], [B[6] + 0.95, 'ding', 0.3]]                     # beam hits, wall holds
foley += [[B[7] + 0.05, 'motor', 0.3, DU[7]]] + [[B[7] + 0.2 + i * 0.41, 'whoosh', 0.1, 0.15] for i in range(int(DU[7] / 0.41))]   # extruder + wire
G = [  # [t0, t1, bpm, amp, root, mode, energy]  A major worksite groove -> E minor kiln -> A major
    [0.0, B[1], 112, 0.032, 220, 'major', 2],
    [B[1], B[3], 104, 0.03, 220, 'major', 1],
    [B[3], B[5], 96, 0.03, 165, 'minor', 1],
    [B[5], B[8], 120, 0.036, 220, 'major', 2],
    [B[8], END, 112, 0.032, 220, 'major', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[6] - 0.6, B[6] + 0.4, 0.09]],
    'braams': [], 'hit': B[6] + 0.45, 'hit_amp': 0.08,
    'heart': [], 'silence': [], 'fade_out': 0.5,
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/brick/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
