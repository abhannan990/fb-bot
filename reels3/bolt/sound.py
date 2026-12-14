"""Music + sound effects for the three.js lightning reel -> reels3/bolt/audio/mix.wav
python3 reels3/bolt/sound.py   (uses witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/bolt/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/bolt/timeline.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault((w['w'].strip('.,?!').lower(), l['id']), w['s'])
W = lambda word, lid, i, frac=0.4: WT.get((word, lid), B[i] + DU[i] * frac)

T_strike = W('does', 'l3', 2, 0.55)
T_shoes = W('blasts', 'l7', 6, 0.15) + 0.05
T_heart = W('heart', 'l8', 7, 0.7)
T_stop = W('stop', 'l9', 8, 0.55)
nine = W('nine', 'l13', 12, 0.1)
tIn = B[13] + DU[13] * 0.62; tSlam = tIn + 0.18; tHit = tSlam + 0.22
cuts = sorted(B[1:] + [B[3] + DU[3] * 0.5])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts if abs(c - B[2]) > 0.05]
foley += [[0.0, 'rain', 0.25, B[4]], [B[5], 'rain', 0.2, B[7] - B[5]], [B[11], 'rain', 0.18, END - B[11]]]
foley += [
    [W('rise', 'l1', 0, 0.7), 'zap', 0.12, 0.8], [W('rise', 'l1', 0, 0.7) + 0.5, 'sizzle', 0.15, 1.0],   # hair crackles
    [B[1] + 0.2, 'zap', 0.12, 1.2], [B[1] + 0.9, 'sizzle', 0.18, 0.8],
    [T_strike - 0.08, 'zap', 0.5, 0.4], [T_strike, 'crack', 0.9, 2.6],              # THE STRIKE
    [B[3] + 0.1, 'sizzle', 0.3, 2.2],
    [B[4] + 0.1, 'zap', 0.25, DU[4] * 0.8],
    [B[5] + 0.1, 'sizzle', 0.5, 1.6], [B[5] + 0.15, 'fizz', 0.3, 1.4],               # steam
    [T_shoes, 'pop', 0.6], [T_shoes + 0.02, 'whoosh', 0.4, 0.5], [T_shoes + 0.7, 'thud', 0.5], [T_shoes + 0.8, 'thud', 0.4],
    [B[7] + 0.1, 'zap', 0.2, T_heart - B[7]], [T_heart, 'thud', 0.6], [T_heart + 0.02, 'zap', 0.4, 0.3],
    *[[B[8] + k * (60 / 72 / 1.3), 'ekg', 0.35] for k in range(8) if B[8] + k * (60 / 72 / 1.3) < T_stop - 0.1],
    [T_stop, 'flat', 0.35, B[9] - T_stop + 0.1],
    [W('red', 'l10', 9, 0.4), 'sizzle', 0.12, 1.6],
    [B[11] + DU[11] * 0.55, 'gulp', 0.35],                                            # gasp as he wakes
    [nine, 'ding', 0.3], [nine + 0.12, 'ding', 0.25],
    [tSlam, 'slam', 0.8], [tHit - 0.06, 'zap', 0.4, 0.3], [tHit, 'crack', 0.9, END - tHit],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2] - 0.05, 92, 0.03, 220, 'minor', 1],            # uneasy storm
    [B[3], B[7], 120, 0.038, 196, 'minor', 2],                # the bolt, current racing
    [B[7], T_stop, 128, 0.04, 196, 'minor', 2],               # heart
    [B[9], B[11], 96, 0.028, 247, 'minor', 0],                # ferns: eerie, quiet
    [B[11] + DU[11] * 0.5, B[13], 112, 0.035, 262, 'major', 1],   # he wakes, survives
    [B[13], tHit - 0.05, 132, 0.04, 262, 'major', 2],         # run!
]
sfx = {
    'dies': [], 'dies_eng': [], 'air': [[0, 0], [END, 0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
    'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.04], [B[2] - 0.1, 0.08], [B[2], 0.0], [T_stop, 0.0], [T_stop + 0.2, 0.05], [B[11], 0.03], [B[11] + 0.6, 0.0], [END, 0.0]],
    'riser': [[B[1], T_strike, 0.14], [B[13], tHit, 0.12]],
    'braams': [[T_strike, 0.3], [tHit, 0.25]], 'hit': T_strike, 'hit_amp': 0.2,
    'heart': [[B[7], T_stop, 110]],
    'silence': [],
}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/bolt/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
