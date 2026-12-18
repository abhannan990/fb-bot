"""Score + sound design for the stomach-window reel -> reels3/stomach/audio/mix.wav
Music feel: minor-key groove at 96 bpm (old story, curious), slower at the grave; musket = crack + boom + braam.
python3 reels3/stomach/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/stomach/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'fizz', 0.12, 1.4], [B[0] + 1.45, 'whoosh', 0.2, 0.25], [B[0] + 1.7, 'ncrack', 0.5], [B[0] + 1.7, 'boom', 0.45], [B[0] + 1.75, 'thump', 0.3]]
foley += [[B[1] + 0.1, 'rustle', 0.1, 0.4], [B[1] + DU[1] * 0.5, 'zap', 0.15, 0.4]]
foley += [[B[2] + 0.2, 'rustle', 0.1, 0.5], [B[2] + DU[2] * 0.45, 'ding', 0.15]]
foley += [[B[3] + DU[3] * 0.45, 'plop', 0.4], [B[3] + DU[3] * 0.55, 'fizz', 0.2, DU[3] * 0.4]]
foley += [[B[4] + i * 0.35, 'tick', 0.15] for i in range(int(DU[4] * 0.55 / 0.35))] + [[B[4] + 0.1, 'fizz', 0.2, DU[4] * 0.5], [B[4] + DU[4] * 0.55, 'squelch', 0.3]]
foley += [[B[5] + 0.1, 'fizz', 0.22, DU[5] - 0.2]] + [[B[5] + 0.3 + i * 0.25, 'click', 0.08] for i in range(int((DU[5] * 0.8 - 0.3) / 0.25))] + [[B[5] + DU[5] * 0.45, 'ding', 0.2], [B[5] + DU[5] * 0.62, 'stamp', 0.3]]
foley += [[B[6] + 0.05, 'rustle', 0.06, 1.0]]
foley += [[B[7] + DU[7] * 0.55 - 0.1, 'whoosh', 0.2, 0.25], [B[7] + DU[7] * 0.57, 'fizz', 0.12, 0.8]]
G = [[0.0, B[6], 96, 0.03, 220, 'minor', 2], [B[6], END, 84, 0.026, 196, 'minor', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[0] + 1.7, 0.3], [B[6], 0.2]], 'riser': [[B[5] + 1.6, B[6], 0.06]], 'silence': [[B[0] + 1.5, B[0] + 1.68]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/stomach/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
