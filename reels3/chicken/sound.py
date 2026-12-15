"""Music + sound effects for the chicken reel -> reels3/chicken/audio/mix.wav
python3 reels3/chicken/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/chicken/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [B[4] + D(4) / 3, B[4] + 2 * D(4) / 3, B[5] + D(5) * 0.5, B[6] + 0.8, B[9] + D(9) * 0.45]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.2, 0.26] for c in cuts]
foley += [
    [0.0, 'pour', 0.18, B[1] + 0.5], *[[0.3 + 0.4 * i, 'squelch', 0.12] for i in range(5)],         # tap running, wet chicken
    [B[1] + 0.45, 'click', 0.6], [B[1] + 0.5, 'hiss', 0.08, 1.2], [B[1] + 0.55, 'zap', 0.15],      # UV switch on, tube hum
    [B[2], 'pour', 0.12, D(2)], *[[B[2] + 0.2 + 0.22 * i, 'plop', 0.22] for i in range(8)],          # slow-mo splashes
    [B[3] + 0.3, 'whoosh', 0.25, 1.5], *[[B[3] + 0.5 + 0.12 * i, 'tick', 0.12] for i in range(10)],  # specks spread out
    [B[4] + 0.1, 'ding', 0.12], [B[4] + D(4) / 3, 'squelch', 0.25], [B[4] + 2 * D(4) / 3, 'rustle', 0.25],   # counter, sponge, salad
    [B[5] + D(5) * 0.5, 'stretch', 0.25, 0.6], [B[5] + D(5) * 0.5 + 0.05, 'thud', 0.25],            # she recoils
    [B[6] + 0.8, 'click', 0.5], [B[6] + 0.9, 'ding', 0.2],                                           # UV again, one bowl glows
    [B[7] + 0.2, 'squelch', 0.12, 0.5], [B[7] + 1.0, 'tick', 0.2, 1.4],                              # bacteria wriggle, clock
    [B[8], 'pour', 0.3, D(8)], [B[8] + 0.6, 'squelch', 0.15],                                        # water over skin
    [B[9] + 0.1, 'sizzle', 0.35, D(9) + D(10)], [B[9] + D(9) * 0.45 + 0.1, 'pop', 0.2], [B[9] + D(9) * 0.45 + 0.4, 'pop', 0.18], [B[9] + D(9) * 0.45 + 0.7, 'pop', 0.15],
    [B[10] + 0.3, 'beep', 0.12], [B[11] - 0.6, 'ding', 0.3],                                         # thermometer hits 74
    [B[11] + 0.3, 'rustle', 0.3, 0.8], [B[11] + 1.6, 'pour', 0.12, 0.8],                            # paper towel pat, hand wash
    [B[12] + 0.3, 'pop', 0.3],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1] + 0.45, 96, 0.026, 220, 'major', 0],     # calm evening
    [B[1] + 0.45, B[5], 108, 0.034, 185, 'minor', 2],   # UV: creepy pulse
    [B[5], B[9], 100, 0.032, 196, 'minor', 1],          # facts / germs
    [B[9], END, 122, 0.034, 247, 'major', 2],           # heat wins, upbeat
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[1], B[1] + 0.45, 0.12], [B[8], B[9], 0.08]],
       'braams': [[B[1] + 0.47, 0.18], [B[5] + D(5) * 0.5, 0.12]], 'hit': B[9] + 0.05, 'hit_amp': 0.1,
       'heart': [], 'silence': [[B[1] + 0.3, B[1] + 0.45]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/chicken/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
