"""Music + sound effects for the pyramid reel -> reels3/pyramid/audio/mix.wav
python3 reels3/pyramid/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/pyramid/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/pyramid/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {1: [0.5], 2: [0.5], 3: [2.4 / DU[3]], 7: [0.5]}   # same as src/shots.js CUTF
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [[0.1, 'roar', 0.12, 1.6], [0.15, 'boom', 0.2], [1.5, 'ding', 0.3], [1.55, 'whoomp', 0.25, 0.6]]       # pyramid rumbles up, eye pings
foley += [[B[1] + 0.6, 'whoosh', 0.25, 0.7], [B[1] + 1.3, 'clank', 0.25], [B[1] + 1.35, 'ding', 0.2]]           # seal flips
foley += [[B[2] + 0.1, 'hiss', 0.06, DU[2]], [B[2] + 0.8, 'tick', 0.12, 1.0]]                                   # dusty archive
foley += [[B[3] + 0.2, 'scrape', 0.25, 1.1], [B[3] + 1.4, 'thud', 0.2], [B[3] + 2.9, 'ding', 0.2]]                                         # book slides
foley += [[B[4] + 0.05 + i * 0.08, 'rustle', 0.15, 0.15] for i in range(7)] + [[B[4] + 0.6, 'kaching', 0.35]]     # notes fan out
foley += [[B[5] + 0.1 + i * (min(DU[5] - 0.4, 1.9) - 0.1) / 13, 'click', 0.18] for i in range(13)]               # 13 steps light
foley += [[B[6] + 0.3 + i * 0.3, 'thud', 0.2] for i in range(4)]                                                 # blocks land
foley += [[B[7] + 0.5, 'whoomp', 0.25, 0.6], [w('roman@l8', 7), 'stamp', 0.35]]
foley += [[B[8] + 1.6, 'pop', 0.3]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  mysterious minor -> 1930s swing-ish -> epic major reveal
    [0.0, B[1], 90, 0.032, 147, 'minor', 2],
    [B[1], B[3], 90, 0.03, 147, 'minor', 1],
    [B[3], B[5], 112, 0.034, 175, 'major', 1],
    [B[5], B[8], 120, 0.04, 196, 'major', 2],
    [B[8], END, 104, 0.03, 196, 'major', 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[1] - 1.0, B[1] + 0.05, 0.1]],
    'braams': [[0.15, 0.22]], 'hit': 0.15, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/pyramid/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
