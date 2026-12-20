"""Music + sound for the Iwo Jima wood-and-nails Sherman reel -> reels3/iwo/audio/mix.wav
python3 reels3/iwo/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: wind over black sand, a magnetic mine clanking onto steel, a dull thud off wood, hammering, nails, a satchel rolling off and a blast.
"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/iwo/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.0, 'roar', 0.22, DU[0]], [0.0, 'purr', 0.2, DU[0]], [1.5, 'whoosh', 0.2, 0.3]]                           # idling Sherman
foley += [[B[1] + 0.2, 'whoosh', 0.2, 0.6], [B[1] + 0.85, 'clank', 0.6], [B[1] + 0.86, 'slam', 0.35], [B[1] + 1.0, 'ding', 0.15]]   # mine snaps onto steel
foley += [[B[2] + 0.7, 'thud', 0.5], [B[2] + 1.0, 'thump', 0.3], [B[2] + 1.15, 'rustle', 0.15, 0.3]]                    # bounces off wood
foley += [[B[3] + 0.05 + r * 0.12, 'thud', 0.3] for r in range(7)] + [[B[3] + DU[3] * 0.48, 'scrape', 0.15, 0.6]]     # planks bang on, concrete
foley += [[B[4] + 0.15 + k * 0.1, 'tick', 0.18] for k in range(10)] + [[B[4] + DU[4] * 0.5, 'whoosh', 0.2, 0.3]]       # nails pop up
foley += [[B[5] + 0.45, 'thump', 0.35], [B[5] + 0.5, 'scrape', 0.2, 0.5], [B[5] + 1.0, 'rustle', 0.2, 0.3], [B[5] + DU[5] * 0.72, 'boom', 0.65], [B[5] + DU[5] * 0.72, 'slam', 0.3]]
foley += [[B[6], 'roar', 0.25, DU[6]], [B[6] + 0.3, 'rustle', 0.12, DU[6] - 0.5], [B[6] + DU[6] * 0.5, 'whoosh', 0.18, 0.3]]
foley += [[B[7], 'roar', 0.22, DU[7]], [B[7], 'purr', 0.2, DU[7]]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], END, 0.4]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[5], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[5] - 0.6, B[5] + DU[5] * 0.72, 0.07]],
    'braams': [[0.05, 0.2], [B[1] + 0.85, 0.12], [B[5] + DU[5] * 0.72, 0.16]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/iwo/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
