"""AH CRICKET cooking Short #8: "Your Fridge Is Ruining Your Bread" (~22 s, growth rules: 18-25 s, loop ending into line 1).
Staling = starch retrogradation (starch recrystallises and binds water), not drying. It runs fastest near fridge temperature,
almost stops in the freezer; reheating (~60 C+) melts the crystals and softens bread again (temporarily).
python3 witness/bread/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'One night in the fridge, and this bread is rock hard.', E(0.9, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'But it never dried out. The water is still in there.', E(0.8))]),
    (2, 2.4, [(0.0, N, 'Fresh bread is soft, because its starch is loose and wet.', E(0.8))]),
    (3, 2.2, [(0.0, N, 'As it cools, the starch locks into stiff crystals.', E(0.85))]),
    (4, 1.8, [(0.0, N, 'And fridge cold makes that happen faster.', E(0.9, 0.3, 5))]),
    (5, 2.4, [(0.0, N, 'The freezer is so cold, the starch can\'t move at all.', E(0.8))]),
    (6, 1.4, [(0.0, N, 'Stale bread? Just heat it.', E(0.9, 0.3, 11))]),
    (7, 2.2, [(0.0, N, 'Heat melts the crystals, and it is soft again...', E(0.85))]),
    (8, 1.6, [(0.0, N, 'until it goes back in the fridge.', E(0.85, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'bread', 'timeline.json')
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
sfx = {}   # sound is built by reels3/bread/sound.py
S = {'story': 'bread', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Your Fridge Is Ruining Your Bread', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'af_heart', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
