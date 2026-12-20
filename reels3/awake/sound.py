"""Score + sound design for the awake-11-days reel -> reels3/awake/audio/mix.wav
Music feel: string ostinato (period drama), clock ticks, heartbeat; differs from the charge reel's groove.
python3 reels3/awake/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/awake/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[0.03, 'stamp', 0.3]] + [[0.1 + i * 0.5, 'tick', 0.16] for i in range(int(B[1] / 0.5))]       # DAY 11 stamp, clock
foley += [[B[0] + 1.1 + i * 0.07, 'tick', 0.12] for i in range(11)]                                     # clock racing
foley += [[B[2] + 0.1, 'stamp', 0.22], [B[2] + 0.5, 'rustle', 0.2, 0.8]]                                 # DAY 3, rubs eyes
foley += [[B[3] + 0.4, 'rustle', 0.12, 0.6], [B[4] + 0.1, 'whoomp', 0.2, 0.6], [B[4] + 0.3, 'hiss', 0.05, DU[4]]]  # paranoia, hallucination
foley += [[B[5] + 0.1, 'stamp', 0.22]] + [[B[5] + 0.3 + i * 0.27, 'ding' if i % 3 == 0 else 'click', 0.12 if i % 3 == 0 else 0.15] for i in range(int(DU[5] / 0.27))]  # pinball
foley += [[B[6] + 0.1, 'stamp', 0.22]] + [[B[6] + 0.4 + i * 0.45, 'scrape', 0.05, 0.25] for i in range(5)]   # chalk
foley += [[B[7] + 0.6, 'scrape', 0.06, 0.6]]                                                               # chalk trails off
foley += [[B[8] + 0.1, 'stamp', 0.22], [B[8] + 1.3, 'thud', 0.3]]                                         # collapses on the bed
foley += [[B[9] + i * 0.06, 'tick', 0.1] for i in range(int(DU[9] * 0.45 / 0.06))]                       # clock time-lapse
foley += [[B[10] + 0.7, 'stamp', 0.4]]                                                                     # NO LONGER TRACKED
foley += [[B[11] + i * 0.5, 'tick', 0.16] for i in range(int(DU[11] / 0.5))]
O = [  # ostinato: [t0, t1, bpm, amp, root, energy]
    [0.0, B[2], 84, 0.03, 110, 1],
    [B[2], B[5], 92, 0.034, 103.8, 1],
    [B[5], B[8], 100, 0.036, 110, 2],
    [B[8], B[11], 72, 0.026, 98, 0],
    [B[11], END, 84, 0.03, 110, 1],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.15], [END, 0.15]], 'crackle': [[0, 0.04], [END, 0.04]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': [], 'ostinato': O, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'heart': [[B[3], B[5], 96], [B[6], B[8], 104]],
       'braams': [[B[4], 0.15], [B[7] + 0.6, 0.14]], 'riser': [[B[4] - 1.0, B[4], 0.08]], 'silence': [[B[8] - 0.12, B[8] - 0.01]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/awake/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
