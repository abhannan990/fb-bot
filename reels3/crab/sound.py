"""Music + sound for the Sherman Crab flail reel -> reels3/crab/audio/mix.wav
python3 reels3/crab/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/crab/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.02, 'boom', 0.4], [0.02, 'thud', 0.5], [0.05, 'crack', 0.15, 1.0]]                                       # mine erupts ahead of the drum
for k in range(60): foley += [[0.08 + k * 0.11, 'clank', 0.07, 0.12]]                                               # chains slapping the sand (hook + mines)
for k in range(20): foley += [[B[3] + k * 0.11, 'clank', 0.09, 0.12]]
for k in range(10): foley += [[B[4] + 0.05 + k * 0.22, 'thud', 0.16, 0.25], [B[4] + 0.07 + k * 0.22, 'rustle', 0.12, 0.3]]   # slow-motion chain hits
foley += [[B[5] + 0.3, 'boom', 0.45], [B[5] + 0.32, 'thud', 0.5], [B[5] + DU[5] * 0.55 + 0.15, 'boom', 0.4], [B[5] + DU[5] * 0.55 + 0.17, 'thud', 0.45]]
for k in range(25): foley += [[B[6] + k * 0.13, 'clank', 0.06, 0.12]]
for k in range(6): foley += [[B[6] + 0.2 + k * 0.5, 'thud', 0.08, 0.18], [B[7] + 0.2 + k * 0.5, 'thud', 0.08, 0.18]]   # boots in the lane
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.5], [B[2], END, 0.45]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[B[1], B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.8, B[5] + 0.3, 0.07]],
    'braams': [[0.03, 0.2], [B[2] + 0.02, 0.12], [B[5] + 0.3, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/crab/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
