"""Music + sound effects for the chocolate-egg reel -> reels3/egg/audio/mix.wav
python3 reels3/egg/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/egg/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda key, i, frac=0.5: WORD.get(key, B[i] + D(i) * frac)        # absolute word time (same keys as shots.js)
# the same in-shot cut times as src/shots.js INCUTS
incuts = [W('because@l13', 12, 0.45), W('hollow@l5', 4, 0.75), W('glues@l11', 10, 0.5)]
cuts = sorted(B[1:] + incuts)
crack = W('open@l1', 0, 0.35); toy = W('toy@l1', 0, 0.8)
sp = W('spun@l5', 4, 0.15); drop = W('half@l7', 6, 0.75); m0 = W('melts@l9', 8, 0.25)
pr = W('pressed@l10', 9, 0.4); glue = W('glues@l11', 10, 0.5); ban = W('banned@l13', 12, 0.3)
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    [crack, 'click', 0.9], [crack + 0.02, 'pop', 0.4], [crack + 0.15, 'pop', 0.2], [toy, 'ding', 0.35], [toy + 0.05, 'pop', 0.3],  # crack, capsule
    [B[1] + 0.1, 'ding', 0.12], [B[2] + 0.05, 'whoosh', 0.3, 0.5], [B[2] + 0.1, 'fizz', 0.1, 1.0],     # look for a seam, x-ray
    [B[3] + 0.1, 'tick', 0.12, B[7] - B[3]],                                                            # factory machines
    *[[B[3] + 0.1 + i * 0.35, 'pour', 0.4, 2.2] for i in range(4)],                                    # four streams
    [sp - 0.1, 'whoosh', 0.35, 1.6], [sp, 'stretch', 0.25, 1.4],                                        # spinning
    [B[5], 'hiss', 0.35, D(5)],                                                                         # cold air
    [B[6] + 0.2, 'clank', 0.3], [B[6] + 0.9, 'clank', 0.2], [drop, 'click', 0.6], [drop + 0.25, 'plop', 0.45],  # robot
    [B[7] + 0.05, 'hiss', 0.3, D(7)],                                                                   # hot plate
    [m0, 'fizz', 0.25, 1.4], [m0 + 0.4, 'squelch', 0.15],                                               # rims melt
    [pr + 0.1, 'clank', 0.6], [pr + 0.12, 'squelch', 0.35],                                             # press
    [glue, 'ding', 0.4], [glue + 0.05, 'pop', 0.3],                                                     # sealed
    [B[11] + 0.1, 'stretch', 0.35, 1.0], [B[11] + 0.4, 'click', 0.2], [B[11] + 0.8, 'click', 0.2],     # foil crinkle
    [ban, 'boom', 0.55],                                                                                # banned stamp
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 120, 0.035, 262, 'major', 2],          # surprise toy
    [B[1], B[3], 100, 0.03, 220, 'minor', 1],          # mystery: no seam
    [B[3], B[7], 124, 0.038, 294, 'major', 2],         # factory, bouncy
    [B[7], B[11], 112, 0.036, 220, 'minor', 2],        # the trick: hot plate, press
    [B[11], ban - 0.1, 120, 0.035, 262, 'major', 1],   # foil
    [ban + 0.3, END, 96, 0.03, 220, 'minor', 1],       # banned twist
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[1], 0.0], [B[1] + 0.2, 0.05], [B[3], 0.0], [ban, 0.0], [ban + 0.3, 0.06], [END, 0.0]],
    'riser': [[B[3] - 0.7, B[3] + 0.05, 0.1], [B[7] - 0.6, B[7] + 0.05, 0.1], [ban - 1.2, ban, 0.12]],
    'braams': [[ban, 0.3]], 'hit': crack, 'hit_amp': 0.1,
    'heart': [], 'silence': [[ban - 0.18, ban - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/egg/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
