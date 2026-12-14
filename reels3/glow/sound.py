"""Music + sound effects for the glow stick reel -> reels3/glow/audio/mix.wav
python3 reels3/glow/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/glow/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]; D = lambda i: BEATS[i][1] - BEATS[i][0]
W = lambda key, i, frac=0.5: WORD.get(key, B[i] + D(i) * frac)        # absolute word time (same keys as shots.js)
## (no in-shot cuts in this reel)
cuts = sorted(B[1:])
snap = W('crack@l1', 0, 0.45); xt = W('battery@l2', 1, 0.2) + 0.15; crack2 = W('snap@l7', 6, 0.25) + 0.05
foley = [[c - 0.12, 'whoosh', 0.18, 0.3] for c in cuts]
foley += [
    [B[0] + 0.1, 'rustle', 0.12, snap - 0.1], [snap - 0.4, 'stretch', 0.25, 0.4],                       # night, bending the stick
    [snap, 'crack', 0.7], [snap + 0.05, 'zap', 0.35], [snap + 0.1, 'whoomp', 0.3],                       # CRACK -> light
    [xt, 'beep', 0.35, 0.3], [xt + 0.02, 'stamp', 0.3],                                                  # battery crossed out
    [B[2] + 0.5, 'ding', 0.25], [B[2] + 0.55, 'click', 0.2],                                             # glass vial ring
    [B[3] + D(3) * 0.25, 'pop', 0.3], [B[3] + D(3) * 0.6, 'pop', 0.3], [B[3] + 0.1, 'pour', 0.08, D(3) - 0.3],   # two chemicals
    [B[4] + 0.05, 'hiss', 0.3, D(4) - 0.1], [B[4] + 0.1, 'sizzle', 0.2, D(4) - 0.3],                    # flame sealing
    *[[B[5] + 0.2 + i * 0.5, 'clank', 0.22] for i in range(int(D(5) / 0.5))], [B[5] + 0.05, 'motor', 0.15, D(5) - 0.1],   # caps pressed on the line
    [crack2, 'crack', 0.8], [crack2 + 0.03, 'rip', 0.2], [crack2 + 0.25, 'pour', 0.2, 1.2],            # glass snaps, liquids swirl
    *[[B[7] + 0.15 + i * 0.3, 'zap', 0.16] for i in range(int(D(7) / 0.3))],                            # molecules flash
    [B[8] + 0.4, 'ding', 0.2],                                                                           # no heat, calm
    [B[9] + 0.05, 'click', 0.4], [B[9] + 0.15, 'hiss', 0.2, 0.9], [B[10] - 0.3, 'slam', 0.45],         # freezer door, frost, shut
    [B[10] + 0.2, 'tick', 0.12, D(10) - 0.3],                                                           # slowed-down time
    [B[11] + 0.2, 'stretch', 0.2, 0.6], [B[11] + D(11) * 0.5, 'ding', 0.3],                           # yawn, still glowing!
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  — this reel: neon night, synth/EDM pulse (E minor -> A major, 118-128 bpm)
    [0.0, B[2], 124, 0.032, 165, 'minor', 1],          # dark night, the crack
    [B[2], B[6], 120, 0.034, 165, 'minor', 2],         # x-ray + factory
    [B[6], B[9], 128, 0.038, 220, 'major', 2],         # snap, mix, light!
    [B[9], B[11], 118, 0.03, 196, 'minor', 1],         # cold, slowed down
    [B[11], END, 124, 0.034, 220, 'major', 2],         # morning: still glowing
]
sfx = dict(shots['sfx']); sfx.update({
    'groove': G, 'foley': foley,
    'pluck': [], 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[snap - 0.6, snap, 0.08], [crack2 - 0.6, crack2, 0.1]],
    'braams': [[crack2, 0.22]], 'hit': snap, 'hit_amp': 0.06,
    'heart': [], 'silence': [[snap - 0.15, snap]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/glow/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
