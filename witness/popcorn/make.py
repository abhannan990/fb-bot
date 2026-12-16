"""AH CRICKET cooking Short #6: "Why Popcorn Pops" (~36 s). Real MakeHuman girl, cosy movie-night kitchen (warm lamps, TV glow),
x-ray kernel cutaway (water droplet -> steam -> pressure gauge -> starch foam bursts out), slow-motion pop + jump.
Facts: kernel ~14% water; pops near 180 C at ~9 atm (135 psi); starch turns into foam and puffs ~40x; the hull opens like a leg and the
kernel jumps; the pop sound is the steam escaping (Virot & Ponomarenko, J. R. Soc. Interface 2015). Unpopped "old maids": too dry or cracked hull.
python3 witness/popcorn/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'This tiny seed is about to explode.', E(0.85, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'Every popcorn kernel hides a drop of water inside.', E(0.75))]),
    (2, 2.4, [(0.0, N, 'Heat it up, and that water turns to steam.', E(0.8))]),
    (3, 2.6, [(0.0, N, 'But the shell is so hard, the steam can\'t get out.', E(0.85))]),
    (4, 2.6, [(0.0, N, 'The pressure climbs to nine times the air around you.', E(0.9, 0.3, 5))]),
    (5, 2.4, [(0.0, N, 'At about a hundred and eighty degrees...', E(0.9, 0.3, 9))]),
    (6, 1.6, [(0.0, N, 'POP!', E(1.0, 0.3, 11))]),
    (7, 2.8, [(0.0, N, 'The shell cracks, and the soft starch blows up into foam.', E(0.85))]),
    (8, 2.6, [(0.0, N, 'Forty times bigger, in a fraction of a second.', E(0.85))]),
    (9, 2.6, [(0.0, N, 'And the pop sound? That\'s the steam escaping.', E(0.8))]),
    (10, 2.8, [(0.0, N, 'Kernels that never pop are too dry, or their shell is cracked.', E(0.75))]),
    (11, 3.2, [(0.0, N, 'Sweet or salty popcorn? Tell me in the comments!', E(0.85, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'popcorn', 'timeline.json')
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
sfx = {}   # sound is built by reels3/popcorn/sound.py
S = {'story': 'popcorn', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Popcorn Pops', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
