"""Score + sound design for the knuckle-cracking reel -> reels3/knuckle/audio/mix.wav
Music feel: bright playful marimba groove (daytime, curious) - differs from awake's string ostinato and charge's thermal drone.
Knuckle cracks = stacked click + pop + stamp transient. python3 reels3/knuckle/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/knuckle/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
def crack(t, g=1.0): return [[t, 'click', 0.5 * g], [t + 0.004, 'pop', 0.35 * g], [t + 0.01, 'stamp', 0.18 * g]]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += crack(B[0] + 0.36, 1.3) + [[B[0] + 0.36, 'whoomp', 0.2, 0.5]]                         # hook CRACK
foley += [[B[1] + 0.8 + i * 0.09, 'click', 0.3] for i in range(4)]                                # he cracks one hand
foley += sum([crack(B[2] + 0.32 + i, 0.9) for i in range(int(DU[2]))], [])                        # twice a day
foley += [[B[3] + 0.1, 'stamp', 0.3]] + [[B[3] + 0.5 + i * 0.08, 'tick', 0.1] for i in range(int((DU[3] - 0.7) / 0.08))]  # years roll
foley += [[B[4] + i * 0.143, 'click', 0.16] for i in range(int(DU[4] / 0.143))]                   # counter rattle
foley += [[B[5] + 0.3, 'rustle', 0.2, 0.7]]
foley += [[B[6] + 0.25, 'stamp', 0.35], [B[6] + 0.75, 'stamp', 0.35], [B[6] + 0.9, 'ding', 0.25]]  # two green checks
foley += [[B[7] + 0.1, 'kaching', 0.12], [B[7] + 0.3, 'rustle', 0.12, 1.5]]                       # prize + applause-ish
foley += [[B[8] + 0.2, 'motor', 0.08, DU[8] - 0.3], [B[8] + DU[8] * 0.5, 'beep', 0.12]]          # MRI hum
foley += [[B[9] + 0.2, 'stretch', 0.18], [B[9] + DU[9] * 0.55, 'pop', 0.6], [B[9] + DU[9] * 0.55, 'whoomp', 0.22, 0.5]]  # pull, bubble
foley += [[B[10] + i * 0.25, 'tick', 0.18] for i in range(int(DU[10] / 0.25))] + crack(B[10] + 0.1 + (DU[10] - 0.5) * 0.6, 0.8)
foley += crack(B[11] + 0.9, 1.0) + crack(B[11] + 1.05, 0.8)
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 112, 0.03, 233, 'major', 1],
    [B[1], B[5], 112, 0.033, 233, 'major', 2],
    [B[5], B[8], 116, 0.034, 262, 'major', 2],
    [B[8], B[11], 100, 0.03, 233, 'minor', 1],
    [B[11], END, 112, 0.032, 233, 'major', 2],
]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.06], [END, 0.06]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[9] - 0.8, B[9] + DU[9] * 0.55, 0.07]], 'silence': [[B[9] + DU[9] * 0.55 - 0.15, B[9] + DU[9] * 0.55 - 0.01]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/knuckle/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
