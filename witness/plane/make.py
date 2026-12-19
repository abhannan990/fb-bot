"""What If reel: "The Man Who Ate an Airplane". Facts: Wikipedia 'Michel Lotito'; Guinness World Records (Oct 2022 article "The man who ate metal").
Michel Lotito "Monsieur Mangetout" (1950-2007, Grenoble, France), pica. Ate a Cessna 150 cut into small pieces from 1978 to about 1980, about 1 kg of
metal a day; also 18 bicycles, 15 supermarket trolleys, 7 TV sets, 6 chandeliers, 2 beds, a coffin, ~9 tonnes of metal in total. Drank mineral oil and
lots of water with it. Doctors said his stomach and intestine linings were twice as thick as normal. Guinness gave him a brass plaque; he ate it.
Died 2007 of natural causes. Loop line runs into line 1.
python3 witness/plane/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'This man ate an entire airplane.', E(0.9, 0.3, 3))]),
    (1, 3.0, [(0.0, N, 'Michel Lotito cut a small plane into tiny pieces...', E(0.8))]),
    (2, 2.8, [(0.0, N, 'and swallowed about a kilo of metal a day, for two years.', E(0.85, 0.3, 9))]),
    (3, 3.0, [(0.0, N, 'Doctors found his stomach lining was twice as thick as normal.', E(0.85, 0.3, 11))]),
    (4, 2.4, [(0.0, N, 'So the sharp metal passed right through him.', E(0.85, 0.3, 13))]),
    (5, 3.0, [(0.0, N, 'He also ate eighteen bikes, seven TVs, and even a coffin.', E(0.85))]),
    (6, 2.8, [(0.0, N, 'When Guinness gave him a brass plaque, he ate that too.', E(0.9, 0.3, 7))]),
    (7, 2.0, [(0.0, N, 'Yes, this man really...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'plane', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'plane', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Man Who Ate an Airplane', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
