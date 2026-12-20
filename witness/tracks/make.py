"""Military Short 14 (20 Dec 2026, danger vs tank, US crews): "Why Sherman Crews Welded Spare Tracks to Their Tanks".
Facts (We Are The Mighty / Sandboxx "5 types of extra armor added to tanks during WWII"): Sherman crews welded spare track links to the
hull front, sides and turret; track steel was not armour-grade and "offered little, if any, additional protection"; the extra weight
strained the suspension and drivetrain. Threats: German anti-tank guns and the Panzerfaust.
python3 witness/tracks/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/tracks/src/shots.js
BEATS = [   # rule 0: hook -> problem -> trick steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'Why did Sherman crews weld spare tracks onto their tanks?', E(0.9, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'One German Panzerfaust could punch through the front.', E(0.9))]),
    (2, 2.6, [(0.0, N, 'So crews grabbed spare track links, and welded them on.', E(0.9))]),
    (3, 2.2, [(0.0, N, 'More steel, they thought, more chances to live.', E(0.85))]),
    (4, 2.2, [(0.0, N, 'But track steel was soft. Not real armour.', E(0.9))]),
    (5, 2.8, [(0.0, N, 'It gave little protection, and the extra weight wore the tank out.', E(0.85))]),
    (6, 2.0, [(0.0, N, 'Crews kept welding it on anyway.', E(0.85))]),
    (7, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'tracks', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'tracks', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why Sherman Crews Welded Spare Tracks to Their Tanks", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
