"""How It's Made reel (Factory Inside 3D): "Bubble Wrap Was Meant to Be Wallpaper" (~32 s).
Facts: 1957, engineers Alfred Fielding and Marc Chavannes (Hawthorne, New Jersey) sealed two shower curtains together trapping
air bubbles, trying to sell it as textured wallpaper; it flopped, so did greenhouse insulation; in 1959-60 IBM used it to ship its
new 1401 computer; Sealed Air was founded in 1960. Made today: polyethylene beads melted + extruded into thin film; one film is
pulled by vacuum into a drum full of holes (the bubbles), a second flat film is laminated on top while hot, sealing the air in.
python3 witness/bubble/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'This was supposed to go on your walls!', E(1.0, 0.3, 31))]),                                  # photoreal macro: bubbles popping
    (1, 3.2, [(0.0, N, 'In 1957, two engineers sealed two shower curtains together, trapping air.', E(0.9))]),       # two sheets press, bubbles form
    (2, 2.0, [(0.0, N, 'They tried to sell it as wallpaper.', E(0.95))]),                                                 # bubbly wallpaper room
    (3, 1.6, [(0.0, N, 'Nobody wanted it.', E(1.0, 0.3, 33))]),                                                           # woman shakes head
    (4, 2.2, [(0.0, N, 'Greenhouse insulation? Another flop.', E(0.95))]),                                                # greenhouse, wilting plant
    (5, 2.8, [(0.0, N, 'Then a computer company needed to ship its new computer safely.', E(0.9))]),                   # 1959 computer cabinet in a crate
    (6, 1.8, [(0.0, N, 'Bubble wrap was perfect!', E(1.0, 0.3, 31))]),                                                    # truck bump, computer safe
    (7, 2.6, [(0.0, N, 'Today, factories melt plastic beads into a thin film.', E(0.9))]),                              # pellets -> extruder -> film
    (8, 2.8, [(0.0, N, 'One sheet is sucked onto a drum full of holes. Pop, pop, pop: bubbles!', E(1.0, 0.3, 33))]),    # vacuum drum
    (9, 2.2, [(0.0, N, 'A second sheet seals the air inside.', E(0.9))]),                                                 # laminating roller
    (10, 2.4, [(0.0, N, 'Every bubble is a tiny air cushion.', E(0.95))]),                                                # x-ray: impact squashes bubbles
    (11, 2.6, [(0.0, N, 'So... would you put it on your wall?', E(1.0, 0.3, 31))]),                                      # woman pops it on her lap, smiles
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'bubble', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'bubble', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Bubble Wrap Was Meant to Be Wallpaper', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
