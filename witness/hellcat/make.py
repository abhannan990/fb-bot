"""Military Short 11 (20 Dec 2026, US crews first): "Why America's Fastest Tank Had No Roof" (M18 Hellcat).
Facts (Wikipedia M18 Hellcat): 55 mph on road; armour 4.8-25.4 mm (turret sides 12.7 mm, about half an inch), small-arms protection only;
open-top turret = great visibility for ambush, but exposed to snipers, grenades and shell fragments; Arracourt Sep 1944: 704th TD Bn
39 German tanks for 4 M18s lost, Sgt Henry R. Hartman's M18 knocked out six, most of them Panthers.
python3 witness/hellcat/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/hellcat/src/shots.js
BEATS = [   # rule 0: hook -> problem -> trick steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'This American tank had no roof, and armour as thin as a book.', E(0.9, 0.35, 31))]),
    (1, 2.4, [(0.0, N, 'One German tank shell could punch right through it.', E(0.85))]),
    (2, 2.8, [(0.0, N, 'So the M18 Hellcat traded armour for speed. Fifty-five miles an hour.', E(0.9))]),
    (3, 2.2, [(0.0, N, 'With no roof, the crew could see everything.', E(0.85))]),
    (4, 2.8, [(0.0, N, 'Hide. Fire first. Then race away before the enemy could turn.', E(0.9))]),
    (5, 3.0, [(0.0, N, 'At Arracourt, one Hellcat knocked out six German tanks.', E(0.9))]),
    (6, 2.2, [(0.0, N, 'But a grenade could drop straight in.', E(0.85))]),
    (7, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hellcat', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'hellcat', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why America's Fastest Tank Had No Roof", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_lewis', 1.1]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
