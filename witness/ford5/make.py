"""Rich or Broke reel 6 (22 Dec 2026): Henry Ford's $5 day. Archive light-table look (engine reels3/ford5).
Facts (en.wikipedia Henry Ford): 5 Jan 1914 Ford raised daily wages from $2.34 to $5.00 and cut shifts from 9 to 8 hours; instead of constant turnover
the best mechanics in Detroit flocked to Ford (Nevins); Ford claimed turnover fell from 31.9% in 1913 to 1.4% in 1915.
Quote: Ford, My Life and Work (1922): "The payment of five dollars a day for an eight-hour day was one of the finest cost-cutting moves we ever made."
python3 witness/ford5/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.6, [(0.0 if 0 else 0.1, N, 'In nineteen fourteen, Henry Ford more than doubled his workers pay. To save money.', E(0.95, 0.35, 31))]),
    (1, 4.0, [(0.0 if 1 else 0.1, N, 'His factory paid two dollars and thirty-four cents a day, for nine hours on the line.', E(0.8, 0.35, 7))]),
    (2, 4.0, [(0.0 if 2 else 0.1, N, 'The work was so dull, men kept quitting. He had to hire and train new ones, again and again.', E(0.8, 0.35, 7))]),
    (3, 3.4, [(0.0 if 3 else 0.1, N, 'So Ford paid five dollars, for an eight-hour day.', E(0.85, 0.35, 7))]),
    (4, 4.4, [(0.0 if 4 else 0.1, N, 'The best mechanics in Detroit came to him. Almost nobody quit anymore.', E(0.85, 0.35, 7))]),
    (5, 4.4, [(0.0 if 5 else 0.1, N, 'Ford later called the raise one of the finest cost-cutting moves he ever made.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ford5', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'ford5', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Doubled His Workers Pay to Save Money', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
