"""Music + sound design for the invasion-flush military reel -> reels3/ball/audio/mix.wav
python3 reels3/ball/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/flush/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/flush/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WORD = {}
for ln in tl['lines']:
    for w in ln['words']:
        WORD.setdefault(re.sub(r"[^a-z0-9\-']", '', w['w'].lower()) + '@' + ln['id'], w['s'])
W = lambda w, l, fb=None: WORD.get(f'{w}@l{l}', fb if fb is not None else B[l - 1] + 0.5)
# same in-shot cuts as src/shots.js INCUTS
incuts = [W('sunk', 1) - 0.15, W('sixty', 2) - 0.15, W('but', 3) - 0.1, W('order', 3) - 0.3, W('wrong', 4) - 0.1, B[5] + 1.0, W('salt', 7) - 0.1, W('crew', 8) - 0.15, W('three', 11) - 0.1]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.16, 0.35] for c in cuts]
foley += [
    [0.15, 'gulp', 0.25], [0.9, 'plop', 0.2],                                   # water gurgles in the bowl
    [W('sunk', 1) - 0.2, 'flush', 0.45],
    *[[W('every', 3) + i * 0.45 + 0.15, 'clank', 0.12] for i in range(3)],               # valves 1-2-3
    [B[3] + 0.9, 'scrape', 0.15], [W('wrong', 4), 'clank', 0.3], [W('wrong', 4) + 0.05, 'hiss', 0.25],
    [W('opens', 5) - 0.25, 'scrape', 0.25, 0.9], [W('opens', 5) + 0.3, 'clank', 0.3],
    [B[5], 'boom', 0.35], [B[5], 'pour', 0.5, B[6] - B[5]], [B[5] + 0.05, 'hiss', 0.4, 1.5],
    [B[6] + 0.3, 'pour', 0.3, 2.0], [W('poison', 7) - 0.3, 'zap', 0.3], [W('poison', 7), 'sizzle', 0.35], [W('poison', 7) + 0.4, 'zap', 0.2],
    [B[7] + 0.3, 'hiss', 0.2, 2.0],
    [B[8] + 0.3, 'whoomp', 0.4], [B[8] + 1.0, 'pour', 0.4, 1.4],
    [W('bombs', 10) - 0.55, 'whoosh', 0.3, 0.9],
    *[[W('bombs', 10) + 0.45 + i * 0.15, 'boom', 0.45] for i in range(3)],
    *[[B[10] + 0.2 + i * 0.3, 'plop', 0.3] for i in range(6)],
    [B[11] + 0.2, 'gulp', 0.2], [B[11] + 1.0, 'flush', 0.35],
    *[[B[12] + 0.3 + i * 0.52, 'clank', 0.08] for i in range(4)],
]
PR = [  # pressure score [t0, t1, bpm, amp, root, energy]
    [0.0, B[1], 70, 0.05, 98, 0],
    [B[1], B[3], 70, 0.05, 98, 1],
    [B[3], B[5], 84, 0.055, 98, 1],
    [B[5], B[8], 110, 0.06, 104, 2],
    [B[8], B[11], 120, 0.06, 110, 2],
    [B[11], END, 60, 0.045, 98, 0],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': [], 'taiko': [], 'pressure': PR, 'foley': foley,
    'sonar': [[B[0] + 2.4, 0.08], [B[1] + 0.3, 0.1], [B[1] + 2.4, 0.08], [B[11] + 0.4, 0.06]],
    'klaxon': [[B[5] + 0.3, B[8], 0.035]],
    'radial': [[B[9], B[10], 0.22]],
    'air': [[0, 0.3], [END, 0.3]],
    'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[4] + 0.3, B[5], 0.12]],
    'braams': [[B[5], 0.28], [W('chlorine', 8, B[7]), 0.2]], 'hit': B[5], 'hit_amp': 0.15,
    'heart': [[B[6], B[8], 110]],
    'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/flush/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
