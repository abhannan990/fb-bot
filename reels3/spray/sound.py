"""Music + sound for the AH FOOTBALL "vanishing spray" reel -> reels3/spray/audio/mix.wav
python3 reels3/spray/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/spray/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
F = lambda i, f: B[i] + DU[i] * f                       # time at fraction f of beat i (in-shot cuts in src/shots.js use the same fractions)
incuts = [min(B[0] + 1.0, F(0, 0.5))] + [F(i, 0.5) for i in range(1, 7)]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.11, 'whoosh', 0.18, 0.28] for c in cuts]
foley += [[0.05 + i * 0.13, 'pop', 0.05 + 0.03 * (i % 3)] for i in range(int(DU[0] / 0.13))]                 # frame 1: bubbles popping
foley += [[B[1] + 0.2 + i * 0.45, 'scrape', 0.08] for i in range(int(DU[1] / 0.45))]                         # boots creeping on grass
foley += [[B[2] + 0.1, 'hiss', 0.3, DU[2] - 0.2]]                                                           # the spray
foley += [[B[3] + 0.2 + i * 0.5, 'plop', 0.08] for i in range(int(DU[3] / 0.5))]                             # gas bubbles in the can
foley += [[B[4] + 0.05, 'hiss', 0.22, DU[4] * 0.8], [B[4] + 0.3, 'fizz', 0.18, DU[4] * 0.7]]
foley += [[B[5] + 0.1 + i * 0.16, 'pop', 0.12 + 0.05 * (i % 2)] for i in range(int(DU[5] / 0.16))]
foley += [[B[6] + 0.1 + i * 0.3, 'pop', 0.05] for i in range(int(DU[6] / 0.3))]
G = [  # golden-hour, light and bouncy: F major throughout, a lift on the science part
    [0.0, B[3], 108, 0.036, 175, 'major', 2],
    [B[3], B[6], 116, 0.036, 175, 'major', 2],
    [B[6], END, 108, 0.036, 175, 'major', 2],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.15], [END, 0.15]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 0.12,
       'pluck': [], 'groove': G, 'pressure': [], 'foley': foley, 'score': [[0, 0], [END, 0]], 'heart': [],
       'braams': [], 'riser': [[B[3] - 0.6, B[3], 0.08]],
       'silence': [], 'hit': END, 'hit_amp': 0.0}
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/spray/voice.flac'), dry], cwd=REPO, check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(A, 'mix.wav')], check=True)
