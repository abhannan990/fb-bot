"""Score + sound design for the airplane-eater reel -> reels3/plane/audio/mix.wav
Music feel: quirky major groove at 124 bpm (French cafe), minor for the X-ray belly part, major again for the list + plaque.
python3 reels3/plane/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/plane/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'motor', 0.08, 2.3], [B[0] + 0.2, 'ding', 0.12]]
foley += [[B[1] + 0.05, 'motor', 0.12, 1.0], [B[1] + 1.0, 'crack', 0.3], [B[1] + 1.05, 'clank', 0.25, 0.4], [B[1] + 1.3, 'rip', 0.2, 0.6], [B[1] + 1.8, 'clank', 0.2, 0.3]]
foley += [[B[2] + 0.2 + i * 0.35, 'chomp', 0.22] for i in range(int((DU[2] - 0.3) / 0.35))]
foley += [[B[3] + 0.4, 'stretch', 0.15, 0.8], [B[3] + 0.5, 'ding', 0.12]]
foley += [[B[4] + 0.1 + i * 0.4, 'clank', 0.1, 0.2] for i in range(int(DU[4] / 0.4))]
foley += [[B[5] + 0.1 + i * 0.07, 'tick', 0.06] for i in range(18)] + [[B[5] + DU[5] * 0.36, 'thump', 0.25], [B[5] + DU[5] * 0.66, 'slam', 0.3]]
foley += [[B[6] + 0.1, 'kaching', 0.15], [B[6] + DU[6] * 0.5, 'chomp', 0.35], [B[6] + DU[6] * 0.5 + 0.3, 'crack', 0.2]]
foley += [[B[7] + 0.1, 'motor', 0.08, 1.8]]
G = [[0.0, B[3], 124, 0.03, 262, 'major', 2], [B[3], B[5], 116, 0.028, 220, 'minor', 2], [B[5], END, 124, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[1] + 1.0, 0.2]], 'riser': [[B[1] + 0.3, B[1] + 1.0, 0.06]], 'silence': [[B[6] + DU[6] * 0.5 - 0.12, B[6] + DU[6] * 0.5 - 0.02]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/plane/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
