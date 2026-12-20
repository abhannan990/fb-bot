"""AH MARKETS Short: "The 100 Trillion Dollar Note" (~28 s loop, rule 0 complete story). Objects only: the Z$100 trillion note
(generic look, not a copy), price tags doubling, a bus/ bread price board, scissors cutting 12 zeros, a bank counter in 2015, a collector's
frame. Facts: Wikipedia "Zimbabwean one hundred trillion dollar note" (issued 16 Jan 2009; BBC: worth around US$30 on its first day;
2 Feb 2009 fourth dollar, note = 100 fourth dollars i.e. 12 zeros cut; Z$ suspended 12 Apr 2009; redeemable to 30 Sep 2015, face value
40 US cents in June 2015; collectors sell for much more). Hanke/Kwok: Nov 2008 prices doubled about every 24.7 hours.
python3 witness/zim/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line (~85 words)
    (0, 2.6, [(0.0, N, 'This banknote says one hundred trillion dollars...', E(1.0, 0.3, 21))]),
    (1, 2.6, [(0.0, N, "and today it's worth more as a souvenir than as money.", E(1.0, 0.3, 23))]),
    (2, 3.6, [(0.0, N, 'Zimbabwe printed it in two thousand nine, when prices were doubling about every day.', E(0.95))]),
    (3, 2.4, [(0.0, N, 'On its first day, it was worth about thirty US dollars.', E(0.95))]),
    (4, 3.6, [(0.0, N, 'Weeks later, the country cut twelve zeros off its money, and in April it dropped its dollar.', E(0.95))]),
    (5, 3.2, [(0.0, N, 'When old notes were bought back in twenty fifteen, this one was worth forty cents.', E(1.0, 0.3, 25))]),
    (6, 2.6, [(0.0, N, 'Now collectors pay far more... just to hold this.', E(1.0, 0.3, 21))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'zim', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)   # loop: no tail
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'zim', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The 100 Trillion Dollar Note', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
