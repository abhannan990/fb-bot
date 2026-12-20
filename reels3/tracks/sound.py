"""Music + sound for the Sherman spare-track-armour reel -> reels3/tracks/audio/mix.wav
python3 reels3/tracks/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: idling Sherman, a Panzerfaust whoosh and blast, hammering and welding hiss, a jet punching through, a groaning heavy hull.
"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/tracks/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.0, 'roar', 0.25, DU[0]], [0.0, 'purr', 0.22, DU[0]], [1.5, 'whoosh', 0.2, 0.3]]
foley += [[B[1] + 0.55, 'whoomp', 0.45], [B[1] + 0.56, 'whoosh', 0.3, 0.6], [B[1] + 1.15, 'boom', 0.65], [B[1] + 1.15, 'slam', 0.4], [B[1] + 1.17, 'ncrack', 0.2]]
foley += [[B[2] + 0.2 + k * 0.45, 'clank', 0.3] for k in range(6)] + [[B[2] + 0.3, 'hiss', 0.12, DU[2] - 0.5]]
foley += [[B[3] + 0.4, 'ding', 0.15], [B[3], 'purr', 0.15, DU[3]]]
foley += [[B[4] + 0.6, 'whoosh', 0.3, 0.4], [B[4] + 0.85, 'crack', 0.45], [B[4] + 0.9, 'clank', 0.3]]
foley += [[B[5] + 0.2, 'thud', 0.4], [B[5] + 0.3, 'scrape', 0.2, 0.7], [B[5], 'purr', 0.2, DU[5]], [B[5] + DU[5] * 0.5, 'thump', 0.25]]
foley += [[B[6] + k * 0.4, 'clank', 0.22] for k in range(4)] + [[B[6], 'hiss', 0.1, DU[6]]]
foley += [[B[7], 'roar', 0.25, DU[7]], [B[7], 'purr', 0.22, DU[7]]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], END, 0.4]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[2], B[4], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[4] - 0.6, B[4] + 0.85, 0.07]],
    'braams': [[0.05, 0.2], [B[1] + 1.15, 0.14], [B[4] + 0.85, 0.14]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/tracks/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
