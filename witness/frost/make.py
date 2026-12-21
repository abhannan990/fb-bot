"""Military Short (21 Dec 2026, real-look standard + rewatch rule 21): German crews lit fires under their own tanks, Russia, winter 1941.
Facts: en.wikipedia Battle of Moscow (Jukes 2002 p.32): German army without winter equipment; "frozen grease had to be removed from every
loaded shell and vehicles had to be heated for hours before use"; Soviets better prepared. Guderian, Panzer Leader: fires had to be lit
beneath the tanks to start the engines; temperatures to about -40. Operation Barbarossa was planned to win before winter (no winter kit issued).
Tank = Panzer IV (no Tigers in 1941). python3 witness/frost/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: disbelief (fire under a tank full of fuel) -> irony payoff; ending hold on the fire
    (0, 2.8, [(0.1, N, "These German soldiers are lighting a fire under their own tank. Here's why.", E(1.0, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'Russia, winter nineteen forty-one. Forty degrees below zero.', E(0.9))]),
    (2, 3.4, [(0.0, N, 'The engine oil froze thick as tar. The engines would not turn.', E(0.9))]),
    (3, 3.6, [(0.0, N, 'So every morning, crews lit fires under their tanks, and waited for hours.', E(0.9))]),
    (4, 2.4, [(0.0, N, 'Right under the fuel and the shells.', E(1.0))]),
    (5, 3.6, [(0.0, N, 'Even the grease on every shell froze, and had to be scraped off by hand.', E(0.85))]),
    (6, 3.6, [(0.0, N, 'This was the army that planned to win before winter came.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'frost', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'frost', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "German Crews Lit Fires Under Their Own Tanks", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
