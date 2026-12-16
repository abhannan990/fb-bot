"""Music + sound effects for the ice reel -> reels3/ice/audio/mix.wav
python3 reels3/ice/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/ice/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [B[2] + D(2) * 0.5, B[8] + min(1.6, D(8) * 0.5)]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.18, 0.24] for c in cuts]
foley += [
    [0.0, 'pour', 0.12, B[1]], [0.25, 'clank', 0.45], [0.3, 'boom', 0.12], [0.33, 'rip', 0.3],          # fizz, the cube cracks (frame 1)
    *[[0.5 + 0.13 * i, 'tick', 0.08] for i in range(8)],                                                # fizz pops
    [B[1] + 0.1, 'hiss', 0.12, D(1)], [B[1] + 0.3, 'whoosh', 0.1, 1.2],                                 # freezer cold air
    [B[2] + 0.1, 'pour', 0.3, D(2) * 0.5], *[[B[2] + 0.3 + 0.2 * i, 'tick', 0.1] for i in range(5)],    # pouring cola, fizz
    [B[2] + D(2) * 0.5 + 0.05, 'plop', 0.5], [B[2] + D(2) * 0.5 + 0.1, 'pour', 0.18, 0.8],              # cube plunges in
    [B[3] + 0.15, 'zap', 0.15], [B[3] + 0.6, 'stretch', 0.18, 1.2],                                     # thermal x-ray on, swelling
    [B[4] + 0.2, 'ding', 0.1], [B[4] + 0.3, 'hiss', 0.08, D(4) - 0.3],                                  # cold core
    [B[5] + 0.1, 'stretch', 0.25, D(5) - 0.1], *[[B[5] + 0.2 + 0.16 * i, 'clank', 0.05 + 0.012 * i] for i in range(10)],   # tug of war, creaks
    [B[6] + 0.02, 'rip', 0.55], [B[6] + 0.03, 'clank', 0.5], [B[6] + 0.05, 'boom', 0.22],                # CRACK
    [B[7] + 0.2, 'rustle', 0.12, 0.8], [B[7] + 1.0, 'rip', 0.3], [B[7] + 1.05, 'clank', 0.25],         # cloudy cube cracks
    [B[8] + 0.2, 'whoosh', 0.12, 0.8], [B[8] + 0.5, 'tick', 0.12],                                      # he leans in -> loop
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 120, 0.03, 220, 'major', 1],           # bright summer
    [B[3], B[6], 112, 0.032, 196, 'minor', 2],         # stress builds
    [B[6] + 0.2, END, 124, 0.034, 247, 'major', 2],    # crack -> payoff (loops)
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[5], B[6], 0.14]],
       'braams': [[B[3] + 0.05, 0.1]], 'hit': B[6] + 0.04, 'hit_amp': 0.14,
       'heart': [], 'silence': [[B[6] - 0.2, B[6] + 0.02]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/ice/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
