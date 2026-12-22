"""Military Short (22 Dec 2026): Sherman Firefly crews painted half the long gun to hide it (feeling: clever trick).
Facts: en.wikipedia Sherman Firefly (17-pounder barrel visibly longer than a normal 75 mm Sherman's, so Fireflies stood out and were more likely
to be targeted; crews countershaded the barrel: front half painted white on the bottom, or white with dark green on top, to give the illusion of
a shorter barrel and look like a regular Sherman from a distance; the 17-pounder could defeat Tiger and Panther armour at normal ranges).
python3 witness/firefly/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: clever -> the payoff is the same tank looking ordinary
    (0, 3.2, [(0.1, N, 'This British Sherman had a gun so long, German gunners shot at it first.', E(1.0, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'It was the Firefly. Its huge gun could knock out a Tiger.', E(0.9))]),
    (2, 2.8, [(0.0, N, 'So the enemy picked it out from far away.', E(0.9))]),
    (3, 3.2, [(0.0, N, 'The crews had a trick. They painted the front half of the barrel.', E(0.9))]),
    (4, 2.6, [(0.0, N, 'White underneath, dark green on top.', E(0.9))]),
    (5, 3.0, [(0.0, N, 'From far away, the end of the gun seemed to vanish.', E(0.85))]),
    (6, 3.4, [(0.0, N, 'And the Firefly looked like just another ordinary Sherman.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'firefly', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'firefly', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "This Sherman Hid Half Its Gun With Paint", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
