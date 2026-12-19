"""Score + sound design for the particle-beam reel -> reels3/beam/audio/mix.wav
Music feel: tense minor pulse at 100 bpm (Soviet lab), drop to silence + whoomp at the flash, hopeful major for survived/PhD.
python3 reels3/beam/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/beam/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'zap', 0.2, 1.0], [B[0] + 0.1, 'motor', 0.06, 2.5]]
foley += [[B[1] + 0.05, 'motor', 0.08, DU[1]], [B[1] + DU[1] * 0.5, 'clank', 0.12, 0.25]]
foley += [[B[2] + 0.05 + i * 0.35, 'beep', 0.2] for i in range(int(DU[2] / 0.35))] + [[B[2] + 0.05, 'motor', 0.12, DU[2]]]
foley += [[B[3] + 0.1, 'whoomp', 0.5], [B[3] + 0.12, 'zap', 0.3, 0.6]]
foley += [[B[4] + 0.2, 'hiss', 0.1, 1.2], [B[4] + DU[4] * 0.5, 'crack', 0.12]]
foley += [[B[5] + 0.2 + i * 0.5, 'ekg', 0.15] for i in range(int(DU[5] / 0.5))]
foley += [[B[6] + 0.1, 'thump', 0.2], [B[6] + DU[6] * 0.42, 'ding', 0.18], [B[6] + DU[6] * 0.45, 'kaching', 0.1]]
foley += [[B[7] + 0.1, 'motor', 0.1, DU[7]], [B[7] + 0.2, 'beep', 0.15], [B[7] + 0.55, 'beep', 0.15]]
G = [[0.0, B[3], 100, 0.03, 220, 'minor', 2], [B[3] + 0.6, B[5] + DU[5] * 0.5, 92, 0.024, 196, 'minor', 1], [B[5] + DU[5] * 0.5, END, 108, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[3] + 0.1, 0.3]], 'riser': [[B[2], B[3] + 0.05, 0.07]], 'silence': [[B[3] - 0.12, B[3] + 0.05]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/beam/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
