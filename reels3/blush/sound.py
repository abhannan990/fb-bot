"""Score + sound design for the blush (why your face turns red) reel -> reels3/blush/audio/mix.wav
Music feel: light awkward groove; phone buzz beeps, alarm blips, heartbeat thumps as adrenaline races, warm whoosh as blood rushes in,
a riser across the body steps, warm major settle at the end.
python3 reels3/blush/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/blush/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.05, 0.2] for c in B[1:]]
foley += [[B[0] + 0.05 + i * 0.5, 'beep', 0.035] for i in range(4)] + [[B[0] + 0.1 + i * 0.5, 'flat', 0.02, 0.25] for i in range(4)] + [[B[0] + 0.3, 'thud', 0.05]]
foley += [[B[1] + 0.2 + i * 0.45, 'beep', 0.025] for i in range(5)] + [[B[1] + 0.2, 'ding', 0.03]]
foley += [[B[2] + 0.3, 'squelch', 0.05], [B[2] + DU[2] * 0.5, 'plop', 0.04]]
foley += [[B[3] + i * 0.55, 'thump', 0.05] for i in range(int(DU[3] / 0.55))] + [[B[3] + 0.1, 'whoosh', 0.05, 0.8]]
foley += [[B[4] + 0.3, 'squelch', 0.04], [B[4] + DU[4] * 0.55, 'whoosh', 0.04, 0.5]]
foley += [[B[5] + 0.1, 'whoosh', 0.06, 0.7]] + [[B[5] + i * 0.6, 'thump', 0.035] for i in range(int(DU[5] / 0.6))]
foley += [[B[6] + 0.5, 'ding', 0.025]]
foley += [[B[7] + 0.4, 'plop', 0.03], [B[7] + 1.2, 'ding', 0.03]]
G = [[0.0, B[1], 104, 0.022, 262, 'major', 2], [B[1], B[6], 100, 0.02, 220, 'minor', 2], [B[6], END, 92, 0.028, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.0], [END, 0.0]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[3] + 0.1, B[5] + 0.6, 0.03]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/blush/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
