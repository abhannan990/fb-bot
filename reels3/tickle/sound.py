"""Score + sound design for the tickle-cracking reel -> reels3/tickle/audio/mix.wav
Music feel: bright playful marimba groove (daytime, curious) - differs from awake's string ostinato and charge's thermal drone.
Knuckle cracks = stacked click + pop + stamp transient. python3 reels3/tickle/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/tickle/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.1 + i * 0.12, 'rustle', 0.08, 0.1] for i in range(int((DU[0] - 0.2) / 0.12))]                               # fingers on the shirt
foley += [[B[1] + 0.15, 'zap', 0.2, 0.3], [B[1] + 0.2, 'stamp', 0.35]]
foley += [[B[2] + 0.4, 'zap', 0.15, 0.5], [B[2] + 0.45, 'ding', 0.2]] + [[B[2] + 0.6 + i * 0.66, 'whoomp', 0.1, 0.3] for i in range(int((DU[2] - 0.6) / 0.66))]
foley += [[B[3] + i * 0.7, 'pop', 0.12] for i in range(int(DU[3] / 0.7))] + [[B[3] + DU[3] * 0.4, 'whoomp', 0.2, 0.6]]
foley += [[B[4] + DU[4] * 0.4 + i * 0.11, 'pop', 0.14] for i in range(int(DU[4] * 0.6 / 0.11))] + [[B[4] + DU[4] * 0.4, 'stamp', 0.35]]   # giggle burst
foley += [[B[5] + 0.05, 'motor', 0.14, DU[5] - 0.1]]
foley += [[B[6] + 0.05, 'motor', 0.12, DU[6] - 0.1], [B[6] + 0.6, 'stamp', 0.35]] + [[B[6] + 0.65 + i * 0.1, 'pop', 0.13] for i in range(int((DU[6] - 0.7) / 0.1))]
foley += [[B[7] + 0.1 + i * 0.12, 'rustle', 0.08, 0.1] for i in range(int((DU[7] - 0.2) / 0.12))]
G = [[0.0, B[4], 120, 0.032, 262, 'major', 2], [B[4], B[7], 124, 0.034, 294, 'major', 2], [B[7], END, 120, 0.032, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[6] - 0.6, B[6] + 0.6, 0.06]], 'silence': [[B[6] + 0.48, B[6] + 0.59]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/tickle/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
