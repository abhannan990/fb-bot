"""Music + sound for the Tiger transport-tracks reel -> reels3/rail/audio/mix.wav
python3 reels3/rail/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/rail/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.55, 'clank', 0.6], [0.55, 'slam', 0.3], [0.57, 'ding', 0.12, 0.3], [1.3, 'rip', 0.12, 0.5]]                # hammer on the pin, track slides off
for k in range(10): foley += [[1.3 + k * 0.12, 'clank', 0.08, 0.12]]
for b in (1, 2): foley += [[B[b] + k * 0.45, 'thud', 0.07, 0.2] for k in range(int(DU[b] / 0.45))]                     # wagon wheels on rail joints
foley += [[B[1] + DU[1] * 0.6, 'clank', 0.3]]                                                                          # tracks hit the gauge
for k in range(5): foley += [[B[3] + 0.45 + k * 0.9, 'clank', 0.45], [B[3] + 0.46 + k * 0.9, 'ding', 0.08, 0.2]]     # hammer blows
foley += [[B[3] + DU[3] * 0.45, 'rip', 0.12, 1.2]]
for i in range(8): foley += [[B[4] + 0.08 + i * 0.16 + 0.2, 'clank', 0.25], [B[4] + 0.08 + i * 0.16 + 0.5, 'thud', 0.22]]   # wheels pop off, drop
for i in range(30): foley += [[B[5] + 0.2 + i * 0.05, 'clank', 0.05, 0.1]]                                           # travel plates laid
for b in (6,): foley += [[B[b] + k * 0.45, 'thud', 0.07, 0.2] for k in range(int(DU[b] / 0.45))]
foley += [[B[6] + DU[6] * 0.45 + 0.2, 'ding', 0.2, 0.6]]                                                               # 8 mm: it fits
foley += [[B[7] + 0.3, 'clank', 0.3], [B[7] + 0.9, 'clank', 0.3], [B[7] + DU[7] * 0.5, 'thud', 0.45]]
for k in range(6): foley += [[B[7] + DU[7] * 0.5 + 0.1 + k * 0.3, 'rustle', 0.2, 0.4]]                                # mud
foley += [[B[8] + 0.4, 'clank', 0.4]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], END, 0.4]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[6] - 0.8, B[6] + 0.3, 0.07]],
    'braams': [[0.55, 0.2], [B[1] + DU[1] * 0.6, 0.12], [B[6] + DU[6] * 0.45 + 0.2, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/rail/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
