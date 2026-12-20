"""How It's Made reel (Factory Inside 3D): "How Do They Get the Cream INSIDE a Snack Cake?" (~38 s).
Facts: cream-filled sponge snack cakes (e.g. Twinkies) are baked as plain sponge in long pans, flipped, and the filling is
injected from the bottom by three nozzles at once, which leaves three small holes/dots on the underside (Hostess factory
tours, widely reported). Sponge is full of air cells, so the cream pushes into a pocket inside.
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/cake/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': min(1.0, emo + 0.2), 'cfg': 0.3, 'seed': seed}   # rule 14 Dec: more emotional narrator
BEATS = [
    (0, 2.4, [(0.1, N, 'You bite into a snack cake, and cream squirts out of the middle.', E(0.85, 0.35, 21))]),  # girl bites, cream
    (1, 2.6, [(0.0, N, 'But the cake has no cut and no seam. So how did the cream get in?', E(0.85))]),         # magnifier on the cake
    (2, 2.2, [(0.0, N, 'At the factory, batter is squirted into long metal trays,', E(0.75))]),                 # nozzles fill pans
    (3, 2.0, [(0.0, N, 'and baked into soft golden sponge.', E(0.75))]),                                      # oven, cakes rise
    (4, 2.0, [(0.0, N, 'The hot cakes pop out and get flipped upside down.', E(0.85))]),                       # flip
    (5, 2.4, [(0.0, N, 'Then three needles stab into the bottom of every cake,', E(0.85))]),                   # injector comes down
    (6, 2.4, [(0.0, N, 'and pump the cream in, all at the same time.', E(0.85))]),                            # x-ray cream fills
    (7, 2.6, [(0.0, N, 'The sponge is full of tiny air pockets, so the cream pushes them aside.', E(0.8))]),   # macro air cells
    (8, 2.2, [(0.0, N, 'The needles pull out, and the holes are tiny.', E(0.8))]),                           # needles out
    (9, 2.2, [(0.0, N, 'Thousands of cakes an hour get wrapped and boxed.', E(0.85))]),                       # wrapper line
    (10, 2.2, [(0.0, N, 'So next time, flip your cake over.', E(0.85))]),                                     # girl flips cake
    (11, 3.2, [(0.0, N, "You'll find three little dots on the bottom. That's where the cream went in.", E(0.9, 0.35, 23))]),  # three dots
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cake', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'cake', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How Do They Get the Cream Inside a Snack Cake?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
