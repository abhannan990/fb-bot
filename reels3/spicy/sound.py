"""Music + sound effects for the spicy reel -> reels3/spicy/audio/mix.wav
python3 reels3/spicy/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/spicy/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [B[0] + 1.25, B[6] + 1.0, B[7] + D(7) * 0.5]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.22, 0.28] for c in cuts]
foley += [
    [B[0] + 0.55, 'chomp', 0.6], [B[0] + 0.85, 'chomp', 0.35], [B[0] + 1.3, 'stretch', 0.12, 0.5],         # bite, chew, freeze
    *[[B[1] + 0.15 + i * 0.32, 'whoosh', 0.16, 0.18] for i in range(7)], [B[1] + 0.6, 'stamp', 0.35], [B[1] + 1.4, 'stamp', 0.3],  # fanning, stamping
    [B[1] + 0.2, 'sizzle', 0.12, D(1) - 0.2],
    [B[2] + 0.3, 'clank', 0.25], [B[2] + 0.6, 'gulp', 0.5], [B[2] + 1.05, 'gulp', 0.5], [B[2] + 1.5, 'gulp', 0.45],   # grabs the glass, chugs
    [B[3] + 0.15, 'burp', 0.0] if False else [B[3] + 0.2, 'squelch', 0.35], [B[3] + 0.25, 'thud', 0.3],      # cough
    [B[4] + 0.1, 'sizzle', 0.2, D(4)], [B[4] + 0.2, 'roar', 0.08, D(4) - 0.3],                           # burns worse
    [B[5] + 0.1, 'whoosh', 0.3, 1.2], [B[5] + 0.6, 'squelch', 0.15],                                     # dive onto the tongue
    [B[6] + 0.2, 'rustle', 0.2, 0.6], *[[B[6] + 1.25 + 0.09 * i, 'plop', 0.2 + 0.03 * (i % 3)] for i in range(12)],   # peppers, oil rain
    [B[7] + 0.5, 'click', 0.5], [B[7] + 0.55, 'zap', 0.3], [B[7] + 0.9, 'beep', 0.15, 1.0], [B[7] + 1.0, 'sizzle', 0.15, D(7) - 1.0],   # gate opens, pulse
    [B[8] + 0.2, 'zap', 0.25], [B[8] + 0.9, 'whoomp', 0.4, 0.6], [B[8] + 0.95, 'roar', 0.22, D(8) - 1.0],   # nerve -> brain fire
    *[[B[9] + w + 0.35, 'plop', 0.3] for w in (0.0, 0.25, 0.4, 0.7, 0.9)], [B[9] + 0.8, 'pour', 0.15, 1.0],    # water drops bounce off
    [B[10] + 0.2, 'squelch', 0.3], [B[10] + 0.4, 'sizzle', 0.25, D(10) - 0.5],                         # spreads, burn grows
    [B[11] + 0.25, 'clank', 0.2], [B[11] + 0.55, 'gulp', 0.55], [B[11] + 1.0, 'gulp', 0.5], [B[11] + 1.45, 'gulp', 0.45],   # milk
    [B[12] + 0.2, 'stretch', 0.2, 1.0], *[[B[12] + 1.4 + 0.15 * i, 'pop', 0.18] for i in range(6)], [B[12] + 1.4, 'whoosh', 0.25, 1.2],   # casein wraps, lifts
    [B[13] + 0.3, 'hiss', 0.12, 0.9], [B[13] + 1.2, 'ding', 0.25],                                       # relief exhale
    [B[14] + 0.3, 'pop', 0.3],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 112, 0.03, 233, 'minor', 1],          # the bite
    [B[1], B[5], 132, 0.036, 233, 'minor', 2],        # mouth on fire, water, worse
    [B[5], B[9], 104, 0.032, 196, 'minor', 1],        # inside the tongue: curious
    [B[9], B[11], 124, 0.034, 196, 'minor', 2],       # water makes it worse
    [B[11], END, 118, 0.034, 262, 'major', 1],        # milk saves him
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[3] - 0.9, B[3], 0.1], [B[8] - 0.6, B[8] + 0.9, 0.09]],
       'braams': [[B[3] + 0.05, 0.16], [B[8] + 0.9, 0.12]], 'hit': B[11] + 0.05, 'hit_amp': 0.1,
       'heart': [], 'silence': [[B[3] - 0.05, B[3] + 0.05]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/spicy/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
