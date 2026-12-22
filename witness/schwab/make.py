"""Rich or Broke reel 10 (22 Dec 2026): Charles M. Schwab, the steel king who lived in a 75-room mansion and died in debt. Archive light-table look (engine reels3/schwab).
Facts: en.wikipedia Charles M. Schwab (began as a stake-driver in the engineering corps of Carnegie's Edgar Thomson Steel Works; president of Carnegie Steel in 1897
at 35; first president of US Steel; built Bethlehem Steel into the second-largest US steel maker; fortune estimated $25-40 million mostly spent before the Depression;
$7 million 75-room house "Riverside" on a full block of the Upper West Side; $100,000 private rail car "Loretto"; Monte Carlo gambling; the 1929 crash finished it;
died 18 Sept 1939 over $300,000 in debt; Mayor La Guardia rejected the house as a mayoral residence, too grandiose; razed). python3 witness/schwab/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.6, [(0.1, N, 'He lived in a seventy-five room mansion. He died three hundred thousand dollars in debt.', E(0.95, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Charles Schwab, the steel king, started out driving stakes at a steel works.', E(0.85, 0.35, 7))]),
    (2, 3.6, [(0.0, N, 'At thirty-five, he ran Carnegie Steel. Then he built Bethlehem Steel.', E(0.85, 0.35, 7))]),
    (3, 3.0, [(0.0, N, 'His fortune reached forty million dollars.', E(0.9, 0.35, 7))]),
    (4, 3.6, [(0.0, N, 'And he spent it. A private train car. Gambling in Monte Carlo.', E(0.85, 0.35, 7))]),
    (5, 3.6, [(0.0, N, 'Then the crash of nineteen twenty-nine took the rest. He died in debt.', E(0.8, 0.35, 7))]),
    (6, 3.4, [(0.0, N, 'Nobody wanted his mansion. Not even the mayor. It was torn down.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'schwab', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'schwab', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Richest Man on the Titanic Couldn't Buy a Seat", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
