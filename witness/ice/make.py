"""AH CRICKET cooking Short #7: "Why Ice Cracks In Your Drink" (~21 s, growth rules 16 Dec: 18-25 s, loop ending into line 1).
Freezer ice (~-18 C) in a warm drink: the outer layer warms and expands while the cold core does not -> stress -> crack (thermal shock).
Cloudy ice (trapped air bubbles) cracks more easily; clear ice is used in bars partly for this reason.
python3 witness/ice/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.0, [(0.1, N, 'Your ice cube just cracked in half.', E(0.9, 0.3, 3))]),
    (1, 2.8, [(0.0, N, 'Out of the freezer, it is minus eighteen degrees.', E(0.75))]),
    (2, 2.6, [(0.0, N, 'Drop it in a warm drink, and the outside heats up fast.', E(0.8))]),
    (3, 2.2, [(0.0, N, 'Warmer ice swells, just a tiny bit.', E(0.8))]),
    (4, 2.2, [(0.0, N, 'But the frozen middle stays cold and small.', E(0.85))]),
    (5, 2.2, [(0.0, N, 'The outside pulls. The inside won\'t budge.', E(0.9, 0.3, 5))]),
    (6, 0.8, [(0.0, N, 'CRACK!', E(1.0, 0.3, 11))]),
    (7, 3.2, [(0.0, N, 'Cloudy ice breaks even faster. Its air bubbles are weak spots.', E(0.8))]),
    (8, 3.2, [(0.0, N, "That's why bars use clear ice, and why your drink goes crack.", E(0.85, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ice', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    CUT = any(l.get('dropped') for l in tl.values())   # tools/cutvoice.py short re-cut (16 Dec growth rules)
    end = round(round((max(l['end'] for l in tl.values() if not l.get('dropped')) + 0.35) * 24) / 24, 4)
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
sfx = {}   # sound is built by reels3/ice/sound.py
S = {'story': 'ice', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Ice Cracks In Your Drink', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_adam', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
