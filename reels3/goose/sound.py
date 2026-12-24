"""Score + sound design for the goose (what goosebumps are) reel -> reels3/goose/audio/mix.wav
Music feel: soft curious 92 bpm minor, then a warm major lift for the song at the end. Small pops as the bumps rise, a stretch as the
tiny muscle pulls, a zap on the nerve signal, cold wind (whoosh/hiss) as he shivers, a cat hiss + meow as the shadow puffs up.
python3 reels3/goose/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/goose/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.08, 0.22] for c in B[1:]]
foley += [[B[0] + 0.05 + i * 0.07, 'pop', 0.04] for i in range(9)]
foley += [[B[1] + DU[1] * 0.35, 'ding', 0.05]]
foley += [[B[2] + 0.05, 'whoosh', 0.1, DU[2] * 0.5], [B[2] + 0.1, 'hiss', 0.04, DU[2] * 0.45], [B[2] + DU[2] * 0.5 + 0.1, 'zap', 0.07]]
foley += [[B[3] + 0.25, 'stretch', 0.1], [B[3] + 1.2, 'pop', 0.06]]
foley += [[B[4] + 0.1 + i * 0.1, 'pop', 0.04] for i in range(12)]
foley += [[B[5] + 0.6, 'fizz', 0.04, 0.8], [B[5] + DU[5] * 0.45 + 0.4, 'hiss', 0.09, 0.9], [B[5] + DU[5] * 0.45 + 1.3, 'meow', 0.07]]
foley += [[B[6] + 0.3, 'rustle', 0.04, 0.6]]
foley += [[B[7] + DU[7] * 0.42 + i * 0.09, 'pop', 0.035] for i in range(8)]
G = [[0.0, B[5], 92, 0.026, 220, 'minor', 2], [B[5], B[7], 92, 0.026, 196, 'minor', 2], [B[7], END, 92, 0.034, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[3] - 0.9, B[3] + 0.25, 0.035]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/goose/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
