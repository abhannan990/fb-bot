"""Music + sound effects for the two reel -> reels3/two/audio/mix.wav
python3 reels3/two/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/two/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/two/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CUT4 = min(1.8, max(1.0, w('from@l4', 3, 0.5) - B[3]))
tc = min(max(w('bank@l5', 4, 0.7) - B[4] - 0.5, 1.0), DU[4] - 0.8); rc = min(max(w('but@l8', 7, 0.55) - B[7] - 0.1, 1.0), DU[7] - 0.9)
CF = {1: [1.5 / DU[1]], 3: [CUT4 / DU[3]], 4: [tc / DU[4]], 6: [1.6 / DU[6]], 7: [rc / DU[7]]}   # in-shot cuts (match shots.js)
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [[0.0, 'whistle', 0.16, 0.6], [0.12, 'slam', 0.35], [0.05, 'beep', 0.12, B[1]]]                        # slap + police whoop from frame 1
foley += [[B[1] + 0.05, 'beep', 0.1, DU[1]], [B[1] + 0.3, 'thud', 0.25]]                                         # school police
foley += [[B[2] + 0.1, 'scrape', 0.18, 0.7], [w('fake@l3', 2, 0.8), 'stamp', 0.4]]                              # FAKE
foley += [[B[3] + CUT4 + 0.2, 'tick', 0.08, 0.8]]                                                                # grandma's kitchen clock
foley += [[B[4] + 0.2, 'rustle', 0.14, 0.6], [B[4] + 0.3, 'ding', 0.15], [B[4] + tc + 0.1, 'rustle', 0.14, 0.6], [B[4] + DU[4] - 0.3, 'click', 0.2]]   # shop bell, note flies to the bank
foley += [[w('real@l6', 5, 0.6) - 0.05, 'stamp', 0.4], [w('real@l6', 5, 0.6) + 0.45, 'ding', 0.25]]           # REAL
foley += [[B[6] + 0.2, 'hiss', 0.05, DU[6] - 0.3], [B[6] + 0.4, 'rustle', 0.12, 0.4]]                           # dusty shelf
foley += [[B[7] + 0.35, 'plop', 0.2], [B[7] + 0.6, 'ding', 0.2], [B[7] + rc + 0.1, 'flat', 0.12, 0.8]]          # bill back, empty tray
foley += [[B[8] + 0.1, 'scrape', 0.16, DU[8] - 0.2], [END - 0.25, 'whoosh', 0.22, 0.3]]                           # tray slides back into the hook
G = [  # [t0, t1, bpm, amp, root, mode, energy]  tense minor, lifts at REAL, sad at the empty tray, same key at both ends so the loop joins
    [0.0, B[5], 104, 0.034, 147, 'minor', 2],
    [B[5], B[7], 104, 0.032, 196, 'major', 2],
    [B[7], END, 104, 0.034, 147, 'minor', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[END - 1.0, END, 0.08]],
    'braams': [[0.12, 0.2]], 'hit': 0.12, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/two/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
