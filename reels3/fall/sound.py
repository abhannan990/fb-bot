"""Music + sound for the Alkemade free-fall reel -> reels3/fall/audio/mix.wav
python3 reels3/fall/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/fall/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[B[0], 'roar', 0.22, DU[0] + DU[1] + DU[2]]]                                             # bomber engines + fire roar
for k in range(int((B[3]) / 0.45)): foley += [[0.05 + k * 0.45, 'sizzle', 0.07, 0.35]]             # fire crackle in the turret
foley += [[B[0] + 0.02, 'whoomp', 0.3, 0.8], [B[1] + DU[1] * 0.62, 'whoomp', 0.18, 0.6]]           # flames flare
for t0, g in [(B[1] + 0.4, 0.2), (B[2] + 0.8, 0.22)]: foley += [[t0, 'boom', g, 2.0]]                 # flak
foley += [[B[3], 'hiss', 0.22, DU[3]], [B[3] + 0.2, 'whoosh', 0.3, 1.2], [B[3] + 1.4, 'whoosh', 0.3, 1.2]]   # wind of the fall
for k in range(5): foley += [[B[4] + 0.25 + k * 0.5, 'rustle', 0.35, 0.35], [B[4] + 0.4 + k * 0.5, 'rip', 0.12, 0.15]]   # branches whip + snap
foley += [[B[5] + 0.45, 'thud', 0.55], [B[5] + 0.45, 'whoomp', 0.35, 0.9]]                           # into deep snow
foley += [[B[6] + 0.6, 'rustle', 0.2, 0.6]]                                                           # sits up in the snow
foley += [[B[7] + DU[7] * 0.45, 'stamp', 0.45], [B[7] + 0.2, 'slam', 0.15]]                           # SPY? + door
foley += [[B[8], 'sizzle', 0.1, DU[8]], [B[8] + DU[8] - 1.0, 'stamp', 0.45]]                         # wreck fire, PROOF
foley += [[B[9], 'roar', 0.14, DU[9]], [B[9] + 0.1, 'sizzle', 0.08, DU[9]]]                         # back in the burning turret (loop)
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [],
    'air': [(0, 0.25), (END, 0.25)], 'jungle': [],
    'pressure': [[0, B[5] + 0.4, 55, 0.06, 50, 0], [B[7], B[8] + 1.0, 50, 0.04, 40, 0]],
    'pluck': [[B[6], B[7], 70, 0.04, 220.0], [B[8] + 1.0, END, 72, 0.05, 220.0]],
    'hope': [(B[8] + 0.6, 0), (B[8] + 1.4, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[4] - 0.5, B[5] + 0.42, 0.06]],
    'braams': [[B[0] + 0.02, 0.2], [B[2] + 0.02, 0.14]], 'hit': B[5] + 0.45, 'hit_amp': 0.08,
    'heart': [], 'silence': [[B[5] + 0.42, B[5] + 0.48]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/fall/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
