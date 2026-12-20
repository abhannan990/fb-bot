"""Music + sound effects for the note reel -> reels3/note/audio/mix.wav
python3 reels3/note/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/note/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/note/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {0: [0.45], 2: [0.5], 4: [0.55], 7: [0.4], 9: [0.5], 11: [0.45]}   # same as src/shots.js CUTF
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.3, 'slam', 0.45], [0.31, 'thud', 0.4], [0.5, 'rustle', 0.2, 0.6]]                                      # bill slapped down
foley += [[B[1] + 0.05, 'whoosh', 0.25, 0.4], [B[1] + 0.3, 'whoosh', 0.25, 0.4], [w('fake@l1', 0), 'ding', 0.2]]
foley += [[B[1] + 0.6, 'pop', 0.3], [B[1] + 0.8, 'pop', 0.3]]                                                          # REAL / ??? tags
foley += [[B[2] + 0.1, 'rustle', 0.2, 1.0], [B[2] + DU[2] * 0.5 + 0.1, 'stretch', 0.2], [w('woven@l3', 2), 'ding', 0.25]]
foley += [[B[3] + k * 0.6, 'click', 0.2] for k in range(int(DU[3] / 0.6) + 1)] + [[w('hundreds@l4', 3), 'ding', 0.3]]
foley += [[B[4] + 0.1, 'rustle', 0.2, 0.8], [B[4] + 0.6, 'beep', 0.25, 0.25], [B[4] + DU[4] * 0.55 + 0.1, 'squelch', 0.15]]
foley += [[B[5] + 0.9, 'rustle', 0.15, 0.6], [w('green@l6', 5), 'ding', 0.3], [B[5] + 2.0, 'pop', 0.3]]
foley += [[B[6] + 0.7, 'beep', 0.25, 0.25]]
foley += [[B[7] + 0.1, 'rustle', 0.2, 0.6], [B[7] + DU[7] * 0.4 + 0.2, 'whoomp', 0.2, 0.8], [w('ghost@l8', 7), 'ding', 0.3]]
foley += [[B[8] + 0.7, 'click', 0.35], [B[8] + 0.7, 'zap', 0.2, 0.3], [B[8] + 0.75, 'motor', 0.08, DU[8] - 0.8], [w('pink@l9', 8), 'ding', 0.3]]
foley += [[B[9] + 0.38, 'stamp', 0.55], [B[9] + 0.38, 'boom', 0.35, 1.0]]
foley += [[B[10] + 0.3, 'beep', 0.2, 0.2], [B[10] + 0.6, 'beep', 0.2, 0.2], [B[10] + 0.9, 'beep', 0.2, 0.2]]           # dialling
foley += [[B[11] + 0.15, 'rip', 0.15, 0.3], [B[11] + 0.6, 'rustle', 0.2, 0.6], [B[11] + DU[11] * 0.45 + 0.4, 'pop', 0.3], [w('wallet@l12', 11), 'kaching', 0.35]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  spy/heist groove at night
    [0.0, B[1], 100, 0.034, 147, 'minor', 1],           # the slap: suspicion
    [B[1], B[4], 104, 0.036, 165, 'minor', 2],          # investigation
    [B[4], B[5], 104, 0.03, 139, 'minor', 1],           # first fail
    [B[5], B[7], 108, 0.036, 165, 'minor', 2],
    [B[7], B[9], 96, 0.032, 147, 'minor', 1],           # light + UV: eerie
    [B[9], B[10], 120, 0.04, 131, 'minor', 2],          # FAKE!
    [B[10], B[11], 112, 0.036, 147, 'minor', 2],        # call the police
    [B[11], END, 108, 0.034, 196, 'major', 1],          # check yours: lighter
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[9] - 0.6, B[9] + 0.35, 0.12]],
    'braams': [[0.3, 0.2], [B[9] + 0.38, 0.3]], 'hit': B[9] + 0.38, 'hit_amp': 0.15,
    'heart': [], 'silence': [[B[9] + 0.15, B[9] + 0.38]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/note/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
