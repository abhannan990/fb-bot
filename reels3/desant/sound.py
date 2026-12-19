"""Music + sound for the T-34 tank riders reel -> reels3/desant/audio/mix.wav
python3 reels3/desant/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/desant/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
for k in range(10): foley += [[0.1 + k * 0.3, 'clank', 0.08, 0.15]]                                         # tracks squeaking
for k in range(5): foley += [[B[2] + 0.3 + k * 0.45, 'thud', 0.15, 0.2]]                                          # boots on the hull
for i in range(4): foley += [[B[3] + 0.3 + i * 0.4, 'sizzle', 0.1, 0.25], [B[3] + 0.32 + i * 0.4, 'clank', 0.25]]  # rails welded on
for i in range(8): foley += [[B[4] + 0.1 + i * 0.25, 'thud', 0.18, 0.2]]                                          # men climbing on
foley += [[B[5] + 0.05, 'gun', 0.12, 1.2], [B[5] + DU[5] * 0.6, 'thud', 0.5]]                                     # shooting starts, he lands
for i in range(4): foley += [[B[6] + i * 0.37, 'ncrack', 0.2], [B[6] + i * 0.37 + 0.02, 'clank', 0.25]]           # rounds sparking off the turret
foley += [[B[7] + 0.1, 'gun', 0.1, 1.5]] + [[B[7] + i * 0.33, 'clank', 0.2] for i in range(5)]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[5], 0.55], [B[8], END, 0.55]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[B[5], B[8], 52, 0.07, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.6, B[6], 0.06]],
    'braams': [[0.05, 0.2], [B[5] + 0.02, 0.15], [B[6] + 0.02, 0.15]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/desant/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
