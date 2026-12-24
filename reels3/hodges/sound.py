"""Score + sound design for the hodges (Ann Hodges, space rock through the roof, 1954) reel -> reels3/hodges/audio/mix.wav
Music feel: sleepy warm major while she naps and the radio plays, a sudden hit (braam) on the crash, curious minor bed for the aftermath,
warm major in the museum. Foley: crack + boom as the ceiling bursts, clank on the radio, thump into her hip, thud on the floor,
whoosh + roar of the fireball over the house, slow-motion whoosh, kaching for the $500, rustle of bills.
python3 reels3/hodges/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/hodges/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.08, 0.22] for c in B[1:]]
# 0 hook: ceiling bursts (~0.08 s), rock hits the radio (~0.6 s), her hip (~0.95 s), rolls to the floor (~1.3 s)
foley += [[B[0] + 0.06, 'crack', 0.16], [B[0] + 0.08, 'boom', 0.1], [B[0] + 0.1, 'rustle', 0.06, 0.8], [B[0] + 0.58, 'clank', 0.12], [B[0] + 0.95, 'thump', 0.12], [B[0] + 1.35, 'thud', 0.08]]
foley += [[B[1] + 0.05, 'tick', 0.03]] + [[B[1] + 0.05 + i * 1.0, 'tick', 0.025] for i in range(1, int(DU[1]))]
hit2 = B[2] + DU[2] * 0.55
foley += [[B[2] + 0.1, 'whoosh', 0.09, hit2 - B[2] - 0.1], [B[2] + 0.2, 'roar', 0.05, hit2 - B[2] - 0.2], [hit2, 'boom', 0.14], [hit2 + 0.02, 'crack', 0.1]]
u2t = lambda u: B[3] + (u - 0.18) / 0.5 * DU[3] * 0.85
foley += [[B[3] + 0.05, 'whoosh', 0.07, 1.4], [u2t(0.35), 'clank', 0.13], [u2t(0.6), 'thump', 0.13]]
foley += [[B[4] + 0.2, 'rustle', 0.03, 0.8]]
foley += [[B[5] + 0.1, 'stamp', 0.08], [B[5] + DU[5] * 0.45, 'rustle', 0.06, 1.4], [B[5] + DU[5] * 0.5, 'kaching', 0.09]]
foley += [[B[6] + 0.2, 'whoomp', 0.05]]
foley += [[B[7] + 0.3, 'ding', 0.05]]
G = [[0.0, 0.05, 92, 0.02, 262, 'major', 2], [B[1], B[2], 92, 0.024, 262, 'major', 2], [B[2], B[6], 92, 0.024, 220, 'minor', 2], [B[6], END, 84, 0.03, 262, 'major', 2]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.03], [END, 0.03]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'fade_out': 2.0, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[0] + 0.08, 0.08], [hit2, 0.07]], 'riser': [[B[2] + 0.1, hit2, 0.04]], 'silence': [], 'sonar': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/hodges/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
