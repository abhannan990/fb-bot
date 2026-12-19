"""Score + sound design for the gage-window reel -> reels3/gage/audio/mix.wav
Music feel: tense minor groove at 108 bpm (railroad, 1848), half-time at the talking/friends part; blast = sizzle, silence, boom + braam.
python3 reels3/gage/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/gage/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'scrape', 0.12, 1.2], [B[0] + 0.1, 'hiss', 0.05, 1.5]]
foley += [[B[1] + 0.3 + i * 0.29, 'clank', 0.1, 0.25] for i in range(int((DU[1] - 0.4) / 0.29))]
foley += [[B[2] + 0.05, 'sizzle', 0.2, 0.65], [B[2] + 0.7, 'boom', 0.5], [B[2] + 0.72, 'ncrack', 0.35], [B[2] + 1.5, 'whoosh', 0.25, 0.3], [B[2] + 1.6, 'scrape', 0.15, 0.6]]
foley += [[B[3] + DU[3] * 0.2, 'ncrack', 0.3], [B[3] + DU[3] * 0.22, 'stamp', 0.3]]
foley += [[B[4] + 0.2, 'rustle', 0.06, 0.8]]
foley += [[B[5] + 0.1, 'slam', 0.18]]
foley += [[B[6] + DU[6] * 0.3, 'zap', 0.15, 0.6], [B[6] + DU[6] * 0.32, 'ding', 0.15]]
foley += [[B[7] + 0.1, 'tick', 0.06]] + [[B[7] + DU[7] * 0.62 - 0.1, 'whoosh', 0.2, 0.25], [B[7] + DU[7] * 0.64, 'scrape', 0.1, 0.6]]
G = [[0.0, B[4], 108, 0.03, 233, 'minor', 2], [B[4], B[6], 100, 0.026, 208, 'minor', 2], [B[6], END, 108, 0.03, 233, 'minor', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.05], [END, 0.05]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.7, 0.3], [B[3] + DU[3] * 0.2, 0.2]], 'riser': [[B[2] - 0.2, B[2] + 0.7, 0.07]], 'silence': [[B[2] + 0.55, B[2] + 0.69]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/gage/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
