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
CF = {8: [0.45]}   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.45, 'rip', 0.55, DU[0] - 0.6]]                                                                       # hook: the rip
foley += [[B[1] + 0.1, 'air', 0.1, DU[1]]] + [[B[1] + 0.2 + i * 0.52, 'thud', 0.08] for i in range(int(DU[1] / 0.52))]   # footsteps on the trail
foley += [[B[2] + 0.3, 'rustle', 0.2, 0.8], [w('burrs@l3', 2, 0.6), 'ding', 0.2]]                                 # picking burrs
foley += [[B[3] + 0.8, 'stretch', 0.2, 0.7]]                                                                      # tug: won't come off
foley += [[B[4] + 0.3, 'click', 0.25], [B[4] + 0.9, 'click', 0.2], [B[4] + 1.4, 'tick', 0.12, 0.4]]                # microscope knob
foley += [[B[5] + 0.3, 'whoomp', 0.2], [B[5] + 1.2, 'click', 0.3]]                                                # hooks catch loops
foley += [[B[6] + DU[6] * 0.85, 'stamp', 0.35]]                                                                   # strips pressed
foley += [[B[7] + 0.1 + i * (DU[7] - 0.4) / 10, 'rustle', 0.15, 0.12] for i in range(10)] + [[B[8] - 0.15, 'ding', 0.3]]   # pages flip
foley += [[B[8] + 0.05, 'motor', 0.3, DU[8]]] + [[B[8] + 0.2 + i * 0.63, 'clank', 0.12] for i in range(int(DU[8] / 0.63))]   # loom + cutter
foley += [[B[9] + 0.7, 'thud', 0.6], [B[9] + 0.72, 'whoomp', 0.35]]                                               # press
foley += [[B[10] + 0.2, 'rip', 0.6, DU[10] - 0.3]]                                                                # x-ray rip
foley += [[B[11] + DU[11] * 0.3, 'rip', 0.4, 0.5]]                                                                # he rips the strap
G = [  # [t0, t1, bpm, amp, root, mode, energy]  E major alpine stroll -> warm study -> driving factory -> playful end
    [0.0, B[1], 112, 0.03, 165, 'major', 2],            # hook
    [B[1], B[4], 100, 0.03, 165, 'major', 1],           # 1941 walk + burrs
    [B[4], B[7], 92, 0.028, 247, 'minor', 0],           # study + microscope (curious)
    [B[7], B[8], 104, 0.03, 165, 'major', 1],           # ten years
    [B[8], B[10], 124, 0.038, 196, 'major', 2],         # factory today + press
    [B[10], B[11], 124, 0.036, 196, 'major', 2],        # x-ray rip
    [B[11], END, 108, 0.032, 165, 'major', 1],          # loop question
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[5] - 0.8, B[5] + 0.05, 0.09]],
    'braams': [], 'hit': B[5] + 0.3, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/velcro/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
