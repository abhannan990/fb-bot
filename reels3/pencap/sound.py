"""Music + sound effects for the pencap-can fizz reel -> reels3/pencap/audio/mix.wav
python3 reels3/pencap/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/pencap/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda key, i, frac=0.5: WORD.get(key, B[i] + D(i) * frac)        # absolute word time (same keys as shots.js)
## the same in-shot cut times as src/shots.js INCUTS
jam = W('stuck@l5', 4, 0.35)
incuts = [jam]
cuts = sorted(B[1:] + incuts)
gasp = W('breathe@l4', 3, 0.45) - 0.05; t1 = W('decoration@l3', 2, 0.3) + 0.15; t2 = W('ink@l3', 2, 0.75) + 0.1
hit = W('punched@l6', 5, 0.5) - 0.05; stamp = W('rule@l9', 8, 0.65); pull = B[11] + D(11) * 0.3
foley = [[c - 0.12, 'whoosh', 0.18, 0.3] for c in cuts]
foley += [
    *[[B[0] + 0.2 + i * 0.45, 'chomp', 0.18] for i in range(5)], [B[0] + 0.1, 'tick', 0.08, D(0)],       # chewing in a quiet class (clock ticks)
    [B[1] + 0.3, 'ding', 0.25],                                                                            # the hole
    [t1, 'beep', 0.35, 0.25], [t2, 'beep', 0.35, 0.25],                                                    # NOPE x2
    [gasp, 'gulp', 0.6], [gasp + 0.05, 'whoosh', 0.3, 0.4],                                             # gasp, cap slips
    [B[4] + 0.1, 'whoosh', 0.3, 0.6], [jam, 'thud', 0.6], [jam + 0.05, 'beep', 0.25, 1.0],                # cap jams, alarm
    [hit - 0.3, 'motor', 0.3, 0.35], [hit, 'stamp', 0.55], [hit + 0.02, 'click', 0.5],                    # punch press
    [B[6] + 0.2, 'hiss', 0.25, D(6) - 0.4], [B[6] + 0.6, 'ding', 0.2],                                    # air flows through the hole
    *[[B[7] + 0.05 + i * 0.22, 'thud', 0.18] for i in range(8)], [B[7] + 0.05, 'tick', 0.25, D(7)],      # teacher running, clock
    [B[8] + 0.45, 'slam', 0.6], [stamp, 'stamp', 0.5], [stamp + 0.1, 'ding', 0.3],                        # rule book, approved
    [B[9] + 0.6, 'ding', 0.2],                                                                             # side hole
    [B[10] + 0.1, 'scrape', 0.15, D(10)], [B[10] + 0.3, 'hiss', 0.1, D(10) - 0.5],                       # pen writing, air in
    [pull, 'pop', 0.5], [pull + 0.6, 'click', 0.4],                                                        # cap out, clicked on
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  — this reel: quiet classroom -> danger -> relief (F / Ab, 84-108 bpm)
    [0.0, B[3], 92, 0.03, 175, 'major', 1],            # lazy class
    [B[3] + 0.3, B[5], 84, 0.036, 175, 'minor', 2],    # danger (gasp, blocked)
    [B[5], B[8], 100, 0.036, 208, 'major', 2],         # the fix, help coming
    [B[8], B[11], 108, 0.036, 208, 'major', 2],        # rules, ink
    [B[11], END, 96, 0.03, 175, 'major', 1],           # sheepish ending
]
sfx = dict(shots['sfx']); sfx.update({
    'groove': G, 'foley': foley,
    'pluck': [], 'score': [[0, 0.0], [B[3], 0.0], [B[3] + 0.3, 0.06], [B[5], 0.0], [END, 0.0]],
    'riser': [[B[3] - 0.5, B[3] + 0.3, 0.08], [B[5] - 0.6, B[5], 0.1]],
    'braams': [[jam, 0.25]], 'hit': gasp, 'hit_amp': 0.06,
    'heart': [[B[3] + 0.4, B[5], 125]], 'silence': [[B[3] + 0.1, B[3] + 0.3]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/pencap/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
