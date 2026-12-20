"""AH MARKETS Short: "Is It Illegal to Burn Your Own Money?" (~38 s, true story + law).
Facts: 23 Aug 1994 the K Foundation burned GBP 1 million (GBP 50 notes, 20 bundles) in a boathouse on Jura, Scotland; took
well over an hour; Drummond said ~GBP 900k actually burned, rest went up the chimney; a local fisherman handed GBP 1,500
to police (Wikipedia: K Foundation Burn a Million Quid). US: 18 USC 333 - mutilating a Federal Reserve note with intent to
render it unfit to be reissued: fine and/or up to 6 months. 18 USC 331 - only FRAUDULENT altering of coins is a crime, so
pressed-penny machines are legal. Prosecutions for burning cash are very rare. python3 witness/burn/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'Two men just set fire to one million pounds.', E(0.85, 0.35, 21))]),
    (1, 3.0, [(0.0, N, 'This really happened, on a Scottish island, in 1994.', E(0.7))]),
    (2, 3.0, [(0.0, N, 'Twenty bundles of fifty pound notes went into the fire.', E(0.8))]),
    (3, 2.4, [(0.0, N, 'It took over an hour to burn it all.', E(0.8))]),
    (4, 2.2, [(0.0, N, 'Some notes even flew up the chimney,', E(0.85))]),
    (5, 3.6, [(0.0, N, 'and a fisherman found fifteen hundred pounds, and handed it to the police.', E(0.8))]),
    (6, 2.4, [(0.0, N, 'But what if you tried this in America?', E(0.9, 0.35, 23))]),
    (7, 3.0, [(0.0, N, "A federal law says, ruin a bill so it can't be used again,", E(0.75))]),
    (8, 2.4, [(0.0, N, 'and you could get up to six months in jail.', E(0.85))]),
    (9, 2.4, [(0.0, N, 'So why are squished penny machines legal?', E(0.9))]),
    (10, 3.4, [(0.0, N, "Because for coins, it's only a crime if you're trying to cheat someone.", E(0.75))]),
    (11, 2.4, [(0.0, N, 'Almost nobody gets charged for burning cash,', E(0.7))]),
    (12, 3.0, [(0.0, N, 'but the law is real. So keep that lighter away from your wallet.', E(0.9, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'burn', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'burn', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Is It Illegal to Burn Your Own Money', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
