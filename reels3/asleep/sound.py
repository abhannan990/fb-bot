"""Score + sound design for the asleep (foot falls asleep, pins and needles) reel -> reels3/asleep/audio/mix.wav
Music feel: playful light 100 bpm minor-ish groove, crackling static (sizzle/zap) on the fizzing feet, squeeze stretch for the pinch,
quiet flat tone for "numb", a whoosh rush when he stands, wild zaps for the misfiring nerves, warm major lift as the static fades.
python3 reels3/asleep/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/asleep/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.10, 0.22] for c in B[1:]]
foley += [[B[0] + 0.05, 'sizzle', 0.08, DU[0] - 0.2]] + [[B[0] + 0.2 + i * 0.55, 'zap', 0.05] for i in range(5)]
foley += [[B[1] + 0.3, 'stretch', 0.09]]
foley += [[B[2] + 0.4, 'squelch', 0.07], [B[2] + 0.9, 'thud', 0.08]]
foley += [[B[3] + 0.9, 'flat', 0.05, DU[3] - 1.1]]
foley += [[B[4] + 0.1, 'whoosh', 0.14, 0.8], [B[4] + 0.3, 'pour', 0.06, DU[4] - 0.4], [B[4] + 0.6, 'thump', 0.08], [B[4] + 1.3, 'thump', 0.07]]
foley += [[B[5] + 0.1 + i * 0.3, 'zap', 0.06] for i in range(int(DU[5] / 0.3))] + [[B[5] + 0.1, 'sizzle', 0.07, DU[5] - 0.2]]
foley += [[B[6] + 0.1, 'sizzle', 0.06, DU[6] - 0.2]]
foley += [[B[7] + 0.2, 'thump', 0.07], [B[7] + 0.8, 'thump', 0.06], [B[7] + 0.1, 'sizzle', 0.04, 1.6], [B[7] + 2.4, 'ding', 0.08]]
G = [[0.0, B[3], 100, 0.026, 220, 'minor', 2], [B[3], B[4], 100, 0.016, 196, 'minor', 2], [B[4], B[7], 100, 0.028, 220, 'minor', 2], [B[7], END, 100, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[4] + 0.1, 0.07]], 'riser': [[B[3] + 1.0, B[4] - 0.05, 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/asleep/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
