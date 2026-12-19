"""Music + sound for the Tiger roof grenade launcher reel -> reels3/nahv/audio/mix.wav
python3 reels3/nahv/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/nahv/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.3, 'slam', 0.45], [0.3, 'crack', 0.2, 0.4], [0.32, 'whoosh', 0.2, 0.6], [0.3 + 1.68, 'boom', 0.5], [0.3 + 1.68, 'thud', 0.45]]   # launch, burst
for k in range(6): foley += [[B[1] + 0.2 + k * 0.42, 'rustle', 0.12, 0.25]]                                            # creeping boots
foley += [[B[2] + DU[2] * 0.5, 'ding', 0.12, 0.4]]
foley += [[B[3] + 0.3, 'clank', 0.25], [B[3] + DU[3] - 0.5, 'clank', 0.4], [B[3] + DU[3] - 0.48, 'slam', 0.15]]         # breech, grenade seated
for k in range(10): foley += [[B[4] + 0.1 + k * 0.24, 'clank', 0.06, 0.1]]                                              # traverse ratchet
foley += [[B[5] + 0.15, 'slam', 0.4], [B[5] + 0.17, 'whoosh', 0.2, 0.6], [B[5] + 0.15 + 1.68, 'boom', 0.55], [B[5] + 0.15 + 1.68, 'thud', 0.5]]
foley += [[B[6] + 0.95, 'slam', 0.5], [B[6] + 0.95, 'clank', 0.45], [B[6] + 1.2, 'slam', 0.4]]                            # hatches shut
foley += [[B[7] + 0.1, 'slam', 0.3], [B[7] + 0.2, 'hiss', 0.2, 1.6], [B[7] + DU[7] * 0.3, 'whoosh', 0.2, 0.8]]          # smoke, flare
foley += [[B[8] + 0.2, 'clank', 0.3]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], END, 0.4]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.8, B[5] + 1.9, 0.07]],
    'braams': [[0.3, 0.2], [B[2] + 0.02, 0.12], [B[5] + 1.83, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/nahv/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
