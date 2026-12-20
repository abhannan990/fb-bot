"""Score + sound design for the memory (Henry Molaison) reel -> reels3/memory/audio/mix.wav
Music feel: soft mysterious minor at 84 bpm (sparkle dings for memories, fizz when they vanish), lifts to warm major at "his hands remembered".
python3 reels3/memory/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/memory/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05 + i * 0.3, 'ding', 0.08] for i in range(4)] + [[B[0] + 1.2 + i * 0.3, 'fizz', 0.1, 0.25] for i in range(4)]
foley += [[B[1] + 0.1, 'beep', 0.12], [B[1] + DU[1] * 0.3, 'squelch', 0.12], [B[1] + DU[1] * 0.55, 'whoomp', 0.25]]
foley += [[B[2] + 0.1, 'ding', 0.15]] + [[B[2] + DU[2] * 0.45 + i * 0.3, 'fizz', 0.12, 0.25] for i in range(4)]
foley += [[B[3] + 0.2 + i * 0.12, 'tick', 0.06] for i in range(int(DU[3] * 0.55 / 0.12))] + [[B[3] + DU[3] * 0.55, 'ding', 0.15]]
foley += [[B[4] + 0.2, 'hiss', 0.05, DU[4] - 0.3]]
foley += [[B[5] + 0.1, 'tick', 0.1], [B[5] + DU[5] * 0.25, 'tick', 0.1], [B[5] + DU[5] * 0.5, 'thump', 0.15]]
foley += [[B[6] + DU[6] * 0.45, 'kaching', 0.1], [B[6] + DU[6] * 0.45, 'zap', 0.1, 0.4]]
foley += [[B[7] + 0.3, 'ding', 0.08]]
G = [[0.0, B[6] + DU[6] * 0.45, 84, 0.028, 220, 'minor', 1], [B[6] + DU[6] * 0.45, END, 96, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[1] + DU[1] * 0.55, 0.2]], 'riser': [[B[0] + 0.2, B[1] - 0.05, 0.05]], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/memory/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
