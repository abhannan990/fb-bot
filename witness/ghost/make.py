"""Military Short (22 Dec 2026): the Ghost Army's rubber Sherman, Normandy 1944 (feeling: laugh).
Facts: en.wikipedia Ghost Army (23rd Headquarters Special Troops, 1,100 men; inflatable tanks; many were artists from New York and
Philadelphia art schools; sonic deception: recorded armor sounds played to the enemy); Smithsonian "When an Army of Artists Fooled Hitler"
(two Frenchmen on bicycles saw four GIs lift a 40-ton Sherman (we say thirty: an M4 weighs about 30 t); told "The Americans are very strong"). python3 witness/ghost/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: laugh -> the punchline calls back to the opening image
    (0, 3.6, [(0.1, N, 'France, 1944. Two Frenchmen on bicycles watched four American soldiers lift a thirty-ton Sherman tank.', E(1.0, 0.35, 31))]),
    (1, 2.4, [(0.0, N, 'With their bare hands.', E(0.9))]),
    (2, 3.0, [(0.0, N, 'Because the tank was made of rubber. It was a balloon.', E(0.95))]),
    (3, 3.4, [(0.0, N, 'These men were the Ghost Army. Many of them were artists from art schools.', E(0.9))]),
    (4, 3.6, [(0.0, N, 'Overnight they pumped up fake tanks and played recorded tank sounds through loudspeakers.', E(0.9))]),
    (5, 3.0, [(0.0, N, 'German scouts saw an armored division that was not there.', E(0.9))]),
    (6, 3.4, [(0.0, N, 'And the two Frenchmen? A soldier just told them, Americans are very strong.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ghost', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'ghost', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Four GIs Lifted a 30-Ton Sherman", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
