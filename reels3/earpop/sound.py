"""Score + sound design for the earpop (why your ears pop on a plane) reel -> reels3/earpop/audio/mix.wav
Music feel: light curious minor while the pressure builds, release to a warm major after the pop.
Foley: low engine motor + rising whoosh on the climb, a creak/stretch while the eardrum bulges, a muffled thump in the cabin,
a gulp when the tube opens, hiss of air through the tube, a big pop, soft chewing in the last shot.
python3 reels3/earpop/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/earpop/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.08, 0.22] for c in B[1:]]
foley += [[B[0] + 0.05, 'stretch', 0.06], [B[0] + 0.05, 'motor', 0.025, DU[0] - 0.1]]
foley += [[B[1] + 0.05, 'motor', 0.06, DU[1] - 0.1], [B[1] + 0.1, 'roar', 0.04, DU[1] - 0.2]]
foley += [[B[2] + 0.1, 'hiss', 0.03, DU[2] * 0.6]]
foley += [[B[3] + 0.2, 'stretch', 0.08], [B[3] + DU[3] * 0.55, 'stretch', 0.06]]
foley += [[B[4] + 0.05, 'motor', 0.03, DU[4] - 0.1], [B[4] + 0.15, 'thump', 0.05]]
foley += [[B[5] + DU[5] * 0.3, 'gulp', 0.12]]
foley += [[B[6] + 0.1, 'hiss', 0.06, DU[6] * 0.5], [B[6] + DU[6] * 0.55, 'pop', 0.16]]
foley += [[B[7] + 0.05, 'motor', 0.025, DU[7] - 0.3]] + [[B[7] + 0.2 + i * 0.7, 'chomp', 0.03] for i in range(int((DU[7] - 2.4) / 0.7))]
G = [[0.0, B[6] + DU[6] * 0.55, 96, 0.022, 220, 'minor', 2], [B[6] + DU[6] * 0.55, END, 96, 0.028, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[6] + DU[6] * 0.55, 0.05]], 'riser': [[B[5] + DU[5] * 0.3, B[6] + DU[6] * 0.55, 0.035]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/earpop/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
