"""Everyday mystery (Few Shot Studio-style format, objects only): how a traffic light knows a car is waiting.
Facts: inductive loop detectors = wire loops in saw cuts sealed with tar; AC current (10-200 kHz) makes a field; car metal lowers the
loop inductance (frequency jumps); detector in the roadside cabinet calls the phase. Bikes often missed; MUTCD 9C-7 bicycle
detector symbol marks the sweet spot.  python3 witness/loop/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, "It's two in the morning. The road is empty. The light is red.", E(0.75, 0.35, 21))]),  # night crossroads, car rolls to the stop line
    (1, 2.2, [(0.0, N, 'You stop. Three seconds later... green.', E(0.85))]),               # red -> green
    (2, 2.2, [(0.0, N, 'Nobody is around. So who saw you?', E(0.9, 0.3, 5))]),           # camera searches the empty pole, no camera
    (3, 2.0, [(0.0, N, 'Not a camera. The road itself.', E(0.9))]),                      # camera drops down to the asphalt
    (4, 2.4, [(0.0, N, 'See those black lines cut into the asphalt?', E(0.8))]),         # macro: tar-sealed saw cuts, rectangle
    (5, 2.4, [(0.0, N, 'Under them is a loop of copper wire.', E(0.75))]),               # x-ray cut-away, copper loop in the slot
    (6, 2.6, [(0.0, N, 'A tiny current runs through it, back and forth, thousands of times a second.', E(0.75))]),  # pulses race round the loop
    (7, 2.4, [(0.0, N, 'That makes an invisible magnetic field above the road.', E(0.8))]),  # field arcs rise out of the road
    (8, 2.2, [(0.0, N, 'Then your car rolls in. A ton of steel.', E(0.85))]),            # x-ray car chassis slides over the loop
    (9, 2.6, [(0.0, N, "The steel pushes back on the field, and the loop's signal jumps.", E(0.85))]),  # field squashes, meter jumps
    (10, 2.4, [(0.0, N, 'A box on the corner sees the jump. Car waiting.', E(0.8))]),   # roadside cabinet screen: CAR DETECTED
    (11, 2.4, [(0.0, N, 'It ends the other green, and gives it to you.', E(0.85))]),     # top view: cross road goes red, ours green
    (12, 2.4, [(0.0, N, "But here's the catch. A bicycle has so little metal,", E(0.9, 0.3, 9))]),  # bike rolls onto the loop, meter barely moves
    (13, 2.4, [(0.0, N, 'the loop may never see it. The light just stays red.', E(0.85))]),  # red stays, clock spins
    (14, 2.6, [(0.0, N, 'So some roads paint this symbol right on top of the wire.', E(0.8))]),  # bike-on-dots symbol paints itself on the loop
    (15, 2.2, [(0.0, N, 'Stop right on it, and the road knows you are there.', E(0.85))]),  # bike on symbol -> green
    (16, 2.8, [(0.0, N, 'Next time you stop at a red light, look down. Have you ever seen the lines?', E(0.9, 0.35, 23))]),  # lines glow, end
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'loop', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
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
sfx = {}   # sound is built by reels3/loop/sound.py
S = {'story': 'loop', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How Does a Red Light Know You Are Waiting?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
