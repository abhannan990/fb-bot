"""AH MARKETS Short: "Termites Ate His Life Savings" (~20 s loop). Objects only: steel trunk, termite swarm eating a cash bundle
(alpha-threshold holes), family house sketch, cotton fibre macro, bank counter refund, US bill half eaten with a 50% meter.
Facts: The News Minute 18 Feb 2021 (Jamalayya, pork seller, Mylavaram near Vijayawada, Rs 5 lakh in a plastic bag inside a trunk,
saving to build a house, termites, Bank of Baroda offered to compensate). BEP mutilated currency: more than 50% of a note
identifiable as US currency can be redeemed, free. US notes 75% cotton / 25% linen (uscurrency.gov).
python3 witness/termite/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # growth rules: 18-25 s, strangest moment first, last line loops into the first
    (0, 1.8, [(0.0, N, 'He hid his life savings in a trunk...', E(1.0, 0.3, 21))]),
    (1, 1.8, [(0.0, N, 'and termites ate five lakh rupees.', E(1.0, 0.3, 23))]),
    (2, 1.6, [(0.0, N, 'It was cash for a new family house.', E(0.95))]),
    (3, 2.4, [(0.0, N, 'Money is made from cotton, and termites eat plant fibre.', E(0.95))]),
    (4, 1.8, [(0.0, N, 'A bank offered to pay him back.', E(0.9))]),
    (5, 2.6, [(0.0, N, 'In the US, if over half a bill survives, you can swap it for free.', E(0.95))]),
    (6, 1.6, [(0.0, N, 'So before you hide cash in a box...', E(1.0, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'termite', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)   # loop: no tail
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'termite', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Termites Ate His Life Savings', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
