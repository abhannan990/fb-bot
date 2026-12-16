"""Music + sound effects for the yellow reel -> reels3/yellow/audio/mix.wav
python3 reels3/yellow/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/yellow/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/yellow/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {i: ([0.34, 0.68] if DU[i] > 2.6 else [0.5]) for i in range(len(B)) if DU[i] > 1.5}   # same rule as src/shots.js CUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.1 + i * 0.07, 'click', 0.12] for i in range(int((DU[0] - 0.2) / 0.07))]                             # pencils flip: tick-tick-tick
foley += [[B[1] + 0.2, 'thud', 0.3], [B[1] + 0.6, 'clank', 0.15]]                                                 # crate on the dock
foley += [[B[2] + 0.2, 'ding', 0.25], [B[2] + 0.25, 'whoomp', 0.2]]                                               # throne reveal
foley += [[B[3] + 0.4, 'plop', 0.4], [B[3] + 1.2, 'pour', 0.12, 0.5]]                                             # dip
foley += [[B[4] + 0.5, 'ding', 0.3], [B[4] + 0.3, 'tick', 0.1, 0.8]]                                              # the yellow box
foley += [[B[5] + 0.1 + i * 0.07, 'pop', 0.18] for i in range(int(DU[5] * 0.75 / 0.07))]                          # shelf flips
foley += [[B[6] + 0.05 + i * 0.12, 'whoomp', 0.25] for i in range(4)]                                              # pencils rise
foley += [[B[7] + 0.05, 'motor', 0.3, DU[7]], [B[7] + 0.1, 'click', 0.2], [B[7] + 0.8, 'clank', 0.25], [B[7] + 1.2, 'scrape', 0.2, 0.5], [B[7] + 1.8, 'ding', 0.25]]   # line
foley += [[B[8] + 0.2, 'scrape', 0.08, DU[8] * 0.5]]                                                              # writing
G = [  # [t0, t1, bpm, amp, root, mode, energy]  bright C major pop -> D minor court -> C major shop/factory
    [0.0, B[1], 118, 0.032, 262, 'major', 2],
    [B[1], B[3], 100, 0.03, 147, 'minor', 1],
    [B[3], B[7], 120, 0.035, 262, 'major', 2],
    [B[7], B[8], 126, 0.036, 196, 'major', 2],
    [B[8], END, 118, 0.032, 262, 'major', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[5] - 0.6, B[5] + 0.05, 0.09]],
    'braams': [], 'hit': B[6] + 0.1, 'hit_amp': 0.08,
    'heart': [], 'silence': [], 'fade_out': 0.5,
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/yellow/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
