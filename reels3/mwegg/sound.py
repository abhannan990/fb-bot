"""Music + sound effects for the microwave-egg reel -> reels3/mwegg/audio/mix.wav
python3 reels3/mwegg/sound.py   (after timing.py; every sound is synthesised by witness/sfx.py, ours to use)"""
import json, os, re, subprocess
ROOT = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.dirname(os.path.dirname(ROOT))
shots = json.load(open(os.path.join(REPO, 'witness/mwegg/shots.json')))
TJ = open(os.path.join(ROOT, 'src/timing.js')).read()
BEATS = json.loads(re.search(r'BEATS = (.*);', TJ).group(1)); WORD = json.loads(re.search(r'WORD = (.*);', TJ).group(1))
B = [b[0] for b in BEATS]; END = BEATS[-1][1]
W = lambda w, l, beat, fb=0.0: WORD.get(f'{w}@l{l}', B[beat] + fb)
# the same in-shot cut times as src/shots.js INCUTS
bang = W('firecracker', 4, 3, 1.0)
incuts = [B[0] + 1.15, bang + 0.5, W('scalding', 13, 12, 2.4) - 0.2, B[13] + 1.6]
cuts = sorted(B[1:] + incuts)
foley = [[c - 0.12, 'whoosh', 0.2, 0.3] for c in cuts]
foley += [
    [B[0], 'motor', 0.18, B[0] + 1.15 - B[0] + 0.6], [B[0] + 1.9, 'ding', 0.5],              # microwave hum, ding
    [B[1] + 0.3, 'plop', 0.25], [B[1] + 0.35, 'pour', 0.18, 0.5],                            # egg lifted out of the water
    [B[2] + 0.15, 'stretch', 0.18, B[3] - B[2] - 0.2],  # fork creeps in
    [bang - 0.03, 'pop', 0.6], [bang, 'boom', 0.45], [bang + 0.02, 'squelch', 0.6], [bang + 0.1, 'hiss', 0.3, 0.5],  # BANG
    [B[4] + 0.1, 'whoosh', 0.4, 0.9],                                                         # dive inside
    [B[5] + 0.3, 'tick', 0.25, 1.6], [B[5] + 1.9, 'beep', 0.14, 0.6], [B[5] + 0.2, 'fizz', 0.12, B[6] - B[5]],  # gauge past 100
    [B[6] + 0.1, 'hiss', 0.1, B[7] - B[6] - 0.2],                                            # trembling pockets, silent-ish
    [B[7] + 0.35, 'squelch', 0.4], [B[7] + 0.4, 'click', 0.4],                                # tine enters yolk
    *[[B[8] + 0.12 + 0.07 * i, 'pop', 0.3] for i in range(10)], [B[8] + 0.1, 'hiss', 0.55, 1.6],  # chain of steam flashes
    [B[9] + 0.1, 'boom', 0.4], [B[9] + 0.12, 'squelch', 0.5], [B[9] + 0.15, 'whoosh', 0.45, 0.7],  # white rips open
    *[[B[10] + 0.4 + 0.33 * i, 'ding', 0.12] for i in range(4)],                            # lab rows of microwaves
    [B[11] + 0.2, 'tick', 0.3, 1.5], [B[11] + 1.6, 'boom', 0.5], [B[11] + 1.65, 'beep', 0.15, 0.5],  # dB meter peaks
    [B[12] + 0.2, 'hiss', 0.25, 1.6],                                                         # yolk glows hot
    *[[B[13] + 0.3 + 0.22 * i, 'clank', 0.22] for i in range(5)],                            # knife chops
]
G = [  # [t0, t1, bpm, amp, root, mode, energy]
    [0.0, B[2], 112, 0.035, 262, 'major', 1],          # normal kitchen, bouncy
    [B[2], bang - 0.1, 96, 0.03, 220, 'minor', 0],      # fork creeping: tense
    [bang + 0.3, B[7], 104, 0.033, 196, 'minor', 1],   # inside: curious
    [B[7], B[10], 132, 0.033, 220, 'minor', 2],        # chain reaction: peak
    [B[10], B[13], 118, 0.034, 247, 'minor', 1],       # lab + danger
    [B[13], END, 112, 0.032, 262, 'major', 1],         # fix: happy
]
sfx = dict(shots['sfx']); sfx.update({
    'pluck': [], 'groove': G, 'foley': foley,
    'score': [[0, 0.0], [END, 0.0]],
    'riser': [[B[2], bang, 0.12], [B[7], B[8] + 0.1, 0.1]],
    'braams': [[bang, 0.2], [B[9], 0.16]], 'hit': bang, 'hit_amp': 0.12,
    'heart': [[B[2], bang, 100]],
    'silence': [[bang - 0.2, bang - 0.02]],
})
cfg = dict(shots); cfg['sfx'] = sfx
os.makedirs(os.path.join(ROOT, 'audio'), exist_ok=True)
cp = os.path.join(ROOT, 'audio', 'sound.json'); json.dump(cfg, open(cp, 'w'))
subprocess.run(['python3', '-m', 'witness.sfx', cp, os.path.join(REPO, 'previews/witness/mwegg/voice.flac'), os.path.join(ROOT, 'audio', 'mix.wav')], cwd=REPO, check=True)
print('mix', os.path.join(ROOT, 'audio', 'mix.wav'))
