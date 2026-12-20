"""AH CRICKET cooking Short #9: "This Fruit Eats You Back" (~21 s, growth rules: 18-25 s, loop ending into line 1).
Fresh pineapple holds bromelain (protein-cutting enzymes) that break down proteins on the tongue/cheek surface -> tingle; the fruit's acid stings.
Mouth lining renews fast. Heat (cooking/canning) destroys bromelain, so canned pineapple doesn't sting (and sets in jelly).
python3 witness/pine/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, 'This pineapple is eating your tongue right now.', E(0.95, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'It is packed with bromelain, an enzyme that chops up protein.', E(0.8))]),
    (2, 2.0, [(0.0, N, 'And your tongue is made of protein.', E(0.85, 0.3, 5))]),
    (3, 2.2, [(0.0, N, 'That tingle is the top layer of your mouth getting cut.', E(0.85))]),
    (4, 1.6, [(0.0, N, 'Then the acid gets in. Ouch.', E(0.95, 0.3, 9))]),
    (5, 2.0, [(0.0, N, 'Relax, your tongue grows it back fast.', E(0.8))]),
    (6, 2.0, [(0.0, N, 'Cook it, and the heat breaks the bromelain.', E(0.85))]),
    (7, 1.8, [(0.0, N, 'That is why canned pineapple never stings.', E(0.85))]),
    (8, 3.2, [(0.0, N, 'But fresh pineapple keeps chewing on you, until you swallow it.', E(0.9, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'pine', 'timeline.json')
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
S = {'story': 'pine', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'This Fruit Eats You Back', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
