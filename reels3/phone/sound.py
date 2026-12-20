"""Music + sound for the Marine tank-phone reel -> reels3/phone/audio/mix.wav
python3 reels3/phone/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: jungle beach under fire, running boots, field-phone clank, turret ratchet, one big 75 mm shot.
"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/phone/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
for k in range(4): foley += [[0.05 + k * 0.26, 'rustle', 0.16, 0.2]]                                                    # running boots
foley += [[0.15, 'crack', 0.22, 0.3], [0.55, 'crack', 0.15, 0.3], [0.9, 'crack', 0.18, 0.3]]                           # rifle fire
foley += [[1.02, 'clank', 0.35], [1.1, 'ding', 0.08, 0.3]]                                                              # handset off the can
foley += [[B[1] + DU[1] * 0.55, 'slam', 0.45], [B[1] + DU[1] * 0.55 + 0.05, 'clank', 0.3]]                               # hatch shut
foley += [[B[2] + DU[2] * 0.5, 'clank', 0.3], [B[2] + DU[2] * 0.5 + 0.1, 'ding', 0.1, 0.4]]                              # the can
foley += [[B[3] + 0.15, 'hiss', 0.12, DU[3] * 0.6]]                                                                     # wire
for k in range(8): foley += [[B[5] + 0.15 + k * 0.09, 'clank', 0.07, 0.1]]                                               # traverse
foley += [[B[5] + 1.0, 'clank', 0.2], [B[5] + 1.9, 'boom', 0.6], [B[5] + 1.9, 'thud', 0.5], [B[5] + 1.98, 'slam', 0.3]]  # elevate, FIRE
foley += [[B[6] + 0.3, 'thud', 0.2]]
for k in range(4): foley += [[B[7] + 0.05 + k * 0.26, 'rustle', 0.16, 0.2]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], END, 0.4]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.2, B[5] + 1.9, 0.07]],
    'braams': [[0.05, 0.2], [B[2] + 0.02, 0.12], [B[5] + 1.85, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/phone/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
