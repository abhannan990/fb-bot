"""AH MARKETS Short: "Why Is American Money Green?" (~33 s). Look: 1861 candle-lit print shop + bellows camera (B/W photo of a note),
1929 note shrink, ink vats; real dad as the counterfeiter (Kimodo sneak), real teen ending.
Facts: NY Fed Liberty Street Economics "It's Not Easy Being Green" (1861 Civil War notes, 'greenbacks'; BEP: green ink deterred
photographic counterfeiting, early cameras saw only black and white; green couldn't be removed without disturbing the black ink);
BEP FAQ (no definite explanation for the original choice; kept in 1929 small notes: pigment readily available, resistant to chemical
and physical changes, identified with strong and stable credit). python3 witness/green/make.py"""

import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, 'Why is American money green... and not blue, or red?', E(1.0, 0.3, 21))]),
    (1, 2.2, [(0.0, N, 'It started in eighteen sixty-one, during the Civil War.', E(0.9))]),
    (2, 2.0, [(0.0, N, 'The new paper dollars got a nickname: greenbacks.', E(1.0, 0.3, 23))]),
    (3, 2.0, [(0.0, N, 'Back then, crooks copied money with cameras.', E(0.95))]),
    (4, 1.8, [(0.0, N, 'But old cameras only saw black and white.', E(0.95))]),
    (5, 1.8, [(0.0, N, 'So the green turned into dull gray on the fakes.', E(1.0, 0.3, 21))]),
    (6, 2.4, [(0.0, N, "And you couldn't scrub the green off without wrecking the black ink.", E(0.95))]),
    (7, 2.4, [(0.0, N, 'In nineteen twenty-nine, dollars got smaller, and the green stayed.', E(0.9))]),
    (8, 2.4, [(0.0, N, 'Green ink was easy to get, tough, and it looked strong and stable.', E(1.0, 0.3, 23))]),
    (9, 2.2, [(0.0, N, 'If you could pick a new color for money, what would it be? Tell me below.', E(0.95))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'green', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'green', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Is American Money Green?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
