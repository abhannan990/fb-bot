"""Military Short (22 Dec 2026): why tank crews stopped sleeping under their tanks, Normandy 1944 (feeling: dread).
Facts: Max Hastings, Overlord (1984), ch. 'From the beachhead to the front': most crews slept under a tarpaulin stretched from the hull;
'Some felt safer lying under the tank itself, although enthusiasm for this practice diminished when the bad weather came: a number of men
were found in the morning crushed by the vast weight of steel subsiding into the soft ground as they slept.' M4 Sherman ~30 t.
python3 witness/sleep/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: dread -> the roof that saved them is the thing that kills them
    (0, 3.8, [(0.1, N, 'Normandy, nineteen forty-four. Every night, German shells fell on the tank crews.', E(0.9, 0.35, 31))]),
    (1, 3.6, [(0.0, N, 'So some crews crawled under their tanks to sleep. Thirty tons of steel made a perfect roof.', E(0.85))]),
    (2, 2.2, [(0.0, N, 'Then the rain came, and did not stop.', E(0.9))]),
    (3, 3.0, [(0.0, N, 'Night after night, the ground under the tanks turned to mud.', E(0.9))]),
    (4, 3.0, [(0.0, N, 'And while the men slept, the steel above them slowly sank.', E(0.9))]),
    (5, 3.0, [(0.0, N, 'In the morning, some were found crushed under their own tank.', E(0.8))]),
    (6, 3.4, [(0.0, N, 'After that, most crews slept beside their tank, under a sheet of canvas.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sleep', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'sleep', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why Tank Crews Stopped Sleeping Under Their Tanks", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
