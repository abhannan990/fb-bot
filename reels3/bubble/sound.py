"""Music + sound effects for the bubble reel -> reels3/bubble/audio/mix.wav
python3 reels3/bubble/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/bubble/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/bubble/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {8: [0.5]}   # same as src/shots.js INCUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.35 + i * 0.22, 'pop', 0.45 - i * 0.02] for i in range(10)]                                           # hook: pop pop pop
foley += [[B[1] + 0.1, 'rustle', 0.25, 1.0], [B[1] + 1.1, 'whoomp', 0.2], [B[1] + 1.2, 'stretch', 0.15, 0.6]]     # curtains fall, sealed
foley += [[B[2] + 0.1, 'tick', 0.1, DU[2] - 0.2], [w('wallpaper@l3', 2, 0.6), 'ding', 0.3]]                       # quiet 50s room
foley += [[B[3] + 0.2, 'rustle', 0.15, 0.6], [B[3] + 0.6, 'flat', 0.12, 0.6]]                                     # nope
foley += [[B[4] + 0.2, 'hiss', 0.08, DU[4] - 0.3], [w('flop@l5', 4, 0.7), 'thud', 0.35]]                          # wilting plant, flop
foley += [[B[5] + 0.2, 'beep', 0.12, 0.2], [B[5] + 0.5, 'tape', 0.2, 0.5], [B[5] + 0.9, 'tape', 0.2, 0.5], [B[5] + 1.3, 'tape', 0.2, 0.5], [B[5] + 0.1, 'motor', 0.1, DU[5]]]   # mainframe, wrapping
foley += [[B[6] + 0.05, 'motor', 0.25, DU[6]], [B[6] + 0.35, 'thud', 0.6], [B[6] + 0.42, 'clank', 0.3], [B[6] + 0.9, 'ding', 0.35]]   # truck bump, safe
foley += [[B[7] + 0.1, 'motor', 0.3, DU[7] - 0.1], [B[7] + 0.2, 'rain', 0.12, DU[7] - 0.4], [B[7] + 0.4, 'sizzle', 0.12, DU[7] - 0.6]]   # pellets pour, hot barrel
foley += [[B[8] + 0.05, 'motor', 0.3, DU[8]], [B[8] + 0.1, 'hiss', 0.2, DU[8] - 0.2]] + [[w('pop@l9', 8, 0.6) + i * 0.28, 'pop', 0.45] for i in range(3)]   # vacuum, pop pop pop
foley += [[B[9] + 0.05, 'motor', 0.25, DU[9]], [B[9] + 0.6, 'squelch', 0.15], [B[9] + 1.2, 'stretch', 0.15, 0.5]]   # rollers press
foley += [[B[10] + 0.1, 'whoosh', 0.3, 0.45], [B[10] + 0.55, 'thud', 0.7], [B[10] + 0.58, 'whoomp', 0.4]]       # box drops on the cushions
foley += [[B[11] + DU[11] * 0.25 + i * 0.38, 'pop', 0.4] for i in range(5)]                                        # she pops bubbles
G = [  # [t0, t1, bpm, amp, root, mode, energy]  1950s bouncy Bb major -> bright D major factory -> x-ray minor -> playful end
    [0.0, B[1], 116, 0.03, 233, 'major', 1],            # hook
    [B[1], B[4], 108, 0.03, 233, 'major', 1],           # 1957 story (retro, light)
    [B[4], B[6], 100, 0.028, 220, 'minor', 0],          # flops
    [B[6], B[7], 120, 0.038, 233, 'major', 2],          # perfect!
    [B[7], B[10], 126, 0.038, 294, 'major', 2],         # factory today
    [B[10], B[11], 96, 0.03, 220, 'minor', 1],          # x-ray cushion
    [B[11], END, 116, 0.032, 233, 'major', 1],          # loop question
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[6] - 0.8, B[6] + 0.05, 0.09]],
    'braams': [], 'hit': B[6] + 0.35, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/bubble/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
