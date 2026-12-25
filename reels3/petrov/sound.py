"""Score + sound design for the petrov (Stanislav Petrov, 1983 missile false alarm) reel -> reels3/petrov/audio/mix.wav
Music feel: tense low minor pulse through the alarm and the decision, hush while he waits, warm major at the end.
Foley: alarm beeps (beep) + siren hum while the lamp spins, phone ring (ding bursts), ticks while minutes pass, low hum of the bunker.
python3 reels3/petrov/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/petrov/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.07, 0.22] for c in B[1:]]
beeps = lambda a, d, g=0.07: [[a + i * 0.5, 'beep', g] for i in range(int(d / 0.5))]
foley += beeps(B[0] + 0.05, DU[0] - 0.2) + [[B[0] + 0.05, 'motor', 0.03, DU[0] - 0.1]]
foley += [[B[1] + 0.05, 'motor', 0.025, DU[1] - 0.1]] + [[B[1] + 0.3 + i * 1.0, 'tick', 0.02] for i in range(int(DU[1]))]
foley += beeps(B[2] + 0.2, DU[2] - 0.3, 0.09) + [[B[2] + 0.2, 'boom', 0.06]]
foley += [[B[3] + 0.2 + i * 0.12, 'ding', 0.05] for i in range(6)] + [[B[3] + 1.6 + i * 0.12, 'ding', 0.05] for i in range(6)] + beeps(B[3] + 0.1, DU[3] - 0.2, 0.04)
foley += beeps(B[4] + 0.1, DU[4] - 0.2, 0.03)
foley += [[B[5] + 0.3, 'stamp', 0.12]] + beeps(B[5] + 0.5, DU[5] - 0.6, 0.025)
foley += [[B[6] + 0.1 + i * 0.6, 'tick', 0.04] for i in range(int(DU[6] / 0.6))] + [[B[6] + 0.1, 'hiss', 0.02, DU[6] - 0.2]]
foley += [[B[7] + 0.05, 'motor', 0.02, DU[7] - 0.3]]
G = [[0.0, B[5], 92, 0.026, 196, 'minor', 2], [B[5], B[7], 84, 0.016, 196, 'minor', 2], [B[7], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[2] + 0.2, 0.08], [B[5] + 0.3, 0.05]], 'riser': [[B[3], B[5] + 0.3, 0.035]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/petrov/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
