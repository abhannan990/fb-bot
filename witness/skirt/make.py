"""Military Short (19 Dec 2026, tank trick + man in danger): from 1943 German Panzer IVs (and StuGs) carried Schürzen,
5 mm side plates hung away from the hull, mainly against Soviet 14.5 mm anti-tank rifles (PTRD/PTRS) that could pierce the thin
side armour. The bullet hits the plate first, tumbles and loses energy (panzerworld add-on armor; Lone Sentry TTT; Wikipedia Panzer IV).
python3 witness/skirt/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line
    (0, 2.4, [(0.1, N, 'Why did this Panzer wear a steel skirt?', E(0.9, 0.35, 31))]),
    (1, 2.8, [(0.0, N, 'Russian soldiers had anti-tank rifles, two metres long.', E(0.85))]),
    (2, 2.6, [(0.0, N, 'Their bullet could punch through the thin side of a Panzer Four.', E(0.85))]),
    (3, 3.0, [(0.0, N, 'So in nineteen forty-three, the Germans hung thin plates along the sides.', E(0.85))]),
    (4, 2.4, [(0.0, N, 'Just five millimetres of steel, with a gap behind it.', E(0.85))]),
    (5, 2.6, [(0.0, N, 'The bullet hits the skirt first, starts to tumble, and slows down.', E(0.9))]),
    (6, 2.4, [(0.0, N, 'When it reaches the real armour, it bounces off.', E(0.9))]),
    (7, 2.4, [(0.0, N, 'A sheet thinner than a pencil saved the tank.', E(0.9))]),
    (8, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'skirt', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'skirt', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why This Panzer Wore a Steel Skirt', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_lewis', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
