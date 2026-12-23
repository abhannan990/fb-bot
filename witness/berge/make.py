"""Military Short (23 Dec 2026): why Tiger crews were not allowed to tow each other, and the Bergepanther (feeling: tension -> relief, the tank that brings tanks home).
Facts: The Tank Museum, 'The Mystery of the Tiger Recovery Vehicle' (David Fletcher: a Tiger towing another was not condoned except in an emergency, the transmission
would not stand it; POW report: "expressly forbidden, except in an emergency"; two tanks rescuing one often meant losing all three to gearbox failure; two or three
18-ton Famo half-tracks coupled together). historyofwar.org 'Bergepanther' (Tigers/Panthers too heavy for one Famo; shortage of towing vehicles lost many repairable
tanks in the retreat; Bergepanther from summer 1943, no turret gun, 40-ton winch, rear earth spade, about 300 built). Tiger I about 57 t. python3 witness/berge/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # tension -> relief: the tank with no gun that brings tanks home
    (0, 3.6, [(0.1, N, 'This Tiger broke down. Its crew was not allowed to tow it with another Tiger.', E(0.9, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'It weighed almost sixty tons, and the gearbox could not take the strain.', E(0.85))]),
    (2, 2.8, [(0.0, N, 'Two Tigers pulling one could leave all three broken.', E(0.85))]),
    (3, 3.0, [(0.0, N, 'So crews chained up two or three of the biggest half-tracks instead.', E(0.85))]),
    (4, 3.2, [(0.0, N, 'There were never enough. Many tanks that could be fixed were lost in the retreat.', E(0.8))]),
    (5, 3.0, [(0.0, N, 'So Germany built a tank with no gun, just a forty-ton winch.', E(0.85))]),
    (6, 3.0, [(0.0, N, 'The Bergepanther. Its only job was to bring tanks home.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'berge', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'berge', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why Tiger Crews Couldn't Tow Each Other", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
