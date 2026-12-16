"""Music + sound effects for the pasta reel -> reels3/pasta/audio/mix.wav
python3 reels3/pasta/sound.py   (after tools/gen_timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/pasta/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
incuts = [B[5] + D(5) * 0.55]   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.1, 'whoosh', 0.18, 0.24] for c in cuts]
foley += [
    [0.0, 'hiss', 0.12, B[1]], [0.0, 'sizzle', 0.2, B[1]], *[[0.05 + 0.15 * i, 'plop', 0.12] for i in range(14)],   # foam spills onto the hot plate
    *[[B[1] + 0.3 + 0.32 * i, 'pop', 0.2] for i in range(8)],                                                     # plain bubbles pop
    [B[2] + 0.1, 'pour', 0.08, D(2)], *[[B[2] + 0.2 + 0.2 * i, 'tick', 0.06] for i in range(8)],                  # starch grains drift
    [B[3] + 0.2, 'stretch', 0.18, 1.0],                                                                            # starch skin
    *[[B[4] + 0.1 + 0.12 * i, 'squelch', 0.08] for i in range(10)],                                               # bubbles pile up
    [B[5] + 0.0, 'sizzle', 0.25, D(5)], *[[B[5] + 0.1 + 0.14 * i, 'plop', 0.14] for i in range(10)], [B[5] + D(5) * 0.55 + 0.05, 'whoosh', 0.15, 0.4],   # spill, she jumps back
    [B[6] + 0.6, 'thud', 0.18], [B[6] + 0.62, 'clank', 0.1],                                                       # spoon laid on the rim
    *[[B[7] + 0.15 + 0.11 * i, 'pop', 0.22] for i in range(16)],                                                  # bubbles burst on the wood
    [B[8] + 0.1, 'click', 0.35], [B[8] + 0.3, 'hiss', 0.1, D(8) - 0.4],                                            # knob down, foam sinks
    [B[9] + 0.05, 'click', 0.35], *[[B[9] + 0.3 + 0.14 * i, 'plop', 0.1] for i in range(8)],                      # back to full heat -> loops
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 112, 0.032, 233, 'minor', 2],          # boiling tension
    [B[3], B[6], 116, 0.032, 233, 'minor', 2],         # foam climbs
    [B[6], END, 108, 0.032, 262, 'major', 1],          # the trick (loops)
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
       'riser': [[B[4], B[5] + 1.0, 0.1]],
       'braams': [[B[6] + 0.02, 0.08]], 'hit': B[5] + D(5) * 0.55, 'hit_amp': 0.14,
       'heart': [], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/pasta/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
