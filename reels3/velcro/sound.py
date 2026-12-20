"""Music + sound effects for the velcro reel -> reels3/velcro/audio/mix.wav
python3 reels3/velcro/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/velcro/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/velcro/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {i: ([0.34, 0.68] if i == 9 else [0.45] if i == 6 else [0.5]) for i in range(len(B)) if DU[i] > 1.5 or i == 9}   # same rule as src/shots.js SHOTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.08, 'rip', 0.6, DU[0] - 0.15]]                                                                       # hook: the rip from frame 1
foley += [[B[1] + 0.2 + i * 0.52, 'thud', 0.08] for i in range(int(DU[1] / 0.52))]                                # footsteps
foley += [[B[2] + 0.2, 'rustle', 0.2, 0.8], [w('burrs@l3', 2, 0.6), 'ding', 0.2]]                                 # burrs
foley += [[B[3] + 0.2, 'click', 0.25], [B[3] + 0.8, 'click', 0.2]]                                                # microscope knob
foley += [[B[4] + 0.3, 'whoomp', 0.2], [B[4] + 1.0, 'click', 0.3]]                                                # hooks catch loops
foley += [[B[5] + DU[5] * 0.85, 'stamp', 0.35]]                                                                   # strips pressed
foley += [[B[6] + 0.05, 'motor', 0.3, DU[6]]] + [[B[6] + 0.2 + i * 0.5, 'clank', 0.12] for i in range(int(DU[6] / 0.5))]   # loom + cutter
foley += [[B[7] + 0.6, 'thud', 0.6], [B[7] + 0.62, 'whoomp', 0.35]]                                               # press
foley += [[B[8] + 0.15, 'rip', 0.6, DU[8] - 0.2]]                                                                 # x-ray rip
foley += [[B[9] + DU[9] * 0.35, 'rip', 0.4, 0.5]]                                                                 # he rips the strap
G = [  # [t0, t1, bpm, amp, root, mode, energy]  E major alpine -> curious minor -> driving factory -> end (loops back)
    [0.0, B[1], 116, 0.032, 165, 'major', 2],
    [B[1], B[3], 104, 0.03, 165, 'major', 1],
    [B[3], B[5], 96, 0.028, 247, 'minor', 1],
    [B[5], B[9], 124, 0.038, 196, 'major', 2],
    [B[9], END, 116, 0.032, 165, 'major', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[4] - 0.6, B[4] + 0.05, 0.09]],
    'braams': [], 'hit': B[7] + 0.6, 'hit_amp': 0.08,
    'heart': [], 'silence': [], 'fade_out': 0.5,
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/velcro/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
