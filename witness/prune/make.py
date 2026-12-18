"""What If reel: "Why Your Fingers Wrinkle in Water". Facts (Smithsonian 2015 'Ask Smithsonian: why do we get prune fingers'; Nature news 2013;
Scientific American): wrinkling starts after ~5 min, it is an active nervous-system response (sympathetic nerves narrow the blood vessels under the
fingertip skin, the pad shrinks and the top skin folds), not simple soaking; since the 1930s doctors saw that fingers whose nerves are cut do not wrinkle
(used as a nerve test). Grip idea: Changizi 2011 'rain treads', Kareklas 2013 Newcastle wet marbles faster; 2014 MDC could not repeat -> say "may".
python3 witness/prune/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.05, N, 'Why do your fingers do this in water?', E(0.85, 0.3, 3))]),
    (1, 2.0, [(0.0, N, "It's not your skin soaking up water.", E(0.8))]),
    (2, 1.4, [(0.0, N, "It's your nerves.", E(0.9, 0.3, 9))]),
    (3, 3.4, [(0.0, N, 'After five minutes, your brain squeezes the tiny blood vessels in your fingertips.', E(0.8))]),
    (4, 2.2, [(0.0, N, 'The pad shrinks underneath, so the skin on top folds.', E(0.8))]),
    (5, 2.4, [(0.0, N, "If a finger's nerve is cut, it never wrinkles.", E(0.85, 0.3, 11))]),
    (6, 3.0, [(0.0, N, 'The folds may work like tyre treads, for a better grip on wet things.', E(0.8))]),
    (7, 1.8, [(0.0, N, 'So next time you are in the bath, ask...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'prune', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'prune', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Your Fingers Wrinkle in Water', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'af_heart', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
