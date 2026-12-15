"""Music + sound effects for the match reel -> reels3/match/audio/mix.wav
python3 reels3/match/sound.py   (witness/sfx.py synth: every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/match/shots.json')))
B = [b['start'] for b in shots['beats']]; DU = [b['dur'] for b in shots['beats']]; END = B[-1] + DU[-1]
W = {}
for l in json.load(open(os.path.join(REPO, 'previews/witness/match/timeline.json')))['lines']:
    for x in l.get('words', []): W.setdefault(x['w'].strip('.,?!').lower() + '@' + l['id'], x['s'])
def w(k, beat, f=0.5):
    return W.get(k, B[beat] + DU[beat] * f)
CF = {}
cuts = sorted(B[1:])
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [[0.4, 'scrape', 0.4, 0.35], [0.95, 'scrape', 0.35, 0.3], [1.4, 'scrape', 0.4, 0.3], [w('nothing@l1', 0, 0.75), 'flat', 0.15, 0.4]]   # scrape, scrape... nothing
hw = w('whoosh@l2', 1, 0.6) - 0.05
foley += [[hw - 0.3, 'scrape', 0.45, 0.25], [hw, 'whoomp', 0.6], [hw + 0.02, 'crack', 0.3], [hw + 0.1, 'sizzle', 0.2, B[2] - hw - 0.1]]   # whoosh!
foley += [[B[2] + 0.2, 'rustle', 0.15, 0.6], [w('half@l3', 2, 0.4), 'ding', 0.3]]
foley += [[B[3] + 0.4, 'pop', 0.3], [B[3] + 0.9, 'pop', 0.3], [B[3] + 0.2, 'hiss', 0.06, DU[3] - 0.3]]            # grains appear
foley += [[B[4] + 0.5, 'pop', 0.3], [B[4] + 1.2, 'click', 0.3], [B[4] + 0.2, 'hiss', 0.06, DU[4] - 0.3]]
foley += [[B[5] + 0.2, 'scrape', 0.35, DU[5] * 0.5], [B[5] + DU[5] * 0.55, 'whoomp', 0.6], [B[5] + DU[5] * 0.56, 'crack', 0.35], [B[5] + DU[5] * 0.6, 'sizzle', 0.2, DU[5] * 0.4]]   # friction -> fire
foley += [[B[6] + 0.15, 'scrape', 0.35, 0.4], [B[6] + 0.55, 'whoomp', 0.5], [B[6] + 0.6, 'sizzle', 0.2, DU[6] - 0.7]]   # old match lights on a wall
foley += [[B[7] + 0.05, 'tick', 0.12, DU[7] - 0.1], [B[7] + 0.3, 'hiss', 0.1, DU[7] - 0.4]]                         # quiet old factory, fumes
foley += [[B[8] + 0.4, 'tape', 0.25, 0.9], [B[8] + 1.35, 'ding', 0.35]]                                               # strip painted on
foley += [[B[9] + 0.05, 'motor', 0.3, DU[9] - 0.1]] + [[B[9] + 0.3 + i * 0.5, 'clank', 0.2] for i in range(int(DU[9] / 0.5))]   # machine
foley += [[B[10] + 0.3, 'rustle', 0.12, 0.6], [B[10] + DU[10] * 0.55, 'ding', 0.25]]                                # he gets it
foley += [[B[11] + 0.05, 'sizzle', 0.15, DU[11] - 0.2]]                                                               # match burning
G = [  # [t0, t1, bpm, amp, root, mode, energy]  dark warm blues-y A minor -> bright G major factory -> warm end
    [0.0, B[1], 92, 0.028, 220, 'minor', 1],            # hook: tension
    [B[1], B[6], 104, 0.034, 220, 'minor', 2],          # whoosh + chemistry
    [B[6], B[8], 84, 0.026, 196, 'minor', 0],           # old dark history
    [B[8], B[10], 118, 0.036, 196, 'major', 2],         # 1844 fix + factory today
    [B[10], END, 100, 0.03, 220, 'major', 1],           # payoff + question
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley, 'score': [[0, 0.0], [END, 0.0]],
    'riser': [[hw - 0.8, hw, 0.09]],
    'braams': [], 'hit': hw, 'hit_amp': 0.08,
    'heart': [], 'silence': [],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/match/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
