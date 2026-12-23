"""Military Short (23 Dec 2026): the T26E4 Super Pershing, the one US tank that wore armour cut from a German Panther (feeling: surprise / ingenuity).
Facts: en.wikipedia T26E4 Super Pershing (T15E1 90 mm gun developed to match the King Tiger's 88; only one sent to Europe, 3rd Armored Division;
crew added an 80 mm plate from a Panther upper glacis over the whole mantlet and two 38 mm boiler plates on the hull front; ~5 t added, so a ~1,000 kg
turret bustle was welded on as a counterweight; 4 April 1945 gunner John P. Irwin destroyed a German tank (maybe a Jagdpanther) at 1,500 yd;
last photographed in a vehicle dump in Kassel, most likely scrapped). python3 witness/spersh/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: surprise -> a US crew armoured their tank with a German one
    (0, 3.4, [(0.1, N, 'This American tank wore armour cut from a German tank.', E(0.95, 0.35, 31))]),
    (1, 3.6, [(0.0, N, 'In nineteen forty-five, the US Army sent one Super Pershing to fight King Tigers.', E(0.85))]),
    (2, 3.4, [(0.0, N, 'Its crew wanted more armour. So they cut the front plate off a wrecked Panther,', E(0.9))]),
    (3, 2.6, [(0.0, N, 'and welded it right over their gun.', E(0.9))]),
    (4, 3.6, [(0.0, N, 'So heavy at the front, they welded a one-ton box on the back to balance it.', E(0.85))]),
    (5, 3.0, [(0.0, N, 'In April, it hit a German tank fifteen hundred yards away.', E(0.85))]),
    (6, 3.4, [(0.0, N, 'There was only ever one. After the war, it ended in a scrap yard.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'spersh', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'spersh', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Lucky Shot That Captured a Tiger Tank", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
