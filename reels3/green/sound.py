"""Music + sound effects for the green reel -> reels3/green/audio/mix.wav
python3 reels3/green/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/green/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/green/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {}   # same as src/shots.js CUTF
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
wb, wr = w('blue@l1', 0, 0.6), w('red@l1', 0, 0.8)
foley += [[wb - 0.05, 'whoosh', 0.2, 0.35], [wr - 0.05, 'whoosh', 0.2, 0.35], [wr + 0.1, 'ding', 0.3], [wr + 0.05, 'whoomp', 0.25, 0.5]]  # blue + red fall, green pops
foley += [[B[1] + 0.05, 'hiss', 0.05, DU[1]], [B[1] + 0.25, 'rustle', 0.25, 0.5], [B[1] + 0.95, 'plop', 0.2]]               # lantern shop, note lands
foley += [[B[2] + 0.1 + i * 0.22, 'rustle', 0.14, 0.2] for i in range(8)] + [[w('greenbacks@l3', 2, 0.6), 'kaching', 0.3]]  # notes flutter
foley += [[B[3] + 0.2, 'tick', 0.1, DU[3]], [B[3] + 0.9, 'scrape', 0.15, 0.6]]                                              # sneaky crook
foley += [[B[4] + 0.5, 'click', 0.4], [B[4] + 0.55, 'zap', 0.12]]                                                         # shutter, colour drains
foley += [[B[5] + 0.3, 'pop', 0.25], [B[5] + 0.7, 'crack', 0.3]]                                                         # REAL tag, red X
foley += [[B[6] + 0.2, 'squelch', 0.2, DU[6] - 0.4], [B[6] + 0.3, 'fizz', 0.1, DU[6] - 0.5]]                               # sponge scrubbing
foley += [[B[7] + 0.5, 'stretch', 0.2, 0.8], [B[7] + 1.3, 'stamp', 0.35]]                                                # note shrinks
foley += [[B[8] + 0.1, 'pour', 0.15, 1.2]] + [[w(k, 8, 0.3 + n * 0.25), 'pop', 0.3] for n, k in enumerate(['get@l9', 'tough@l9', 'strong@l9'])]
foley += [[B[9] + 0.3, 'whoosh', 0.2, 0.4], [END - 1.2, 'ding', 0.2]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  bright march hook -> sneaky minor crook -> proud major -> light outro
    [0.0, B[3], 124, 0.034, 220, 'major', 2],
    [B[3], B[6], 88, 0.03, 131, 'minor', 1],
    [B[6], B[7], 96, 0.032, 131, 'minor', 2],
    [B[7], B[9], 124, 0.04, 220, 'major', 2],
    [B[9], END, 110, 0.03, 220, 'major', 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[7] - 0.9, B[7] + 0.05, 0.1]],
    'braams': [[B[4] + 0.55, 0.18]], 'hit': 1.5, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/green/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
