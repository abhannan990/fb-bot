"""What If reel: "He Hiccupped for 68 Years" (Charles Osborne, Nebraska farmer; Guinness World Records + Wikipedia:
started 1922 when a 350-pound hog he was preparing to slaughter fell on him; 20-40 hiccups a minute; ~430 million in total;
about 4,000 letters with cures, none worked; stopped one morning in February 1990, cause unknown; died May 1991, Smithsonian). Hiccup = diaphragm spasm, then the
vocal cords snap shut ("hic"). ~30 s complete-story explainer (rule 0), loop line runs into line 1. Bright farm daylight + real-anatomy X-ray chest (BodyParts3D).
python3 witness/hiccup/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.4, [(0.05, N, 'In nineteen twenty two, a farmer started hiccupping. For sixty eight years.', E(0.85, 0.3, 3))]),
    (1, 2.6, [(0.0, N, 'He was hanging a three hundred fifty pound hog when it fell on him.', E(0.85))]),
    (2, 2.0, [(0.0, N, 'Twenty to forty hiccups a minute. Day and night.', E(0.8))]),
    (3, 1.8, [(0.0, N, 'Over four hundred thirty million hiccups.', E(0.85))]),
    (4, 2.2, [(0.0, N, 'Four thousand letters with cures. None worked.', E(0.8))]),
    (5, 2.6, [(0.0, N, 'Each hic is your diaphragm jerking, then your vocal cords slamming shut.', E(0.8))]),
    (6, 2.2, [(0.0, N, 'Then one morning in nineteen ninety... they stopped.', E(0.9, 0.3, 9))]),
    (7, 2.4, [(0.0, N, 'Nobody knows why. He died a year later.', E(0.75, 0.35, 11))]),
    (8, 1.8, [(0.0, N, 'And it all began with one hiccup...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hiccup', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'hiccup', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Hiccupped for 68 Years', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_fenrir', 1.1]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
