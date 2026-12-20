"""How It's Made reel (Factory Inside 3D): "Why Matches Only Light on Their Own Box" (~32 s).
Facts: safety match heads hold potassium chlorate + sulfur (+ glue, glass powder); the striker on the box holds red phosphorus
+ powdered glass. Friction turns a trace of red phosphorus into white phosphorus, which ignites and sets off the head.
Earlier matches carried white phosphorus in the head: they lit on any rough surface and match-factory workers got
"phossy jaw" (the jawbone decayed). Gustaf Erik Pasch (Sweden) patented the safety match in 1844; the Lundstrom brothers
mass-produced it in Jonkoping from the 1850s. Modern machines cut aspen splints and dip millions of heads a day.
python3 witness/match/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, 'Strike this match on a wall... Nothing!', E(1.0, 0.3, 41))]),                                   # match scrapes on brick, nothing
    (1, 1.6, [(0.0, N, 'But on its own box? Whoosh!', E(1.0, 0.3, 43))]),                                                # flame bursts
    (2, 2.6, [(0.0, N, "That's because half the fire isn't in the match at all.", E(0.95))]),                          # match + box split apart
    (3, 2.4, [(0.0, N, 'The head holds potassium chlorate and sulfur.', E(0.9))]),                                      # x-ray head
    (4, 2.6, [(0.0, N, 'The strip on the box holds red phosphorus and crushed glass.', E(0.9))]),                      # x-ray striker strip
    (5, 2.8, [(0.0, N, 'Rub them together, and friction turns a speck of phosphorus into fire.', E(1.0, 0.3, 41))]),    # macro friction, spark
    (6, 2.4, [(0.0, N, 'Why split them up? Old matches had it all in the head.', E(0.95))]),                           # old match lights on a boot
    (7, 2.8, [(0.0, N, 'They lit on anything, and the fumes hurt the workers who made them.', E(0.95))]),              # sepia factory, fumes
    (8, 2.4, [(0.0, N, 'So in 1844, a Swedish chemist moved the phosphorus onto the box.', E(0.9))]),                 # box gets its strip
    (9, 2.4, [(0.0, N, 'Today, machines dip millions of tiny wooden sticks every day.', E(0.9))]),                     # dipping machine
    (10, 2.2, [(0.0, N, "So the box isn't just packaging. It's half the match!", E(1.0, 0.3, 43))]),                   # man looks at box, smiles
    (11, 2.4, [(0.0, N, 'Did you know that? Tell me below.', E(0.95))]),                                                # flame lights, comment
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'match', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'match', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Matches Only Light on Their Own Box', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
