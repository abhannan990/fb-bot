"""What If reel: "The Woman Who Can Smell Parkinson's". Facts: Smithsonian Magazine 2019, CBS News, Scientific American: Joy Milne (Perth, Scotland)
noticed a woody, musky odour on her husband Les about 12 years before his Parkinson's diagnosis; Edinburgh neurobiologist Tilo Kunath gave her 12 worn
T-shirts (6 Parkinson's, 6 healthy); she picked all six plus one more, whose wearer was diagnosed 8 months later; the smell is in sebum on the upper back,
leading to a skin-swab test (ACS Central Science 2019). Loop line runs into line 1.
python3 witness/smell/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'This woman smelled a disease twelve years before doctors found it.', E(0.9, 0.3, 3))]),
    (1, 2.6, [(0.0, N, 'Joy Milne noticed her husband Les had a new, musky smell.', E(0.8))]),
    (2, 2.4, [(0.0, N, "Years later, he was diagnosed with Parkinson's.", E(0.85, 0.3, 9))]),
    (3, 2.4, [(0.0, N, 'Scientists tested her with twelve worn T-shirts.', E(0.9, 0.3, 11))]),
    (4, 2.6, [(0.0, N, "She picked all six Parkinson's shirts, plus one more.", E(0.85, 0.3, 13))]),
    (5, 2.4, [(0.0, N, 'Eight months later, that person was diagnosed too.', E(0.9))]),
    (6, 2.6, [(0.0, N, "Her nose led to a new skin swab test for Parkinson's.", E(0.9, 0.3, 7))]),
    (7, 1.6, [(0.0, N, 'All because this woman...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'smell', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'smell', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Woman Who Can Smell Parkinson’s', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bf_alice', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
