"""Music + sound design for the ball-turret military reel -> reels3/ball/audio/mix.wav
python3 reels3/ball/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/ball/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/ball/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WORD = {}
for ln in tl['lines']:
    for w in ln['words']:
        WORD.setdefault(re.sub(r"[^a-z0-9\-']", '', w['w'].lower()) + '@' + ln['id'], w['s'])
W = lambda w, l, fb=None: WORD.get(f'{w}@l{l}', fb if fb is not None else B[l - 1] + 0.5)
# same in-shot cuts as src/shots.js INCUTS
incuts = [B[0] + 1.55, W('a', 2), W('nobody', 3), W('squeezed', 6), W('he', 7), W('electric', 8), W('hunting', 9), W('ball', 11), B[11] + 0.7]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
hit = W('hunting', 9) + 0.9
foley += [
    [0.2, 'motor', 0.18, 1.2], [1.3, 'motor', 0.15, 1.0],                     # turret hums while he looks around
    [B[0] + 1.55, 'whoosh', 0.4, 0.6],                                        # pull back reveal
    [W('below', 3) - 0.05, 'beep', 0.0], [W('below', 3), 'thud', 0.35],          # blind spot sting
    [W('hung', 4) - 0.2, 'motor', 0.25, 0.8], [W('hung', 4) + 0.5, 'clank', 0.45],
    [W('four', 5) + 0.15, 'ding', 0.3],
    [W('smallest', 6) + 0.25, 'pop', 0.3],
    [W('squeezed', 6) + 0.2, 'squelch', 0.25], [W('squeezed', 6) + 0.8, 'clank', 0.2],
    [W('parachute', 7), 'thud', 0.5],                                          # red X
    [W('forty', 8), 'fizz', 0.15, 1.6],                                        # frost creeping
    [W('electric', 8), 'fizz', 0.2, 1.2], [W('electric', 8), 'ding', 0.15],
    [B[8] + 0.1, 'motor', 0.3, 1.6],                                           # turret spins
    [W('hunting', 9), 'gun', 0.35, 1.3], [hit, 'thud', 0.6], [hit + 0.05, 'clank', 0.25],
    [B[9] + 0.2, 'motor', 0.3, 1.4], [W('straight', 10) + 0.6, 'clank', 0.45],    # guns down, hatch opens
    [W('wheels', 11) + 0.1, 'clank', 0.3], [W('wheels', 11) + 0.35, 'clank', 0.25],  # gear sticks
    [W('wheels', 11), 'beep', 0.35, 1.2], [W('ball', 11), 'beep', 0.35, 1.4],
    [B[11] + 0.1, 'clank', 0.25], [B[11] + 0.35, 'thud', 0.2],                 # climbing out
    [B[11] + 0.7, 'thud', 0.9], [B[11] + 0.72, 'scrape', 0.55, 1.4], [B[11] + 0.75, 'clank', 0.5],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 100, 0.03, 220, 'minor', 1],               # mystery hook
    [B[1], B[3], 104, 0.034, 220, 'minor', 2],             # 1944, fighters
    [B[3], B[5], 104, 0.032, 262, 'major', 1],             # the invention
    [B[5], B[7], 96, 0.034, 196, 'minor', 1],              # smallest man, no parachute
    [B[7], B[8], 90, 0.03, 196, 'minor', 0],               # cold
    [B[8], B[10], 120, 0.04, 220, 'minor', 2],             # hunting: action
    [B[10], B[11] + 0.65, 132, 0.042, 196, 'minor', 2],     # jammed wheels: danger
    [B[12], END, 84, 0.028, 196, 'minor', 0],              # lonely ending
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'radial': [[0, B[5], 0.22], [B[5] + 1.0, B[10] + 2.0, 0.18], [B[12], END, 0.16]],   # engine drone (off on the ground shots)
    'air': [[0, 0.6], [END, 0.6]],
    'score': [[0, 0.0], [B[10] - 0.2, 0.0], [B[10], 0.06], [B[11] + 0.65, 0.1], [B[11] + 1.1, 0.0], [B[12], 0.04], [END, 0.03]],
    'riser': [[B[10] + 0.4, B[11] + 0.7, 0.14]],
    'braams': [[B[11] + 0.7, 0.32]], 'hit': B[11] + 0.7, 'hit_amp': 0.2,
    'heart': [[B[6], B[7], 90], [B[10], B[11] + 0.65, 128]],
    'silence': [[B[11] + 0.5, B[11] + 0.68]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/ball/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
