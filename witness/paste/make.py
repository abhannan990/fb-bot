"""How It's Made reel (Factory Inside 3D): "Striped toothpaste" (~22 s, growth rules).
Facts (striped toothpaste fill-nozzle patents, e.g. US3881529 "Striped toothpaste fill nozzle", US3952782; Marraffino 1950s
striped-dentifrice patents): the colours are not mixed in the cap. The tube is filled upside down through its open back end by a
filling nozzle that lays each colour side by side along the tube; then the end is heat-sealed and crimped. Toothpaste is a thick
paste (it flows like a plug in a pipe, not a swirling liquid), so the stripes keep their place and squeeze out together.
python3 witness/paste/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # growth rules: 18-25 s, strangest moment first, last line runs into the first (loop)
    (0, 2.0, [(0.05, N, 'Striped toothpaste hides a trick inside the tube.', E(1.0, 0.3, 41))]),   # striped ribbon onto a brush
    (1, 1.6, [(0.0, N, 'Nothing mixes in the cap.', E(0.95))]),                                       # x-ray neck: no mixer
    (2, 2.2, [(0.0, N, 'The stripes are already in there, the whole way down.', E(0.95))]),          # tube turns x-ray
    (3, 2.2, [(0.0, N, 'Factories fill tubes upside down, through the open end.', E(0.9))]),          # filling line
    (4, 2.0, [(0.0, N, 'One nozzle pumps every colour in, side by side.', E(0.95))]),                 # nozzle, stripes rise
    (5, 1.8, [(0.0, N, 'Then the end is heat-sealed shut.', E(0.95))]),                               # hot jaws crimp
    (6, 2.4, [(0.0, N, 'The paste is so thick, it slides like a plug, so the colours never swirl.', E(0.9))]),  # plug flow x-ray
    (7, 3.0, [(0.0, N, 'Squeeze it to the very last drop, and the stripes still come out perfect.', E(1.0, 0.3, 43))]),  # grandma + rolled tube
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'paste', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'paste', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Striped Toothpaste', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
