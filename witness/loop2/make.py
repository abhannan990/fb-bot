"""Everyday mystery (Few Shot Studio-style format, objects only): how a traffic light knows a car is waiting.
Facts: inductive loop detectors = wire loops in saw cuts sealed with tar; AC current (10-200 kHz) makes a field; car metal lowers the
loop inductance (frequency jumps); detector in the roadside cabinet calls the phase. Bikes often missed; MUTCD 9C-7 bicycle
detector symbol marks the sweet spot.  python3 witness/loop/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'The light turned green the second you stopped.', E(0.85, 0.35, 21))]),   # x-ray car rolls onto the glowing loop
    (1, 1.3, [(0.0, N, 'No camera saw you.', E(0.9))]),                          # empty pole
    (2, 1.1, [(0.0, N, 'The road did.', E(0.95, 0.3, 5))]),                      # dive to the asphalt
    (3, 2.3, [(0.0, N, 'Those black lines hide a loop of copper wire.', E(0.8))]),  # x-ray: copper loop
    (4, 2.3, [(0.0, N, 'Current races through it thousands of times a second,', E(0.8))]),  # pulses
    (5, 1.4, [(0.0, N, 'making a magnetic field.', E(0.8))]),                     # field arcs
    (6, 2.4, [(0.0, N, "Your car's steel squashes that field.", E(0.9))]),  # x-ray car + read-out
    (7, 1.5, [(0.0, N, 'A box on the corner feels it: a car is waiting!', E(0.85))]),                # cabinet: CAR WAITING
    (8, 1.4, [(0.0, N, 'So it turns your light green.', E(0.9))]),                  # signal flips green
    (9, 2.4, [(0.0, N, 'But a bike has so little metal, the box never feels it.', E(0.9, 0.3, 9))]),  # bike, red stays
    (10, 1.6, [(0.0, N, 'So stop on this symbol,', E(0.85))]),           # bike symbol paints on
    (11, 1.4, [(0.0, N, 'and the road finds you too.', E(0.9, 0.35, 23))]),          # bike on symbol -> green (loops to line 1)
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'loop2', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
WT = {}
if os.path.exists(TL):
    for l in json.load(open(TL))['lines']:
        for w in l.get('words', []): WT.setdefault((l['id'], w['w'].strip('.,?!').lower()), w['s'])
def W(lid, word, beat=None, off=0.0):
    """absolute time of a word (voice timeline); falls back to the beat start"""
    v = WT.get((lid, word))
    return round((v if v is not None else st[beat if beat is not None else 0]) + off, 3)
sfx = {}   # sound is built by reels3/loop2/sound.py
S = {'story': 'loop2', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How a Red Light Knows You Are There', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
