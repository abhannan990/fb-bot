"""Music + sound effects for the cash reel -> reels3/cash/audio/mix.wav
python3 reels3/cash/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/cash/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/cash/timeline.json')))['lines']:
    for w in l.get('words', []): W.setdefault(w['w'].strip('.,?!').lower() + '@' + l['id'], w['s'])
w = lambda k: W[k]
# in-shot cuts (same fractions as src/shots.js CUTS)
CF = {0: [0.48], 1: [0.42], 2: [0.5], 3: [0.5], 4: [0.5], 8: [0.5], 10: [0.45, 0.72], 12: [0.45], 13: [0.45]}
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.1 + k * 0.21, 'chomp', 0.45] for k in range(10)]                          # chomping cash
foley += [[0.25, 'rip', 0.35], [0.9, 'rip', 0.3], [1.5, 'rip', 0.3], [0.6, 'rustle', 0.25, 1.2]]
foley += [[B[1] + DU[1] * 0.1, 'rustle', 0.2, 0.5]]                                  # envelope
foley += [[B[1] + DU[1] * 0.42 + 0.05, 'ding', 0.2], [B[1] + DU[1] * 0.42 + 0.06, 'whoomp', 0.15, 0.5]]   # shock hit
foley += [[B[2] + 0.2, 'squelch', 0.2, 1.0], [w('chewed@l3'), 'chomp', 0.35], [w('pieces@l3'), 'squelch', 0.18]]
foley += [[B[3] + 0.4 + k * 0.27, 'thud', 0.12] for k in range(6)]                    # trotting paws
foley += [[w('end@l4'), 'pop', 0.2], [B[3] + DU[3] * 0.55, 'squelch', 0.12]]
foley += [[B[4] + 0.1, 'pour', 0.3, 2.6], [w('scrap@l5'), 'squelch', 0.15], [w('three@l5'), 'ding', 0.25], [w('times@l5'), 'ding', 0.2]]
foley += [[B[5] + 0.05 + i * DU[5] * 0.55 / 15, 'click', 0.18] for i in range(15)]    # pieces snapping in
foley += [[B[5] + DU[5] * 0.62 + i * 0.18, 'tape', 0.3, 0.2] for i in range(3)]
foley += [[B[6], 'whoomp', 0.15, 0.6], [w('secret@l7'), 'ding', 0.3], [w('rule@l7'), 'ding', 0.22]]
foley += [[B[7] + i * DU[7] * 0.8 / 18 * 0.62 / 0.62, 'tick', 0.0] for i in range(0)]
foley += [[B[7] + 0.1 + i * 0.11, 'click', 0.12] for i in range(16)] + [[w('survives@l8'), 'ding', 0.35]]
foley += [[B[8] + 0.1, 'rustle', 0.22, 0.6], [B[8] + DU[8] * 0.5, 'kaching', 0.4]]
foley += [[B[9] + DU[9] * 0.25, 'rip', 0.6, 0.4], [B[9] + DU[9] * 0.25 + 0.6, 'stamp', 0.6], [w('nothing@l10'), 'boom', 0.25, 1.2]]
foley += [[B[10] + 0.3, 'whoosh', 0.2, 0.6], [w('burnt@l11'), 'hiss', 0.18, 0.4], [w('chewed@l11'), 'chomp', 0.3], [w('rotten@l11'), 'squelch', 0.15]]
foley += [[B[10] + DU[10] * 0.5 + k * 0.6, 'click', 0.15] for k in range(4)]          # tweezers
foley += [[B[11] + i * 0.06 + 0.37, 'thud', 0.22] for i in range(0, 31, 2)] + [[w('cases@l12'), 'stamp', 0.4]]
foley += [[B[12] + 0.2, 'rustle', 0.3, 0.8], [w('back@l13'), 'kaching', 0.45]]
burp = B[13] + DU[13] * 0.45
foley += [[B[13] + 0.2, 'woof', 0.25], [burp, 'burp', 0.75, 0.6], [burp + 0.7, 'ding', 0.2]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 120, 0.034, 262, 'major', 2],          # chaos hook
    [B[2], B[4], 100, 0.034, 220, 'minor', 1],         # x-ray + yard: uh-oh
    [B[4], B[6], 112, 0.034, 294, 'major', 1],         # wash + tape: busy
    [B[6] + 0.3, B[7], 96, 0.03, 220, 'minor', 0],     # secret rule: hush
    [B[7], B[9], 126, 0.038, 262, 'major', 2],         # the rule + bank swap
    [B[9], B[10], 92, 0.036, 196, 'minor', 2],         # rip: worth nothing
    [B[10], B[12], 108, 0.032, 247, 'major', 1],       # cash experts, cases
    [B[12], burp - 0.15, 122, 0.038, 262, 'major', 2], # money back
    [burp + 0.55, END, 104, 0.03, 262, 'major', 1],    # not sorry
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[6], 0.0], [B[6] + 0.2, 0.05], [B[7] - 0.1, 0.05], [B[7], 0.0], [END, 0.0]],
    'riser': [[B[6] + 0.3, B[7] + 0.05, 0.12], [B[9] - 0.6, B[9] + DU[9] * 0.25, 0.1]],
    'braams': [[w('nothing@l10'), 0.25]], 'hit': w('nothing@l10'), 'hit_amp': 0.14,
    'heart': [], 'silence': [[burp - 0.15, burp + 0.5]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/cash/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
