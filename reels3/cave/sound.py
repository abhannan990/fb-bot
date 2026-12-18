"""Score + sound design for the cave-cracking reel -> reels3/cave/audio/mix.wav
Music feel: bright playful marimba groove (daytime, curious) - differs from awake's string ostinato and charge's thermal drone.
Knuckle cracks = stacked click + pop + stamp transient. python3 reels3/cave/sound.py"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/cave/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.18, 0.26] for c in B[1:]]
foley += [[B[0] + i * 0.068, 'rip', 0.12] for i in range(int(1.6 / 0.068))] + [[B[0] + 1.6, 'stamp', 0.45], [B[0] + 1.6, 'whoomp', 0.25, 0.6]]   # pages fly, SEPT 14 lands
foley += [[B[1] + 0.3 + i * 0.45, 'clank', 0.08] for i in range(int(DU[1] / 0.45))]                                              # ladder rungs
foley += [[B[2] + 0.05, 'stamp', 0.3], [B[2] + 0.75, 'stamp', 0.3], [B[2] + 1.45, 'stamp', 0.3], [B[2] + 0.2, 'hiss', 0.08, DU[2]]]   # NO CLOCK / NO SUN / cold wind
foley += [[B[3] + i * 0.5, 'tick', 0.2] for i in range(int(DU[3] / 0.5))]
foley += [[B[4] + i * 0.35, 'tick', 0.16] for i in range(int(DU[4] / 0.35))] + [[B[4] + DU[4] * 0.45, 'ding', 0.22]]
foley += [[B[5] + i * 0.12, 'beep', 0.12] for i in range(int(1.1 / 0.12))] + [[B[5] + 1.15, 'click', 0.3]]                        # field phone rings, picks up
foley += [[B[6] + 0.0, 'slam', 0.5], [B[6], 'whoomp', 0.3, 0.6]]
foley += [[B[7] + i * 0.9, 'plop', 0.07] for i in range(int(DU[7] / 0.9))] + [[B[7] + 2.25 + i * 0.07, 'rip', 0.1] for i in range(int((DU[7] - 2.3) / 0.07))]
foley += [[B[0] + 0.5 + i * 1.3, 'plop', 0.06] for i in range(int(END / 1.3))]                                                    # cave drips
G = [[0.0, B[5], 96, 0.026, 196, 'minor', 1], [B[5], B[6], 104, 0.03, 220, 'minor', 2], [B[6], END, 96, 0.026, 196, 'minor', 1]]
sfx = {'dies': [], 'dies_eng': [], 'air': [[0, 0.1], [END, 0.1]], 'crackle': [[0, 0.0], [END, 0.0]], 'chimes': [], 'pa': 999,
       'sad': [[0, 0], [1, 0]], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.02, 'pluck': [], 'groove': G, 'foley': foley,
       'score': [[0, 0.0], [END, 0.0]], 'braams': [[B[6], 0.25]], 'riser': [[B[5] + 1.2, B[6], 0.07]], 'silence': [[B[6] - 0.12, B[6] - 0.01]]}
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.environ.get('VOICE', os.path.join(REPO, 'previews/witness/cave/voice.flac')), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
