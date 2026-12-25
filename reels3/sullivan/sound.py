"""Score + sound design for the sullivan (Roy Sullivan, park ranger struck by lightning 7 times) reel -> reels3/sullivan/audio/mix.wav
Music feel: tense minor storm pulse through the strikes, a quieter wonder bed for the odds, warm major in the museum.
Foley: rain bed under every storm shot, crack + boom (thunder) on each strike, zap on the arc from the power pole, sizzle + hiss when
his hair burns, a soft ding in the museum.
python3 reels3/sullivan/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/sullivan/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.06, 0.2] for c in B[1:7]] + [[B[7] - 0.1, 'whoosh', 0.08, 0.3]]
hit = lambda t, v=0.14: [[t, 'crack', v], [t + 0.04, 'boom', v * 0.8]]
foley += [[B[0], 'rain', 0.05, B[7] - B[0]]]
foley += hit(B[0] + 0.12, 0.16) + hit(B[1] + 0.4) + hit(B[2] + 0.6) + hit(B[3] + 0.3) + [[B[3] + 0.7, 'zap', 0.12]]
foley += hit(B[4] + 0.05, 0.1) + [[B[4] + 0.15, 'sizzle', 0.06, DU[4] - 0.3], [B[4] + 0.2, 'hiss', 0.03, DU[4] - 0.4]]
foley += hit(B[5] + 0.5, 0.16) + [[B[6] + 0.3 + k * 0.9, 'crack', 0.09] for k in range(3)] + [[B[6] + 0.34 + k * 0.9, 'boom', 0.07] for k in range(3)]
foley += [[B[7] + 0.4, 'ding', 0.04]]
G = [[0.0, B[6], 100, 0.022, 220, 'minor', 2], [B[6], B[7], 92, 0.02, 196, 'minor', 2], [B[7], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.02]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[0] + 0.12, 0.07]], 'riser': [[B[5] + 0.05, B[5] + 0.5, 0.03]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/sullivan/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
