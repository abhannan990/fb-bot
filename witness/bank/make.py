"""AH MARKETS Short: "Where Does Your Bank Put Your Savings?" (~40 s). Look: bright daytime bank, real MakeHuman cast.
Facts: FDIC national rate, savings 0.39% (FRED SNDR, Nov 2026); Federal Reserve G.19 (Dec 2026 release, Aug 2026 data):
new car loan 60 mo 7.54%, credit card plans (all accounts) 21.19%. Reserve requirement 0% since March 2020 (banks lend most deposits).
Spread / net interest income = a big part of bank income. python3 witness/bank/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.1, N, 'Your bank pays you almost nothing. So where does your money go?', E(1.0, 0.3, 21))]),
    (1, 2.4, [(0.0, N, 'Grandma deposits one thousand dollars.', E(0.95))]),
    (2, 1.8, [(0.0, N, "But it doesn't sit in a vault.", E(1.0, 0.3, 23))]),
    (3, 2.0, [(0.0, N, 'The bank lends most of it out.', E(0.95))]),
    (4, 2.6, [(0.0, N, 'A car loan, at about seven and a half percent.', E(0.9))]),
    (5, 2.2, [(0.0, N, 'Credit cards? Over twenty-one percent!', E(1.0, 0.3, 21))]),
    (6, 1.8, [(0.0, N, "And Grandma's savings account?", E(0.95))]),
    (7, 2.8, [(0.0, N, 'The average one pays about zero point four percent.', E(0.95))]),
    (8, 2.0, [(0.0, N, "That's about four dollars a year.", E(1.0, 0.3, 23))]),
    (9, 3.4, [(0.0, N, 'On a credit card, that same thousand could earn the bank over two hundred.', E(1.0, 0.3, 21))]),
    (10, 3.4, [(0.0, N, "That gap is called the spread. It's a big part of how banks make money.", E(0.9))]),
    (11, 2.8, [(0.0, N, 'Did you know your bank does this? Tell me in the comments.', E(1.0, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'bank', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'bank', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Where Does Your Bank Put Your Savings?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
