"""Score + sound design for the nitsch (830 ft freedive) reel -> reels3/nitsch/audio/mix.wav
Music feel: deep tense minor 84 bpm pulse while he sinks, sonar pings + rushing bubbles, crushing low thud for the lungs, heartbeat-like ekg in the
hospital, warm major lift for the comeback and a soft fade over the last held shot.
python3 reels3/nitsch/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/nitsch/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.10, 0.22] for c in B[1:]]
foley += [[B[0] + 0.05, 'pour', 0.10, DU[0] - 0.2]]
foley += [[B[1] + 0.1, 'pour', 0.07, DU[1] - 0.3]]
foley += [[B[2] + 0.3, 'boom', 0.18], [B[2] + 0.4, 'stretch', 0.14], [B[2] + 1.6, 'thud', 0.14]]
foley += [[B[3] + 0.2, 'plop', 0.06], [B[3] + 1.4, 'plop', 0.05]]
foley += [[B[4] + 0.3 + i * 0.6, 'zap', 0.08] for i in range(4)]
foley += [[B[5] + 0.1, 'ekg', 0.10, DU[5] - 0.2]]
foley += [[B[6] + 0.2 + i * 0.55, 'thud', 0.07] for i in range(4)]
foley += [[B[7] + 0.2, 'plop', 0.06], [B[7] + 1.2, 'ding', 0.10]]
G = [[0.0, B[5], 84, 0.026, 196, 'minor', 2], [B[5], B[6], 84, 0.02, 175, 'minor', 2], [B[6], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.04], [END, 0.04]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.3, 0.10], [B[4] + 0.3, 0.08]], 'riser': [[B[1], B[2] - 0.05, 0.04]], 'silence': [], 'sonar': [[B[0] + 0.4, 0.12], [B[0] + 1.9, 0.10], [B[1] + 1.2, 0.08]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/nitsch/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
