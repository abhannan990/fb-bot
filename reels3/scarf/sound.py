"""Music + sound effects for the scarf reel -> reels3/scarf/audio/mix.wav
python3 reels3/scarf/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/scarf/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/scarf/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
cuts = sorted(B[1:] + [w('scarves@l1', 0) - 0.1, w('behind@l3', 2) - 0.2, w('up@l3', 2) - 0.15, w('goggles@l6', 5) - 0.25, w('check@l8', 7) - 0.05])
foley = [[c - 0.12, 'whoosh', 0.22, 0.35] for c in cuts]
foley += [[w('never@l2', 1), 'whistle', 0.12, 1.2]]                                              # enemy dives out of the sun
for k in ['left@l3', 'right@l3', 'behind@l3', 'up@l3', 'again@l3']: foley.append([w(k, 2) - 0.1, 'rustle', 0.18, 0.3])   # leather creak on each head turn
foley += [[B[3] + 0.3 + i * 0.3, 'scrape', 0.12, 0.25] for i in range(9)]                          # wool rubbing
foley += [[B[4] + 0.3 + i * 0.45, 'rustle', 0.1, 0.4] for i in range(8)]                            # silk sliding (soft)
foley += [[B[5] + 0.2 + i * 0.25, 'sizzle', 0.06, 0.3] for i in range(10)] + [[w('goggles@l6', 5) + 0.05 + i * 0.09, 'plop', 0.1] for i in range(5)]   # oil splats
foley += [[w('scarf@l7', 6) - 0.25, 'rustle', 0.3, 0.5], [w('again@l7', 6), 'ding', 0.12]]
foley += [[w('check@l8', 7) - 0.4, 'gun', 0.4, 1.4], [w('check@l8', 7) + 0.4, 'whoosh', 0.35, 0.9], [w('six@l8', 7) + 0.3, 'gun', 0.3, 0.9]]
foley += [[w('last@l9', 8) - 0.05, 'pop', 0.25]]
O = [  # [t0, t1, bpm, amp, root, energy]  string ostinato that builds to the attack
    [0.0, B[1], 132, 0.05, 147, 0],
    [B[1], B[2], 132, 0.055, 147, 1],
    [B[2], B[5], 132, 0.05, 147, 1],
    [B[5], B[7], 140, 0.06, 156, 1],
    [B[7], B[8], 150, 0.075, 165, 2],
    [B[8], END, 120, 0.045, 147, 0],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': [], 'ostinato': O, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'radial': [[0, END, 0.16]], 'air': [(0, 0.6), (END, 0.6)],
    'riser': [[w('check@l8', 7) - 1.2, w('check@l8', 7), 0.1]],
    'braams': [[w('check@l8', 7), 0.25]], 'hit': w('check@l8', 7), 'hit_amp': 0.12,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/scarf/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
