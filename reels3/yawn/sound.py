"""Music + sound effects for the three.js yawning reel -> reels3/yawn/audio/mix.wav
python3 reels3/yawn/sound.py   (witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/yawn/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/yawn/timeline.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault((w['w'].strip('.,?!').lower(), l['id']), w['s'])
W = lambda word, lid, i, frac=0.4: WT.get((word, lid), B[i] + DU[i] * frac)

cuts = sorted(B[1:]) + [B[3] + 1.15, B[7] + 2.0, B[9] + 3.0]
foley = [[c - 0.12, 'whoosh', 0.18, 0.3] for c in cuts]
foley += [
    [0.05, 'whoosh', 0.25, 1.3],                                                   # the hook yawn's long inhale
    [B[1] + 0.3, 'stretch', 0.3, 0.8], [B[1] + 0.6, 'whoosh', 0.2, 1.2],            # stretch + waves
    *[[B[2] + 0.05 * i, 'pop', 0.12] for i in range(10)],                          # 10 icons pop in
    *[[B[2] + 0.55 + k * 0.32, 'pop', 0.3] for k in range(5)], [B[2] + 2.1, 'ding', 0.35],
    [B[3] + 0.1, 'rustle', 0.35, 0.6], [B[3] + 1.55, 'whoosh', 0.15, 0.9],
    [B[4] + 0.1, 'zap', 0.18], [B[4] + 0.25, 'sizzle', 0.18, DU[4] - 0.4], [B[4] + 0.9, 'pop', 0.3],
    [B[5] + 0.15, 'whoosh', 0.35, 1.6], [B[5] + 0.6, 'pour', 0.22, 1.6], [B[5] + 1.5, 'ding', 0.3],
    [B[6] + 0.02, 'thud', 0.3], [B[6] + 0.05, 'hiss', 0.3, 1.0], [B[6] + 1.75, 'pop', 0.3],
    *[[B[7] + 0.35 + k * 0.3, 'pop', 0.18] for k in range(3)],
    *[[B[8] + 0.2 + k * 0.14, 'tick', 0.12] for k in range(10)], [B[8] + 1.2, 'ding', 0.25],
    *[[B[9] + 0.6 + k * 2.0 / 21, 'tick', 0.1] for k in range(21)], [B[9] + 2.6, 'ding', 0.35], [B[9] + 0.3, 'woof', 0.3], [B[9] + 2.7, 'woof', 0.25],
    [B[10] + 0.9, 'pop', 0.35],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]: sleepy lullaby -> curious -> science pulse -> warm -> bouncy dogs -> sleepy end
    [0.0, B[1], 84, 0.028, 175, 'major', 0],
    [B[1], B[4], 96, 0.032, 175, 'major', 1],
    [B[4], B[7], 108, 0.034, 147, 'minor', 2],
    [B[7], B[9], 90, 0.03, 196, 'major', 1],
    [B[9], B[10], 116, 0.034, 196, 'major', 2],
    [B[10], END, 84, 0.028, 175, 'major', 0],
]
sfx = {
    'dies': [], 'dies_eng': [], 'air': [[0, 0], [END, 0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
    'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[4], 0.035], [B[7], 0.0], [END, 0.0]],
    'riser': [[B[9], B[9] + 2.6, 0.07]],
    'braams': [[B[4] + 0.05, 0.12]], 'hit': B[9] + 2.6, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/yawn/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
