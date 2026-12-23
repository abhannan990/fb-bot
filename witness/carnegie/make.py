"""Rich or Broke reel 11 (23 Dec 2026): Andrew Carnegie, the bobbin boy on $1.20 a week who gave almost all of his fortune away. Archive light-table look (engine reels3/carnegie).
Facts: en.wikipedia Andrew Carnegie (emigrated 1848 from Dunfermline; bobbin boy at Anchor Cotton Mills, $1.20 a week, 12-hour days; as a working boy he read books from
Colonel James Anderson's library, opened to working boys; sold Carnegie Steel to J. P. Morgan in 1901 for about $303 million; gave away about $350 million, almost 90 percent
of his fortune; funded some 3,000 libraries; "the man who dies thus rich dies disgraced" (The Gospel of Wealth, 1889); died 1919). python3 witness/carnegie/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.4, [(0.1, N, 'This boy worked in a cotton mill for one dollar twenty a week.', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Andrew Carnegie had no money for books.', E(0.85, 0.35, 7))]),
    (2, 3.2, [(0.0, N, 'But a rich man let working boys borrow his books every Saturday.', E(0.85, 0.35, 7))]),
    (3, 3.4, [(0.0, N, 'Fifty years later, Andrew sold his steel company for three hundred million dollars.', E(0.9, 0.35, 7))]),
    (4, 3.0, [(0.0, N, 'Then he gave almost all of it away.', E(0.85, 0.35, 7))]),
    (5, 3.6, [(0.0, N, 'He paid for about three thousand free libraries, for poor boys like him.', E(0.8, 0.35, 7))]),
    (6, 3.4, [(0.0, N, 'He wrote: the man who dies rich, dies disgraced.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'carnegie', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'carnegie', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Richest Man on the Titanic Couldn't Buy a Seat", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
