"""Score + sound design for the smell (Joy Milne) reel -> reels3/smell/audio/mix.wav
Music feel: soft mysterious minor 84 bpm, plucks; sniffs (hiss) + rustle shirts + stamp picks, minor->major at swab test.
python3 reels3/smell/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/smell/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.14, 0.24] for c in B[1:]]
foley += [[B[0] + 0.15, 'hiss', 0.10, 0.6], [B[0] + 1.2, 'hiss', 0.10, 0.6]]
foley += [[B[1] + 0.4, 'hiss', 0.08, 0.8], [B[1] + 1.6, 'ding', 0.08]]
foley += [[B[2] + 0.2, 'stamp', 0.22], [B[2] + 0.3, 'thud', 0.15]]
foley += [[B[3] + 0.1 + i * 0.18, 'rustle', 0.10] for i in range(6)]
foley += [[B[4] + 0.2 + i * (DU[4] - 0.5) / 7, 'tick', 0.22] for i in range(7)] + [[B[4] + DU[4] - 0.4, 'ding', 0.15]]
foley += [[B[5] + 0.2, 'ding', 0.12]]
foley += [[B[6] + 0.2, 'click', 0.2], [B[6] + DU[6] * 0.55, 'plop', 0.15], [B[6] + DU[6] * 0.8, 'ding', 0.15]]
foley += [[B[7] + 0.1, 'hiss', 0.08, 0.8]]
G = [[0.0, B[6], 84, 0.028, 220, 'minor', 2], [B[6], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.05, 0.12]], 'riser': [[B[4], B[5] - 0.05, 0.05]], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/smell/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
