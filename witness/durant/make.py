"""Rich or Broke reel 8 (22 Dec 2026): Billy Durant founded General Motors and ended up running a bowling alley. Archive light-table look (engine reels3/durant).
Facts: en.wikipedia William C. Durant (Flint Road Cart Co. 1886 with Dort, $2,000 start-up grew to a $2 million company; GM founded 16 Sep 1908;
lost control 1910 and finally 1920; bankrupt by 1936; opened a bowling alley in Flint; died 1947); gm.com/heritage/durant (millionaire at 40; 1920 he tried
to hold up GM stock, "Six months later, his $90 million was all gone"; opened a bowling alley at 78); Jalopnik (North Flint Recreation, 1940; GM CEO
Alfred P. Sloan and the Chrysler family covered his bills). python3 witness/durant/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.6, [(0.1, N, 'He founded General Motors. And he ended up running a bowling alley.', E(0.95, 0.35, 31))]),
    (1, 4.0, [(0.0, N, 'Billy Durant started with two thousand dollars, and built the biggest carriage company in America.', E(0.85, 0.35, 7))]),
    (2, 3.4, [(0.0, N, 'Then he bet on cars. In nineteen oh eight, he created General Motors.', E(0.85, 0.35, 7))]),
    (3, 2.6, [(0.0, N, 'He was worth about ninety million dollars.', E(0.9, 0.35, 7))]),
    (4, 5.0, [(0.0, N, "In nineteen twenty, GM's stock began to fall. He borrowed money to hold it up. Six months later, all ninety million was gone.", E(0.9, 0.35, 7))]),
    (5, 3.4, [(0.0, N, 'At seventy-eight, he opened a bowling alley in Flint, hoping to start again.', E(0.8, 0.35, 7))]),
    (6, 3.6, [(0.0, N, "He died almost broke. GM's new boss quietly helped pay his bills.", E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'durant', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'durant', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Founded General Motors. Then He Ran a Bowling Alley.', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
