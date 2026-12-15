"""Music + sound for the strap reel -> reels3/strap/audio/mix.wav
python3 reels3/strap/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)
Feel: heartbeat-led tension (no melody), rain bed, distant artillery, braams on the blast and the buckle pop."""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/strap/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/strap/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
TB = B[3] + 0.55                      # the close blast (s_blast tb)
TP = w('pops@l8', 7, 0.6)              # T-1 pops
foley = [[c - 0.12, 'whoosh', 0.2, 0.35] for c in B[1:]]
foley += [[0, 'rain', 0.32, END]]
# distant shells (match F.boom times in shots.js) with a low incoming whoosh first
for t0, g in [(B[0] + 1.15, 0.5), (B[1] + 0.3, 0.3), (B[1] + 1.3, 0.4), (B[1] + 2.2, 0.5), (B[1] + DU[1] - 0.35, 0.65), (B[6] + 2.2, 0.35)]:
    foley += [[t0 - 0.7, 'whoosh', g * 0.35, 0.7], [t0, 'boom', g, 2.5]]
foley += [[TB - 0.9, 'whoosh', 0.45, 0.9], [TB, 'boom', 1.0, 3.0], [TB, 'crack', 0.5], [TB + 0.05, 'whoomp', 0.6]]
foley += [[TB + 0.4 + i * 0.13, 'thud', 0.12 - i * 0.008] for i in range(10)]          # debris raining down
foley += [[B[4] + 0.4, 'whoosh', 0.3, 2.5], [B[4] + 1.0, 'roar', 0.18, 2.4]]               # slow-motion wall of air
foley += [[B[5] + 0.6, 'scrape', 0.2, 0.4], [B[5] + 0.75, 'crack', 0.18]]                   # neck yank
foley += [[w('open@l7', 6), 'clank', 0.08], [B[6] + 0.3, 'rustle', 0.15, 0.4]]
foley += [[B[7] + 0.3 + i * 0.4, 'stretch', 0.1, 0.35] for i in range(int((TP - B[7] - 0.3) / 0.4))]
foley += [[TP, 'pop', 0.4], [TP, 'clank', 0.3]]
foley += [[w('buckle@l9', 8) - 0.05, 'click', 0.25]]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': [], 'ostinato': [], 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'radial': [], 'air': [(0, 0.35), (END, 0.35)],
    'heart': [[0.0, TB, 84], [TB + 0.6, B[7], 120], [B[7], END - 0.6, 90]],
    'riser': [[TB - 1.6, TB, 0.12], [TP - 1.4, TP, 0.08]],
    'braams': [[TB, 0.35], [w('snap@l6', 5, 0.7), 0.25], [TP, 0.2]], 'hit': TB, 'hit_amp': 0.14,
    'pressure': [[B[4], B[6], 60, 0.05, 55, 0], [B[8], END, 60, 0.04, 55, 0]],
    'silence': [[TB + 0.02, TB + 0.08]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/strap/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', END)
