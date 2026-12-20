"""Score + sound design for the sigh reel -> reels3/sigh/audio/mix.wav
Music feel: airy major 92 bpm pulse; long breath hiss swells, pops for air sacs, stretch for collapse.
python3 reels3/sigh/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/sigh/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.14, 0.24] for c in B[1:]]
foley += [[B[0] + 0.1, 'hiss', 0.14, DU[0] - 0.4]]
foley += [[B[1] + 0.2 + i * 0.3, 'tick', 0.12] for i in range(int((DU[1] - 0.4) / 0.3))]
foley += [[B[2] + 0.2, 'stretch', 0.15], [B[2] + 0.6, 'thud', 0.12]]
foley += [[B[3] + 0.2, 'zap', 0.12], [B[3] + 0.5, 'ekg', 0.15]]
foley += [[B[4] + 0.1, 'hiss', 0.16, DU[4] * 0.6]] + [[B[4] + DU[4] * 0.55 + i * 0.12, 'pop', 0.16] for i in range(6)]
foley += [[B[5] + 0.2, 'thud', 0.16], [B[5] + 0.5, 'flat', 0.03, 0.9]]
foley += [[B[6] + 0.1, 'hiss', 0.14, 1.4], [B[6] + DU[6] - 0.5, 'ding', 0.16]]
foley += [[B[7] + 0.1, 'hiss', 0.1, 1.2]]
G = [[0.0, B[5], 92, 0.03, 277, 'major', 2], [B[5], B[6], 92, 0.02, 233, 'minor', 2], [B[6], END, 92, 0.032, 277, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[3], B[4] - 0.05, 0.05]], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/sigh/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
