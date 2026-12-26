"""Score + sound design for the okene (Harrison Okene, 3 days in an air bubble) reel -> reels3/okene/audio/mix.wav
Music feel: tense low minor pulse; underwater fizz/bubbles, water flushing in, slow drips in the dark, sonar pings when the light comes,
a thud on the grab, warm major settle at the end.
python3 reels3/okene/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/okene/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.05, 0.2] for c in B[1:]]
foley += [[B[0] + 0.2 + i * 0.7, 'fizz', 0.03, 0.5] for i in range(4)] + [[B[0] + DU[0] * 0.55, 'thud', 0.07], [B[0] + DU[0] * 0.55, 'squelch', 0.05]]
foley += [[B[1] + 0.4, 'flush', 0.06, 1.6], [B[1] + DU[1] * 0.4, 'thud', 0.06], [B[1] + DU[1] * 0.8, 'gulp', 0.05]]
foley += [[B[2] + 0.1, 'flush', 0.07, DU[2] * 0.85], [B[2] + 0.6, 'gulp', 0.04], [B[2] + 1.6, 'plop', 0.04]]
foley += [[B[3] + 0.3, 'fizz', 0.03, 1.2], [B[3] + DU[3] * 0.6, 'plop', 0.03]]
foley += [[B[4] + i * 1.1, 'plop', 0.02] for i in range(int(DU[4] / 1.1))]
foley += [[B[5] + 0.2, 'fizz', 0.035, 1.0], [B[5] + DU[5] * 0.6, 'squelch', 0.05], [B[5] + DU[5] * 0.62, 'gulp', 0.05]]
foley += [[B[6] + DU[6] * 0.45, 'thud', 0.07], [B[6] + 0.3, 'fizz', 0.03, 0.8]]
foley += [[B[7] + 0.5, 'plop', 0.03], [B[7] + 1.3, 'gulp', 0.02]]
G = [[0.0, B[5], 84, 0.02, 196, 'minor', 2], [B[5], B[7], 92, 0.022, 220, 'minor', 2], [B[7], END, 84, 0.026, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[1] + DU[1] * 0.55, 0.05], [B[4] + 0.5, 0.06]], 'riser': [[B[5] + 0.1, B[6], 0.04]], 'silence': [], 'sonar': [[B[5] + 0.3, 0.025], [B[5] + 1.6, 0.02]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/okene/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
