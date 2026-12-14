"""Music + sound effects for the onion reel -> reels3/onion/audio/mix.wav
python3 reels3/onion/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/onion/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
# the same in-shot cut times as src/shots.js INCUTS
incuts = [B[0] + 1.3, (B[2] + B[3]) / 2, (B[6] + B[7]) / 2, W('wash', 8, 7, 1.6) - 0.1, W('goggles', 13, 12, 2.2) + 0.25]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
chops = lambda t0, t1, rate, g=0.35: [[t0 + i / rate, 'click', g] for i in range(int((t1 - t0) * rate))]
foley += [
    *chops(B[0] + 0.15, B[0] + 1.3, 3.2), [B[0] + 1.35, 'stretch', 0.15, 0.6],                       # chopping, then a sniffle
    [B[1] + 0.1, 'whoosh', 0.25, 0.4], [B[1] + 0.6, 'whoosh', 0.2, 0.3], [B[1] + 1.1, 'whoosh', 0.2, 0.3],   # fanning her face
    [B[2] + 0.3, 'tick', 0.2, 1.2],                                                                    # the cells sit, ticking like bombs
    [B[3] + 0.55, 'clank', 0.6], [B[3] + 0.58, 'squelch', 0.5], *[[B[3] + 0.6 + 0.05 * i, 'pop', 0.25] for i in range(8)],   # knife smash
    [B[4] + 0.15, 'hiss', 0.4, 1.8], [B[4] + 0.2, 'fizz', 0.25, 1.6],                                  # gas forms
    *chops(B[5] + 0.1, B[5] + 1.2, 2.4, 0.25), [B[5] + 0.4, 'whoosh', 0.25, 1.4],                       # gas floats up
    [B[6] + 0.45, 'zap', 0.35] if False else [B[6] + 0.45, 'hiss', 0.5, 0.5], [B[6] + 1.0, 'beep', 0.18, 0.9],  # sting, nerve signal
    [B[7] + 0.15, 'pour', 0.35, 1.2], *[[B[7] + 0.3 + 0.18 * i, 'plop', 0.18] for i in range(5)],     # tears pump out
    *[[B[8] + 0.2 + i / 1.6, 'squelch', 0.45] for i in range(3)], [B[8] + 0.3, 'hiss', 0.3, 1.5],     # dull knife squashes
    [B[9] + 0.9, 'ding', 0.25], [B[9] + 1.2, 'click', 0.5],                                            # sharp knife glints
    [B[10] + 0.2, 'clank', 0.2], [B[10] + 0.3, 'hiss', 0.12, 1.6], [B[10] + 0.4, 'tick', 0.2, 1.4],   # ice + frost + gauge
    [B[11], 'motor', 0.1, B[12] - B[11]], *chops(B[11] + 0.1, B[12] - 0.1, 3.4, 0.12),             # fan hum
    *chops(B[12] + 0.05, END - 0.3, 4.0, 0.3), [W('goggles', 13, 12, 2.2), 'boing', 0.5] if False else [W('goggles', 13, 12, 2.2), 'pop', 0.6],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 120, 0.035, 262, 'major', 1],          # cosy kitchen
    [B[2], B[4], 100, 0.032, 220, 'minor', 1],         # tiny bombs: sneaky
    [B[4], B[8], 128, 0.034, 220, 'minor', 2],         # attack on the eye
    [B[8], B[12], 116, 0.034, 247, 'major', 1],        # the fixes
    [B[12], END, 124, 0.034, 262, 'major', 2],         # grandma's goggles: fun
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[2], B[3] + 0.5, 0.1], [B[5], B[6] + 0.45, 0.08]],
    'braams': [[B[3] + 0.55, 0.16]], 'hit': B[6] + 0.45, 'hit_amp': 0.1,
    'heart': [], 'silence': [[W('goggles', 13, 12, 2.2) - 0.25, W('goggles', 13, 12, 2.2) - 0.05]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/onion/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
