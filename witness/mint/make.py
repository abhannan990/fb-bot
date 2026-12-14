"""AH MARKETS Short: "America Paid Almost 4 Cents for Every Penny" (~40 s). Look: dark mint factory, sparks.
Facts (usmint.gov coin-production): coils 1,500 ft; blanking 14,000 blanks/min; annealing up to 1,600 F; upsetting mill
raises the rim (planchet); circulating presses 35-100 metric tons, 750 coins/min; failed coins go to the "waffler".
usmint.gov press release: final circulating one-cent strike 12 Nov 2025, Philadelphia, after 232 years; cost rose from
1.42 to 3.69 cents per penny; penny remains legal tender. python3 witness/mint/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'This is one of the last pennies America will ever make.', E(1.0, 0.3, 21))]),
    (1, 3.0, [(0.0, N, 'In November 2025, the Mint stopped, after 232 years.', E(0.95))]),
    (2, 1.8, [(0.0, N, "Here's how a coin is born.", E(0.95))]),
    (3, 2.8, [(0.0, N, 'It starts as a metal coil, fifteen hundred feet long.', E(0.9))]),
    (4, 2.8, [(0.0, N, 'A press punches out fourteen thousand blanks every minute.', E(1.0, 0.3, 23))]),
    (5, 2.6, [(0.0, N, 'They bake in a furnace at sixteen hundred degrees,', E(0.95))]),
    (6, 2.4, [(0.0, N, 'then a machine squeezes a rim around the edge.', E(0.9))]),
    (7, 3.0, [(0.0, N, 'Then, BANG! Up to a hundred tons of force stamp the design.', E(1.0, 0.3, 23))]),
    (8, 2.6, [(0.0, N, 'One press can strike seven hundred fifty coins a minute.', E(0.95))]),
    (9, 2.8, [(0.0, N, 'Bad coins get crushed in a machine called the waffler!', E(1.0, 0.3, 21))]),
    (10, 3.0, [(0.0, N, 'So why stop? Each penny cost almost four cents to make.', E(0.95))]),
    (11, 2.8, [(0.0, N, "But don't throw yours away. They're still real money.", E(1.0, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'mint', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'mint', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'America Paid Almost 4 Cents for Every Penny', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
