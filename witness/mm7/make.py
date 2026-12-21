"""Military Short sample (21 Dec 2026): "7 seconds" - Magnet Mine sequel. One soldier, one deadly moment, one trick.
Facts: Hafthohlladung (German hollow-charge magnetic AT mine), 3 horseshoe magnets, friction igniter, 4.5 s (blue cap) or 7 s (yellow cap)
delay - Lone Sentry, "German Grenades" manual (lonesentry.com/manuals/german-grenades/hafthohlladung.html). Had to be placed by hand.
Close to a tank there is dead ground: the main gun and hull/coax MGs cannot depress onto a man at the hull, and vision blocks don't see him.
python3 witness/mm7/make.py
SAMPLE ONLY - not queued."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one soldier, one thread: the bomb is on -> why he is there -> the run -> the trick -> slap -> 7 s -> payoff
    (0, 2.9, [(0.1, N, 'He just stuck a bomb on this tank. Now he has seven seconds.', E(1.0, 0.35, 31))]),
    (1, 4.4, [(0.0, N, 'Normandy, nineteen forty-four. His only weapon is a magnetic mine, and it only works by hand.', E(0.9))]),
    (2, 2.2, [(0.0, N, 'So he runs straight at the tank.', E(1.0))]),
    (3, 3.4, [(0.0, N, 'Sounds like suicide. But the closer he gets, the safer he is.', E(0.9))]),
    (4, 3.8, [(0.0, N, "Up close, the guns can't point this low, and the crew can't see him.", E(0.9))]),
    (5, 2.6, [(0.0, N, 'He slaps the mine on. Pulls the cord.', E(1.0))]),
    (6, 4.4, [(0.0, N, 'Seven seconds.', E(1.0))]),
    (7, 4.6, [(0.0, N, 'The safest place near a tank? Right next to it.', E(0.85))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'mm7', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.1) * 24) / 24, 4)
    starts[7] = round(round((starts[7] - 0.55) * 24) / 24, 4)   # the blast lands ~1.3 s before the last line (no explosion under the words)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'mm7', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "He Had 7 Seconds to Escape This Tank", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
