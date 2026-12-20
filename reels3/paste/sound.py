"""Music + sound effects for the paste reel -> reels3/paste/audio/mix.wav
python3 reels3/paste/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/paste/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/paste/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {i: ([0.34, 0.68] if DU[i] > 2.6 else [0.5]) for i in range(len(B)) if DU[i] > 1.5}   # same rule as src/shots.js CUTS
cuts = sorted(B[1:] + [B[i] + DU[i] * f for i, fs in CF.items() for f in fs])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.05, 'squelch', 0.45], [0.6, 'squelch', 0.3]]                                                   # paste squeezes onto the brush
foley += [[B[1] + 0.1, 'squelch', 0.25], [B[1] + 0.2, 'whoosh', 0.15, 0.5]]                                     # ribbon out of the neck
foley += [[B[2] + 0.3, 'zap', 0.12], [B[2] + 0.6, 'ding', 0.2]]                                                # tube turns x-ray
foley += [[B[3] + 0.05, 'motor', 0.25, DU[3]]] + [[B[3] + 0.45 + i * 0.8, 'clank', 0.18] for i in range(int(DU[3] / 0.8) + 1)]   # carousel steps
foley += [[B[4] + 0.1, 'pour', 0.3, DU[4] - 0.2], [B[4] + 0.15, 'motor', 0.15, DU[4] - 0.2]]                    # nozzle pumps
foley += [[B[5] + 0.3, 'clank', 0.4], [B[5] + 0.4, 'sizzle', 0.3, DU[5] - 0.8], [B[5] + DU[5] - 0.4, 'hiss', 0.15]]   # hot jaws
foley += [[B[6] + 0.25, 'stretch', 0.25], [B[6] + 0.5, 'squelch', 0.35], [B[6] + 1.4, 'squelch', 0.3]]        # squeeze, plug slides
foley += [[B[7] + DU[7] * 0.5 + 0.1, 'squelch', 0.4]]                                                           # last squeeze (loops to the hook)
G = [  # [t0, t1, bpm, amp, root, mode, energy]  bright F major bathroom bounce -> D minor x-ray -> F major factory
    [0.0, B[1], 124, 0.032, 174.6, 'major', 2],
    [B[1], B[3], 116, 0.03, 146.8, 'minor', 1],
    [B[3], B[6], 128, 0.034, 174.6, 'major', 2],
    [B[6], B[7], 116, 0.03, 146.8, 'minor', 1],
    [B[7], END, 124, 0.032, 174.6, 'major', 2],
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[5] - 0.6, B[5] + 0.3, 0.08]],
    'braams': [], 'hit': B[5] + 0.3, 'hit_amp': 0.08,
    'heart': [], 'silence': [], 'fade_out': 0.12,
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/paste/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
