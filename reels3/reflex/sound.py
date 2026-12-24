"""Score + sound design for the reflex (knee-jerk) reel -> reels3/reflex/audio/mix.wav
Music feel: curious light 96 bpm groove; whoosh on every kick, a tick for the hammer tap, small ticks as stretch sensors light up,
a zap as the signal runs up the nerve, a ding at the spinal cord, a boom-thump on the big X-ray kick, warm major lift at the end.
python3 reels3/reflex/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/reflex/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.09, 0.22] for c in B[1:]]
foley += [[B[0] + 0.28, 'whoosh', 0.14, 0.35], [B[0] + 0.33, 'stretch', 0.07]]
foley += [[B[1] + 0.35, 'tick', 0.12], [B[1] + 0.45, 'stretch', 0.08]]
foley += [[B[2] + 0.2 + i * 0.12, 'tick', 0.05] for i in range(9)] + [[B[2] + DU[2] * 0.5, 'beep', 0.05]]
foley += [[B[3] + 0.3, 'zap', 0.06], [B[3] + 0.8, 'zap', 0.05], [B[3] + DU[3] * 0.5, 'flat', 0.035, 0.8]]
foley += [[B[4] + 0.8, 'ding', 0.09], [B[4] + 0.85, 'zap', 0.07], [B[4] + 1.0, 'whoosh', 0.1, 0.4]]
foley += [[B[5] + 0.25, 'whoomp', 0.12], [B[5] + 0.3, 'whoosh', 0.14, 0.4], [B[5] + 0.55, 'thump', 0.08]]
foley += [[B[6] + 0.2, 'zap', 0.04], [B[6] + 1.0, 'ding', 0.07]]
foley += [[B[7] + 0.66, 'whoosh', 0.12, 0.35], [B[7] + 2.66, 'whoosh', 0.1, 0.35], [B[7] + 3.0, 'ding', 0.06]]
G = [[0.0, B[3], 96, 0.026, 220, 'minor', 2], [B[3], B[5], 96, 0.024, 196, 'minor', 2], [B[5], B[7], 96, 0.028, 220, 'minor', 2], [B[7], END, 96, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[5] + 0.25, 0.07]], 'riser': [[B[4] - 1.2, B[4] + 0.75, 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/reflex/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
