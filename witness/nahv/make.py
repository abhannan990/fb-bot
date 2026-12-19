"""Military Short (19 Dec 2026, Zimmerit-winner shape): "Why Tiger Tanks Had a Grenade Launcher on the Roof".
Facts (Wikipedia Nahverteidigungswaffe): roof-mounted 26 mm close-defence launcher, 360 deg, fixed 50 deg, loaded from inside
through a hinged breech (armoured plug), first on the Panther March 1944, also Panzer IV, Tiger I, Tiger II. Sprenggranatpatrone 326 Lp:
range 7-10 m, bursts 0.5-2 m above ground after 1 s; all hatches closed before firing. Also smoke, signal smoke, flares.
python3 witness/nahv/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: hook -> problem -> trick steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'This Tiger shot a grenade out of its own roof.', E(0.9, 0.35, 31))]),
    (1, 2.8, [(0.0, N, 'Enemy soldiers who crept up close were safe from its big gun.', E(0.85))]),
    (2, 3.0, [(0.0, N, 'So from nineteen forty-four, German tanks got a tiny launcher on the turret roof.', E(0.85))]),
    (3, 2.6, [(0.0, N, 'The crew loaded it from inside, without opening a hatch.', E(0.85))]),
    (4, 2.4, [(0.0, N, 'It turned all the way round.', E(0.85))]),
    (5, 3.0, [(0.0, N, 'The grenade landed about ten metres away and burst just above the ground.', E(0.9))]),
    (6, 2.4, [(0.0, N, 'Before firing, the crew shut every hatch.', E(0.85))]),
    (7, 2.4, [(0.0, N, 'The same tube could fire smoke and flares too.', E(0.85))]),
    (8, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'nahv', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'nahv', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Tiger Tanks Had a Grenade Launcher on the Roof', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
