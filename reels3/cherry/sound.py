"""Music + sound effects for the chocolate-cherry reel -> reels3/cherry/audio/mix.wav
python3 reels3/cherry/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/cherry/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda key, i, frac=0.5: WORD.get(key, B[i] + D(i) * frac)        # absolute word time (same keys as shots.js)
# the same in-shot cut times as src/shots.js INCUTS
incuts = [B[13] + D(13) * 0.45, W('so@l3', 2, 0.5), W('belt@l5', 4, 0.6) - 0.15, W('white@l6', 5, 0.55) - 0.1, W('worker@l10', 9, 0.45) - 0.1]
cuts = sorted(B[1:] + incuts)
bite = W('bite@l1', 0, 0.45) + 0.12
gush = B[1] + 0.25
k0 = W('solid@l7', 6, 0.35) - 0.25; knocks = [k0, k0 + 0.27, k0 + 0.54]
first = W('chops@l11', 10, 0.2) + 0.05; gap = max(0.28, (BEATS[10][1] - first - 0.4) / 6)
chops = [first] + [first + 0.35 + i * gap * 0.8 for i in range(1, 7)]
hero = W('worker@l10', 9, 0.45) - 0.1
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    [bite - 0.02, 'click', 0.5], [bite, 'pop', 0.45], [bite + 0.03, 'squelch', 0.5],                     # crack + squirt
    [gush - 0.1, 'pour', 0.5, D(1) - 0.2], [gush + 0.4, 'plop', 0.25], [gush + 0.8, 'plop', 0.2],          # syrup gushes, drips
    [B[2] + 0.2, 'ding', 0.15], [incuts[0], 'whoosh', 0.35, 0.5], [incuts[0] + 0.1, 'fizz', 0.12, 1.0],    # x-ray reveal
    [B[3] + 0.05, 'whoosh', 0.45, 1.2],                                                                    # fly into the factory
    [B[3] + 0.2, 'tick', 0.12, B[8] - B[3] - 0.3],                                                         # machines running
    *[[B[4] + 0.2 + 0.43 * i, 'clank', 0.08] for i in range(int(D(4) / 0.43))],                           # belt rollers
    *[[B[5] + 0.25 + 0.545 * i, 'plop', 0.3] for i in range(int(D(5) / 0.545))],                          # paste plops on
    *[[k, 'click', 0.85] for k in knocks], *[[k + 0.01, 'clank', 0.2] for k in knocks],                    # knock knock knock
    [B[7] + 0.05, 'pour', 0.45, D(7) - 0.1],                                                               # chocolate waterfall
    *[[B[8] + 0.3 + i * 0.07, 'plop', 0.18] for i in range(12)], [BEATS[8][1] - 0.2, 'clank', 0.45],       # into the box, lid shuts
    [hero, 'ding', 0.35], [hero + 0.05, 'pop', 0.3],                                                       # enzyme appears
    *[[c, 'pop', 0.4] for c in chops], *[[c + 0.02, 'ding', 0.12] for c in chops],                         # chop chop chop
    [B[11] + 0.3, 'fizz', 0.15, D(11) - 0.5], [B[11] + 0.6, 'squelch', 0.15], [B[11] + 1.6, 'squelch', 0.15],  # paste melts
    *[[B[12] + 0.05 + (D(12) - 0.4) * (i / 13) ** 0.33, 'tick', 0.4, 0.06] for i in range(14)],           # calendar flips
    [B[13] + 0.1, 'ding', 0.25], [W('itself@l14', 13, 0.6), 'ding', 0.3],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 120, 0.035, 262, 'major', 2],          # bite + squirt: playful hit
    [B[2], B[3], 100, 0.03, 220, 'minor', 1],          # "no hole?" mystery
    [B[3], B[9], 124, 0.038, 294, 'major', 2],         # factory: busy, bouncy
    [B[9], B[12], 108, 0.035, 220, 'minor', 1],        # the secret enzyme: curious, sneaky
    [B[12], END, 120, 0.035, 262, 'major', 2],         # payoff
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[2], 0.0], [B[2] + 0.2, 0.05], [B[3], 0.0], [B[9], 0.0], [B[9] + 0.3, 0.05], [B[12], 0.0], [END, 0.0]],
    'riser': [[B[3] - 0.7, B[3] + 0.05, 0.1], [B[9] - 0.6, hero, 0.1]],
    'braams': [[B[13], 0.22]], 'hit': bite, 'hit_amp': 0.12,
    'heart': [], 'silence': [[B[3] - 0.15, B[3] - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/cherry/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
