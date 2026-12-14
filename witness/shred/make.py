"""AH MARKETS Short: "What Happens to Worn-Out Money?" (~38 s).
Facts: Fed cash offices check every deposited note with sensor machines (tears, holes, dirt, writing, missing security
features); suspected fakes go to handlers / Secret Service; unfit notes are shredded on the spot (Boston Fed 2019).
~5,000 tons of unfit US currency removed per year (frbservices Fed360 currency facts; Boston Fed: 5,287 tons, 86% recycled).
Lifespan: $1 ~5.8 years, $100 ~15 years. Shreds: New Orleans -> compost for urban gardens; Salt Lake City -> burned to cure
cement; Boston -> incinerator in Saugus making electricity. python3 witness/shred/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'Every year, America shreds five thousand tons of its own money.', E(0.85, 0.35, 21))]),
    (1, 2.0, [(0.0, N, "Here's where your old dollar goes.", E(0.8))]),
    (2, 3.0, [(0.0, N, 'At a Federal Reserve bank, every bill goes through a machine.', E(0.7))]),
    (3, 2.6, [(0.0, N, 'Sensors check it for tears, holes, dirt, and writing.', E(0.75))]),
    (4, 2.8, [(0.0, N, 'Fake bills get pulled out, and handed to experts.', E(0.85))]),
    (5, 2.6, [(0.0, N, 'Too worn out? It gets shredded, right there on the spot.', E(0.9, 0.35, 23))]),
    (6, 3.4, [(0.0, N, 'A one dollar bill lasts about six years. A hundred, about fifteen.', E(0.75))]),
    (7, 3.0, [(0.0, N, 'And the shreds? In New Orleans, they became compost for gardens.', E(0.8))]),
    (8, 2.4, [(0.0, N, 'In Boston, they were burned to make electricity.', E(0.8))]),
    (9, 2.4, [(0.0, N, 'And in Salt Lake City, they helped make cement.', E(0.8))]),
    (10, 3.4, [(0.0, N, 'So your dollar never really dies. It might just end up growing tomatoes.', E(0.9, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'shred', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'shred', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens to Worn-Out Money', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
