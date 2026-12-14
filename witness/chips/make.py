"""How It's Made reel (Factory Inside 3D): "Why Chip Bags Are Half Air" (~38 s).
Facts: crisp/chip bags are flushed with nitrogen (modified-atmosphere packaging) to push out oxygen, which oxidises the
frying oil and makes chips stale/rancid; the gas-filled bag also cushions the chips against crushing in transport.
Earth's air is ~78% nitrogen. (Food packaging MAP literature; snack makers' FAQs.)
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/chips/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': min(1.0, emo + 0.2), 'cfg': 0.3, 'seed': seed}   # rule 14 Dec: more emotional narrator
BEATS = [
    (0, 2.6, [(0.1, N, "You open a bag of chips, and it's half empty. What a rip-off!", E(0.85, 0.35, 31))]),   # grandpa opens bag, peers in
    (1, 2.4, [(0.0, N, "Not quite. That air inside isn't normal air at all.", E(0.85))]),                     # x-ray bag: gas glows
    (2, 2.2, [(0.0, N, 'At the factory, thin potato slices fry in hot oil,', E(0.75))]),                     # fryer river
    (3, 2.2, [(0.0, N, 'get salted, and tumble into a weighing machine.', E(0.75))]),                        # salt + multihead weigher
    (4, 2.4, [(0.0, N, 'As each bag is sealed, a nozzle blasts in pure nitrogen,', E(0.85))]),             # bagger, blue gas
    (5, 2.0, [(0.0, N, 'and shoves the oxygen out.', E(0.85))]),                                           # red O2 balls pushed out
    (6, 2.8, [(0.0, N, 'Oxygen attacks the oil in chips and makes them taste stale.', E(0.85))]),          # O2 chomps a chip, it goes grey
    (7, 2.8, [(0.0, N, 'Nitrogen does nothing. It just sits there and keeps them fresh for months.', E(0.8))]),  # N2 bored, calendar
    (8, 2.0, [(0.0, N, 'And the puffy bag works like a pillow,', E(0.85))]),                               # bag squeezed, bounces back
    (9, 2.8, [(0.0, N, "so trucks and shopping bags don't crush your chips into crumbs.", E(0.85))]),       # truck bump, chips safe
    (10, 2.4, [(0.0, N, 'The funny part? The air you breathe is already mostly nitrogen.', E(0.9))]),        # grandpa breathes, 78%
    (11, 2.6, [(0.0, N, 'So that empty half of the bag is basically just fresh air.', E(0.9, 0.35, 33))]),     # grandpa laughs, eats
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'chips', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'chips', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Chip Bags Are Half Air', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
