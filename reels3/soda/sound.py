"""Music + sound effects for the soda-can fizz reel -> reels3/soda/audio/mix.wav
python3 reels3/soda/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/soda/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda key, i, frac=0.5: WORD.get(key, B[i] + D(i) * frac)        # absolute word time (same keys as shots.js)
## the same in-shot cut times as src/shots.js INCUTS
incuts = [B[2] + D(2) * 0.5, B[5] + D(5) * 0.5, B[11] + D(11) * 0.45, W('explodes@l13', 12, 0.35)]
cuts = sorted(B[1:] + incuts)
pop1 = W('open@l1', 0, 0.3) + 0.05; pump = W('pumped@l5', 4, 0.5) - 0.2; seal = W('sealed@l8', 7, 0.35)
pop2 = W('open@l11', 10, 0.35); boom = W('explodes@l13', 12, 0.35)
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    [pop1 - 0.05, 'click', 0.8], [pop1, 'hiss', 0.55, 0.5], [pop1 + 0.05, 'fizz', 0.45, 2.2],        # crack open, fizz
    [B[1] + 0.1, 'ding', 0.12], [B[1] + 0.2, 'fizz', 0.05, D(1) - 0.3],                             # x-ray: quiet can
    [B[2] + 0.1, 'motor', 0.12, D(2)], [B[2] + 0.4, 'crackle', 0.15, 1.5],                           # cold tank, frost
    [pump, 'clank', 0.4], [pump + 0.05, 'hiss', 0.5, D(4) - (pump - B[4])],                          # CO2 pumped in
    [B[5] + 0.2, 'surge', 0.2, 2.0],                                                                  # gas squeezed down
    [B[6] + 0.05, 'tick', 0.2, D(6)], [B[6] + 0.05, 'motor', 0.25, D(6)],                            # filler spins
    *[[B[6] + 0.15 + i * 0.18, 'clank', 0.08] for i in range(10)],
    [seal - 0.05, 'clank', 0.6], [seal, 'stamp', 0.5], [seal + 0.05, 'crank', 0.3],                  # lid seamed
    [B[8] + 0.3, 'air', 0.3, 1.2], [B[8] + 1.0, 'beep', 0.15],                                       # tyre pump, gauges
    [B[9] + 0.2, 'stretch', 0.35, 1.2], [B[9] + 0.5, 'thud', 0.25],                                  # squeeze, rock hard
    [pop2 - 0.05, 'click', 0.9], [pop2, 'hiss', 0.7, 0.9], [pop2 + 0.1, 'fizz', 0.5, 2.0],           # macro pop
    [B[11] + 0.05, 'fizz', 0.55, D(11)], [B[11] + 0.3, 'surge', 0.25, 2.5],                          # millions of bubbles
    [boom - 0.05, 'click', 0.8], [boom, 'boom', 0.45], [boom + 0.02, 'hiss', 0.7, 1.2], [boom + 0.1, 'fizz', 0.6, 2.5],  # warm explodes
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 120, 0.035, 262, 'major', 2],          # pop + fizz
    [B[1], B[2], 100, 0.03, 220, 'minor', 1],          # mystery: where were the bubbles?
    [B[2], B[6], 118, 0.036, 247, 'minor', 2],         # cold + CO2 + pressure, building
    [B[6], B[10], 128, 0.038, 294, 'major', 2],        # factory speed, seal, tyre
    [B[10], boom - 0.1, 124, 0.037, 262, 'major', 2],  # release
    [boom + 0.3, END, 100, 0.03, 262, 'major', 1],     # warm-soda gag
]
sfx = dict(shots['sfx']); sfx.update({
    'groove': G, 'foley': foley,
    'pluck': [], 'score': [[0, 0.0], [B[1], 0.0], [B[1] + 0.2, 0.05], [B[2], 0.0], [END, 0.0]],
    'riser': [[B[6] - 0.7, B[6] + 0.05, 0.1], [pop2 - 0.8, pop2, 0.1], [boom - 1.0, boom, 0.12]],
    'braams': [[seal, 0.2]], 'hit': pop1, 'hit_amp': 0.08,
    'heart': [], 'silence': [[pop2 - 0.15, pop2 - 0.02], [boom - 0.15, boom - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/soda/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
