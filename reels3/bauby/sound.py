"""Score + sound design for the bauby reel -> reels3/bauby/audio/mix.wav
Music feel: quiet minor 76 bpm (lump in the throat), soft ticks for the alphabet, page flutters, book thuds, warm major lift at the bestseller, minor fade at the end.
python3 reels3/bauby/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/bauby/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.10, 0.22] for c in B[1:]]
foley += [[B[0] + a, 'click', 0.18] for a in (0.3, 1.15, 1.9, 2.6)]
foley += [[B[1] + 0.3, 'tape', 0.05, 1.2]]
foley += [[B[2] + 0.35, 'boom', 0.22], [B[2] + 0.4, 'thud', 0.18]]
foley += [[B[3] + 0.2, 'ekg', 0.10, DU[3] - 0.4]]
foley += [[B[4] + 0.1 + i * 0.09, 'tick', 0.10] for i in range(int((DU[4] - 0.3) / 0.09))]
foley += [[B[5] + 0.2 + i * 0.12, 'rustle', 0.08] for i in range(int((DU[5] - 0.4) / 0.12))]
foley += [[B[6] + 0.38 + i * 0.4, 'thud', 0.16] for i in range(3)] + [[B[6] + 1.0, 'ding', 0.14]]
foley += [[B[7] + 0.3, 'ekg', 0.06, 1.2]]
G = [[0.0, B[6], 76, 0.026, 220, 'minor', 2], [B[6], B[7], 76, 0.03, 262, 'major', 2], [B[7], END, 76, 0.024, 220, 'minor', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.35, 0.10]], 'riser': [[B[5], B[6] - 0.05, 0.04]], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/bauby/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
