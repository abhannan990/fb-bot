"""How It's Made reel (Factory Inside 3D): "Why Do Bricks Have Holes?" (~20 s, growth rules).
Facts (Brick Industry Association technical notes + brick-making explainers): the holes ("cores") make a brick lighter and use
less clay, let it dry and fire evenly in the kiln (no raw middle, fewer cracks), and wet mortar squeezes into the holes and sets
like little pins that lock the rows together. Made: wet clay pushed through an extruder die as a long column (core bars make the
holes), cut into bricks by wires, dried, then fired in a kiln at over 1,000 C.
python3 witness/brick/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # growth rules: 18-25 s, strangest moment first, last line runs into the first (loop)
    (0, 1.8, [(0.05, N, 'Why do bricks have holes in them?', E(1.0, 0.3, 31))]),            # brick smashes / x-ray of holes
    (1, 2.0, [(0.0, N, 'First: a solid brick is heavy.', E(0.95))]),                         # worker lifts a solid brick, struggles
    (2, 2.0, [(0.0, N, 'Holes save clay and weight.', E(0.95))]),                            # solid vs holed on a scale
    (3, 2.4, [(0.0, N, 'Second: in the kiln, a solid brick stays raw in the middle.', E(0.9))]),   # x-ray heat: raw core
    (4, 2.0, [(0.0, N, 'Holes let the heat in, so it bakes evenly.', E(0.95))]),            # heat flows through holes
    (5, 2.4, [(0.0, N, 'Third: wet mortar squeezes into the holes and sets like pins.', E(0.9))]),  # mortar keys
    (6, 1.8, [(0.0, N, 'The wall locks together!', E(1.0, 0.3, 33))]),                       # push test, wall holds
    (7, 2.4, [(0.0, N, 'Factories push clay through a die with rods, then wire-cut it.', E(0.9))]),  # extruder + wire cutter
    (8, 3.0, [(0.0, N, 'So three little holes make every brick lighter, stronger, and easier to bake.', E(1.0, 0.3, 31))]),             # worker lays brick on wall
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'brick', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'brick', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Do Bricks Have Holes', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
