"""AH MARKETS Short: "Why Money Survives the Washing Machine" (~35 s). Look: sunny home laundry room, real MakeHuman cast.
Facts (uscurrency.gov Currency Facts): Federal Reserve notes are 75% cotton + 25% linen; tiny red and blue synthetic fibers
throughout the paper; it takes ~4,000 double folds (forward and back) to tear a note. python3 witness/wash/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.1, N, 'Dad just washed a twenty in his jeans. Is it ruined?', E(1.0, 0.3, 21))]),
    (1, 2.4, [(0.0, N, 'Normal paper would turn to mush in there.', E(0.95))]),
    (2, 1.6, [(0.0, N, "But money isn't paper.", E(1.0, 0.3, 23))]),
    (3, 3.0, [(0.0, N, "It's seventy-five percent cotton and twenty-five percent linen.", E(0.9))]),
    (4, 2.0, [(0.0, N, "Basically, it's fabric, like your jeans!", E(1.0, 0.3, 21))]),
    (5, 2.6, [(0.0, N, 'It even has tiny red and blue fibers mixed in.', E(0.95))]),
    (6, 2.6, [(0.0, N, 'And it takes about four thousand folds to tear one.', E(1.0, 0.3, 23))]),
    (7, 2.4, [(0.0, N, 'So Dad lets it dry flat, and...', E(0.9))]),
    (8, 1.8, [(0.0, N, 'Still worth twenty dollars.', E(1.0, 0.3, 21))]),
    (9, 2.4, [(0.0, N, 'Yes, he just did real money laundering.', E(1.0, 0.3, 23))]),
    (10, 3.0, [(0.0, N, "What's the most you've ever found in your pockets? Tell me below.", E(0.95))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'wash', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'wash', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Money Survives the Washing Machine', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
