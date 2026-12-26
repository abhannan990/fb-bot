"""Score + sound design for the stars (why you see stars when you stand up fast) reel -> reels3/stars/audio/mix.wav
Music feel: light playful groove; doorbell, woozy fizz for the stars, sensor blips, heartbeat thumps speeding up, a whoosh as blood rushes back,
footsteps and a happy ka-ching for the pizza.
python3 reels3/stars/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/stars/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.05, 0.2] for c in B[1:]]
foley += [[B[0] + 0.0, 'ding', 0.05], [B[0] + 0.45, 'ding', 0.04], [B[0] + 1.2, 'whoosh', 0.04, 1.4], [B[0] + 1.5, 'fizz', 0.02, 2.0]]
foley += [[B[1] + 0.2, 'whoosh', 0.05, 1.2], [B[1] + DU[1] * 0.5, 'thud', 0.04]]
foley += [[B[2] + 0.1, 'fizz', 0.025, DU[2]], [B[2] + 0.5, 'flat', 0.015, 1.5]]
foley += [[B[3] + 0.2 + i * 0.6, 'beep', 0.025] for i in range(3)]
foley += [[B[4] + i * 0.4, 'thump', 0.06] for i in range(int(DU[4] / 0.4))] + [[B[4] + 0.8, 'stretch', 0.03, 1.0]]
foley += [[B[5] + 0.1, 'whoosh', 0.07, 1.0]] + [[B[5] + i * 0.5, 'thump', 0.04] for i in range(int(DU[5] / 0.5))]
foley += [[B[6] + 0.2 + i * 0.5, 'stamp', 0.03] for i in range(3)] + [[B[6] + DU[6] * 0.45, 'kaching', 0.03]]
G = [[0.0, B[1], 100, 0.02, 262, 'major', 2], [B[1], B[5], 96, 0.02, 220, 'minor', 2], [B[5], END, 104, 0.028, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[3] + 0.1, B[5] + 0.3, 0.03]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/stars/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
