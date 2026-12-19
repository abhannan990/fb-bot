"""Music + sound for the Panzer IV skirts reel -> reels3/skirt/audio/mix.wav
python3 reels3/skirt/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/skirt/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.05, 'ncrack', 0.3], [0.08, 'clank', 0.5], [0.1, 'ding', 0.2, 0.4], [1.3, 'ncrack', 0.22], [1.33, 'clank', 0.4]]   # rifle rounds ringing off the skirt
foley += [[B[1] + DU[1] * 0.25, 'boom', 0.3, 0.8], [B[1] + DU[1] * 0.27, 'ncrack', 0.2], [B[1] + DU[1] * 0.75, 'boom', 0.3, 0.8], [B[1] + DU[1] * 0.85, 'click', 0.3]]   # PTRD shots + bolt
foley += [[B[2] + DU[2] * 0.4, 'ncrack', 0.25], [B[2] + DU[2] * 0.45, 'slam', 0.35]]                             # punches the hull
for i in range(5): foley += [[B[3] + DU[3] * 0.5 + 0.15 + i * 0.35, 'clank', 0.4]]                               # plates hung on
foley += [[B[4] + 0.3, 'ding', 0.12, 0.5]]
foley += [[B[5] + 0.3, 'ncrack', 0.25], [B[5] + 0.5, 'clank', 0.3], [B[5] + 0.7, 'whoosh', 0.12, 0.6]]          # hits skirt, tumbles
foley += [[B[6] + DU[6] * 0.4, 'clank', 0.55], [B[6] + DU[6] * 0.42, 'ding', 0.2, 0.6]]                         # bounces off
foley += [[B[8] + DU[8] - 0.3, 'ncrack', 0.2]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, END, 0.25]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[B[1], B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.6, B[6], 0.06]],
    'braams': [[0.05, 0.2], [B[3] + 0.02, 0.12], [B[6] + DU[6] * 0.4, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/skirt/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
