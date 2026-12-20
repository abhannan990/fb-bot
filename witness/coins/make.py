"""AH MARKETS Short: "Why Do Coins Have Ridges?" (~28 s). Look: candlelit 1600s clipper workshop (Z-Image photoreal close-ups + Wan motion),
then bright modern coin macro + real MakeHuman girl (Kimodo motion). Facts: reeding was a fix for coin clippers shaving precious-metal coins;
Isaac Newton (Warden of the Royal Mint from 1696) prosecuted clippers/counterfeiters; US Mint specs: dime 118 reeds, quarter 119;
cent + nickel smooth (base metal); reeding helps tell coins apart by touch. python3 witness/coins/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'This man is stealing silver... from coins.', E(1.0, 0.3, 21))]),
    (1, 2.4, [(0.0, N, 'Long ago, coins were made of real silver and gold.', E(0.9))]),
    (2, 3.0, [(0.0, N, 'So crooks shaved tiny bits off the edges and spent the coins anyway.', E(1.0, 0.3, 23))]),
    (3, 2.0, [(0.0, N, "Melt enough shavings, and you're rich.", E(1.0, 0.3, 21))]),
    (4, 3.0, [(0.0, N, "Isaac Newton even hunted these clippers when he ran England's Mint.", E(0.95))]),
    (5, 1.6, [(0.0, N, 'The fix? Ridges on the edge.', E(1.0, 0.3, 23))]),
    (6, 2.2, [(0.0, N, 'Shave a ridged coin, and everyone can see it.', E(0.95))]),
    (7, 3.0, [(0.0, N, 'Today, a dime has one hundred eighteen ridges. A quarter has one hundred nineteen.', E(0.9))]),
    (8, 2.6, [(0.0, N, 'Pennies and nickels stay smooth. They were never worth shaving.', E(1.0, 0.3, 21))]),
    (9, 2.4, [(0.0, N, 'And ridges help people who cannot see tell coins apart by touch.', E(0.9))]),
    (10, 2.8, [(0.0, N, 'Did you ever count the ridges on your quarter? Tell me below.', E(0.95))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'coins', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'coins', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Do Coins Have Ridges?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
