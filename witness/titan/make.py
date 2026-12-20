"""AH MARKETS Short: "The £100 Million Banknote" (~20 s loop). Objects only: A4-size giant note under a vault spotlight,
glass case, vault door, Giant (£1m) vs Titan (£100m) plates, six generic Scottish/NI-style notes fan out, pound-for-pound balance.
Facts: Bank of England "Scottish and Northern Ireland banknotes" (six issuing banks must set aside backing assets at least equal to
their notes in circulation: BoE notes incl. £1 million Giants and £100 million Titans, UK coin, funds at the BoE; notes kept at the
BoE or authorised locations). Wikipedia "Bank of England £100,000,000 note" (non-circulating, A4 size 297 x 210 mm, kept in the
vault, signed by the Chief Cashier). python3 witness/titan/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # growth rules: 18-25 s, strangest moment first, last line loops into the first
    (0, 2.0, [(0.0, N, 'This banknote is worth one hundred million pounds...', E(1.0, 0.3, 21))]),
    (1, 1.4, [(0.0, N, 'and nobody can ever spend it.', E(1.0, 0.3, 23))]),
    (2, 2.4, [(0.0, N, 'The Bank of England calls it a Titan. The million-pound ones are Giants.', E(0.95))]),
    (3, 2.2, [(0.0, N, 'Six banks in Scotland and Northern Ireland print their own pound notes.', E(0.95))]),
    (4, 1.8, [(0.0, N, 'Every pound they print must be backed, pound for pound.', E(0.95))]),
    (5, 2.2, [(0.0, N, 'And part of that backing is giant notes, locked in a vault.', E(0.95))]),
    (6, 2.4, [(0.0, N, "That's why a Scottish fiver is as safe as an English one... because of notes like this.", E(1.0, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'titan', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)   # loop: no tail
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'titan', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The 100 Million Pound Banknote', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
