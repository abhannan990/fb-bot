"""Music + sound for the jeep reel -> reels3/jeep/audio/mix.wav
python3 reels3/jeep/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: driving swing groove (major, sunny) that drops out for the trap, tension heartbeat, groove back after the snap."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/jeep/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/jeep/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
TS = w('snaps@l8', 7, 0.7) - 0.05       # wire snaps (s_snap zt)
TC = B[6] - 0.12                        # POV hard cut to black
foley = [[c - 0.12, 'whoosh', 0.2, 0.35] for c in B[1:] if abs(c - B[6]) > 0.01]
foley += [[B[0], 'roar', 0.07, B[3] - B[0]], [B[5], 'roar', 0.1, DU[5]], [B[7], 'roar', 0.06, DU[7] + DU[8]]]        # road + wind noise
foley += [[w('flat@l3', 2), 'ding', 0.06]]                                                                           # sun glint
foley += [[B[3] + 0.3, 'stretch', 0.12, 0.8], [w('neck@l5', 4) - 0.1, 'stretch', 0.15, 0.6]]                      # wire creak
foley += [[TC - 0.6, 'whoosh', 0.45, 0.6]]
foley += [[B[6] + 0.2, 'clank', 0.2], [B[6] + 0.5, 'clank', 0.15]] + [[B[6] + 1.6 + i * 0.12, 'zap', 0.05, 0.1] for i in range(int((DU[6] - 1.9) / 0.12))] + [[B[6] + 1.6, 'sizzle', 0.12, DU[6] - 1.9]]
foley += [[TS - 0.5, 'whoosh', 0.3, 0.5], [TS, 'crack', 0.5], [TS, 'clank', 0.35], [TS + 0.05, 'whoosh', 0.35, 0.6], [TS + 0.1, 'stretch', 0.2, 0.5]]
foley += [[w('spotted@l9', 8) - 0.05, 'pop', 0.2]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3] - 0.05, 112, 0.05, 110, 'major', 1],
    [B[6], B[7], 112, 0.04, 98, 'minor', 0],
    [TS + 0.3, END, 112, 0.05, 110, 'major', 1],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'ostinato': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'radial': [[0, B[3] - 0.1, 0.06], [B[5], TC, 0.1], [B[7], END, 0.05]], 'air': [(0, 0.45), (END, 0.45)],
    'heart': [[B[3], TC, 104]],
    'riser': [[TC - 1.4, TC, 0.1], [TS - 1.0, TS, 0.08]],
    'braams': [[w('trick@l4', 3, 0.6), 0.2], [TS, 0.25]], 'hit': TS, 'hit_amp': 0.12,
    'silence': [[TC + 0.02, TC + 0.1]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/jeep/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
