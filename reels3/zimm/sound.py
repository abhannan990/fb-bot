"""Music + sound for the Zimmerit Tiger reel -> reels3/zimm/audio/mix.wav
python3 reels3/zimm/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: roaring burning bomber + fire crackle, wind of the fall, branches whipping, a dead-stop silence on the snow
impact, cold plucks for the interrogation, a warm 'hope' pad on the proof."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/zimm/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
for k in range(4): foley += [[0.1 + k * 0.24, 'thud', 0.12, 0.2]]                                                # running boots
foley += [[1.0, 'clank', 0.5], [1.0, 'slam', 0.25], [1.62, 'rip', 0.12, 0.25], [1.95, 'thud', 0.45]]            # slap, slide, mine hits the mud
foley += [[B[1] + 0.1, 'hiss', 0.06, DU[1] * 0.4], [B[1] + DU[1] * 0.45 + 0.25, 'clank', 0.55], [B[1] + DU[1] * 0.45 + 0.27, 'ding', 0.15, 0.3]]   # magnets, mine snaps on
for i in range(6): foley += [[B[2] + 0.15 + i * 0.36 + 0.18, 'clank', 0.35]]                                    # mines snapping on
for k in range(8): foley += [[B[3] + 0.15 + k * 0.33, 'rustle', 0.2, 0.35]]                                      # paste spreading
for k in range(6): foley += [[B[4] + 0.1 + k * 0.3, 'rip', 0.08, 0.2]]                                           # combing ridges
foley += [[B[5] + DU[5] * 0.62, 'rip', 0.12, 0.4], [B[5] + DU[5] * 0.95, 'thud', 0.4]]                           # magnet slips off
foley += [[B[6] + DU[6] * 0.5, 'thud', 0.2], [B[8] + 0.3, 'rip', 0.1, 0.25]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.6, B[6], 0.06]],
    'braams': [[B[0] + 0.02, 0.2], [B[2] + 0.02, 0.12], [B[6] + 0.02, 0.18]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/zimm/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
