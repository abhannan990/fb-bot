"""What If reel: "Why Ice Cream Stabs Your Brain". Facts: 2012 Experimental Biology study (Jorge Serrador et al., Harvard Medical School;
ScienceDaily 22 Apr 2012, Scientific American): 13 adults sipped ice water through a straw pressed to the upper palate; brain freeze came with a
sudden widening of the anterior cerebral artery and a rush of blood to the brain; the pain stopped when the artery narrowed again. Cold palate
(sphenopalatine ganglioneuralgia). Common fix: press the tongue / warm the roof of the mouth. Loop line runs into line 1.
python3 witness/freeze/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.05, N, 'Why does one bite of ice cream stab you right in the head?', E(0.9, 0.3, 3))]),
    (1, 2.2, [(0.0, N, 'The cold hits the roof of your mouth.', E(0.8))]),
    (2, 2.8, [(0.0, N, 'Right above it, an artery feeds the front of your brain.', E(0.8, 0.3, 9))]),
    (3, 2.8, [(0.0, N, 'It swells fast and floods your brain with warm blood.', E(0.9, 0.3, 11))]),
    (4, 2.2, [(0.0, N, 'That sudden pressure is the stab you feel.', E(0.85, 0.3, 13))]),
    (5, 3.0, [(0.0, N, 'In 2012, scientists watched this happen with ice water.', E(0.8))]),
    (6, 3.0, [(0.0, N, 'The fix? Press your warm tongue to the roof of your mouth.', E(0.85))]),
    (7, 2.0, [(0.0, N, 'Then go ahead, take another bite...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'freeze', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'freeze', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Ice Cream Stabs Your Brain', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'af_bella', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
