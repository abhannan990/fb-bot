"""Rich or Broke reel 5 (22 Dec 2026): Charles Ponzi. Archive light-table look (engine reels3/ponzi).
Facts (en.wikipedia Charles Ponzi, citing Zuckoff 2005): promised 50% profit in 45 days via postal reply coupons bought abroad; paid earlier investors with later investors' money;
making $250,000 a day in July 1920; during the run he paid out $2 million in 3 days, handed coffee and doughnuts to the crowd, many left their money with him;
collapsed August 1920; name became 'Ponzi scheme'; deported 1934; died in the charity ward of a Rio de Janeiro hospital in 1949, left an estate of $75.
python3 witness/ponzi/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 4.0, [(0.0 if 0 else 0.1, N, 'In nineteen twenty, this man made two hundred and fifty thousand dollars a day.', E(0.95, 0.35, 31))]),
    (1, 3.8, [(0.0 if 1 else 0.1, N, 'Charles Ponzi promised Boston fifty percent profit, in forty-five days.', E(0.8, 0.35, 7))]),
    (2, 3.8, [(0.0 if 2 else 0.1, N, 'He said the profit came from postage coupons, bought in other countries.', E(0.8, 0.35, 7))]),
    (3, 3.8, [(0.0 if 3 else 0.1, N, 'In truth, he paid old investors with new investors money.', E(0.85, 0.35, 7))]),
    (4, 5.0, [(0.0 if 4 else 0.1, N, 'When panic hit, he handed the crowd coffee and doughnuts. Many kept their money with him.', E(0.9, 0.35, 7))]),
    (5, 4.4, [(0.0 if 5 else 0.1, N, 'Weeks later, it all collapsed. His name became the word for it. A Ponzi scheme.', E(0.85, 0.35, 7))]),
    (6, 3.6, [(0.0 if 6 else 0.1, N, 'He died poor in Brazil. He left seventy-five dollars.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ponzi', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'ponzi', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Made $250,000 a Day. He Died With $75.', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
