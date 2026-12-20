"""Football reel 8 for AH FOOTBALL: "Why Old Footballs Hurt in the Rain" (~20 s, loops). Sepia 1950s rainy mud pitch vs bright modern ball.
Facts (Wikipedia Football (ball)): early balls = leather panels stitched round a rubber bladder, laced; leather soaked up water and the ball got much heavier when wet; modern balls use synthetic (PU) panels that do not absorb water; laws: 410-450 g. python3 witness/leather/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cold/src/shots.js
BEATS = [
    (0, 1.8, [(0.0, N, "Heading this ball in the rain really hurt.", E(1.0, 0.3, 21))]),                      # FRAME 1: wet leather ball smacks a forehead, spray of water
    (1, 2.6, [(0.0, N, 'Old footballs were leather, stitched around a rubber bladder.', E(0.9, 0.3, 31))]),   # x-ray of the old ball: panels, laces, bladder
    (2, 1.6, [(0.0, N, 'And leather is like a sponge.', E(1.0, 0.3))]),                                      # macro leather pores
    (3, 2.6, [(0.0, N, 'In the rain, it soaked up water, and the ball got much heavier.', E(1.0, 0.3))]),     # pores fill, scale tips
    (4, 2.6, [(0.0, N, "Today's balls have plastic-coated panels, so water can't soak in.", E(1.0, 0.3))]),   # modern ball, droplets bead off
    (5, 1.8, [(0.0, N, 'Same weight, rain or shine.', E(1.0, 0.3))]),                                        # scales level
    (6, 1.6, [(0.0, N, 'But back then, one header...', E(1.0, 0.3, 23))]),                                    # loop -> line 1
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'leather', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'heart': [], 'silence': [],
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': []}
S = {'story': 'leather', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Old Footballs Hurt in the Rain', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
