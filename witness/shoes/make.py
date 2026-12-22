"""Military Short (22 Dec 2026, winter real look): German tanks sank in the Russian snow, T-34s did not.
Facts: en.wikipedia T-34 (wide tracks gave superior off-road performance; Guderian on its superiority); T-34/76 track width 550 mm;
en.wikipedia Panzer IV (Ausf F track widened from 380 to 400 mm to reduce ground pressure; ice sprags); Ostketten ("east tracks"):
German track extensions/wider tracks for Panzer III/IV and StuG on the Eastern Front, 1943-44. python3 witness/shoes/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: "so simple" -> payoff (even Panzers needed bigger shoes)
    (0, 2.8, [(0.1, N, 'In the Russian snow, this German tank sank. The Soviet T-34 drove right over.', E(1.0, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'The difference was under the tank. The tracks.', E(0.9))]),
    (2, 3.4, [(0.0, N, 'A Panzer Four had tracks forty centimetres wide. The T-34 had fifty-five.', E(0.9))]),
    (3, 3.6, [(0.0, N, 'Wider tracks spread the same weight over more snow, like snowshoes.', E(0.9))]),
    (4, 3.4, [(0.0, N, 'So the T-34 pressed down softer, and stayed on top.', E(0.95))]),
    (5, 3.4, [(0.0, N, 'The Germans noticed. They bolted wider tracks onto their tanks, called east tracks.', E(0.85))]),
    (6, 3.6, [(0.0, N, 'In Russia, even the Panzers had to wear bigger shoes.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'shoes', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'shoes', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "German Tanks Sank in the Snow. T-34s Didn't.", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
