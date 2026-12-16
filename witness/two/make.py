"""AH MARKETS Short: "Sent to Police for a $2 Bill" (~34 s). Look: bright school cafeteria (lunch tray POV, kid never shown),
school police office (real dad + police hat), grandma's kitchen (real grandma), bank stamp, 1966/1976 print timeline.
Facts: ABC13 Houston May 2016 (13-year-old Fort Bend ISD 8th grader, Series 1953 $2 from her grandmother, cafeteria said fake,
counterfeit pen could not check it, sent to campus police, "could be in big trouble", bank found it real, no charges, bill returned).
Wikipedia/BEP: $2 United States Note production stopped Aug 1966, back as a Federal Reserve Note dated 1976 (issued Apr 13 1976).
uscurrency.gov "Much Ado About the Two": still issued, ordered about every 2-4 years, low demand, all designs remain legal tender.
python3 witness/two/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'A thirteen-year-old got sent to the police... for paying with a two-dollar bill.', E(1.0, 0.3, 21))]),
    (1, 2.2, [(0.0, N, 'Texas, twenty sixteen. The lunch line said it was fake.', E(0.95))]),
    (2, 1.6, [(0.0, N, 'Their counterfeit pen could not check it.', E(0.9))]),
    (3, 1.8, [(0.0, N, 'And an officer warned of big trouble.', E(1.0, 0.3, 23))]),
    (4, 2.6, [(0.0, N, 'But it was real. It came from Grandma, a nineteen fifty-three note.', E(0.95))]),
    (5, 1.8, [(0.0, N, 'A bank checked it, and the police gave it back.', E(0.9))]),
    (6, 1.8, [(0.0, N, 'So why do people think two-dollar bills are fake?', E(1.0, 0.3, 21))]),
    (7, 2.4, [(0.0, N, 'Printing stopped in nineteen sixty-six, and came back in nineteen seventy-six.', E(0.9))]),
    (8, 2.4, [(0.0, N, 'Hardly anyone spends them, so new ones are printed only every few years.', E(0.95))]),
    (9, 1.6, [(0.0, N, 'But every one of them is still real money.', E(1.0, 0.3, 23))]),
    (10, 2.2, [(0.0, N, 'Has anyone ever handed you a two-dollar bill? Tell me below.', E(0.95))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'two', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'two', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Sent to Police for a $2 Bill', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
