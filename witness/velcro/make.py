"""How It's Made reel (Factory Inside 3D): "Velcro Was Copied From a Weed" (~32 s).
Facts (Lemelson-MIT, WIPO "From a Mountain Walk to 2,100 Patents"): 1941 Swiss engineer George de Mestral, walk in the Alps with
his dog, burdock burrs stuck to his trousers and the dog's fur; under a microscope: tiny hooks catching loops; ~10 years of work,
patent 1955 (filed 1951); name = velours + crochet. Made: nylon woven into loops; for the hook side some loops are cut open.
python3 witness/velcro/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'Every time you rip this open, you are using a weed!', E(1.0, 0.3, 31))]),                       # macro rip, hooks fly off loops
    (1, 3.0, [(0.0, N, 'In 1941, a Swiss engineer went walking in the Alps with his dog.', E(0.9))]),                  # alpine trail, man walks
    (2, 2.2, [(0.0, N, 'Back home, his pants were covered in burrs.', E(0.95))]),                                       # man picks burrs off his trousers
    (3, 2.0, [(0.0, N, 'Why did they stick so well?', E(1.0, 0.3, 33))]),                                               # burr close-up on wool
    (4, 2.0, [(0.0, N, 'He put one under a microscope.', E(0.9))]),                                                     # man at microscope
    (5, 2.6, [(0.0, N, 'Hundreds of tiny hooks, grabbing every loop!', E(1.0, 0.3, 31))]),                              # microscope view
    (6, 2.6, [(0.0, N, 'So he copied it: hooks on one strip, loops on the other.', E(0.9))]),                          # two strips
    (7, 2.0, [(0.0, N, 'It took him ten years.', E(0.95))]),                                                            # calendar years flip
    (8, 3.0, [(0.0, N, 'Today, machines weave nylon into tiny loops, then cut some open into hooks.', E(0.9))]),      # loom + cutter
    (9, 2.4, [(0.0, N, 'Press them together, and thousands of hooks grab on.', E(0.95))]),                             # x-ray press
    (10, 2.2, [(0.0, N, 'That ripping sound? Hooks letting go.', E(1.0, 0.3, 33))]),                                    # x-ray rip
    (11, 2.6, [(0.0, N, 'So what else should we copy from nature?', E(1.0, 0.3, 31))]),                                 # man rips strap, smiles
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
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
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
