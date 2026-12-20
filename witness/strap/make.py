"""Military reel (15 Dec 2026): "The Helmet Strap That Could Break Your Neck".
Facts: many WWII US soldiers left the M1 helmet chin strap unbuckled or hooked over the brim, fearing a nearby blast
could catch the helmet and wrench or break the neck; from 1944 the T-1 pressure-release buckle let the strap open under load.
Sources: Military.com "Why World War II-Era Soldiers Didn't Use Their Helmet's Chin Strap"; Wikipedia M1 helmet; War History Online.
python3 witness/strap/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'This little strap could kill the man wearing it.', E(0.9, 0.35, 21))]),
    (1, 3.5, [(0.0, N, 'France, 1944. Night. Shells are landing closer and closer.', E(0.85))]),
    (2, 3.5, [(0.0, N, 'His helmet strap is buckled tight under his chin, just like in training.', E(0.8))]),
    (3, 3.0, [(0.0, N, 'But a big blast throws a wall of air.', E(0.95))]),
    (4, 3.5, [(0.0, N, 'It catches the wide steel brim like a sail, and yanks the helmet back.', E(0.9))]),
    (5, 4.0, [(0.0, N, 'With the strap locked, his head goes with it. Soldiers feared it could snap a neck.', E(0.9))]),
    (6, 4.0, [(0.0, N, 'So veterans did something that looks careless. They left the strap hanging open.', E(0.8))]),
    (7, 3.5, [(0.0, N, 'Later, the army added a buckle that pops open under pressure.', E(0.8))]),
    (8, 3.0, [(0.0, N, 'Would you buckle it, or leave it open? Tell me in the comments.', E(0.85, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'strap', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'strap', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Helmet Strap That Could Break Your Neck', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
