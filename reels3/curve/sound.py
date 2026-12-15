"""Music + sound for the AH FOOTBALL "why the ball curves" reel -> reels3/curve/audio/mix.wav
python3 reels3/curve/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/curve/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
F = lambda i, f: B[i] + DU[i] * f                       # time at fraction f of beat i (in-shot cuts in src/shots.js use the same fractions)
incuts = [0.92, F(0, 0.48), F(3, 0.5), F(5, 0.55), F(7, 0.56)]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.11, 'whoosh', 0.2, 0.28] for c in cuts]
foley += [[0.3, 'rustle', 0.12, 0.4], [0.55, 'rustle', 0.12, 0.3]]                    # run-up steps
foley += [[0.88, 'kick', 0.6], [0.9, 'thud', 0.3], [0.95, 'whoosh', 0.3, 0.9]]       # strike + ball whistles off
foley += [[2.2, 'swish' if False else 'whoosh', 0.25, 0.4], [2.22, 'thud', 0.3], [2.4, 'rustle', 0.25, 0.6]]   # into the net
foley += [[B[1] + 0.1, 'whoosh', 0.35, 1.6]]                                           # slow-mo spin
foley += [[B[2] + 0.45, 'kick', 0.5]]                                                  # slowed strike
foley += [[B[3] + 0.1, 'hiss', 0.12, DU[3] - 0.2], [B[4] + 0.1, 'hiss', 0.12, DU[4] - 0.2]]   # wind tunnel air
foley += [[F(4, 0.4), 'whoomp', 0.2, 0.5], [B[5] + 0.5, 'whoomp', 0.2, 0.5], [B[5] + 1.0, 'ding', 0.2]]
foley += [[F(5, 0.55) + 0.1, 'whoosh', 0.3, 0.8], [B[6] + 0.2, 'whoosh', 0.4, 1.0]]
foley += [[B[7] + 0.4 + i * 0.12, 'tick', 0.12] for i in range(8)] + [[F(7, 0.56) + 0.2, 'kick', 0.5], [F(7, 0.56) + 1.5, 'thud', 0.3]]
foley += [[END - 0.8, 'ding', 0.3]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]  sunny, bouncy
    [0.0, B[3], 118, 0.036, 330, 'major', 2],
    [B[3], B[6], 104, 0.032, 277, 'major', 1],       # the science part, lighter
    [B[6], END, 124, 0.04, 330, 'major', 2],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.15], [END, 0.15]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
       'pluck': [], 'groove': G, 'pressure': [], 'foley': foley, 'score': [[0, 0], [END, 0]], 'heart': [],
       'braams': [[B[6] + 0.02, 0.12]], 'riser': [[B[6] - 0.6, B[6], 0.1], [B[8] - 0.5, B[8], 0.1]],
       'silence': [], 'hit': B[8], 'hit_amp': 0.08}
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/curve/voice.flac'), dry], cwd=REPO, check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(A, 'mix.wav')], check=True)
