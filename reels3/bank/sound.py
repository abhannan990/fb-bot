"""Music + sound effects for the bank reel -> reels3/bank/audio/mix.wav
python3 reels3/bank/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/bank/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/bank/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [0.4]}   # same as src/shots.js CUTF
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.2, 'rustle', 0.25, 0.8], [0.6, 'thud', 0.15], [w('go@l1', 0), 'ding', 0.25]]                               # cash slid across
foley += [[B[1] + 0.1 + i * 0.12, 'rustle', 0.12, 0.15] for i in range(10)] + [[B[1] + 1.2, 'kaching', 0.35]]           # bills counted
foley += [[B[2] + 0.05, 'clank', 0.3], [B[2] + 0.3, 'scrape', 0.2, 0.6], [B[2] + 0.5, 'motor', 0.15, 0.8], [w('vault@l3', 2), 'thud', 0.3]]
foley += [[B[3] + 0.1, 'whoosh', 0.35, 1.2], [B[3] + 0.2, 'rustle', 0.3, 1.6]]                                          # money flies out
foley += [[B[4] + 0.3, 'tick', 0.2, 0.4], [B[4] + 0.5, 'beep', 0.12, 0.2], [w('seven@l5', 4), 'ding', 0.3]]              # car keys jingle + unlock
foley += [[B[5] + 0.7, 'beep', 0.3, 0.25], [B[5] + 0.75, 'kaching', 0.3], [w('twenty-one@l6', 5), 'stamp', 0.4]]
foley += [[B[6] + 0.2, 'rustle', 0.2, 0.5]]
foley += [[B[7] + 0.1, 'stretch', 0.15], [B[7] + 0.5, 'whoomp', 0.2, 0.6], [B[7] + 0.9, 'whoomp', 0.25, 0.6]]           # bars grow
foley += [[B[8] + 0.35 + i * 0.18, 'ding', 0.12] for i in range(4)]                                                        # four coins
foley += [[B[9] + 0.35 + i * 0.12, 'ding', 0.12] for i in range(4)] + [[w('over@l10', 9) + 0.05, 'thud', 0.5], [w('over@l10', 9) + 0.07, 'clank', 0.4], [w('over@l10', 9) + 0.25, 'kaching', 0.35]]
foley += [[B[10] + 0.3, 'stretch', 0.2], [B[10] + 1.3, 'kaching', 0.3]] + [[B[10] + 1.4 + i * 0.22, 'ding', 0.08] for i in range(8)]
foley += [[B[11] + 1.6, 'pop', 0.3]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  bright daytime, light funk
    [0.0, B[1], 104, 0.032, 196, 'major', 1],
    [B[1], B[3], 110, 0.034, 220, 'major', 1],
    [B[3], B[6], 118, 0.038, 196, 'major', 2],          # money goes out, loans
    [B[6], B[9], 100, 0.03, 175, 'minor', 1],           # grandma's tiny interest
    [B[9], B[11], 120, 0.04, 165, 'minor', 2],          # the bank wins
    [B[11], END, 108, 0.032, 196, 'major', 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[w('over@l10', 9) - 0.8, w('over@l10', 9) + 0.05, 0.1]],
    'braams': [[w('over@l10', 9) + 0.05, 0.25]], 'hit': w('over@l10', 9) + 0.05, 'hit_amp': 0.12,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/bank/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
