"""Military Short (18 Dec 2026, tank crew trick + one man in danger): "The Secret Door in the Floor of a Sherman Tank".
Facts: the M4 Sherman had an escape hatch in the hull floor behind the assistant driver / bow gunner's seat (theshermantank.com,
Wikipedia M4 Sherman); crews used it when the top hatches were under fire, then sheltered under the hull. The film Fury (2014) shows
a crewman escaping through it and hiding under the tank.
python3 witness/hatch/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line
    (0, 2.6, [(0.15, N, 'Bullets were hitting every hatch on top. So he left through the floor.', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Normandy, nineteen forty-four. A Sherman tank is hit, and it starts to burn.', E(0.85))]),
    (2, 2.4, [(0.0, N, 'The hatches on top face the enemy guns.', E(0.85))]),
    (3, 2.6, [(0.0, N, 'But under the bow gunner, there is a door in the floor.', E(0.85))]),
    (4, 2.6, [(0.0, N, 'He pulls the lever. The hatch drops into the mud.', E(0.85))]),
    (5, 2.8, [(0.0, N, 'He slides out, under thirty tonnes of steel.', E(0.85))]),
    (6, 2.6, [(0.0, N, 'Now the whole tank is his shield.', E(0.85))]),
    (7, 2.8, [(0.0, N, 'He crawls to the ditch behind it, out of sight.', E(0.85))]),
    (8, 3.2, [(0.0, N, 'The movie Fury shows this exact escape hatch.', E(0.85))]),
    (9, 2.0, [(0.0, N, 'Because in that tank,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hatch', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'hatch', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Secret Door in the Floor of a Sherman Tank', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_fable', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
