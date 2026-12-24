"""Score + sound design for the koepcke (Juliane Koepcke fell two miles) reel -> reels3/koepcke/audio/mix.wav
Music feel: tense low 84 bpm minor bed while she falls and the plane breaks up, softer minor in the jungle, warm major at the end.
Wind roar while falling, propeller motor drone, crack + boom of lightning, whoosh/rustle as the row crashes through the leaves,
pour (stream water) by the river, ticks for the day counter, a ding when the hut appears.
python3 reels3/koepcke/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/koepcke/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.09, 0.22] for c in B[1:]]
foley += [[B[0] + 0.02, 'roar', 0.06, DU[0] - 0.1], [B[0] + 0.05, 'whoosh', 0.1, 1.2]]
foley += [[B[1] + 0.05, 'motor', 0.06, DU[1] - 0.1]]
foley += [[B[2] + 0.05, 'motor', 0.05, 0.5], [B[2] + 0.45, 'crack', 0.14], [B[2] + 0.5, 'zap', 0.08], [B[2] + 0.65, 'boom', 0.12], [B[2] + 0.8, 'rip', 0.09], [B[2] + 1.0, 'clank', 0.06]]
foley += [[B[3] + 0.1, 'whoosh', 0.1, 1.0], [B[3] + DU[3] * 0.3, 'rustle', 0.1, 1.4], [B[3] + DU[3] * 0.75, 'thud', 0.12]]
foley += [[B[4] + 0.1, 'rustle', 0.03, DU[4] - 0.2]]
foley += [[B[5] + 0.05, 'pour', 0.05, DU[5] - 0.1]]
foley += [[B[6] + 0.05, 'pour', 0.05, DU[6] - 0.1]] + [[B[6] + 0.3 + i * DU[6] / 11, 'tick', 0.05] for i in range(10)] + [[B[6] + DU[6] * 0.6, 'ding', 0.08]]
foley += [[B[7] + 0.05, 'pour', 0.04, DU[7] - 0.2]]
G = [[0.0, B[3], 84, 0.026, 196, 'minor', 2], [B[3], B[5], 84, 0.02, 220, 'minor', 2], [B[5], B[7], 84, 0.026, 220, 'minor', 2], [B[7], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.04], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.45, 0.08], [B[3] + DU[3] * 0.75, 0.06]], 'riser': [[B[1] + DU[1] - 1.4, B[2] + 0.4, 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/koepcke/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
