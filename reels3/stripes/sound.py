"""Music + sound design for the invasion-stripes military reel -> reels3/ball/audio/mix.wav
python3 reels3/ball/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/stripes/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/stripes/timeline.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
WORD = {}
for ln in tl['lines']:
    for w in ln['words']:
        WORD.setdefault(re.sub(r"[^a-z0-9\-']", '', w['w'].lower()) + '@' + ln['id'], w['s'])
W = lambda w, l, fb=None: WORD.get(f'{w}@l{l}', fb if fb is not None else B[l - 1] + 0.5)
# same in-shot cuts as src/shots.js INCUTS
incuts = [B[0] + 1.5, W('enemy', 3), W('friend', 6), W('hand', 9), B[10] + 1.0]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
fire = W('fire', 3)
foley += [
    *[[0.2 + i * 0.62, 'squelch', 0.12, 0.4] for i in range(3)],                 # brush strokes
    [B[0] + 1.5, 'whoosh', 0.4, 0.6],
    [fire, 'gun', 0.4, max(0.4, B[3] - fire + 0.6)], [fire + 0.2, 'gun', 0.25, max(0.4, B[3] - fire + 0.4)],  # AA guns open up
    [B[3] + 0.4, 'thud', 0.6], [B[3] + 0.75, 'thud', 0.5], [B[3] + 1.1, 'thud', 0.5], [B[3] + 0.3, 'gun', 0.2, 1.4],
    [W('friend', 6), 'ding', 0.2],
    *[[W('three', 7) + i * 0.12, 'pop', 0.3] for i in range(3)], *[[W('two', 7) + i * 0.12, 'pop', 0.3] for i in range(2)],
    [W('secret', 8) - 0.05, 'thud', 0.8], [W('secret', 8), 'clank', 0.2],
    *[[B[8] + 0.3 + i * 0.55, 'squelch', 0.14, 0.4] for i in range(5)],
    *[[B[9] + 0.3 + i * 0.3, 'plop', 0.12] for i in range(6)],                   # wet paint drips
    [W('friend', 11), 'ding', 0.25],
    *[[B[11] + 0.4 + i * 0.6, 'squelch', 0.12, 0.4] for i in range(4)],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 104, 0.032, 220, 'minor', 1],              # mystery night painting
    [B[1], B[4], 112, 0.04, 196, 'minor', 2],              # Sicily disaster
    [B[4], B[6], 108, 0.034, 220, 'minor', 1],             # D-Day problem
    [B[6], B[8], 112, 0.034, 262, 'major', 1],             # the idea, the secret
    [B[8], B[10], 120, 0.038, 262, 'major', 2],            # all-night rush, wet paint
    [B[10], B[12], 100, 0.032, 262, 'major', 1],           # it worked
    [B[12], END, 84, 0.028, 220, 'minor', 0],              # outro
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'radial': [[B[1], B[4], 0.14], [B[4], B[6], 0.2], [B[9], B[10], 0.22], [B[12], END, 0.16]],
    'air': [[0, 0.4], [END, 0.4]],
    'score': [[0, 0.0], [B[2] - 0.2, 0.0], [B[2], 0.07], [B[4], 0.07], [B[4] + 0.3, 0.0], [END, 0.0]],
    'riser': [[B[7] - 0.8, W('secret', 8) - 0.05, 0.12]],
    'braams': [[W('secret', 8) - 0.05, 0.28]], 'hit': W('secret', 8) - 0.05, 'hit_amp': 0.16,
    'heart': [[B[7], B[8], 96]],
    'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/stripes/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
