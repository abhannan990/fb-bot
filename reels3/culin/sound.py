"""Music + sound for the Culin hedgerow-cutter reel -> reels3/culin/audio/mix.wav
python3 reels3/culin/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/culin/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.1, 'boom', 0.35], [0.12, 'thud', 0.5], [0.14, 'crack', 0.18, 1.2]]                                       # tank bursts through the hedge
for k in range(7): foley += [[0.18 + k * 0.13, 'rustle', 0.3, 0.5]]                                              # branches, earth falling
for k in range(5): foley += [[0.5 + k * 0.22, 'thud', 0.12, 0.2]]                                                # clods landing
foley += [[B[2] + DU[2] * 0.55, 'ncrack', 0.25], [B[2] + DU[2] * 0.62, 'boom', 0.2]]                              # German gun at the belly
for k in range(3): foley += [[B[4] + 0.3 + k * 0.5, 'clank', 0.35]]                                               # beach obstacle steel
for k in range(9): foley += [[B[5] + 0.1 + k * 0.2, 'sizzle', 0.1, 0.18], [B[5] + 0.12 + k * 0.2, 'zap', 0.05, 0.1]]   # welding
foley += [[B[6] + DU[6] * 0.35, 'boom', 0.3], [B[6] + DU[6] * 0.36, 'thud', 0.45]]                                # teeth bite, hedge bursts
for k in range(8): foley += [[B[6] + DU[6] * 0.4 + k * 0.12, 'rustle', 0.3, 0.5]]
for k in range(4): foley += [[B[7] + 0.4 + k * 0.6, 'clank', 0.12, 0.3]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.5], [B[2], B[3], 0.45], [B[6], END, 0.5]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[B[1], B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[6] - 0.8, B[6], 0.07]],
    'braams': [[0.1, 0.2], [B[3] + 0.02, 0.12], [B[6] + DU[6] * 0.35, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/culin/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
