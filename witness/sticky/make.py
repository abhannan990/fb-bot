"""Military Short (22 Dec 2026): the British sticky bomb (No. 74 ST grenade) that stuck to its own soldiers (feeling: laugh / wince).
Facts: en.wikipedia Sticky bomb (glass flask covered in adhesive, later plastic; users were urged to run up and place it on the tank by hand, so
the adhesive could stick to their uniform and they had to pry it loose while still holding the lever; the Ordnance Board did not approve it but
Churchill's intervention led to production; about 2.5 million produced 1940-1943; mostly issued to the Home Guard). python3 witness/sticky/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: wince-laugh -> payoff: they built millions anyway
    (0, 3.0, [(0.1, N, 'This British anti-tank bomb was a glass ball covered in glue.', E(1.0, 0.35, 31))]),
    (1, 2.8, [(0.0, N, 'You ran up to an enemy tank and stuck it on by hand.', E(0.9))]),
    (2, 3.0, [(0.0, N, 'But the glue stuck to anything, including your own uniform.', E(0.9))]),
    (3, 3.0, [(0.0, N, 'Then you had to pull it off while holding down the lever.', E(0.9))]),
    (4, 2.6, [(0.0, N, 'The army experts refused to approve it.', E(0.9))]),
    (5, 2.6, [(0.0, N, 'But Winston Churchill ordered it made anyway.', E(0.85))]),
    (6, 3.4, [(0.0, N, 'About two and a half million sticky bombs were built.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sticky', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'sticky', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Britain's Bomb That Stuck to Its Own Soldiers", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
