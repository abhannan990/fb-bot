"""AH CRICKET cooking Short #10: "Why Pasta Water Boils Over" (~30 s, rule 0: complete arc, 2.6 words/s, loop line).
Pasta releases starch; starch films stabilise bubbles so they don't pop -> foam stacks up and spills. A wooden spoon across the pot pops
bubbles that touch it (dry, cooler surface; works for a while); turning the heat down is the real fix.
python3 witness/pasta/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'This pot of pasta is about to explode all over the stove.', E(0.95, 0.3, 3))]),
    (1, 3.0, [(0.0, N, 'Plain water boils just fine. Its bubbles rise, pop, and they are gone.', E(0.8))]),
    (2, 2.0, [(0.0, N, 'But pasta leaks starch into the water.', E(0.85, 0.3, 5))]),
    (3, 2.6, [(0.0, N, 'Starch wraps every bubble in a sticky, stretchy skin.', E(0.85))]),
    (4, 2.4, [(0.0, N, 'Now the bubbles can not pop. They pile up into foam.', E(0.85))]),
    (5, 2.6, [(0.0, N, 'The foam climbs higher and higher, until it spills over the edge.', E(0.95, 0.3, 9))]),
    (6, 2.6, [(0.0, N, 'The trick? Lay a wooden spoon across the pot.', E(0.85))]),
    (7, 2.4, [(0.0, N, 'Bubbles that touch the dry wood burst.', E(0.85))]),
    (8, 2.6, [(0.0, N, 'Even better, turn the heat down, and the foam sinks back.', E(0.8))]),
    (9, 1.8, [(0.0, N, 'Leave it on full heat, and it boils over every time.', E(0.9, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'pasta', 'timeline.json')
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
sfx = {}   # sound is built by reels3/bread/sound.py
S = {'story': 'pasta', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Pasta Water Boils Over', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
