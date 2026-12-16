"""Music + sound effects for the titan reel -> reels3/titan/audio/mix.wav
python3 reels3/titan/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/titan/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/titan/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
tT = w('titan@l3', 2, 0.4); tG = w('giants@l3', 2, 0.85)
cn = min(max(tG - 0.45 - B[2], tT - B[2] + 0.5), DU[2] - 0.6)
CF = {0: [min(1.4, DU[0] * 0.5) / DU[0]], 2: [cn / DU[2]], 3: [0.55], 4: [0.5]}   # in-shot angle cuts (match shots.js)
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.0, 'boom', 0.3], [0.05, 'hiss', 0.04, DU[0]]]                                       # spotlight on the vault note
foley += [[B[1] + 0.35, 'stamp', 0.35], [B[1] + 0.37, 'beep', 0.12]]                              # red cross: can't spend it
foley += [[tT - 0.05, 'stamp', 0.3], [tG - 0.05, 'stamp', 0.3]]                                   # TITAN / GIANT plates
foley += [[B[3] + 0.05 + i * 0.12, 'rustle', 0.12, 0.3] for i in range(6)]                       # six notes fan out
foley += [[B[4] + 0.1 + i * 0.18 + 0.28, 'click', 0.2] for i in range(4)] + [[B[4] + DU[4] * 0.8, 'ding', 0.25]]   # £1 tokens, beam level
foley += [[B[5] + 0.2, 'motor', 0.08, DU[5] * 0.6], [B[5] + DU[5] * 0.75, 'clank', 0.4], [B[5] + DU[5] * 0.8, 'slam', 0.3]]   # vault door shuts
foley += [[B[6] + 0.1 + i * 0.12, 'rustle', 0.08, 0.3] for i in range(6)] + [[END - 0.3, 'whoomp', 0.15, 0.4]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  regal minor pulse, lift on the pound-for-pound answer, same key at both ends for the loop
    [0.0, B[4], 92, 0.034, 147, 'minor', 2],
    [B[4], B[6], 92, 0.034, 196, 'major', 2],
    [B[6], END, 92, 0.034, 147, 'minor', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[END - 1.0, END, 0.08]],
    'braams': [[0.05, 0.2]], 'hit': 0.12, 'hit_amp': 0.1,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/titan/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
