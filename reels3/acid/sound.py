"""Score + sound design for the acid (why your stomach doesn't digest itself) reel -> reels3/acid/audio/mix.wav
Music feel: curious bouncy minor 96 bpm while the acid attacks, fizz/sizzle for the nail and the burns, soft pops as the mucus stops the drops,
warm major lift when the lining regrows, a hit on the ulcer, and a soft fade over the last held beaker shot.
python3 reels3/acid/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/acid/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.10, 0.22] for c in B[1:]]
foley += [[B[0] + 0.38, 'plop', 0.12], [B[0] + 0.42, 'fizz', 0.12, DU[0] - 0.5]]
foley += [[B[1] + 0.3, 'squelch', 0.08]]
foley += [[B[2] + 0.3, 'pour', 0.08, 1.6], [B[2] + 0.4, 'rustle', 0.05]]
foley += [[B[3] + 0.4 + i * 0.5, 'pop', 0.05] for i in range(5)]
foley += [[B[4] + 0.5, 'sizzle', 0.10, 1.6]]
foley += [[B[5] + 0.4, 'stretch', 0.07], [B[5] + 1.4, 'ding', 0.07]]
foley += [[B[6] + 0.2, 'rip', 0.10], [B[6] + 0.8, 'sizzle', 0.10, 2.0], [B[6] + 0.8, 'thud', 0.12]]
foley += [[B[7] + 0.1, 'fizz', 0.05, 1.5]]
G = [[0.0, B[5], 96, 0.026, 220, 'minor', 2], [B[5], B[6], 96, 0.028, 262, 'major', 2], [B[6], B[7], 96, 0.022, 196, 'minor', 2], [B[7], END, 96, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[6] + 0.8, 0.10]], 'riser': [[B[5] - 1.0, B[5] - 0.05, 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/acid/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
