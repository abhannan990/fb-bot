"""Score + sound design for the charge-overnight reel -> reels3/charge/audio/mix.wav
Music feel differs from the night reel: a groove (tense minor on the thermal shots, light major on the facts, warm major in the morning).
python3 reels3/charge/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/charge/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.2, 0.26] for c in B[1:]]                                     # swipe on every cut
foley += [[0.02, 'beep', 0.1], [0.05, 'hiss', 0.04, B[2]]]                                    # thermal cam on, sensor hiss
foley += [[B[1] + 0.3, 'sizzle', 0.05, 1.2]]
foley += [[B[2] + 0.35, 'click', 0.3], [B[2] + 0.45, 'beep', 0.08]]                          # plug in, charge chime
foley += [[B[3] + 0.9, 'ding', 0.2]]                                                          # 100%
foley += [[B[4] + 0.5 + i * 0.32, 'tick', 0.18] for i in range(6)]                           # capacity ticking down
foley += [[B[5] + 0.3, 'beep', 0.09]]                                                         # on hold
foley += [[B[6] + 0.1 + i * 0.12, 'tick', 0.1] for i in range(int(DU[6] / 0.12) - 1)]        # time-lapse clock
foley += [[B[7] - 0.05 + 0.25 * i, 'beep', 0.12] for i in range(3)]                          # warning beeps
foley += [[B[7] + 0.4, 'sizzle', 0.07, DU[7] + DU[8] - 0.5]]                                  # heat
foley += [[B[9] + 0.3, 'click', 0.25]]                                                        # highlight
foley += [[B[10] + 0.2, 'ding', 0.12], [B[11] + 0.3, 'rustle', 0.25, 1.0]]                   # morning, stretch
foley += [[END - 0.55, 'beep', 0.1]]                                                          # back to the thermal cam (loop)
G = [  # groove: [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 96, 0.03, 110, 'minor', 1],
    [B[2], B[7], 104, 0.032, 130.8, 'major', 2],
    [B[7], B[10], 96, 0.036, 110, 'minor', 2],
    [B[10], END - 0.55, 100, 0.03, 146.8, 'major', 1],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.12], [END, 0.12]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02,
       'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]],
       'braams': [[B[7], 0.16]], 'riser': [[B[7] - 1.2, B[7], 0.1]], 'silence': [[B[7] - 0.15, B[7] - 0.02]],
       'hit': B[7], 'hit_amp': 0.12}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/charge/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
