"""Music + sound for the AH FOOTBALL "ball goes flat in the cold" reel -> reels3/cold/audio/mix.wav
python3 reels3/cold/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/cold/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
F = lambda i, f: B[i] + DU[i] * f                       # time at fraction f of beat i (in-shot cuts in src/shots.js use the same fractions)
incuts = [F(0, 0.62), F(2, 0.5), F(3, 0.45), F(4, 0.42), F(5, 0.5), F(6, 0.6), F(7, 0.55)]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.11, 'whoosh', 0.2, 0.28] for c in cuts]
foley += [[0.05, 'hiss', 0.05, 1.6]]                                                   # cold wind
foley += [[1.58, 'kick', 0.5], [1.6, 'thud', 0.35]]                                    # the dull cold kick (contact ~1.6 s in, on 'kick')
foley += [[1.8 + i * 0.32, 'rustle', 0.1 - i * 0.025, 0.25] for i in range(3)]   # ball rolls through frosty grass, dies
foley += [[B[1] + 0.3 + i * 0.6, 'stretch', 0.12, 0.3] for i in range(3)]             # squeezing the ball
foley += [[B[2] + 0.1 + i * 0.07, 'pop', 0.05 + 0.04 * (i % 3)] for i in range(int(DU[2] / 0.07))]   # molecules zipping
foley += [[B[3] + 0.1 + i * 0.11, 'tick', 0.12 + 0.05 * (i % 2)] for i in range(int(DU[3] / 0.11))]  # wall hits
foley += [[F(4, 0.42) + 0.1, 'whoomp', 0.15, 0.6]] + [[F(4, 0.42) + 0.3 + i * 0.3, 'tick', 0.06] for i in range(4)]   # freeze, slow hits
foley += [[B[4] + 0.1, 'rustle', 0.15, 0.5]]                                            # rubbing hands
foley += [[F(5, 0.5) + 0.32, 'thud', 0.35], [F(5, 0.5) + 0.7, 'thud', 0.12]]            # dead bounce
foley += [[B[6] + 0.1, 'click', 0.3], [B[6] + 0.5, 'tick', 0.15], [B[6] + 0.9, 'tick', 0.15], [B[6] + 1.3, 'tick', 0.15]]   # gauge
foley += [[F(6, 0.6), 'crack', 0.12]]                                                   # frost
foley += [[B[7] + 0.1, 'hiss', 0.08, 1.0], [F(7, 0.55) + 0.05, 'whoosh', 0.25, 0.5]]   # radiator, warm-up
foley += [[F(7, 0.55) + 0.3 + i * 0.06, 'pop', 0.08] for i in range(int(DU[7] * 0.45 / 0.06))]
foley += [[B[8] + 0.95, 'kick', 0.45], [B[8] + 1.35, 'pop', 0.3], [END - 0.6, 'ding', 0.3]]  # bounce is back
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 92, 0.03, 247, 'minor', 1],          # frosty, a bit puzzled
    [B[2], B[4], 108, 0.036, 247, 'minor', 2],       # inside the ball: busy
    [B[4], B[7], 80, 0.028, 220, 'minor', 1],        # cold: slows down
    [B[7], END, 116, 0.04, 294, 'major', 2],         # warm again, bounce
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.3], [B[2], 0.12], [B[4], 0.3], [B[7], 0.12], [END, 0.2]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
       'pluck': [], 'groove': G, 'pressure': [], 'foley': foley, 'score': [[0, 0], [END, 0]], 'heart': [],
       'braams': [[B[4] + 0.02, 0.12]], 'riser': [[B[7] - 0.6, B[7] + 0.1, 0.1], [B[8] - 0.5, B[8], 0.1]],
       'silence': [], 'hit': B[8], 'hit_amp': 0.08}
cfg = dict(shots); cfg['sfx'] = sfx
A = os.path.join(ROOT, 'audio'); os.makedirs(A, exist_ok=True)
cp = os.path.join(A, 'sound.json'); json.dump(cfg, open(cp, 'w'))
dry = os.path.join(A, 'music_voice.wav')
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/cold/voice.flac'), dry], cwd=REPO, check=True)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', dry, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11', '-ar', '48000', os.path.join(A, 'mix.wav')], check=True)
