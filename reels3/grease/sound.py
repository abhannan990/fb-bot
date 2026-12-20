"""Music + sound effects for the grease-fire reel -> reels3/grease/audio/mix.wav
python3 reels3/grease/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/grease/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
# the same in-shot cut times as src/shots.js INCUTS
incuts = [B[0] + 0.95, B[1] + 1.05, W('hits', 9, 8, 1.6), W('carry', 15, 14, 0.8) + 0.8]
cuts = sorted(B[1:] + incuts)
ign = B[0] + 0.12
pop5 = W('split', 6, 5, 0.3) + 0.15
boom6 = W('takes', 7, 6, 0.55)
ign7 = W('burning', 8, 7, 1.4)
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    [B[0] + 0.02, 'roar', 0.12, 0.12], [ign, 'whoomp', 0.75], [ign + 0.1, 'roar', 0.35, B[1] - ign + 1.1],  # pan bursts into flame
    [B[1] + 0.0, 'pour', 0.45, 1.0],                                                                          # tap into the glass
    [B[2] + 0.1, 'whoosh', 0.35, 0.9], [B[2] + 0.05, 'roar', 0.15, B[3] - B[2]],                               # bullet-time throw
    *[[B[3] + 0.35 + 0.17 * i, 'plop', 0.22] for i in range(6)],                                               # drops sink into oil
    [B[4] + 0.25, 'tick', 0.3, 1.0], [B[4] + 1.3, 'beep', 0.18, 0.7],                                          # gauge climbs to 300+
    [pop5, 'hiss', 0.7, 1.4], *[[pop5 + 0.04 * i, 'pop', 0.25] for i in range(8)],                             # flash boil
    [boom6, 'hiss', 0.8, 2.2], [boom6, 'whoosh', 0.5, 1.2],                                                    # steam fills the room
    [B[7] + 0.15, 'hiss', 0.22, 1.0], [ign7 - 0.05, 'whoomp', 0.4], [ign7 + 0.1, 'roar', 0.14, B[8] - ign7],     # oil thrown up, ignites
    [B[8], 'boom', 0.55], [B[8] + 0.05, 'roar', 0.16, B[9] - B[8]], [B[8] + 0.6, 'beep', 0.1, B[9] - B[8] - 0.6],  # fireball + smoke alarm
    [B[9], 'stretch', 0.4, 0.8], [B[9] + 0.05, 'whoosh', 0.4, 0.8], [B[9] + 0.8, 'roar', 0.25, B[11] - B[9]],  # rewind
    [B[10] + 0.35, 'click', 0.9], [B[10] + 0.47, 'click', 0.5],                                                # knob off
    [B[11] + 0.75, 'clank', 0.6],                                                                              # lid lands
    [B[12] + 0.2, 'hiss', 0.25, 1.4],                                                                          # flames choke
    [B[13] + 0.05, 'tick', 0.3, B[14] - B[13] - 0.1],                                                          # timer
    [W('carry', 15, 14, 0.8) - 0.25, 'clank', 0.35], [W('carry', 15, 14, 0.8) + 0.5, 'stretch', 0.25, 0.4],  # dad lifts pan, girl stops him
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[3], 128, 0.04, 220, 'minor', 2],          # fire! urgent
    [B[3], B[7], 104, 0.035, 196, 'minor', 1],        # the science: tense, curious
    [B[7], B[9], 136, 0.032, 220, 'minor', 2],        # fireball: peak
    [B[9] + 0.35, B[13], 116, 0.035, 262, 'major', 1],  # the right way: confident
    [B[13], END, 100, 0.03, 262, 'major', 0],         # calm, then the warning
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [B[2], 0.0], [B[2] + 0.2, 0.06], [B[3], 0.0], [B[7], 0.0], [B[7] + 0.3, 0.05], [B[9], 0.0], [END, 0.0]],
    'riser': [[B[2], B[3] + 0.05, 0.12], [B[6], boom6 + 0.05, 0.1]],
    'braams': [[B[8], 0.22], [W('never', 15, 14, 0.4), 0.18]], 'hit': B[8], 'hit_amp': 0.12,
    'heart': [[B[2], B[3], 110]],
    'silence': [[B[3] - 0.18, B[3] - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/grease/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
