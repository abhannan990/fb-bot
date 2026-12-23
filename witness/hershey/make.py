"""Rich or Broke reel 12 (23 Dec 2026): Milton Hershey, who left school after fourth grade and gave most of his fortune to a free school for orphan boys. Archive light-table look (engine reels3/hershey).
Facts: en.wikipedia Milton S. Hershey (no schooling beyond the fourth grade, left school 1871 for a printer's apprenticeship; first confectionery business Philadelphia 1876;
New York business closed 1886; Lancaster Caramel Company sold in 1900 for $1 million, which funded the Hershey Chocolate Company, first Hershey bar 1900;
married Catherine "Kitty" Sweeney 1898, no children; Hershey Industrial School deed of trust 1909 for orphans, now Milton Hershey School;
1918 transferred most of his assets, including control of the company, to the school trust; died 1945). python3 witness/hershey/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.4, [(0.1, N, 'He left school after the fourth grade. Then he gave his fortune to a school.', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Milton Hershey\'s first two candy shops closed.', E(0.85, 0.35, 7))]),
    (2, 3.4, [(0.0, N, 'Then he made caramels, and sold that company for one million dollars.', E(0.85, 0.35, 7))]),
    (3, 3.0, [(0.0, N, 'He used the money to make chocolate bars.', E(0.9, 0.35, 7))]),
    (4, 3.0, [(0.0, N, 'He and his wife Kitty never had children.', E(0.8, 0.35, 7))]),
    (5, 3.4, [(0.0, N, 'So in nineteen oh nine, they opened a free school for orphan boys.', E(0.8, 0.35, 7))]),
    (6, 3.6, [(0.0, N, 'Nine years later, he gave most of his fortune to that school. It still runs today.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hershey', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'hershey', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Richest Man on the Titanic Couldn't Buy a Seat", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
