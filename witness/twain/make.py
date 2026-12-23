"""Rich or Broke reel 13 (23 Dec 2026): Mark Twain went bankrupt at 58 and paid every creditor back in full. Archive light-table look (engine reels3/twain).
Facts: Time (2016, Mark Twain's bad business); libertystory.net (Sam Clemens bankruptcy April 1894, age 58, ~$94,000 owed to 96 creditors;
world lecture tour from July 1895 through Australia, New Zealand, Ceylon, India, South Africa; H. H. Rogers: creditors paid "a hundred cents on the dollar" by Jan 1898;
"honor is a harder master than the law"); amusingplanet (Paige compositor: about $300,000 of his money, over 18,000 parts, beaten by the Linotype, no legal obligation to repay in full).
Time: 122 shows in 71 cities. python3 witness/twain/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.4, [(0.1, N, 'Mark Twain was the most famous writer in America. At fifty eight, he was broke.', E(0.9, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'He had put three hundred thousand dollars into a typesetting machine.', E(0.85, 0.35, 7))]),
    (2, 3.0, [(0.0, N, 'A simpler machine beat it. His publishing company failed too.', E(0.85, 0.35, 7))]),
    (3, 3.0, [(0.0, N, 'In eighteen ninety four, he went bankrupt, owing ninety six people.', E(0.85, 0.35, 7))]),
    (4, 3.0, [(0.0, N, 'He did not have to pay them all back. He did anyway.', E(0.8, 0.35, 7))]),
    (5, 3.4, [(0.0, N, 'He sailed around the world, telling jokes on stage in city after city.', E(0.8, 0.35, 7))]),
    (6, 3.6, [(0.0, N, 'By eighteen ninety eight, every person was paid in full. Honor, he said, is a harder master than the law.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'twain', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'twain', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Did Mark Twain Go Broke at 58?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
