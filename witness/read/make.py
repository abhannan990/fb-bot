"""Rich or Broke reel 1 (21 Dec 2026): Ronald Read, the Vermont gas-station attendant and janitor who left ~$8M.
Facts (AP/NYT/WSJ 2015 coverage, Brattleboro Reformer): Read (1921-2014) worked ~25 years at a gas station and ~17 years as a part-time
janitor at JCPenney in Brattleboro, Vermont; drove a used Toyota Yaris, fastened his coat with safety pins; bought dividend stocks of
big companies he understood and held them for decades; estate ~$8M; left $4.8M to Brattleboro Memorial Hospital and $1.2M to Brooks
Memorial Library. FB audience is 45+: slower pace, voice 0.97x, plain words.
python3 witness/read/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [   # one thread: the surprise -> who he was -> how he lived -> what he did -> how it grew -> the gift
    (0, 3.2, [(0.1, N, 'This man pumped gas and cleaned floors all his life. He died with eight million dollars.', E(0.9, 0.35, 31))]),
    (1, 3.2, [(0.0, N, 'His name was Ronald Read, from Brattleboro, Vermont.', E(0.8))]),
    (2, 4.0, [(0.0, N, 'He drove a cheap used car, and held his old coat together with safety pins.', E(0.8))]),
    (3, 4.6, [(0.0, N, 'But every month, he quietly bought shares in big, steady companies. And he never sold them.', E(0.85))]),
    (4, 3.6, [(0.0, N, 'Year after year, for decades, the money kept growing. Nobody knew.', E(0.8))]),
    (5, 5.4, [(0.0, N, 'When he died in 2014, aged ninety-two, he left four point eight million dollars to his town hospital, and one point two million to its library.', E(0.85))]),
    (6, 3.0, [(0.0, N, 'The man nobody noticed gave his whole town a gift.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'read', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'read', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "This Janitor Secretly Left $8 Million", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 0.97]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
