"""Music + sound effects for the pineapple reel -> reels3/pine/audio/mix.wav
python3 reels3/pine/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/pine/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [B[4] + D(4) * 0.55, B[6] + D(6) * 0.5, B[7] + D(7) * 0.5]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.18, 0.24] for c in cuts]
foley += [
    *[[0.0 + 0.19 * i, 'chomp', 0.16 + 0.04 * (i % 2)] for i in range(12)],                    # enzymes chomping the tongue (frame 1)
    [0.05, 'squelch', 0.18],
    *[[B[1] + c, 'chomp', 0.35] for c in (0.5, 1.4, 2.3, 3.0)], *[[B[1] + c + 0.03, 'pop', 0.2] for c in (0.5, 1.4, 2.3, 3.0)],   # snips the protein chain
    *[[B[2] + 0.2 + 0.25 * i, 'chomp', 0.08] for i in range(7)],                                 # grandpa chewing
    *[[B[3] + 0.1 + 0.17 * i, 'chomp', 0.13] for i in range(15)],                                # top layer chewed down
    *[[B[4] + 0.1 + 0.12 * i, 'sizzle', 0.06, 0.2] for i in range(8)], [B[4] + D(4) * 0.55 + 0.05, 'thud', 0.25],   # acid, ouch
    [B[5] + 0.2, 'ding', 0.1], *[[B[5] + 0.4 + 0.2 * i, 'pop', 0.08] for i in range(8)],          # new cells pop up
    [B[6] + 0.05, 'sizzle', 0.2, D(6) * 0.5], [B[6] + D(6) * 0.5 + 0.05, 'zap', 0.15], [B[6] + D(6) * 0.5 + 0.1, 'clank', 0.2],   # pan, enzymes break
    [B[7] + 0.1, 'clank', 0.15], [B[7] + 0.2, 'kaching', 0.08],                                 # can
    [B[8] + 0.05, 'whoosh', 0.2, 0.6],                                                           # push-in -> loop
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 118, 0.032, 294, 'major', 2],          # tropical bounce
    [B[3], B[6], 110, 0.03, 247, 'minor', 2],          # ouch
    [B[6], END, 120, 0.034, 294, 'major', 2],          # cooked / canned (loops)
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[3] + 0.5, B[4], 0.1]],
       'braams': [[B[1] + 0.02, 0.08]], 'hit': B[4] + D(4) * 0.55, 'hit_amp': 0.14,
       'heart': [], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/pine/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
