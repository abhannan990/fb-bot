"""Rich or Broke reel 14 (23 Dec 2026): Walt Disney went bankrupt at 21, lost his hit character Oswald, and drew a mouse on the train home. Archive light-table look (engine reels3/disney).
Facts: National Archives at Kansas City (Laugh-O-Gram Films, Inc. bankruptcy 1923, signed by Walter E. Disney as president; he then moved to California);
biography.com 'Walt Disney failures' ($40 when he left for Los Angeles; his producer took Oswald the Lucky Rabbit and his team of animators);
history.com '7 things you might not know about Walt Disney' (Oswald series from 1927; lost the rights in 1928; began developing the mouse on the 1928 train trip
from New York to Los Angeles; Mickey debuted in Steamboat Willie, 1928). Born December 1901. python3 witness/disney/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.4, [(0.1, N, 'At twenty one, Walt Disney\'s first cartoon studio went bankrupt.', E(0.9, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'He went to Hollywood with forty dollars, and started again.', E(0.85, 0.35, 7))]),
    (2, 3.0, [(0.0, N, 'He made a hit cartoon: Oswald the Lucky Rabbit.', E(0.85, 0.35, 7))]),
    (3, 3.4, [(0.0, N, 'Then in nineteen twenty eight, his producer took Oswald, and his animators too.', E(0.85, 0.35, 7))]),
    (4, 2.6, [(0.0, N, 'Disney did not own his own cartoon.', E(0.8, 0.35, 7))]),
    (5, 3.4, [(0.0, N, 'On the train home, he started drawing a new character. A mouse.', E(0.8, 0.35, 7))]),
    (6, 3.0, [(0.0, N, 'Later that year, the whole world met Mickey Mouse.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'disney', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.4) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'disney', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Lost His Hit Cartoon. So He Drew a Mouse.', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
