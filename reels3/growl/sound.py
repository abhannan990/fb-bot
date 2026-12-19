"""Score + sound design for the stomach-growl reel -> reels3/growl/audio/mix.wav
Music feel: bouncy major groove at 112 bpm with a low rumble bed; drum-like thumps for the echo line; quiet for "muffled".
python3 reels3/growl/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/growl/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'roar', 0.18, 1.2], [B[0] + 0.3, 'squelch', 0.2], [B[0] + 1.2, 'squelch', 0.15]]
foley += [[B[1] + 0.1 + i * 0.25, 'tick', 0.06] for i in range(int(DU[1] / 0.25))]
foley += [[B[2] + 0.3 + i * 0.52, 'squelch', 0.2] for i in range(int((DU[2] - 0.3) / 0.52))]
foley += [[B[3] + 0.1 + i * 0.3, 'fizz', 0.08, 0.25] for i in range(int(DU[3] / 0.3))] + [[B[3] + 0.4, 'gulp', 0.15]]
foley += [[B[4] + 0.1, 'thump', 0.4], [B[4] + 0.45, 'thump', 0.35], [B[4] + DU[4] * 0.5, 'roar', 0.15, 0.9]]
foley += [[B[5] + 0.15, 'ding', 0.15]]
foley += [[B[6] + 0.2, 'chomp', 0.2], [B[6] + 0.6, 'chomp', 0.2], [B[6] + DU[6] * 0.5, 'squelch', 0.06]]
foley += [[B[7] + 0.3, 'roar', 0.14, 1.0]]
G = [[0.0, B[6], 112, 0.03, 262, 'major', 2], [B[6], B[7], 112, 0.02, 262, 'major', 0], [B[7], END, 112, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/growl/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
