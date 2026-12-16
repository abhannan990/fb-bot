"""Music + sound for the AH FOOTBALL "pitch stripes" reel -> reels3/mow/audio/mix.wav
python3 reels3/mow/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/mow/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
F = lambda i, f: B[i] + DU[i] * f                       # time at fraction f of beat i (in-shot cuts in src/shots.js use the same fractions)
incuts = [F(i, 0.5) for i in range(6)]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.11, 'whoosh', 0.18, 0.28] for c in cuts]
foley += [[0.0, 'whoosh', 0.3, 1.2], [F(0, 0.5), 'whoosh', 0.25, 1.0]]                                   # drone sweep
foley += [[B[1] + 0.1 + i * 0.4, 'rustle', 0.08] for i in range(int(DU[1] / 0.4))]                           # grass
foley += [[B[2] + 0.05, 'motor', 0.22, DU[2] - 0.1]]                                                       # mower engine
foley += [[B[3] + 0.1, 'swish' if False else 'whoosh', 0.2, 0.6], [B[3] + 0.7, 'ding', 0.15]]
foley += [[B[4] + 0.15, 'whoosh', 0.22, 0.7], [B[4] + 0.9, 'thud', 0.12]]
foley += [[B[5] + 0.05, 'motor', 0.15, DU[5] - 0.1]]
foley += [[B[6] + 0.1, 'whoosh', 0.25, DU[6]]]
G = [  # bright summer day: upbeat major, a lift for the science, back to the opening groove for the loop
    [0.0, B[3], 120, 0.036, 196, 'major', 2],
    [B[3], B[5], 104, 0.034, 247, 'major', 1],
    [B[5], END, 120, 0.036, 196, 'major', 2],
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
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/mow/voice.flac'), dry], cwd=REPO, check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(A, 'mix.wav')], check=True)
