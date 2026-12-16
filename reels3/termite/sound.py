"""Music + sound effects for the termite reel -> reels3/termite/audio/mix.wav
python3 reels3/termite/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/termite/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/termite/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [1.5 / DU[0]], 1: [0.5], 3: [1.2 / DU[3]], 5: [1.4 / DU[5], 3.2 / DU[5]]}   # in-shot angle cuts (s_eat half, s_fibre 1.2 s, s_us 1.4 s)
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.0, 'clank', 0.35], [0.05, 'scrape', 0.2, 0.5], [0.1, 'rustle', 0.1, DU[0] + DU[1]], [0.25, 'hiss', 0.04, DU[0] + DU[1]]]   # lid opens, crawling
foley += [[B[1] + 0.2 + i * 0.22, 'chomp', 0.08] for i in range(7)]                                                                   # nibbling
foley += [[B[2] + 0.2, 'ding', 0.15], [B[2] + DU[2] * 0.6, 'whoomp', 0.2, 0.5]]                                                         # dream fades
foley += [[B[3] + 0.3 + i * 0.25, 'crack', 0.06] for i in range(6)]                                                                     # jaws on fibre
foley += [[w('back@l5', 4, 0.7), 'ding', 0.3], [w('back@l5', 4, 0.7) + 0.05, 'kaching', 0.2]]
foley += [[B[5] + 0.15 + i * 0.2, 'chomp', 0.07] for i in range(6)] + [[B[5] + 1.5, 'ding', 0.3]]
foley += [[B[6] + 0.3, 'thud', 0.3], [END - 0.25, 'slam', 0.3]]                                                                         # bundle drops, lid shuts -> loop
G = [  # [t0, t1, bpm, amp, root, mode, energy]  creepy-crawly minor, warm lift at the bank, same key at both ends for the loop
    [0.0, B[4], 96, 0.034, 139, 'minor', 2],
    [B[4], B[6], 96, 0.034, 185, 'major', 2],
    [B[6], END, 96, 0.034, 139, 'minor', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[END - 1.0, END, 0.08]],
    'braams': [[0.12, 0.2]], 'hit': 0.12, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/termite/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
