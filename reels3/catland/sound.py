"""Music + sound effects for the three.js cat-landing reel -> reels3/catland/audio/mix.wav
python3 reels3/catland/sound.py   (uses witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/catland/shots.json')))
tl = json.load(open(os.path.join(REPO, 'previews/witness/catland/timeline.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
WT = {}
for l in tl['lines']:
    for w in l.get('words', []): WT.setdefault((w['w'].strip('.,?!').lower(), l['id']), w['s'])
W = lambda word, lid, i, frac=0.4: WT.get((word, lid), B[i] + DU[i] * frac)

slip = W('slips', 'l1', 0, 0.35)
land = B[11] + min(DU[11] - 0.7, 1.6)
shut = W('shut', 'l13', 12, 0.8)
cuts = sorted(B[1:])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    *[[0.15 + k * 0.22, 'tick', 0.05, 0.06] for k in range(int(slip / 0.22))],      # paw steps on the rail
    [slip, 'scrape', 0.25, 0.3], [slip + 0.05, 'meow', 0.5, 0.6], [slip + 0.2, 'whoosh', 0.5, 1.2],
    [B[1] + 0.1, 'whoosh', 0.35, DU[1]],                                           # wind while falling
    [W('turns', 'l3', 2, 0.35), 'whoosh', 0.35, 0.3], [W('turns', 'l3', 2, 0.35) + 0.35, 'ding', 0.2],
    [W('spins', 'l4', 3, 0.6), 'whoosh', 0.5, 0.6], [W('twists', 'l5', 4, 0.45), 'whoosh', 0.5, 0.6],
    [W('feet', 'l6', 5, 0.7), 'pop', 0.4], [W('feet', 'l6', 5, 0.7), 'thud', 0.25],
    [W('spreads', 'l7', 6, 0.3), 'stretch', 0.25, 0.6], [B[6] + 0.1, 'whoosh', 0.3, DU[6]],
    [B[7] + 0.1, 'motor', 0.15, 1.2], [W('hundred', 'l8', 7, 0.5), 'ding', 0.3],
    *[[B[8] + 0.4 + k * 0.25, 'click', 0.15] for k in range(6)],                   # pen ticks on the clipboard
    *[[B[9] + 0.2 + k * 0.1, 'pop', 0.22] for k in range(9)], [W('survived', 'l10', 9, 0.6), 'kaching', 0.25],
    [B[10] + 0.1, 'whoosh', 0.3, 1.5], [W('less', 'l11', 10, 0.8), 'ding', 0.35], [W('less', 'l11', 10, 0.8), 'boom', 0.12, 1.0],
    [B[11] + 0.1, 'whoosh', 0.25, 1.2], [land, 'thud', 0.6], [land + 0.02, 'rustle', 0.3, 0.4], [land + 0.5, 'meow', 0.3, 0.5],
    [shut - 0.7, 'scrape', 0.15, 0.6], [shut, 'click', 0.5], [shut, 'thud', 0.25], [shut + 0.2, 'purr', 0.6, max(0.6, END - shut - 0.3)],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 112, 0.032, 262, 'major', 1],         # playful balcony
    [B[1], B[2], 112, 0.03, 220, 'minor', 0],         # slow-mo: hush
    [B[2], B[7], 124, 0.036, 220, 'minor', 2],        # the flip: busy, clever
    [B[7], B[10], 104, 0.034, 196, 'major', 1],       # facts
    [B[10], B[12], 124, 0.036, 247, 'major', 2],      # twist: hurt less
    [B[12], END, 96, 0.03, 262, 'major', 0],          # cosy ending
]
sfx = {
    'dies': [], 'dies_eng': [], 'air': [[0, 0], [END, 0]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
    'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[1], 0.04], [B[7], 0.0], [END, 0.0]],
    'riser': [[B[9], W('less', 'l11', 10, 0.8), 0.1]],
    'braams': [[slip + 0.05, 0.18]], 'hit': W('less', 'l11', 10, 0.8), 'hit_amp': 0.12,
    'heart': [], 'silence': [],
}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/catland/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
