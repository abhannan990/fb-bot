"""Rich or Broke reel 9 (22 Dec 2026): John Jacob Astor IV, richest man on the Titanic, could not buy a seat. Archive light-table look (engine reels3/astor).
Facts: en.wikipedia John Jacob Astor IV (richest passenger aboard Titanic, net worth roughly $87 million; helped his pregnant wife Madeleine into lifeboat 4;
asked to join her, Second Officer Lightoller refused: no men until the women and children were loaded; he did not protest, kissed his wife and said he would
follow in another boat; body recovered 22 April 1912 by the Mackay-Bennett with $2,440 in notes; son Vincent claimed his gold pocket watch and wore it
for the rest of his life). python3 witness/astor/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.6, [(0.1, N, 'He was the richest man on the Titanic. And money could not buy him a seat.', E(0.95, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'John Jacob Astor was worth about eighty-seven million dollars.', E(0.85, 0.35, 7))]),
    (2, 3.6, [(0.0, N, 'When the ship began to sink, he helped his pregnant wife into lifeboat four.', E(0.85, 0.35, 7))]),
    (3, 3.6, [(0.0, N, 'He asked to go with her. The officer said no. Women and children first.', E(0.9, 0.35, 7))]),
    (4, 3.6, [(0.0, N, 'Astor did not argue. He kissed her, and said he would take another boat.', E(0.8, 0.35, 7))]),
    (5, 3.6, [(0.0, N, 'A week later, his body was found. In his pocket, over two thousand dollars in cash.', E(0.8, 0.35, 7))]),
    (6, 3.4, [(0.0, N, 'His son kept his gold watch, and wore it for the rest of his life.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'astor', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'astor', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Richest Man on the Titanic Couldn't Buy a Seat", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
