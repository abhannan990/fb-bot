"""Music + sound effects for the three.js gum reel -> reels3/gum/audio/mix.wav
python3 reels3/gum/sound.py   (uses witness/sfx.py synth; every sound is generated, ours to use)"""
import json, os, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/gum/shots.json')))
B = [b['start'] for b in shots['beats']]; END = B[-1] + shots['beats'][-1]['dur']
incuts = [B[1] + (4.25 - B[1]), B[2] + 0.62, B[3] + 1.45, B[5] + 1.5, 16.84 + 0.5, 21.74, 30.11, 34.98]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.22, 0.3] for c in cuts]
foley += [
    [0.3, 'squelch', 0.08], [0.62, 'squelch', 0.08],                 # chewing
    [0.95, 'gulp', 0.6], [1.1, 'ding', 0.12],                         # gulp + "uh-oh"
    [B[2] + 0.62, 'whoosh', 0.45, 0.6],                               # into the mouth
    [B[3] + 0.2, 'squelch', 0.15], [8.9, 'squelch', 0.12],            # sliding
    [B[4] + 0.62, 'plop', 0.6], [B[4] + 0.66, 'squelch', 0.2],        # drops in acid
    [B[5] + 0.7, 'fizz', 0.35, 2.3],                                  # nail dissolves
    *[[B[6] + h, 'pop', 0.25] for h in (0.2, 0.45, 0.7, 0.9, 1.1)],   # acid darts hit
    [B[6] + 0.2, 'fizz', 0.2, 1.0],
    [15.17 + 0.35, 'ding', 0.35],                                      # "nothing happens" glint
    [16.84, 'pop', 0.4], [16.86, 'whoosh', 0.3, 0.35],                 # gum bursts apart
    [17.9, 'stretch', 0.55, 1.0], [18.96, 'pop', 0.45],                # stretch + snap
    [20.61, 'squelch', 0.3], [21.0, 'squelch', 0.25], [21.74, 'whoosh', 0.4],
    [22.55, 'ding', 0.25],                                             # 8 metres trace
    [B[9], 'whoosh', 0.3, 0.8], [25.5, 'squelch', 0.12], [26.4, 'squelch', 0.1],
    [B[10] + 0.05, 'flush', 0.45],
    [30.11, 'ding', 0.3], [30.25, 'ding', 0.22],
    *[[B[12] + 0.15 + i * 0.25 + 0.28, 'pop', 0.25] for i in range(7)],
    *[[B[13] + 0.2 + i * 0.12 + 0.9, 'pop', 0.14] for i in range(12)],
    [37.89, 'stretch', 0.5, 0.9], [37.9, 'squelch', 0.3], [38.9, 'pop', 0.3],
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 112, 0.035, 262, 'major', 1],          # playful hook
    [B[2], B[5], 112, 0.035, 262, 'major', 2],         # the journey starts
    [B[5], 15.17, 96, 0.04, 220, 'minor', 2],          # acid: tense
    [15.6, B[9], 112, 0.035, 262, 'major', 1],         # "nothing happens" -> curious
    [B[9], B[12], 124, 0.038, 294, 'major', 2],        # ride, flush, laugh: bouncy
    [B[12], 35.64, 128, 0.042, 220, 'minor', 2],       # whole pack: danger builds
    [35.9, END, 100, 0.03, 262, 'major', 0],           # doctors: resolve
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[5] - 0.3, 0.0], [B[5], 0.05], [15.0, 0.05], [15.2, 0.0], [B[12], 0.0], [B[12] + 0.3, 0.07], [35.6, 0.1], [35.9, 0.0], [END, 0.0]],
    'riser': [[B[2] - 0.6, B[2] + 0.1, 0.1], [B[12] + 1.5, 35.64, 0.14]],
    'braams': [[35.643, 0.32]], 'hit': 35.643, 'hit_amp': 0.18,
    'heart': [[B[3], B[4], 96], [B[13], B[14], 120]],
    'silence': [[15.17, 15.45]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/gum/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
