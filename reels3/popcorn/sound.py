"""Music + sound effects for the popcorn reel -> reels3/popcorn/audio/mix.wav
python3 reels3/popcorn/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/popcorn/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [B[8] + D(8) * 0.5, B[10] + D(10) * 0.58]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.2, 0.26] for c in cuts]
foley += [
    [0.0, 'sizzle', 0.16, B[1]], *[[0.3 + 0.35 * i, 'tick', 0.08] for i in range(6)],               # kernel trembling in hot oil
    [B[1] + 0.3, 'zap', 0.12], [B[1] + 0.8, 'plop', 0.18],                                          # x-ray on, the water drop
    [B[2] + 0.3, 'hiss', 0.12, D(2) - 0.3], [B[2] + 0.2, 'sizzle', 0.1, D(2)],                      # water -> steam
    *[[B[3] + 0.2 + 0.25 * i, 'clank', 0.08] for i in range(9)],                                     # steam slams the shell
    [B[4] + 0.2, 'stretch', 0.2, D(4) - 0.4], *[[B[4] + 0.3 + 0.2 * i, 'tick', 0.1 + 0.01 * i] for i in range(10)],   # gauge climbing
    [B[5], 'sizzle', 0.2, D(5)], *[[B[5] + 0.15 + 0.18 * i, 'clank', 0.07] for i in range(12)],    # pot shaking on the plate
    [B[6] + 0.08, 'pop', 0.55], [B[6] + 0.1, 'boom', 0.18], [B[6] + 0.12, 'whoomp', 0.2],         # THE POP (slow motion)
    [B[7] + 0.1, 'stretch', 0.18, 1.2], [B[7] + 0.4, 'whoosh', 0.15, 1.2],                          # starch foams out
    [B[8] + 0.2, 'ding', 0.12], *[[B[8] + D(8) * 0.5 + 0.08 * i, 'pop', 0.22 - 0.01 * i] for i in range(14)],   # pot overflows, popping storm
    [B[8] + D(8) * 0.5 + 0.1, 'thud', 0.2],                                                          # she jumps back
    [B[9] + 0.1, 'hiss', 0.3, 0.9], [B[9] + 0.15, 'pop', 0.3], [B[9] + 1.2, 'hiss', 0.25, 0.7], [B[9] + 1.25, 'pop', 0.25],
    [B[10] + 0.3, 'tick', 0.15], [B[10] + D(10) * 0.58 + 0.2, 'hiss', 0.1, 0.8], [B[10] + D(10) * 0.58 + 0.3, 'beep', 0.08],
    [B[11] + 0.2, 'rustle', 0.2, 0.6], [B[11] + 0.9, 'chomp', 0.3], [B[11] + 1.3, 'chomp', 0.25],    # crunch
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 104, 0.026, 233, 'minor', 1],          # suspense in the pot
    [B[3], B[6], 116, 0.032, 196, 'minor', 2],         # pressure builds
    [B[6] + 0.3, B[10], 124, 0.034, 262, 'major', 2],  # pop! bouncy
    [B[10], END, 112, 0.03, 294, 'major', 1],          # movie night
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[4], B[6], 0.14]],
       'braams': [[B[3] + 0.05, 0.12]], 'hit': B[6] + 0.06, 'hit_amp': 0.14,
       'heart': [], 'silence': [[B[6] - 0.25, B[6] + 0.05]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/popcorn/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
