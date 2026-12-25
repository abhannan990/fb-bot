"""Score + sound design for the itch (why mosquito bites itch) reel -> reels3/itch/audio/mix.wav
Music feel: sneaky light minor plucks while the mosquito feeds, a busier pulse inside the skin as the alarm spreads, and a playful
major ending on the itchy bump. Foley: the mosquito whine (motor, high), a tiny pop as the needle goes in, slurp-like rustle while she
fills, squelchy pops as the guard cells burst, a soft hiss for the leak, tick pulses on the itch nerve, fast scratch rustles, whine as she flies off.
python3 reels3/itch/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/itch/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.06, 0.2] for c in B[1:]]
foley += [[B[0], 'motor', 0.02, 0.6], [B[0] + 0.1, 'pop', 0.04], [B[0] + 0.6, 'rustle', 0.02, DU[0] - 0.8]]
foley += [[B[1] + 0.3, 'rustle', 0.03, 1.2]]
foley += [[B[2] + 0.3 + i * 0.25, 'pop', 0.015] for i in range(int((DU[2] - 0.5) / 0.25))]
foley += [[B[3] + 0.3, 'beep', 0.03], [B[3] + 0.6, 'beep', 0.03]]
foley += [[B[4] + 0.3 + i * 0.12, 'squelch', 0.04] for i in range(5)]
foley += [[B[5] + 0.2, 'hiss', 0.02, 2.0]] + [[B[5] + DU[5] * 0.55 + i * 0.28, 'tick', 0.03] for i in range(int(DU[5] * 0.45 / 0.28))]
foley += [[B[6] + 0.05 + i * 0.35, 'scrape', 0.05, 0.25] for i in range(int(DU[6] / 0.35))]
foley += [[B[7] + 0.6, 'motor', 0.02, 1.6], [B[7] + 0.5, 'ding', 0.03]]
G = [[0.0, B[1], 100, 0.022, 220, 'minor', 2], [B[1], B[6], 108, 0.022, 220, 'minor', 2], [B[6], END, 96, 0.028, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.02], [END, 0.02]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[0] + 0.1, 0.05]], 'riser': [[B[4] + 0.05, B[4] + 0.3, 0.03]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/itch/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
