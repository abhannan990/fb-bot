"""Music + sound effects for the bread reel -> reels3/bread/audio/mix.wav
python3 reels3/bread/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/bread/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [1.25, B[5] + D(5) * 0.5, B[7] + D(7) * 0.5]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.18, 0.24] for c in cuts]
foley += [
    [0.06, 'thud', 0.5], [0.065, 'clank', 0.35], [0.07, 'tick', 0.3], [0.25, 'clank', 0.22], [0.26, 'tick', 0.2], [0.37, 'tick', 0.15],   # slice clacks on the board like a tile
    [0.1, 'rustle', 0.1, 0.4],                                                                                                         # crumbs
    [1.3, 'whoosh', 0.08, 0.6],                                                                                                        # head shake
    [B[1] + 0.2, 'ding', 0.08], *[[B[1] + 0.35 + 0.12 * i, 'tick', 0.06] for i in range(8)],                                          # water beads light up
    [B[2] + 0.1, 'pour', 0.08, D(2) - 0.2],                                                                                            # wet, loose chains
    [B[3] + 0.2, 'stretch', 0.2, 0.9], [B[3] + 1.2, 'clank', 0.35], [B[3] + 1.25, 'click', 0.3],                                       # chains lock into crystals
    [B[4] + 0.0, 'click', 0.3], [B[4] + 0.05, 'hiss', 0.12, D(4)],                                                                     # fridge door, cold air
    [B[5] + 0.0, 'scrape', 0.12, 0.5], [B[5] + 0.1, 'hiss', 0.1, D(5) * 0.5], [B[5] + D(5) * 0.5 + 0.05, 'zap', 0.08],                # freezer drawer, frozen
    [B[6] + 0.2, 'whoosh', 0.1, 0.3], [B[6] + 0.65, 'click', 0.45], [B[6] + 0.75, 'sizzle', 0.12, D(6) - 0.7],                        # toaster
    [B[7] + 0.1, 'sizzle', 0.08, D(7) * 0.5], [B[7] + D(7) * 0.5 + 0.1, 'rustle', 0.2, 0.8],                                          # melt, squeeze
    [B[8] + 0.3, 'whoosh', 0.1, 0.5], [B[8] + 0.9, 'slam', 0.45], [B[8] + 0.92, 'thud', 0.3],                                         # fridge shuts -> loop
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 100, 0.032, 262, 'major', 1],          # warm morning
    [B[3], B[6], 96, 0.03, 220, 'minor', 2],           # stale / cold
    [B[6], END, 104, 0.034, 262, 'major', 2],          # heat -> soft again (loops)
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[2] + 0.5, B[3] + 1.2, 0.1]],
       'braams': [[B[4] + 0.02, 0.08]], 'hit': B[3] + 1.22, 'hit_amp': 0.14,
       'heart': [], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/bread/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
