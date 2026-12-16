"""Football reel 6 for AH FOOTBALL: "Why Do Footballers Get Cramp?" (~25 s). Real cast, night match under floodlights.
Facts: exercise-associated muscle cramp; leading theory = neuromuscular fatigue (overexcited motor neurons, less inhibition);
dehydration/electrolyte loss is a contested contributor (hence "may"); static stretch relieves it. python3 witness/cramp/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cold/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, "Ninety minutes in, he sprints... and his calf locks solid.", E(1.0, 0.3, 21))]),     # night match, sprint, grabs calf, goes down
    (1, 1.6, [(0.0, N, "That's a cramp.", E(1.0, 0.3))]),                                                    # x-ray calf, muscle red and knotted
    (2, 3.0, [(0.0, N, 'Inside the muscle, millions of fibres pull and relax, on command from nerves.', E(1.0, 0.3))]),   # fibres + nerve sparks
    (3, 2.6, [(0.0, N, 'After a long, hard match, those nerves get tired and jumpy.', E(1.0, 0.3))]),
    (4, 2.4, [(0.0, N, "They keep firing... and the muscle can't switch off.", E(1.0, 0.3))]),
    (5, 2.4, [(0.0, N, 'Losing lots of sweat may make it worse.', E(1.0, 0.3))]),
    (6, 3.0, [(0.0, N, 'The fix? Stretch it. Pull the toes up, and the muscle lets go.', E(1.0, 0.3))]),
    (7, 1.8, [(0.0, N, 'Then rest, and drink.', E(1.0, 0.3))]),
    (8, 2.4, [(0.0, N, 'Ever had one mid-game? Tell me below.', E(1.0, 0.3, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cramp', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'heart': [], 'silence': [],
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': []}
S = {'story': 'cramp', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Do Footballers Get Cramp?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
