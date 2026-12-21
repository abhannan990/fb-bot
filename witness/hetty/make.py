"""Rich or Broke sample 2 (21 Dec 2026): Hetty Green (1834-1916), "richest woman in America", archive light-table look.
Facts (en.wikipedia Hetty Green, citing Wallach 2012 / Slack 2004 / NYT 1916): born New Bedford MA 1834; wore a single black dress until
worn out; after 1898 lived in small Hoboken flats mainly to avoid New York property tax; "I buy when things are low and nobody wants
them"; amassed cash before the Panic of 1907, wrote New York City a check for $1.1 million (took short-term revenue bonds); died 1916,
estate est. $100-200 million; daughter Sylvia died 1951 leaving ~$200M, giving all but $1,388,000 to 64 colleges, churches, hospitals
and other charities.
python3 witness/hetty/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [   # one thread: the surprise -> who -> how she lived -> her rule -> 1907 payoff -> fortune -> twist (it was given away)
    (0, 3.4, [(0.1, N, 'The richest woman in America wore one black dress, until it fell apart.', E(0.9, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'Hetty Green. New Bedford, Massachusetts.', E(0.75))]),
    (2, 4.2, [(0.0, N, "She rented tiny flats in Hoboken, just to dodge New York's property tax.", E(0.8))]),
    (3, 3.8, [(0.0, N, 'Her secret: buy when nobody wants it. Keep cash ready.', E(0.85))]),
    (4, 6.4, [(0.0, N, 'In the Panic of nineteen-oh-seven, New York City needed cash. She loaned the city one point one million dollars.', E(0.9))]),
    (5, 2.8, [(0.0, N, 'She died worth over one hundred million.', E(0.8))]),
    (6, 5.0, [(0.0, N, 'And her daughter gave almost all of it away, to sixty-four colleges, churches and hospitals.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hetty', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'hetty', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Richest Woman Who Wore One Dress", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
