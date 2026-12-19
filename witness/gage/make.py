"""What If reel: "The Iron Rod That Went Through His Head". Facts (Wikipedia 'Phineas Gage'; Harlow 1848/1868; Warren Anatomical Museum):
13 Sept 1848 near Cavendish, Vermont, railroad blasting foreman Phineas Gage (25) tamped blasting powder, a spark set it off and the tamping iron
(1.1 m long, 3.2 cm thick, 6 kg) went in under his left cheekbone, behind the left eye, through the left frontal lobe and out the top of his skull,
landing ~25 m away. He spoke within minutes and sat up in an oxcart. Friends said he was "no longer Gage" (Harlow). He lived 12 more years
(stagecoach driver in Chile), died 1860; his skull and the iron are in Harvard's Warren Anatomical Museum. Loop line runs into line 1.
python3 witness/gage/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.2, [(0.05, N, "In 1848, an iron rod shot straight through this man's head.", E(0.9, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'Phineas Gage was blasting rock for a railroad.', E(0.8))]),
    (2, 3.0, [(0.0, N, 'A spark lit the powder, and a one-metre rod flew up through his cheek...', E(0.9, 0.3, 9))]),
    (3, 1.8, [(0.0, N, 'and out the top of his skull.', E(0.95, 0.3, 11))]),
    (4, 2.0, [(0.0, N, 'Minutes later, he was talking.', E(0.85, 0.3, 13))]),
    (5, 2.6, [(0.0, N, 'But his friends said he was no longer Gage.', E(0.85))]),
    (6, 3.4, [(0.0, N, 'His case taught doctors that the front of your brain shapes who you are.', E(0.8))]),
    (7, 3.0, [(0.0, N, 'Today his skull sits in a Harvard museum, next to the iron rod...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'gage', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'gage', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Iron Rod That Went Through His Head', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_adam', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
