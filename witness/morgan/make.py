"""Rich or Broke reel 7 (22 Dec 2026): J.P. Morgan locks the bankers in his library, Panic of 1907. Archive light-table look (engine reels3/morgan).
Facts (en.wikipedia Panic of 1907; themorgan.org exhibition guide stop 23): Oct-Nov 1907 runs on New York trust companies, no central bank;
night of 2-3 Nov 1907 about 120 bank and trust company officials at Morgan's library; "Morgan had locked them in the library and pocketed the key";
he told the trust companies to provide a loan of $25 million to save the weaker institutions; just after 4 a.m. they signed (Morgan guide);
the panic led to the Federal Reserve (1913). python3 witness/morgan/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.6, [(0.1, N, 'In nineteen oh seven, New York banks were collapsing. And America had no central bank.', E(0.95, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'So everyone turned to one banker. J.P. Morgan.', E(0.85, 0.35, 7))]),
    (2, 3.6, [(0.0, N, 'One night, he called about a hundred and twenty bankers to his private library.', E(0.8, 0.35, 7))]),
    (3, 3.2, [(0.0, N, 'Then he locked the door, and put the key in his pocket.', E(0.9, 0.35, 7))]),
    (4, 4.4, [(0.0, N, 'Nobody could leave until they agreed to lend twenty-five million dollars, to save the weaker banks.', E(0.85, 0.35, 7))]),
    (5, 2.6, [(0.0, N, 'Just after four in the morning, they signed.', E(0.85, 0.35, 7))]),
    (6, 4.4, [(0.0, N, 'Six years later, America created the Federal Reserve. So one man would never have to do this again.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'morgan', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'morgan', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Locked 120 Bankers in a Room Until They Paid', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
