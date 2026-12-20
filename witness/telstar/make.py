"""Football reel 3 for AH FOOTBALL: "Why Was the Football Black and White?" (~25 s). Object-history format.
Facts: Adidas Telstar, official ball of the 1970 FIFA World Cup (Mexico), 32 panels = 12 black pentagons + 20 white hexagons
(truncated icosahedron); the design was meant to show up better on black-and-white TV, which most viewers still watched; the
name comes from the Telstar communications satellite. No brand logos shown. python3 witness/telstar/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/telstar/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, "It's 1970. Millions are watching the World Cup on black-and-white TV.", E(1.0, 0.3, 21))]),  # family round an old TV
    (1, 2.8, [(0.0, N, 'But the old brown ball keeps vanishing into the grey grass.', E(1.0, 0.3))]),                # b&w TV: brown ball melts into grass
    (2, 2.4, [(0.0, N, 'Where is it?', E(1.0, 0.3, 23))]),                                                            # dad squints, leans in
    (3, 2.6, [(0.0, N, 'So a new ball was built from thirty-two panels:', E(1.0, 0.3))]),                            # panels fly in, assemble
    (4, 2.8, [(0.0, N, 'twelve black pentagons, and twenty white hexagons.', E(1.0, 0.3))]),                          # pentagons glow, hexagons pop
    (5, 2.8, [(0.0, N, 'On a grey screen, that pattern flickers as it spins,', E(1.0, 0.3))]),                       # b&w TV, spinning ball pops out
    (6, 2.2, [(0.0, N, 'so you can always find it.', E(1.0, 0.3))]),                                                  # tracking bracket, family cheers
    (7, 2.6, [(0.0, N, 'They named it Telstar, after a TV satellite.', E(1.0, 0.3))]),                              # satellite in space, beam
    (8, 3.0, [(0.0, N, 'And that black-and-white ball became the picture of football itself.', E(1.0, 0.3, 23))]),  # icon everywhere: signs, pins
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'telstar', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    starts[2] = round(round((tl['l2']['end'] - 0.75) * 24) / 24, 4)   # 'Where is it?' is only 0.5 s of voice: the squint starts on 'grey grass'
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'heart': [], 'silence': [],
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': []}
S = {'story': 'telstar', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Was the Football Black and White', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
