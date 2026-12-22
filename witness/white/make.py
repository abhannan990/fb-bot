"""Military Short (22 Dec 2026, winter real look): why German tanks turned white every winter in Russia.
Facts: German tanks went into the 1941 Russian winter in dark grey with no winter paint issued; crews improvised white camouflage with
chalk, lime and white sheets; from winter 1942/43 a washable white winter paint was issued, to be washed off with water in spring
(German winter camouflage practice, see Jentz/Doyle Panzer Tracts painting guides). Tank = Panzer IV. python3 witness/white/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: "huh, clever" -> payoff loop (white tank turns grey again in spring)
    (0, 2.8, [(0.1, N, 'Every winter in Russia, German tanks turned white. Here is how.', E(1.0, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'Dark grey stood out on the snow. Soviet gunners could spot it from far away.', E(0.9))]),
    (2, 3.4, [(0.0, N, 'In the first winter, nineteen forty-one, the crews had no white paint.', E(0.9))]),
    (3, 3.6, [(0.0, N, 'So they used what they had. Chalk, lime, even white bedsheets.', E(0.9))]),
    (4, 3.4, [(0.0, N, 'They painted it on by hand, and the tank faded into the snow.', E(0.95))]),
    (5, 3.4, [(0.0, N, 'Later, the army sent white paint that washed off with water.', E(0.85))]),
    (6, 3.6, [(0.0, N, 'Because in spring, the snow melted, and every tank had to turn grey again.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'white', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'white', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why German Tanks Turned White Every Winter", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
