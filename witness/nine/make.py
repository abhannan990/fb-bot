"""AH MARKETS Short: "Why Do Prices End in .99?" (~38 s).
Facts: Eric Anderson (Northwestern Kellogg) + Duncan Simester (MIT Sloan) had a national women's clothing catalog change one
dress price: $34 -> $39 raised demand by about a third; $34 -> $44 made no difference (Live Science; MIT Sloan Management Review
"The Big Difference a Penny Makes"). Left-digit effect: we read left to right, first digit weighs most, $4.99 feels like $4.
Charm pricing used for at least a century; origin unknown. python3 witness/nine/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'This dress sold MORE after the price went up!', E(1.0, 0.3, 21))]),
    (1, 3.0, [(0.0, N, 'Scientists from MIT and Northwestern tested it with a clothing catalog.', E(0.9))]),
    (2, 2.2, [(0.0, N, 'At thirty four dollars, it sold okay.', E(0.9))]),
    (3, 2.8, [(0.0, N, 'At thirty nine dollars, sales jumped by about a third!', E(1.0, 0.3, 23))]),
    (4, 2.6, [(0.0, N, 'And at forty four? No better than thirty four.', E(0.95))]),
    (5, 2.0, [(0.0, N, 'So why does a nine make us buy?', E(1.0, 0.3, 23))]),
    (6, 2.4, [(0.0, N, 'Our brains read prices from left to right,', E(0.95))]),
    (7, 3.0, [(0.0, N, 'so four ninety nine feels like four dollars, not five.', E(0.95))]),
    (8, 2.2, [(0.0, N, "It's called the left digit effect.", E(0.9))]),
    (9, 2.6, [(0.0, N, 'One tiny penny, and your brain sees a bargain.', E(0.95))]),
    (10, 2.6, [(0.0, N, 'Shops have used this trick for over a hundred years.', E(0.9))]),
    (11, 2.8, [(0.0, N, 'So next time you see point ninety nine, just round it up!', E(1.0, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'nine', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'nine', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Do Prices End in 99', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
