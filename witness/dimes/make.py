"""Rich or Broke reel 4 (22 Dec 2026): John D. Rockefeller handed out dimes. Archive light-table look (engine reels3/dimes).
Facts (en.wikipedia John D. Rockefeller citing Chernow 1998 pp. 613-614): known in later life for giving dimes to adults and nickels to children wherever he went;
even gave dimes to wealthy men such as Harvey Firestone; donated about $530 million in total; Standard Oil founder, richest American of his time.
python3 witness/dimes/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.4, [(0.0 if 0 else 0.1, N, 'The richest man in America walked around, handing out dimes.', E(0.95, 0.35, 31))]),
    (1, 3.4, [(0.0 if 1 else 0.1, N, 'John D. Rockefeller made his fortune in oil.', E(0.8, 0.35, 7))]),
    (2, 4.6, [(0.0 if 2 else 0.1, N, 'In old age, wherever he went, he gave dimes to adults, and nickels to children.', E(0.85, 0.35, 7))]),
    (3, 4.0, [(0.0 if 3 else 0.1, N, 'He even gave dimes to other rich men, like the tire maker Harvey Firestone.', E(0.9, 0.35, 7))]),
    (4, 4.0, [(0.0 if 4 else 0.1, N, 'In total, he gave away about five hundred and thirty million dollars.', E(0.8, 0.35, 7))]),
    (5, 3.4, [(0.0 if 5 else 0.1, N, 'But people still remember the dimes.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'dimes', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'dimes', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Richest Man in America Handed Out Dimes', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
