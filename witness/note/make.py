"""AH MARKETS Short: "Can You Spot a Fake $100 Bill?" (~40 s). Look: night corner shop, neon + UV blacklight, spy groove.
Facts (uscurrency.gov, $100 note 2013-present features): blue 3-D security ribbon woven into the paper, bells change to
100s when tilted; bell in the copper inkwell shifts copper->green; portrait watermark of Franklin seen when held to light;
security thread left of portrait, "USA" and "100", glows pink under UV; raised printing, Franklin's shoulder feels rough.
Secret Service: don't return a suspected counterfeit to the passer, contact local police / Secret Service.
python3 witness/note/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.1, N, 'Someone just paid with this hundred. Is it fake?', E(1.0, 0.3, 21))]),
    (1, 2.2, [(0.0, N, "A real one hides secrets. Let's check.", E(0.95))]),
    (2, 3.0, [(0.0, N, 'Tilt it. A blue ribbon is woven into the paper,', E(0.9))]),
    (3, 2.6, [(0.0, N, 'and its bells flip into hundreds as you move it.', E(1.0, 0.3, 23))]),
    (4, 2.2, [(0.0, N, "This one? Just printed. Nothing moves.", E(1.0, 0.3, 21))]),
    (5, 3.0, [(0.0, N, 'The copper bell in the inkwell should turn green.', E(0.9))]),
    (6, 1.6, [(0.0, N, 'It stays copper.', E(0.95))]),
    (7, 3.0, [(0.0, N, 'Hold it to the light. A ghost of Franklin should appear.', E(1.0, 0.3, 23))]),
    (8, 3.2, [(0.0, N, 'And under a U V lamp, a hidden thread glows pink.', E(0.95))]),
    (9, 1.8, [(0.0, N, 'Nothing. It is fake!', E(1.0, 0.3, 21))]),
    (10, 3.2, [(0.0, N, "Never hand it back. Keep it, and call the police.", E(0.95))]),
    (11, 2.8, [(0.0, N, 'Now go check the hundreds in your wallet.', E(1.0, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'note', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'note', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Can You Spot a Fake $100 Bill?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
