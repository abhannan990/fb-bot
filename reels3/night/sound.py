"""Suspense score + sound design for the night reel -> reels3/night/audio/mix.wav
python3 reels3/night/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/night/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
cuts = B[1:]
foley = [[c - 0.1, 'whoosh', 0.22, 0.28] for c in cuts]                                   # a swipe on every cut
foley += [[0.25 + i * 0.13 + (0.05 if i % 3 == 0 else 0), 'click', 0.07] for i in range(17)]  # typing to Claude
foley += [[2.9, 'ding', 0.12]]                                                              # Claude answers
foley += [[B[1] + 0.25, 'beep', 0.06], [B[1] + 0.3, 'hiss', 0.03, 1.2]]                      # screen wakes, room tone
for f in (B[2] + 0.5, B[10] + 0.7, B[16] + 0.35):                                            # shutter + flash pop
    foley += [[f - 0.02, 'click', 0.35], [f, 'zap', 0.12, 0.25], [f + 0.05, 'whoomp', 0.18, 0.5]]
foley += [[B[3] + 0.1, 'rustle', 0.2, 0.7], [B[4] + 0.2, 'rustle', 0.08, 0.3]]               # sits up, scrolls
foley += [[B[6] + 0.3, 'rustle', 0.18, 0.5]]                                                 # turns to the corner
foley += [[B[8] + 0.3, 'scrape', 0.08, 0.6]]                                                 # chair creak
foley += [[B[9] + 0.3, 'tape', 0.35, 0.5], [B[9] + 1.1, 'tape', 0.25, 0.3]]                  # tape over the camera
foley += [[B[11] + 0.25, 'ding', 0.3]]                                                       # new photo notification
foley += [[B[13] + 0.3, 'beep', 0.12], [B[14] + 0.6, 'click', 0.3]]                          # REC, press play
foley += [[B[17] + 0.4 + i * 0.25, 'scrape', 0.05 + i * 0.02, 0.2] for i in range(3)]        # the chair turned...
foley += [[B[19] + 0.3, 'ding', 0.18], [B[21] + 0.2, 'tick', 0.25], [B[21] + 1.0, 'tick', 0.25]]
foley += [[B[23] + 1.2, 'click', 0.2], [B[23] + 2.0, 'ding', 0.25]]                          # lamp dies, phone lights up 3:07
P = [  # pressure: [t0, t1, bpm, amp, root, energy]
    [0.0, B[1], 70, 0.018, 98, 0],          # Claude intro, quiet hum
    [B[1], B[6], 70, 0.03, 98, 1],          # the photos
    [B[6], B[9], 76, 0.034, 92.5, 1],       # the corner / chair
    [B[9], B[13], 84, 0.04, 98, 2],         # tape... it still happens
    [B[13], B[16], 70, 0.03, 87.3, 1],      # laptop
    [B[16], B[18], 90, 0.044, 98, 2],       # playback flash, chair facing bed
    [B[18], B[22], 96, 0.046, 103.8, 2],    # the odd photo
    [B[22] + 0.6, END, 80, 0.04, 98, 2],    # empty bed -> end
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.25], [END, 0.25]], 'crackle': [[0, 0], [1, 0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
       'pluck': [], 'groove': [], 'pressure': P, 'foley': foley,
       'score': [[0, 0.0], [B[1], 0.03], [B[9], 0.05], [B[22], 0.08], [END, 0.06]],
       'heart': [[B[18], B[22], 92], [B[22] + 0.6, END - 0.5, 110]],
       'braams': [[B[10] + 0.7, 0.16], [B[16] + 0.35, 0.18], [B[22] + 0.6, 0.24]],
       'riser': [[B[22] - 1.4, B[22], 0.12]],
       'silence': [[B[22] + 0.05, B[22] + 0.55]],
       'hit': B[22] + 0.6, 'hit_amp': 0.14}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/night/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
