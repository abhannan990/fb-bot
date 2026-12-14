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
incuts = [W('trucks@l10', 9, 0.35) + 0.5]
cuts = sorted(B[1:] + incuts)
pop = W('open@l1', 0, 0.25) + 0.1; look = W('half@l1', 0, 0.55); blast = W('blasts@l5', 4, 0.5) - 0.15
hit = W('pillow@l9', 8, 0.3); bite = B[11] + D(11) * 0.55
foley = [[c - 0.12, 'whoosh', 0.18, 0.3] for c in cuts]
foley += [
    [pop - 0.15, 'rustle', 0.5, 0.4], [pop, 'pop', 0.6], [pop + 0.05, 'hiss', 0.2, 0.4], [look + 0.1, 'beep', 0.2, 0.4],  # bag pops open, "rip-off"
    [B[1] + 0.2, 'ding', 0.15], [B[1] + 0.3, 'fizz', 0.06, D(1) - 0.4],                                               # x-ray gas
    [B[2] + 0.05, 'sizzle', 0.45, D(2)], [B[2] + 0.05, 'sizzle', 0.2, D(2)],                                            # fryer
    [B[3] + 0.05, 'rustle', 0.3, D(3)], *[[B[3] + 0.2 + i * 0.3, 'tick', 0.15] for i in range(6)],                       # weigher
    [blast - 0.3, 'clank', 0.4], [blast, 'hiss', 0.6, 0.6], [blast + 0.05, 'whoomp', 0.3],                              # nitrogen blast
    [B[5] + 0.2, 'whoosh', 0.35, 0.8], [B[5] + 0.6, 'pop', 0.2], [B[5] + 0.8, 'pop', 0.15],                              # O2 shoved out
    [B[6] + 0.2, 'chomp', 0.35], [B[6] + 0.7, 'chomp', 0.3], [B[6] + 1.2, 'chomp', 0.3], [B[6] + 1.6, 'crack', 0.3],    # O2 attacks chip
    [B[7] + 0.2, 'ding', 0.2], *[[B[7] + 0.7 + i * 0.12, 'tick', 0.08] for i in range(10)],                            # lazy N2, calendar
    [hit - 0.35, 'whoosh', 0.3, 0.35], [hit, 'thud', 0.6], [hit + 0.05, 'stretch', 0.3, 0.5], [hit + 0.2, 'pop', 0.2],   # pillow
    [B[9] + 0.05, 'motor', 0.35, D(9)], [B[9] + D(9) * 0.3, 'thud', 0.5], [B[9] + D(9) * 0.3 + 0.1, 'rustle', 0.4, 0.8],  # truck bump
    [B[10] + 0.15, 'hiss', 0.3, 1.0], [B[10] + 1.7, 'hiss', 0.2, 0.6], [B[10] + 1.9, 'ding', 0.3],                        # big breath, 78%
    [bite, 'crack', 0.6], [bite + 0.05, 'chomp', 0.4], [bite + 0.3, 'chomp', 0.3], [bite + 0.6, 'chomp', 0.25],          # crunch
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  — this reel: slower funky G/Bb grooves (different from the last reels)
    [0.0, B[1], 96, 0.034, 196, 'minor', 1],           # grumpy grandpa
    [B[1], B[2], 88, 0.03, 233, 'minor', 1],           # mystery gas
    [B[2], B[5], 108, 0.038, 196, 'major', 2],         # night shift line
    [B[5], B[8], 100, 0.036, 233, 'minor', 2],         # oxygen vs nitrogen battle
    [B[8], B[10], 112, 0.038, 196, 'major', 2],        # pillow, truck
    [B[10], END, 96, 0.032, 233, 'major', 1],          # punchline
]
sfx = dict(shots['sfx']); sfx.update({
    'groove': G, 'foley': foley,
    'pluck': [], 'score': [[0, 0.0], [B[1], 0.0], [B[1] + 0.2, 0.05], [B[2], 0.0], [END, 0.0]],
    'riser': [[B[2] - 0.6, B[2] + 0.05, 0.08], [blast - 0.8, blast, 0.1], [B[10] - 0.6, B[10], 0.1]],
    'braams': [[blast, 0.15]], 'hit': pop, 'hit_amp': 0.07,
    'heart': [], 'silence': [[B[10] - 0.12, B[10] - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/chips/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
