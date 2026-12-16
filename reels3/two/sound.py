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
CF = {4: [1.25 / DU[4]]}   # in-shot cut table -> grandma (matches s_grandma cut)
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [[0.12, 'slam', 0.35], [0.3, 'whistle', 0.18, 0.5], [0.35, 'beep', 0.12, 1.2]]                       # bill slaps tray, police whoop
foley += [[B[1] + 0.1, 'scrape', 0.18, 1.0], [w('fake@l2', 1, 0.8), 'stamp', 0.4]]                              # tray slides, FAKE
foley += [[B[2] + 0.1, 'scrape', 0.12, 0.6], [B[2] + 0.95, 'pop', 0.25]]                                         # pen swipe, ?
foley += [[B[3] + 0.05, 'beep', 0.1, DU[3]], [w('trouble@l4', 3, 0.7), 'thud', 0.3]]                             # office, warning
foley += [[B[4] + 0.2, 'tick', 0.1, 1.0], [B[4] + 1.3, 'ding', 0.18]]                                             # kitchen clock
foley += [[B[5] + 0.45, 'stamp', 0.45], [B[5] + 0.95, 'ding', 0.3]]                                              # REAL
foley += [[B[6] + 0.1 + i * 0.18, 'rustle', 0.12, 0.2] for i in range(9)]                                       # bills fly
foley += [[w('sixty-six@l8', 7, 0.3), 'stamp', 0.35]] + [[w('came@l8', 7, 0.5) + i * 0.08, 'tick', 0.18] for i in range(10)] + [[w('seventy-six@l8', 7, 0.9), 'kaching', 0.3]]
foley += [[B[8] + 0.2, 'hiss', 0.05, DU[8] - 0.3], [B[8] + 0.5, 'rustle', 0.12, 0.4]]                           # dusty shelf
foley += [[w('real@l10', 9, 0.5), 'stamp', 0.45], [w('real@l10', 9, 0.5) + 0.05, 'kaching', 0.25]]
foley += [[B[10] + 0.3, 'whoosh', 0.15, 0.4]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  tense minor (lunch + police) -> warm major (grandma, bank) -> playful -> bright end
    [0.0, B[4], 100, 0.032, 147, 'minor', 2],
    [B[4], B[6], 92, 0.03, 196, 'major', 1],
    [B[6], B[9], 116, 0.035, 165, 'minor', 2],
    [B[9], END, 112, 0.034, 196, 'major', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[4] - 0.9, B[4] + 0.05, 0.1]],
    'braams': [[0.12, 0.2]], 'hit': 0.12, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/two/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
