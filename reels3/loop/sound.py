"""Music + sound effects for the three.js loop-detector reel -> reels3/loop/audio/mix.wav
python3 reels3/loop/sound.py   (uses witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/loop/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/loop/timeline.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault((w['w'].strip('.,?!').lower(), l['id']), w['s'])
W = lambda word, lid, i, frac=0.4: WT.get((word, lid), B[i] + DU[i] * frac)

L = lambda i: B[i]
tGreen = W('green', 'l2', 1, 0.8)
tPush = W('pushes', 'l10', 9, 0.2); tJump = W('jumps', 'l10', 9, 0.8)
tDet = W('jump', 'l11', 10, 0.55); tEnds = W('ends', 'l12', 11, 0.2); tGive = W('gives', 'l12', 11, 0.65)
tSym = W('symbol', 'l15', 14, 0.5); tKnow = W('knows', 'l16', 15, 0.6)
cuts = B[1:]
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [
    [0.0, 'motor', 0.25, DU[0] * 0.75], [DU[0] * 0.76, 'thud', 0.25],              # car rolls up, stops
    [tGreen, 'click', 0.6], [tGreen + 0.02, 'ding', 0.18],                         # signal switches
    [B[2] + 0.3, 'tick', 0.12], [B[2] + 1.1, 'tick', 0.12],
    [W('black', 'l5', 4, 0.3), 'scrape', 0.12, 0.6],                               # saw cut
    [W('loop', 'l6', 5, 0.4) - 0.3, 'whoomp', 0.4],                                # x-ray reveal
    [B[6], 'zap', 0.12, DU[6] * 0.9], [B[7], 'zap', 0.08, DU[7]], [B[8], 'zap', 0.07, DU[8] + DU[9]],
    [B[7] + 0.1, 'whoomp', 0.3],
    [B[8], 'motor', 0.3, DU[8] * 0.7],
    [tPush, 'whoomp', 0.35], [tJump, 'beep', 0.45], [tJump + 0.12, 'beep', 0.4],
    [B[10] + 0.05, 'clank', 0.4], [tDet, 'beep', 0.4], [tDet + 0.15, 'beep', 0.4],
    [tEnds, 'click', 0.5], [tGive, 'click', 0.6], [tGive + 0.03, 'ding', 0.25],
    [B[12] + 0.3, 'zap', 0.05, DU[12] * 0.8],
    *[[B[13] + k * 0.5, 'tick', 0.18] for k in range(int(DU[13] / 0.5))],
    [tSym - 0.1, 'stamp', 0.5], [tSym, 'pop', 0.3],
    [tKnow, 'click', 0.6], [tKnow + 0.03, 'ding', 0.3], [tKnow + 0.05, 'kaching', 0.25],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3] - 0.05, 84, 0.03, 220, 'minor', 0],           # 2 AM, empty road, mystery
    [B[3], B[8], 104, 0.036, 196, 'minor', 1],               # under the road
    [B[8], B[12] - 0.05, 118, 0.04, 196, 'minor', 2],        # car, field, detector, green
    [B[12], B[14], 90, 0.03, 175, 'minor', 0],               # the bike waits
    [B[14], END, 112, 0.038, 262, 'major', 1],               # the fix
]
sfx = {
    'dies': [], 'dies_eng': [], 'air': [[0, 0], [END, 0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
    'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.03], [END, 0.03]],
    'riser': [[B[8], tJump, 0.1], [B[15], tKnow, 0.1]],
    'braams': [[tJump, 0.2]], 'hit': tGive, 'hit_amp': 0.12,
    'heart': [],
    'silence': [],
}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/loop/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
