"""How It's Made reel (Factory Inside 3D): "How Do They Get a Toy INSIDE a Chocolate Egg?" (~36 s).
Facts: hollow chocolate egg halves are made by depositing chocolate into half-egg moulds and spinning/shell-moulding them so it
coats the walls; cooled in cooling tunnels; the toy sits in a plastic capsule placed into one half; the flat rims of both halves
are briefly melted on a heated plate and pressed together, the re-setting chocolate seals the egg; then foil-wrapped
(standard shell-moulding / chocolate egg production). US: FDA says the Federal Food, Drug and Cosmetic Act bans non-nutritive
objects embedded in confectionery, so toy-inside chocolate eggs are not allowed (FDA import alert 34-02).
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/egg/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, "You crack open a chocolate egg, and there's a toy inside.", E(0.85, 0.35, 21))]),  # boy cracks egg, capsule pops
    (1, 2.2, [(0.0, N, 'But the egg had no cut, no seam, nothing.', E(0.85))]),                            # egg spins, magnifier
    (2, 1.6, [(0.0, N, 'So how did the toy get in?', E(0.9, 0.3, 5))]),                                   # x-ray: capsule floating inside
    (3, 2.6, [(0.0, N, 'At the factory, warm chocolate is poured into half-egg moulds,', E(0.75))]),      # pour into moulds
    (4, 2.8, [(0.0, N, 'then spun fast, so it coats the walls and leaves the middle hollow.', E(0.8))]),  # mould spins, chocolate climbs walls
    (5, 1.8, [(0.0, N, 'Cold air sets them hard.', E(0.75))]),                                            # cold tunnel, frost
    (6, 2.6, [(0.0, N, 'A robot drops a yellow capsule with the toy into one half.', E(0.8))]),          # robot arm places capsule
    (7, 2.2, [(0.0, N, 'Now the trick: both halves slide over a hot plate,', E(0.9))]),                  # halves on glowing plate
    (8, 2.0, [(0.0, N, 'which melts their edges for just a second,', E(0.8))]),                           # rims glisten, melt
    (9, 2.0, [(0.0, N, "and they're pressed together while still soft.", E(0.85))]),                     # halves clamp together
    (10, 2.4, [(0.0, N, 'The melted chocolate sets again and glues one perfect egg.', E(0.8))]),          # seam vanishes, x-ray glue
    (11, 1.6, [(0.0, N, 'Then it gets wrapped in foil.', E(0.7))]),                                       # foil wraps
    (12, 3.6, [(0.0, N, 'And in America, these eggs are banned, because toys hidden inside food break the law.', E(0.9, 0.35, 23))]),  # stamp BANNED
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'egg', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'egg', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How Do They Get a Toy Inside a Chocolate Egg?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
