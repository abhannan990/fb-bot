"""How It's Made reel (Factory Inside 3D): "Velcro Was Copied From a Weed" (~32 s).
Facts (Lemelson-MIT, WIPO "From a Mountain Walk to 2,100 Patents"): 1941 Swiss engineer George de Mestral, walk in the Alps with
his dog, burdock burrs stuck to his trousers and the dog's fur; under a microscope: tiny hooks catching loops; ~10 years of work,
patent 1955 (filed 1951); name = velours + crochet. Made: nylon woven into loops; for the hook side some loops are cut open.
python3 witness/velcro/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # 16 Dec growth rules: 18-25 s, strangest moment first, the last line runs into the first (loop)
    (0, 1.8, [(0.05, N, 'This strap was copied from a weed!', E(1.0, 0.3, 31))]),                 # macro rip, hooks fly off loops
    (1, 2.4, [(0.0, N, '1941: a Swiss engineer walks his dog in the Alps.', E(0.9))]),           # alpine trail
    (2, 2.0, [(0.0, N, 'His pants come home covered in burrs.', E(0.95))]),                       # burrs on his jeans
    (3, 1.4, [(0.0, N, 'Under a microscope:', E(0.95))]),                                         # man at microscope
    (4, 1.8, [(0.0, N, 'tiny hooks, grabbing every loop!', E(1.0, 0.3, 33))]),                    # microscope view
    (5, 1.9, [(0.0, N, 'He copied it: hooks here, loops there.', E(0.95))]),                      # two strips, pressed
    (6, 2.2, [(0.0, N, 'Today, machines cut nylon loops into hooks.', E(0.9))]),                  # loom + cutter
    (7, 1.8, [(0.0, N, 'Press: thousands of hooks grab on.', E(0.95))]),                          # x-ray press
    (8, 1.4, [(0.0, N, 'Pull: they let go.', E(1.0, 0.3, 33))]),                                  # x-ray rip
    (9, 3.0, [(0.0, N, 'That rip is thousands of tiny hooks letting go. An idea stolen from a weed.', E(1.0, 0.3, 31))]),          # he rips the strap -> loops to line 1
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'velcro', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'velcro', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Velcro Was Copied From a Weed', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
