"""Music + sound for the AH FOOTBALL "cramp" reel -> reels3/cramp/audio/mix.wav
python3 reels3/cramp/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/cramp/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
F = lambda i, f: B[i] + DU[i] * f                       # time at fraction f of beat i (in-shot cuts in src/shots.js use the same fractions)
incuts = [min(B[0] + 0.95, F(0, 0.5)), F(2, 0.5), F(3, 0.45), F(4, 0.5), F(5, 0.5), F(6, 0.55), F(7, 0.5)]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.11, 'whoosh', 0.2, 0.28] for c in cuts]
foley += [[0.05, 'crack', 0.2], [0.35, 'thud', 0.35], [0.12, 'whistle', 0.05]]   # frame 1: calf locks, he hits the grass
foley += [[B[7] + 0.05 + i * 0.27, 'thud', 0.12] for i in range(int(DU[7] / 0.27))]          # loop sprint footsteps
foley += [[B[1] + 0.05, 'braams' if False else 'whoomp', 0.25, 0.8]]
foley += [[B[2] + 0.3 + i * 0.6, 'zap', 0.08, 0.2] for i in range(int(DU[2] / 0.6))]      # nerve pulses
foley += [[F(3, 0.45) + i * 0.23, 'zap', 0.07 + 0.05 * (i % 2), 0.15] for i in range(int(DU[3] * 0.55 / 0.23))]
foley += [[B[4] + 0.1 + i * 0.12, 'zap', 0.1, 0.12] for i in range(int(DU[4] / 0.12))] + [[B[4] + 0.2, 'stretch', 0.2, 1.2]]
foley += [[B[5] + 0.2 + i * 0.35, 'plop', 0.12] for i in range(int(DU[5] / 0.35))]          # water drops leaving
foley += [[B[6] + 0.3, 'stretch', 0.25, 1.0], [F(6, 0.55) + 0.2, 'whoosh', 0.3, 0.8], [F(6, 0.55) + 0.5, 'ding', 0.18]]
foley += []
G = [  # [t0, t1, bpm, amp, root, mode, energy]  night match: tense -> relief
    [0.0, B[2], 126, 0.038, 196, 'minor', 2],
    [B[2], B[6], 100, 0.032, 196, 'minor', 1],
    [B[6], B[7], 112, 0.038, 262, 'major', 2],
    [B[7], END, 126, 0.038, 196, 'minor', 2],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.15], [END, 0.15]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 0.12,
       'pluck': [], 'groove': G, 'pressure': [], 'foley': foley, 'score': [[0, 0], [END, 0]], 'heart': [],
       'braams': [[B[1] + 0.02, 0.14]], 'riser': [[B[1] - 0.6, B[1], 0.1], [B[6] - 0.5, B[6], 0.1]],
       'silence': [], 'hit': END, 'hit_amp': 0.0}
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/cramp/voice.flac'), dry], cwd=REPO, check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(A, 'mix.wav')], check=True)
