"""Score + sound design for the brain-freeze reel -> reels3/freeze/audio/mix.wav
Music feel: bright playful major groove at 118 bpm (sunny park), drops to a tense minor pulse for the artery/pain part, back to major for the fix.
python3 reels3/freeze/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/freeze/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'hiss', 0.08, 1.2], [B[0] + 0.3, 'thump', 0.25], [B[0] + 0.9, 'thump', 0.25], [B[0] + 1.5, 'thump', 0.25]]
foley += [[B[1] + DU[1] * 0.45, 'chomp', 0.35], [B[1] + DU[1] * 0.5, 'hiss', 0.12, 0.8], [B[1] + DU[1] * 0.55, 'crack', 0.15]]
foley += [[B[2] + 0.1, 'zap', 0.12, 0.8]]
foley += [[B[3] + 0.1 + i * 0.5, 'thump', 0.35] for i in range(int(DU[3] / 0.5))] + [[B[3] + 0.15, 'stretch', 0.15, 0.9]]
foley += [[B[4] + 0.05, 'stamp', 0.3], [B[4] + DU[4] * 0.55, 'thump', 0.4]]
foley += [[B[5] + 0.2, 'click', 0.12], [B[5] + DU[5] * 0.55, 'beep', 0.12], [B[5] + DU[5] * 0.75, 'beep', 0.12]]
foley += [[B[6] + 0.2, 'ding', 0.18], [B[6] + DU[6] * 0.68, 'pop', 0.15]]
foley += [[B[7] + 0.1, 'whoosh', 0.2, 0.4], [B[7] + DU[7] * 0.8, 'chomp', 0.25]]
G = [[0.0, B[2], 118, 0.03, 262, 'major', 2], [B[2], B[6], 112, 0.028, 220, 'minor', 2], [B[6], END, 118, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[4] + 0.05, 0.25]], 'riser': [[B[3], B[4], 0.06]], 'silence': [[B[4] - 0.12, B[4] - 0.02]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/freeze/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
