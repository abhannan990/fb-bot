"""Score + sound design for the jessop (Violet Jessop: Olympic 1911, Titanic 1912, Britannic 1916) reel -> reels3/jessop/audio/mix.wav
Music feel: tense minor strings for the sinking night, a steady march as each ship sails, hits on the ram and the mine, a churning riser at
the propellers, a warm hopeful major for "Miss Unsinkable". Sea wash under everything.
python3 reels3/jessop/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/jessop/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.05, 0.2] for c in B[1:]]
foley += [[B[0] + 0.3, 'rain', 0.02, DU[0] - 0.4], [B[0] + 1.2, 'ncrack', 0.04]]
foley += [[B[1] + DU[1] * 0.55, 'boom', 0.12], [B[1] + DU[1] * 0.55 + 0.03, 'clank', 0.08], [B[1] + DU[1] * 0.6, 'pour', 0.05, 1.0]]
foley += [[B[2] + 0.4, 'whistle', 0.04]]
foley += [[B[3] + 0.2, 'scrape', 0.03, 1.5], [B[3] + DU[3] - 0.6, 'plop', 0.06]]
foley += [[B[4] + 0.5, 'boom', 0.16], [B[4] + 0.52, 'whoomp', 0.1], [B[4] + 0.7, 'pour', 0.06, 1.4]]
foley += [[B[5] + 0.1, 'motor', 0.04, DU[5] - 0.3], [B[5] + DU[5] * 0.62, 'plop', 0.1], [B[5] + DU[5] * 0.62 + 0.05, 'pour', 0.06, 0.8]]
foley += [[B[6] + 0.9, 'thud', 0.08]]
foley += [[B[7] + 0.6, 'whistle', 0.03]]
G = [[0.0, B[1], 76, 0.03, 220, 'minor', 2], [B[1], B[3], 96, 0.022, 262, 'major', 2], [B[3], B[4], 76, 0.028, 220, 'minor', 2], [B[4], B[7], 88, 0.024, 220, 'minor', 2], [B[7], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[1] + DU[1] * 0.55, 0.05], [B[4] + 0.5, 0.06]], 'riser': [[B[5] + 0.1, B[6], 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/jessop/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
