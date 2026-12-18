"""Military Short (18 Dec 2026, tank trick + one man in danger): "Why Tiger Tanks Wore a Coat of Paste".
Facts (Wikipedia Zimmerit, Tank Museum "Zimmerit and Why"): Germany fielded hand-placed magnetic anti-tank mines
(Hafthohlladung) and feared the Allies would copy them. From late 1943 factories coated German tanks (Tiger included)
in Zimmerit paste, combed into ridges, about 5 mm thick on vertical plates, so a magnet could not grip the steel.
The Allies hardly ever used magnetic mines. Coating stopped in September 1944.
python3 witness/zimm/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'Slap a magnetic mine on this Tiger tank, and it falls right off.', E(0.9, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'Germany built mines that stick to steel with magnets.', E(0.85))]),
    (2, 2.6, [(0.0, N, 'Then they got scared. What if the enemy copied them?', E(0.85))]),
    (3, 3.0, [(0.0, N, 'So from late nineteen forty-three, new tanks got a coat of paste.', E(0.85))]),
    (4, 2.6, [(0.0, N, 'Workers combed it into ridges, five millimetres thick.', E(0.85))]),
    (5, 2.6, [(0.0, N, 'Now the magnet sits too far from the steel to grip.', E(0.85))]),
    (6, 2.8, [(0.0, N, 'The twist? The Allies almost never used magnetic mines.', E(0.9))]),
    (7, 2.8, [(0.0, N, 'Germany armoured its tanks against its own weapon.', E(0.85))]),
    (8, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'zimm', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'zimm', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Tiger Tanks Wore a Coat of Paste', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
