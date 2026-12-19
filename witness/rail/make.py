"""Military Short (19 Dec 2026, same shape as the Zimmerit winner): "Why Tiger Crews Ripped Off Their Own Tracks".
Facts (Tank Museum "Two Widths of Track"): Tiger I 3547 mm wide on 725 mm battle tracks; Berne loading gauge max 3150 mm.
For rail the battle tracks and the 8 outermost road wheels per side came off, 520 mm transport tracks went on -> 3142 mm (8 mm spare),
SSyms wagon. Reversed at the destination; narrow tracks raise ground pressure (sink in soft ground).
python3 witness/rail/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: hook -> problem -> trick steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'Tiger crews ripped the tracks off their own tank.', E(0.9, 0.35, 31))]),
    (1, 2.2, [(0.0, N, 'The Tiger was too wide for a train.', E(0.85))]),
    (2, 3.0, [(0.0, N, 'Three and a half metres. European railways allowed three point one five.', E(0.85))]),
    (3, 2.8, [(0.0, N, 'So before every train ride, the crew pulled off the wide battle tracks,', E(0.85))]),
    (4, 2.2, [(0.0, N, 'and eight wheels from each side.', E(0.85))]),
    (5, 2.8, [(0.0, N, 'Then they fitted thin travel tracks, only fifty-two centimetres wide.', E(0.85))]),
    (6, 2.8, [(0.0, N, 'Now it fit the train with eight millimetres to spare.', E(0.9))]),
    (7, 3.0, [(0.0, N, 'At the station, they swapped it all back. Thin tracks sink in mud.', E(0.85))]),
    (8, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'rail', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'rail', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Tiger Crews Ripped Off Their Own Tracks', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
