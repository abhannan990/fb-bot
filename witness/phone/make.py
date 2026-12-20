"""Military Short (20 Dec 2026, US crews first: 53 % of viewers in the USA): "Why Marines Had a Phone on the Back of Their Tanks".
Facts (Wikipedia Tank phone): first US tanks with phones = M4 Shermans at Bougainville 1943; field telephones on the rear, typically in
ammunition cans, linked to the internal intercom (also Tarawa, Iwo Jima). Buttoned-up crews could barely see, so infantry directed fire
using the gun's direction as a reference (up/down/left/right corrections).
python3 witness/phone/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: hook -> problem -> trick steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'This Marine picked up a phone on the back of a tank.', E(0.9, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'Inside, the crew was sealed in and could barely see.', E(0.85))]),
    (2, 3.0, [(0.0, N, 'So from nineteen forty-three, Marines bolted a field phone to the back of their Shermans.', E(0.85))]),
    (3, 2.6, [(0.0, N, 'Often inside an old ammo can, wired to the crew intercom.', E(0.85))]),
    (4, 2.2, [(0.0, N, 'Now he talked straight to the commander.', E(0.85))]),
    (5, 2.8, [(0.0, N, 'Using the big gun as a pointer. Left. Up. Fire.', E(0.9))]),
    (6, 2.4, [(0.0, N, 'The Marine became the tank\'s eyes.', E(0.85))]),
    (7, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'phone', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'phone', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Marines Had a Phone on the Back of Their Tanks', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
