"""Music + sound for the M18 Hellcat open-top reel -> reels3/hellcat/audio/mix.wav
python3 reels3/hellcat/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: a fast tank roaring across a farm field, a shell punching steel, 55 mph rush, ambush shot, six bursts, a grenade tink.
"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/hellcat/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
foley = [[c - 0.1, 'whoosh', 0.16, 0.3] for c in B[1:]]
foley += [[0.0, 'roar', 0.3, DU[0]], [0.0, 'purr', 0.25, DU[0]], [0.1, 'scrape', 0.08, DU[0] - 0.2]]                     # engine + tracks
foley += [[B[1] + 0.25, 'boom', 0.5], [B[1] + 0.27, 'whoosh', 0.2, 0.8], [B[1] + 1.4, 'clank', 0.5], [B[1] + 1.4, 'slam', 0.4], [B[1] + 1.42, 'ncrack', 0.2]]  # shot, hit
foley += [[B[2], 'roar', 0.4, DU[2]], [B[2], 'purr', 0.3, DU[2]], [B[2] + 0.2, 'scrape', 0.1, DU[2] - 0.3], [B[2] + 9.15 - B[2] - 0.05, 'whoomp', 0.3]]
foley += [[B[3] + 0.1, 'purr', 0.12, DU[3]], [B[3] + 0.4, 'rustle', 0.12, 0.3]]
foley += [[B[4] + 0.5, 'boom', 0.55], [B[4] + 0.5, 'slam', 0.35], [B[4] + 0.95, 'boom', 0.4], [B[4] + 2.6, 'roar', 0.4, DU[4] - 2.6], [B[4] + 2.6, 'scrape', 0.1, DU[4] - 2.6]]
for k in range(6): foley += [[B[5] + (0.15 + [0, 0.45, 0.9, 1.35, 1.85, 2.35][k]) * DU[5] / 3.0, 'boom', 0.4 + 0.03 * k]]
foley += [[B[6] + 0.5, 'tick', 0.2], [B[6] + DU[6] * 0.5 + 0.05, 'clank', 0.35], [B[6] + DU[6] * 0.5 + 0.1, 'tick', 0.2]]   # grenade tink
foley += [[B[7], 'roar', 0.3, DU[7]], [B[7], 'purr', 0.25, DU[7]]]
sfx = dict(shots.get('sfx', {})); sfx.update({
    'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]], 'radial': [[0, B[1], 0.45], [B[2], END, 0.4]],
    'air': [(0, 0.2), (END, 0.2)], 'jungle': [],
    'pressure': [[0, B[6], 52, 0.06, 50, 0]],
    'pluck': [[B[3], B[6], 70, 0.04, 196.0]],
    'hope': [(B[7] - 0.2, 0), (B[7] + 0.6, 0.06), (END - 0.3, 0.05), (END, 0.02)],
    'riser': [[B[6] - 0.6, B[6] + DU[6] * 0.5, 0.07]],
    'braams': [[0.05, 0.2], [B[2] + 0.02, 0.12], [B[5] + 0.05, 0.16]], 'hit': 1.0, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/hellcat/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
