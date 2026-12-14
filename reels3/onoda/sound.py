"""Music + sound design for the invasion-onoda military reel -> reels3/ball/audio/mix.wav
python3 reels3/ball/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/onoda/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/onoda/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WORD = {}
for ln in tl['lines']:
    for w in ln['words']:
        WORD.setdefault(re.sub(r"[^a-z0-9\-']", '', w['w'].lower()) + '@' + ln['id'], w['s'])
W = lambda w, l, fb=None: WORD.get(f'{w}@l{l}', fb if fb is not None else B[l - 1] + 0.5)
# same in-shot cuts as src/shots.js INCUTS
incuts = [W('soldier', 1), W('take', 3) - 0.3, W('trick', 5) - 0.2, W('heat', 6), W('alone', 7) - 0.15, W('looking', 8) - 0.1, W('commander', 9) + 0.1, W('lowers', 11) + 0.15]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.15, 'whoosh', 0.12, 0.35] for c in cuts]          # softer whooshes: a drama, not a comedy
foley += [[B[5] + 0.05, 'rain', 0.12, B[6] - B[5]],
    [0.25, 'rustle', 0.5], [0.6, 'rustle', 0.35],                              # leaves part
    [W('soldier', 1), 'thud', 0.35],
    [B[2] + 0.1, 'rustle', 0.25], [W('never', 3) - 0.1, 'clank', 0.12],          # salute, rifle sling
    *[[B[3] + 0.6 + i * 0.25, 'rustle', 0.12] for i in range(5)],               # paper flutter
    [B[4] + 0.2, 'rustle', 0.3], [W('trick', 5), 'rip', 0.35], [W('trick', 5) + 0.15, 'rustle', 0.4],
    [B[5] + 0.3, 'chomp', 0.25], [B[5] + 0.9, 'chomp', 0.2],
    [W('alone', 7), 'thud', 0.25],
    *[[B[7] + 0.2 + i * 0.38, 'thud', 0.08, 0.2] for i in range(7)],            # footsteps
    [W('only', 9), 'clank', 0.15],
    [W('lowers', 11), 'clank', 0.2], [W('lowers', 11) + 0.5, 'thud', 0.2],
]
T = [  # taiko score [t0, t1, bpm, amp, root, energy]
    [0.0, B[1], 76, 0.11, 147, 1],            # hook: drum + pluck
    [B[1], B[3], 72, 0.1, 147, 1],          # 1944, orders
    [B[3], B[5], 72, 0.1, 131, 1],          # leaflets, trick
    [B[5], B[7], 60, 0.09, 131, 0],           # survival, alone: drone only
    [B[7], B[10], 84, 0.1, 147, 2],          # 1974: the traveller, the refusal, the flight
    [B[10], END, 56, 0.1, 165, 1],          # surrender + outro
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': [], 'taiko': T, 'foley': foley,
    'jungle': [[0, B[5], 0.08], [B[5], B[6], 0.04], [B[6], B[7], 0.03], [B[7], B[9], 0.08], [B[10], END, 0.08]],
    'radial': [[B[3], B[4], 0.16], [B[9], B[10], 0.2]],
    'air': [[0, 0.3], [END, 0.3]],
    'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[10] - 0.9, W('lowers', 11) - 0.05, 0.1]],
    'braams': [[W('seventy-four', 1, 2.5), 0.22], [W('twenty-nine', 12, B[11] + 0.2), 0.2]], 'hit': W('surrender', 3) - 0.05, 'hit_amp': 0.12,
    'heart': [[B[8], B[10], 80]],
    'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/onoda/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
