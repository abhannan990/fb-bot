"""Football reel 7 for AH FOOTBALL: "Why the Referee Spray Disappears" (~20 s, loops). Sunny stadium pitch, referee + wall.
Facts (Wikipedia Vanishing spray, LiveScience 2014): ~80% water, ~17% butane, ~1% surfactant; butane expands into foam bubbles, which pop and the line vanishes in about a minute. Law: wall 9.15 m (10 yd). python3 witness/spray/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cold/src/shots.js
BEATS = [
    (0, 1.8, [(0.0, N, "This white line is about to vanish.", E(1.0, 0.3, 21))]),                          # FRAME 1: foam line already fizzing away on the grass
    (1, 2.4, [(0.0, N, 'Players in a free-kick wall kept creeping closer.', E(1.0, 0.3))]),                  # wall shuffles forward
    (2, 2.2, [(0.0, N, 'So the referee sprays a line, nine point one five metres out.', E(0.9, 0.3, 31))]),   # ref sprays line
    (3, 2.0, [(0.0, N, 'Inside the can: mostly water, a little gas, and soap.', E(1.0, 0.3))]),              # x-ray can
    (4, 2.4, [(0.0, N, 'The gas puffs the soapy water into millions of tiny bubbles.', E(1.0, 0.3))]),        # nozzle macro, bubbles
    (5, 2.0, [(0.0, N, 'Then the bubbles pop, one by one.', E(1.0, 0.3))]),                                  # macro foam popping
    (6, 1.8, [(0.0, N, 'In about a minute, the line is gone.', E(1.0, 0.3, 23))]),                            # loop -> line 1
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'spray', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'heart': [], 'silence': [],
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': []}
S = {'story': 'spray', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why the Referee Spray Disappears', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
