"""How It's Made reel (Factory Inside 3D): "Why Are Pencils Yellow?" (~20 s, growth rules).
Facts (Mental Floss "Why Pencils Are Yellow", Reader's Digest, CBS): in the 1890s the world's best graphite came from China;
yellow was the colour of royalty there; Koh-i-Noor painted its top pencil yellow (Paris 1900 era), buyers linked yellow with
quality and other makers copied; ~75% of pencils sold in the US are yellow. Made: graphite+clay lead in a grooved cedar slat,
second slat glued on top, sandwich cut into pencils, then painted (many coats).
python3 witness/yellow/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # growth rules: 18-25 s, strangest moment first, last line runs into the first (loop)
    (0, 1.8, [(0.05, N, 'Why are almost all pencils yellow?', E(1.0, 0.3, 31))]),               # rainbow of pencils flips to yellow
    (1, 2.4, [(0.0, N, 'In the 1890s, the best pencil graphite came from China.', E(0.9))]),   # globe, China glows, graphite rock
    (2, 1.8, [(0.0, N, 'And in China, yellow meant royalty.', E(0.95))]),                       # golden throne room
    (3, 1.8, [(0.0, N, 'So a pencil maker painted its best pencil yellow.', E(0.95))]),         # pencil dipped / painted
    (4, 2.0, [(0.0, N, 'Buyers thought yellow meant the best.', E(1.0, 0.3, 33))]),             # shop shelf, hands pick yellow
    (5, 1.8, [(0.0, N, 'Everyone copied it.', E(1.0, 0.3, 31))]),                               # shelf boxes flip to yellow
    (6, 2.4, [(0.0, N, 'Today, about three out of four pencils sold in America are yellow.', E(0.9))]),   # 4 pencils, 3 yellow
    (7, 2.2, [(0.0, N, 'Lead goes in a wood sandwich, gets cut, then painted yellow.', E(0.9))]),        # factory
    (8, 3.0, [(0.0, N, 'So that yellow pencil in your bag is still copying a royal pencil from the 1890s.', E(1.0, 0.3, 31))]),                   # girl writing, looks at pencil
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'yellow', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'yellow', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Are Pencils Yellow', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
