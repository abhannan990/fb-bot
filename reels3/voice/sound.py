"""Score + sound design for the recorded-voice reel -> reels3/voice/audio/mix.wav
Music feel: light bouncy major pop at 100 bpm; air hiss for the air path, bony thumps for the skull path.
python3 reels3/voice/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/voice/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.26] for c in B[1:]]
foley += [[B[0] + 0.1, 'hiss', 0.08, DU[0] - 0.3]] + [[B[0] + 0.2 + i * 0.45, 'thump', 0.12] for i in range(int(DU[0] / 0.45))]
foley += [[B[1] + 0.3, 'ding', 0.15]]
foley += [[B[2] + 0.1, 'hiss', 0.12, DU[2] - 0.2]]
foley += [[B[3] + 0.1 + i * 0.4, 'thump', 0.25] for i in range(int(DU[3] / 0.4))]
foley += [[B[4] + 0.1, 'whoomp', 0.2]] + [[B[4] + 0.3 + i * 0.5, 'thump', 0.15] for i in range(int(DU[4] / 0.5))]
foley += [[B[5] + 0.1, 'beep', 0.15], [B[5] + 0.2, 'hiss', 0.06, DU[5] - 0.3]]
foley += [[B[6] + 0.1, 'squelch', 0.1], [B[6] + DU[6] * 0.5, 'ding', 0.18]]
foley += [[B[7] + 0.2, 'hiss', 0.06, 1.0]]
G = [[0.0, B[6] + DU[6] * 0.5, 100, 0.03, 247, 'major', 2], [B[6] + DU[6] * 0.5, END, 100, 0.032, 294, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[5], B[6] - 0.05, 0.05]], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/voice/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
