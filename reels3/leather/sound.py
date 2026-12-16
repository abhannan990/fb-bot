"""Music + sound for the AH FOOTBALL "old leather ball in the rain" reel -> reels3/leather/audio/mix.wav
python3 reels3/leather/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/leather/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
F = lambda i, f: B[i] + DU[i] * f                       # time at fraction f of beat i (in-shot cuts in src/shots.js use the same fractions)
incuts = [min(B[0] + 0.9, F(0, 0.5))] + [F(1, 0.5), F(2, 0.5), F(3, 0.45), F(4, 0.5), F(6, 0.5)]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.11, 'whoosh', 0.18, 0.28] for c in cuts]
foley += [[0.0, 'rain', 0.22, B[1]], [B[6], 'rain', 0.22, END - B[6]]]                                   # rain on the old pitch
foley += [[0.2, 'thud', 0.5], [0.21, 'splash' if False else 'plop', 0.35], [0.5, 'squelch', 0.15]]        # FRAME 1: wet ball hits the forehead
foley += [[B[2] + 0.1 + i * 0.22, 'plop', 0.07] for i in range(int(DU[2] / 0.22))]                        # drops on the leather
foley += [[B[3] + 0.2, 'pour', 0.15, DU[3] * 0.4], [F(3, 0.45) + 0.5, 'clank', 0.3], [F(3, 0.45) + 0.55, 'thud', 0.25]]   # pores fill, scale drops
foley += [[B[4] + 0.2 + i * 0.3, 'plop', 0.06] for i in range(int(DU[4] / 0.3))]
foley += [[B[5] + 0.15, 'ding', 0.25]]
foley += [[B[6] + 0.3, 'whoosh', 0.2, 0.6]]
G = [  # 1950s: slow minor shuffle in the rain, bright major for the modern ball
    [0.0, B[4], 96, 0.034, 220, 'minor', 1],
    [B[4], B[6], 112, 0.036, 262, 'major', 2],
    [B[6], END, 96, 0.034, 220, 'minor', 1],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.15], [END, 0.15]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 0.12,
       'pluck': [], 'groove': G, 'pressure': [], 'foley': foley, 'score': [[0, 0], [END, 0]], 'heart': [],
       'braams': [], 'riser': [[B[4] - 0.6, B[4], 0.08]],
       'silence': [], 'hit': END, 'hit_amp': 0.0}
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/leather/voice.flac'), dry], cwd=REPO, check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(A, 'mix.wav')], check=True)
