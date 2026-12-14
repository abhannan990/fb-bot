"""Music + sound effects for the burn reel -> reels3/burn/audio/mix.wav
python3 reels3/burn/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/burn/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/burn/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat):
    return W.get(k, B[beat] + DU[beat] * 0.5)
# in-shot cuts (same fractions as src/shots.js CUTS)
CF = {0: [0.45], 2: [0.55], 5: [0.45], 7: [0.45], 9: [0.5], 10: [0.42], 12: [0.45]}
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
def crackle(t0, t1, g, step=0.17):
    out, t, k = [], t0, 0
    while t < t1:
        out.append([t, 'click', g * (0.6 + 0.4 * ((k * 7) % 5) / 4)]); t += step * (0.6 + ((k * 3) % 4) * 0.25); k += 1
    return out
# big fire scenes: roar bed + crackles
for b0, b1, g in [(0, 1, 0.35), (2, 4, 0.3), (4, 5, 0.22)]:
    t, e = B[b0], B[b1]
    while t < e - 0.2:
        foley.append([t, 'roar', g * 0.55, min(2.0, e - t)]); t += 1.9
    foley += crackle(B[b0] + 0.05, e - 0.1, g * 0.5)
foley += [[0.05, 'whoomp', 0.35, 1.2], [w('fire@l1', 0), 'sizzle', 0.25]]
foley += [[B[1] + 0.1, 'rain', 0.08, DU[1]], [B[1] + DU[1] * 0.5, 'ding', 0.18]]      # waves on the island
foley += [[B[2] + 0.15 + k * 0.22, 'thud', 0.25] for k in range(6)] + [[B[2] + DU[2] * 0.55 + 0.1, 'rustle', 0.3, 0.6]]
foley += [[B[3] + 0.1 + k * 0.5, 'tick', 0.18, 0.4] for k in range(int(DU[3] / 0.5))] + [[w('hour@l4', 3), 'ding', 0.3]]
foley += [[B[4] + 0.2, 'whoosh', 0.3, 0.9], [B[4] + DU[4] * 0.6, 'whoosh', 0.22, 0.7]]   # notes up the chimney
foley += [[B[5] + 0.2, 'rain', 0.06, DU[5] * 0.4], [w('found@l6', 5), 'kaching', 0.35], [w('police@l6', 5), 'stamp', 0.4]]
foley += [[B[6] + 0.25, 'click', 0.5], [B[6] + 0.32, 'sizzle', 0.18, 0.5], [B[6] + DU[6] * 0.6, 'ding', 0.22]]   # lighter flick
foley += [[B[7] + 0.15, 'rustle', 0.3, 0.6], [w('law@l8', 7), 'stamp', 0.5], [w('again@l8', 7), 'ding', 0.2]]
foley += [[B[8] + 0.1, 'slam', 0.5], [B[8] + 0.15, 'clank', 0.4], [w('months@l9', 8), 'boom', 0.25, 1.2]]
foley += [[B[9] + 0.3 + k * 0.28, 'clank', 0.12, 0.25] for k in range(5)] + [[B[9] + DU[9] * 0.5 + 0.2, 'pop', 0.3]]
foley += [[B[10] + 0.2, 'kaching', 0.25], [w('cheat@l11', 10), 'stamp', 0.45], [B[10] + DU[10] * 0.72, 'click', 0.3]]
foley += [[B[11] + 0.2, 'whoosh', 0.2, 0.5], [B[11] + DU[11] * 0.6, 'pop', 0.2]]
foley += [[w('real@l13', 12), 'stamp', 0.5], [B[12] + DU[12] * 0.72, 'click', 0.35], [B[12] + DU[12] * 0.85, 'rustle', 0.25, 0.5]]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[1], 118, 0.034, 220, 'minor', 2],          # fire hook
    [B[1], B[3], 96, 0.03, 196, 'minor', 1],           # island night, bundles
    [B[3], B[5], 108, 0.032, 220, 'minor', 1],         # an hour burning, chimney
    [B[5], B[6], 112, 0.032, 262, 'major', 1],         # fisherman
    [B[6] + 0.2, B[8], 100, 0.034, 196, 'minor', 2],   # what about the USA -> law
    [B[8], B[9], 88, 0.036, 175, 'minor', 2],          # jail
    [B[9], B[11], 120, 0.034, 262, 'major', 2],        # penny machines: playful
    [B[11], END, 110, 0.032, 247, 'major', 1],         # wrap up
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[6] - 0.8, B[6] + 0.1, 0.1], [B[8] - 0.6, B[8] + 0.05, 0.12]],
    'braams': [[B[8] + 0.1, 0.25]], 'hit': B[8] + 0.1, 'hit_amp': 0.14,
    'heart': [], 'silence': [[B[6], B[6] + 0.2]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/burn/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
