"""Music + sound effects for the chips-can fizz reel -> reels3/chips/audio/mix.wav
python3 reels3/chips/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/chips/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda key, i, frac=0.5: WORD.get(key, B[i] + D(i) * frac)        # absolute word time (same keys as shots.js)
## the same in-shot cut times as src/shots.js INCUTS
incuts = [B[2] + D(2) * 0.5, B[3] + D(3) * 0.5, W("that's@l12", 11, 0.55)]
cuts = sorted(B[1:] + incuts)
bite = W('bite@l1', 0, 0.3) + 0.15; xcut = W('so@l2', 1, 0.55); fl = W('flipped@l5', 4, 0.6) - 0.15
stab = W('stab@l6', 5, 0.55); go = W('pump@l7', 6, 0.25); out = W('pull@l9', 8, 0.25)
flip2 = W('flip@l11', 10, 0.6) - 0.1; three = W('three@l12', 11, 0.12)
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    [bite, 'chomp', 0.7], [bite + 0.05, 'squelch', 0.55], [bite + 0.2, 'plop', 0.25],             # bite, cream squirts
    [B[1] + 0.2, 'ding', 0.12], [xcut, 'whoosh', 0.3, 0.5], [xcut + 0.05, 'zap', 0.15],            # magnifier, x-ray
    *[[B[2] + 0.2 + i * 0.12, 'squelch', 0.18] for i in range(6)], [B[2] + 0.1, 'motor', 0.15, D(2)],  # batter squirts
    [B[3] + 0.1, 'roar', 0.12, D(3)], [B[3] + D(3) * 0.5, 'sizzle', 0.2, D(3) * 0.5],            # oven
    [fl - 0.2, 'whoosh', 0.35, 0.5], [fl + 0.35, 'clank', 0.5], [fl + 0.55, 'thud', 0.4],        # flip
    [stab - 0.3, 'motor', 0.2, 0.35], [stab, 'stamp', 0.45], [stab + 0.02, 'click', 0.5],        # needles stab
    [go, 'squelch', 0.4], [go + 0.1, 'pour', 0.35, D(6) - 0.4],                                  # cream pumped
    [B[7] + 0.1, 'stretch', 0.35, D(7) - 0.3], [B[7] + 0.4, 'squelch', 0.2],                     # air pockets pushed
    [out, 'whoosh', 0.3, 0.3], [out + 0.05, 'pop', 0.4], [out + 0.5, 'ding', 0.2],              # needles out, tiny holes
    [B[9] + 0.05, 'tick', 0.2, D(9)], [B[9] + 0.05, 'motor', 0.2, D(9)], [B[9] + 0.5, 'rustle', 0.25, 1.2],  # wrapping line
    [flip2, 'whoosh', 0.3, 0.4], [flip2 + 0.4, 'rustle', 0.2, 0.5],                              # girl flips her chips
    *[[three + i * 0.25, 'ding', 0.35] for i in range(3)],                                       # 3 dots ping
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 120, 0.035, 262, 'major', 2],          # bite surprise
    [B[1], B[2], 100, 0.03, 220, 'minor', 1],          # mystery: no hole
    [B[2], B[5], 124, 0.038, 294, 'major', 2],         # bakery line, bouncy
    [B[5], B[9], 112, 0.037, 220, 'minor', 2],         # the trick: needles + cream
    [B[9], B[11], 126, 0.037, 262, 'major', 2],        # wrapping, flip yours
    [B[11], END, 104, 0.032, 262, 'major', 1],         # reveal: 3 dots
]
sfx = dict(shots['sfx']); sfx.update({
    'groove': G, 'foley': foley,
    'pluck': [], 'score': [[0, 0.0], [B[1], 0.0], [B[1] + 0.2, 0.05], [B[2], 0.0], [END, 0.0]],
    'riser': [[B[5] - 0.7, B[5] + 0.05, 0.1], [B[11] - 0.8, B[11], 0.12]],
    'braams': [[stab, 0.2]], 'hit': bite, 'hit_amp': 0.08,
    'heart': [], 'silence': [[B[11] - 0.15, B[11] - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/chips/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
