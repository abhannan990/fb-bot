"""What If reel: "He Cracked Only ONE Hand for 60 Years" (Dr Donald Unger, 2009 Ig Nobel Medicine; Sci Am: mother, aunts, mother-in-law
warned him; left hand at least twice a day, right never, >=36,500 cracks, no arthritis in either hand. 2015 Univ. of Alberta cine-MRI
(Kawchuk): a gas cavity forms in the joint fluid as the joint separates, each crack captured in under 310 ms). ~35 s.
Bright daytime look: mint clinic, X-ray lightbox, MRI room, X-ray hand macro. python3 witness/knuckle/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.8, [(0.05, N, 'His mother said cracking his knuckles would give him arthritis.', E(0.85, 0.3, 3))]),
    (1, 2.0, [(0.0, N, 'So he cracked only one hand.', E(0.8))]),
    (2, 2.2, [(0.0, N, 'The left one. At least twice a day.', E(0.75))]),
    (3, 2.4, [(0.0, N, 'The right hand? Never. For sixty years.', E(0.85))]),
    (4, 2.2, [(0.0, N, 'That is over thirty six thousand cracks.', E(0.8))]),
    (5, 2.0, [(0.0, N, 'Then he compared both hands.', E(0.75))]),
    (6, 2.2, [(0.0, N, 'No arthritis. In either hand.', E(0.9, 0.3, 9))]),
    (7, 2.8, [(0.0, N, 'Doctor Donald Unger won an Ig Nobel Prize for it.', E(0.8))]),
    (8, 2.6, [(0.0, N, 'So what is the crack? Scientists filmed it inside an MRI.', E(0.8))]),
    (9, 3.0, [(0.0, N, 'As the joint is pulled apart, a gas bubble forms in the fluid.', E(0.8))]),
    (10, 1.8, [(0.0, N, 'In under a third of a second.', E(0.85))]),
    (11, 3.0, [(0.0, N, 'Do you crack your knuckles? Tell me in the comments.', E(0.85, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'knuckle', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'knuckle', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Cracked Only One Hand', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'af_heart', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
