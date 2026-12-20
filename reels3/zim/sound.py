"""Music + sound effects for the zim reel -> reels3/zim/audio/mix.wav
python3 reels3/zim/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/zim/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/zim/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
tz = w('twelve@l5', 4, 0.3); tA = w('april@l5', 4, 0.75); tf = w('forty@l6', 5, 0.75); tw = w('thirty@l4', 3, 0.6)
cz = min(max(tA - 0.4 - B[4], 1.8), DU[4] - 0.8)
CF = {0: [min(1.6, DU[0] * 0.5) / DU[0]], 1: [1 / 3, 2 / 3], 2: [1 / 3, 2 / 3], 3: [1 / 3, 2 / 3], 4: [cz / DU[4]], 5: [1 / 3, 2 / 3], 6: [0.4]}
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.0, 'rustle', 0.2, 0.8], [0.05, 'boom', 0.25]]                                                    # note spins out of the cash pile
foley += [[B[1] + 0.1, 'tick', 0.06, DU[1]]]                                                                  # quiet room clock at the frame
foley += [[B[2] + i * DU[2] / 11, 'ding', 0.12] for i in range(11)]                                          # price tag doubling
foley += [[B[3] + 0.2 + i * 0.25, 'rustle', 0.14, 0.3] for i in range(3)] + [[tw, 'kaching', 0.25]]           # three $10 bills, $30
foley += [[tz + i * 0.06, 'pop', 0.12] for i in range(12)] + [[tA, 'stamp', 0.4]]                              # 12 zeros fly off, DROPPED
foley += [[B[5] + 0.15, 'scrape', 0.18, 1.0]] + [[tf - 0.5 + i * 0.12, 'clank', 0.15] for i in range(4)] + [[tf, 'ding', 0.25]]   # counter, 4 coins
foley += [[B[6] + 0.2, 'hiss', 0.04, DU[6] - 0.3], [END - 0.3, 'whoomp', 0.15, 0.4]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  anxious minor through the crash, lift at the collectors, same key at both ends for the loop
    [0.0, B[2], 100, 0.034, 165, 'minor', 2],
    [B[2], B[5], 112, 0.036, 165, 'minor', 3],
    [B[5], B[6], 100, 0.032, 220, 'major', 2],
    [B[6], END, 100, 0.034, 165, 'minor', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[END - 1.0, END, 0.08]],
    'braams': [[0.05, 0.2]], 'hit': 0.12, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/zim/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
