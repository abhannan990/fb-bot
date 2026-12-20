"""AH CRICKET cooking Short #4: "Never Drink Water After Spicy Food" (~38 s). Real MakeHuman dad in a sunny kitchen (Kimodo motion),
photoreal Z-Image macro cards (pepper bite, water, milk), 3D tongue macro (papillae, capsaicin oil, heat switch, casein).
Facts: capsaicin is an oil-soluble molecule that opens TRPV1, the receptor that normally fires above ~43 C (Caterina 1997, Nobel 2021);
milk beat water and other drinks for burn relief (Nolden & Hayes, Physiology & Behavior 2019); casein binds capsaicin.
python3 witness/spicy/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, 'He just bit into a ghost pepper.', E(0.8, 0.35, 3))]),
    (1, 2.4, [(0.0, N, 'Three seconds later... his mouth is on fire!', E(0.95, 0.3, 21))]),
    (2, 2.4, [(0.0, N, 'So he does what everyone does. Water.', E(0.75))]),
    (3, 1.6, [(0.0, N, 'Big mistake.', E(0.9, 0.3, 5))]),
    (4, 2.0, [(0.0, N, 'Now it burns even worse.', E(0.9))]),
    (5, 2.2, [(0.0, N, "Here's the thing. There is no real fire.", E(0.75))]),
    (6, 2.6, [(0.0, N, 'Chili peppers are full of an oil called capsaicin.', E(0.7))]),
    (7, 3.0, [(0.0, N, 'It flips the same switch in your tongue that real heat does.', E(0.8))]),
    (8, 2.4, [(0.0, N, 'So your brain thinks your mouth is burning.', E(0.85))]),
    (9, 2.2, [(0.0, N, "And oil and water don't mix.", E(0.75))]),
    (10, 2.6, [(0.0, N, 'Water just spreads the oil all around your mouth.', E(0.8))]),
    (11, 2.4, [(0.0, N, 'But milk has a protein called casein.', E(0.75))]),
    (12, 3.0, [(0.0, N, 'It grabs the oil like soap... and pulls it away.', E(0.8))]),
    (13, 2.2, [(0.0, N, 'Ten seconds later, the fire is out.', E(0.75))]),
    (14, 3.2, [(0.0, N, "What's the spiciest thing you've ever eaten? Tell me in the comments!", E(0.85, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'spicy', 'timeline.json')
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
sfx = {}   # sound is built by reels3/spicy/sound.py
S = {'story': 'spicy', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Never Drink Water After Spicy Food', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
