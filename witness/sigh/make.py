"""What If reel: "Why You Sigh Every Five Minutes". Facts: UCLA/Stanford news release Feb 2016 (Feldman, Krasnow, Nature): people sigh about every
five minutes (~12 per hour); a sigh is about twice a normal breath and re-inflates collapsed alveoli (about half a billion in the lungs); "If you don't sigh,
your lungs will fail over time"; the reflex comes from the brainstem (~200 neurons each side, shown in mice). Loop line runs into line 1.
python3 witness/sigh/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.8, [(0.05, N, "You sigh about twelve times an hour, and you'd be in trouble if you didn't.", E(0.9, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'Your lungs hold about half a billion tiny air sacs.', E(0.8))]),
    (2, 2.0, [(0.0, N, 'Some slowly collapse, like flat balloons.', E(0.85, 0.3, 9))]),
    (3, 2.4, [(0.0, N, 'So every five minutes, your brainstem fires a sigh.', E(0.9, 0.3, 11))]),
    (4, 2.6, [(0.0, N, 'It pulls in twice a normal breath and pops them back open.', E(0.85, 0.3, 13))]),
    (5, 2.0, [(0.0, N, 'Without it, your lungs would slowly fail.', E(0.9))]),
    (6, 2.2, [(0.0, N, "So that sigh isn't drama. It's maintenance.", E(0.9, 0.3, 7))]),
    (7, 1.6, [(0.0, N, 'And right now, you...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sigh', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'sigh', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why You Sigh Every Five Minutes', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_liam', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
