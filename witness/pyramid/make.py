"""AH MARKETS Short: "Why Is There a Pyramid on the Dollar?" (~30 s). Look: golden desert dawn with a 13-step stone pyramid
rising out of a $1 note, sepia 1930s office (real grandpa), real mom at the end (Kimodo motion).
Facts: uscurrency.gov podcast 7 (13 steps, unfinished pyramid, Roman numerals = 1776, Eye of Providence, 1935 FDR $1 design);
greatseal.com (Henry Wallace found the unused reverse in 1934, showed FDR; $1 silver certificates printed from summer 1935);
state.gov Great Seal (adopted 1782; 13 layers = 13 original states; unfinished = future growth). python3 witness/pyramid/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, 'Why is there a pyramid... on your dollar bill?', E(1.0, 0.3, 21))]),
    (1, 2.4, [(0.0, N, "It's the back of America's Great Seal, from seventeen eighty-two.", E(0.95))]),
    (2, 2.0, [(0.0, N, 'And for over a hundred fifty years, almost nobody used it.', E(0.9))]),
    (3, 2.6, [(0.0, N, 'Then in nineteen thirty-four, Henry Wallace showed it to President Roosevelt.', E(1.0, 0.3, 23))]),
    (4, 1.8, [(0.0, N, 'A year later, it was on the dollar.', E(1.0, 0.3, 21))]),
    (5, 2.2, [(0.0, N, 'Thirteen steps, one for each original state.', E(0.95))]),
    (6, 2.0, [(0.0, N, "It's unfinished, because the country was still growing.", E(0.95))]),
    (7, 1.8, [(0.0, N, 'And at the bottom? Seventeen seventy-six, in Roman numerals.', E(1.0, 0.3, 23))]),
    (8, 2.4, [(0.0, N, 'Grab a dollar and look. Did you ever notice it? Tell me below.', E(0.95))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'pyramid', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'pyramid', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Is There a Pyramid on the Dollar?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
