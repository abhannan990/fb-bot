"""Score + sound design for the prune-cracking reel -> reels3/prune/audio/mix.wav
Music feel: bright playful marimba groove (daytime, curious) - differs from awake's string ostinato and charge's thermal drone.
Knuckle cracks = stacked click + pop + stamp transient. python3 reels3/prune/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/prune/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + 0.05, 'plop', 0.4], [B[0] + 0.1, 'stretch', 0.22]] + [[B[0] + 0.3 + i * 0.25, 'plop', 0.12] for i in range(4)]   # finger wrinkles in the bath
foley += [[B[1] + 0.2 + i * 0.3, 'plop', 0.1] for i in range(int(DU[1] / 0.3))] + [[B[1] + DU[1] * 0.45, 'stamp', 0.35]]          # molecules / NOT SOAKING
foley += [[B[2] + 0.05, 'zap', 0.18, 0.4], [B[2] + 0.05, 'whoomp', 0.2, 0.4]]                                                      # NERVES
foley += [[B[3] + i * 0.25, 'tick', 0.16] for i in range(int(DU[3] * 0.4 / 0.25))] + [[B[3] + DU[3] * 0.4, 'ding', 0.25], [B[3] + DU[3] * 0.45, 'squelch', 0.25]]
foley += [[B[4] + 0.15, 'stretch', 0.3], [B[4] + 1.2, 'stretch', 0.22]]
foley += [[B[5] + 0.1, 'stamp', 0.3], [B[5] + DU[5] * 0.55, 'zap', 0.15, 0.3], [B[5] + DU[5] * 0.56, 'stamp', 0.35]]
foley += [[B[6] + 0.05, 'pour', 0.25, DU[6] * 0.5], [B[6] + DU[6] * 0.55, 'plop', 0.3]] + [[B[6] + DU[6] * 0.6 + i * 0.22, 'plop', 0.1] for i in range(5)]
foley += [[B[7] + 0.2, 'plop', 0.2], [END - 0.15, 'plop', 0.35]]
G = [[0.0, B[3], 112, 0.03, 220, 'major', 2], [B[3], B[6], 118, 0.032, 247, 'major', 2], [B[6], END, 108, 0.03, 220, 'major', 1]]
PL = [[0.0, B[2], 112, 0.04, 440], [B[4], B[6], 118, 0.045, 494], [B[7], END, 108, 0.04, 440]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.06], [END, 0.06]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': PL, 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [], 'riser': [[B[5] - 0.8, B[5], 0.06]], 'silence': []}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/prune/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
