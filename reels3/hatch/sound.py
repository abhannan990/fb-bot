"""Music + sound for the Sherman floor-hatch reel -> reels3/hatch/audio/mix.wav
python3 reels3/hatch/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/hatch/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
for t0 in [B[0] + 0.0, B[1] + 0.5, B[2] + 0.1, B[6] + 0.1, B[9] + 0.0]: foley += [[t0, 'gun', 0.32, 1.2]]          # MG bursts from the hedge
for k in range(14): foley += [[0.08 + k * 0.23, 'ding', 0.1, 0.12]]                                              # ricochets on the hatches
for k in range(6): foley += [[B[2] + 0.1 + k * 0.3, 'ding', 0.1, 0.12], [B[6] + 0.1 + k * 0.25, 'clank', 0.08]]
foley += [[B[9] + 0.05 + k * 0.23, 'ding', 0.1, 0.12] for k in range(5)]
foley += [[B[1], 'roar', 0.14, DU[1] + DU[2]], [B[1] + 0.2, 'boom', 0.3, 2.2]]                                   # the hit + engine fire
foley += [[B[3] + 0.2, 'hiss', 0.08, DU[3]]]                                                                      # x-ray reveal
foley += [[B[4] + DU[4] * 0.3, 'clank', 0.45], [B[4] + DU[4] * 0.45 + 0.3, 'thud', 0.55], [B[4] + DU[4] * 0.45 + 0.32, 'slam', 0.25]]   # lever, hatch hits the mud
for k in range(6): foley += [[B[5] + 0.2 + k * 0.45, 'rustle', 0.25, 0.35]]                                      # crawling in mud
for k in range(5): foley += [[B[7] + 0.1 + k * 0.45, 'rustle', 0.25, 0.35]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[7], 52, 0.06, 50, 0]],
    'pluck': [[B[5], B[8], 70, 0.04, 196.0]],
    'hope': [(B[8] - 0.2, 0), (B[8] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[3] - 0.6, B[4] + DU[4] * 0.45 + 0.3, 0.06]],
    'braams': [[B[0] + 0.02, 0.2], [B[3] + 0.02, 0.12]], 'hit': B[4] + DU[4] * 0.45 + 0.3, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/hatch/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
