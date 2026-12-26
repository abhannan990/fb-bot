"""Score + sound design for the larry (Larry Walters' 1982 lawn-chair balloon flight) reel -> reels3/larry/audio/mix.wav
Music feel: light, cheeky major bounce for the take-off and the picnic kit, a rising whoosh as the chair shoots up, airy wind and a jet
roar at 16,000 ft, comedy pops for the pellet gun, a zap + crackle and silence for the blackout, warm major for the dream at the end.
python3 reels3/larry/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/larry/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.06, 0.2] for c in B[1:]]
foley += [[B[0] + 0.05, 'stretch', 0.04], [B[0] + 0.3, 'rustle', 0.02, 1.5]]
foley += [[B[1] + 0.25, 'pop', 0.03], [B[1] + 1.0, 'fizz', 0.03, 0.6], [B[1] + 1.9, 'click', 0.05]]
foley += [[B[2] + 0.05, 'whoosh', 0.1, DU[2] - 0.2]]
foley += [[B[3] + 0.2, 'roar', 0.05, DU[3] - 0.4]]
foley += [[B[4] + 0.2 + i * 0.33, 'gun', 0.03] for i in range(3)] + [[B[4] + 0.25 + i * 0.33, 'pop', 0.08] for i in range(3)] + [[B[4] + 1.6, 'whistle', 0.03]]
hit = B[5] + DU[5] * 0.42
foley += [[hit, 'zap', 0.14], [hit + 0.02, 'crack', 0.1], [hit + 0.05, 'sizzle', 0.05, 0.8]]
foley += [[B[6] + 0.3, 'thud', 0.05], [B[6] + 1.0, 'kaching', 0.05]]
foley += [[B[7] + 0.5, 'ding', 0.04]]
G = [[0.0, B[2], 104, 0.024, 262, 'major', 2], [B[2], B[5], 104, 0.024, 262, 'major', 2], [B[5], B[6], 96, 0.018, 220, 'minor', 2], [B[6], END, 88, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.02], [B[3], 0.06], [B[5], 0.02], [END, 0.02]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[hit, 0.06]], 'riser': [[B[2] + 0.05, B[3], 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/larry/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
