"""Music + sound effects for the three.js loop-detector reel -> reels3/loop2/audio/mix.wav
python3 reels3/loop2/sound.py   (uses witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/loop2/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/loop2/timeline.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault((w['w'].strip('.,?!').lower(), l['id']), w['s'])
W = lambda word, lid, i, frac=0.4: WT.get((word, lid), B[i] + DU[i] * frac)

tGreen = W('green', 'l9', 8, 0.75)
tSq = W('squashes', 'l7', 6, 0.3); tJump = W('field', 'l7', 6, 0.85)
tDet = W('waiting', 'l8', 7, 0.6); tSym = W('symbol', 'l11', 10, 0.7); tLike = W('finds', 'l12', 11, 0.45)
cuts = B[1:]
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [
    [0.0, 'motor', 0.3, DU[0] * 0.7], [0.0, 'zap', 0.1, DU[0]],
    [B[2] + 0.1, 'whoomp', 0.35],
    [B[3] + 0.2, 'whoomp', 0.35], [B[4], 'zap', 0.14, DU[4]], [B[5], 'zap', 0.08, DU[5] + DU[6]], [B[5] + 0.05, 'whoomp', 0.3],
    [tSq, 'whoomp', 0.35], [tJump, 'beep', 0.45], [tJump + 0.12, 'beep', 0.4],
    [B[7] + 0.05, 'clank', 0.4], [tDet, 'beep', 0.4],
    [tGreen, 'click', 0.6], [tGreen + 0.03, 'ding', 0.25],
    *[[B[9] + k * 0.45, 'tick', 0.18] for k in range(int(DU[9] / 0.45))],
    [tSym - 0.1, 'stamp', 0.5], [tSym, 'pop', 0.3],
    [tLike, 'click', 0.6], [tLike + 0.03, 'ding', 0.3],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3] - 0.05, 112, 0.036, 196, 'minor', 1],
    [B[3], B[9] - 0.05, 120, 0.04, 196, 'minor', 2],
    [B[9], B[10], 96, 0.03, 175, 'minor', 0],
    [B[10], END, 116, 0.038, 196, 'minor', 1],          # same key as the opening so the loop is seamless
]
sfx = {
    'dies': [], 'dies_eng': [], 'air': [[0, 0], [END, 0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
    'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.0,
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.03], [END, 0.03]],
    'riser': [[B[5], tJump, 0.1]],
    'braams': [[tJump, 0.2]], 'hit': tGreen, 'hit_amp': 0.12,
    'heart': [],
    'silence': [],
}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/loop2/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
