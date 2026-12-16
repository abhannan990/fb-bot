"""AH CRICKET cooking Short #5: "Stop Washing Raw Chicken" (~38 s). Real MakeHuman mom in an EVENING kitchen (warm pendant light),
UV germ-glow reveal (green splash trails), Kimodo motion. Facts: USDA FSIS 2019 observational study (300 people: 60% of those who washed
had bacteria in the sink, 14% still after cleaning, 26% transferred bacteria to salad); CDC: splash up to 3 ft; Campylobacter/Salmonella
survive on surfaces up to 32 h (FSIS); washing does not kill bacteria, cooking to 165 F / 74 C does.
python3 witness/chicken/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'She rinses raw chicken before cooking. Most of us do.', E(0.7, 0.35, 3))]),
    (1, 2.0, [(0.0, N, 'But under a UV light...', E(0.85, 0.3, 21))]),
    (2, 2.4, [(0.0, N, 'every splash is carrying bacteria.', E(0.9))]),
    (3, 2.4, [(0.0, N, 'The drops fly up to three feet from the sink!', E(0.95, 0.3, 5))]),
    (4, 2.4, [(0.0, N, 'Onto the counter, the sponge... her salad.', E(0.85))]),
    (5, 3.0, [(0.0, N, 'In a USDA test, sixty percent of people who washed chicken left germs in the sink.', E(0.75))]),
    (6, 2.6, [(0.0, N, 'And one salad in four picked up bacteria from the chicken.', E(0.85))]),
    (7, 2.6, [(0.0, N, 'Those germs can live on a counter for thirty two hours.', E(0.85))]),
    (8, 2.2, [(0.0, N, "And the water didn't even clean the chicken.", E(0.8))]),
    (9, 2.0, [(0.0, N, 'Only heat kills them.', E(0.8))]),
    (10, 2.6, [(0.0, N, 'Cook it until the inside hits seventy four degrees.', E(0.75))]),
    (11, 2.6, [(0.0, N, 'So skip the rinse. Pat it dry, and wash your hands.', E(0.75))]),
    (12, 3.2, [(0.0, N, 'Do you wash your chicken? Be honest, and tell me in the comments!', E(0.85, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'chicken', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    CUT = any(l.get('dropped') for l in tl.values())   # tools/cutvoice.py short re-cut (16 Dec growth rules)
    end = round(round((max(l['end'] for l in tl.values() if not l.get('dropped')) + (0.35 if CUT else 0.8)) * 24) / 24, 4)
    drop = [tl[f'l{i + 1}'].get('dropped', False) for i in range(len(BEATS))]
    starts = [end if all(drop[i:]) else min(x, end) for i, x in enumerate(starts)]
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
WT = {}
if os.path.exists(TL):
    for l in json.load(open(TL))['lines']:
        for w in l.get('words', []): WT.setdefault((l['id'], w['w'].strip('.,?!').lower()), w['s'])
def W(lid, word, beat=None, off=0.0):
    """absolute time of a word (voice timeline); falls back to the beat start"""
    v = WT.get((lid, word))
    return round((v if v is not None else st[beat if beat is not None else 0]) + off, 3)
sfx = {}   # sound is built by reels3/chicken/sound.py
S = {'story': 'chicken', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Stop Washing Raw Chicken', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
