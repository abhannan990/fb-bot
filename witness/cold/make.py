"""Football reel 4 for AH FOOTBALL: "Why Your Football Goes Flat in the Cold" (~25 s). Everyday-physics format, real cast.
Facts: gas pressure ~ absolute temperature (Gay-Lussac). Ball at 0.8 bar gauge (1.8 bar abs) at 20 C -> 1.8*273/293 = 1.68 bar abs
= ~0.68 bar gauge at 0 C, nothing leaks; FIFA range 0.6-1.1 bar; cold rubber is stiffer and less bouncy. python3 witness/cold/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cold/src/shots.js
BEATS = [
    (0, 2.8, [(0.1, N, "A freezing morning. You kick your football... and it just dies.", E(1.0, 0.3, 21))]),   # teen kicks, ball thuds, barely rolls
    (1, 2.6, [(0.0, N, "Is it flat? No. Not a single bit of air got out.", E(1.0, 0.3))]),                     # squeezes ball, puzzled; dad shrugs
    (2, 2.8, [(0.0, N, 'Inside, the ball is packed with air molecules, flying around.', E(1.0, 0.3))]),       # x-ray ball: fast molecules
    (3, 2.8, [(0.0, N, 'They slam into the wall, and that push is the pressure.', E(1.0, 0.3))]),              # hits glow on the wall
    (4, 2.4, [(0.0, N, 'But in the cold, they slow right down.', E(1.0, 0.3))]),                              # frost creeps, molecules turn blue
    (5, 2.6, [(0.0, N, 'Softer hits. Less push. The ball goes soft.', E(1.0, 0.3))]),
    (6, 3.0, [(0.0, N, 'Point eight bar drops to under point seven. And the rubber stiffens too.', E(1.0, 0.3))]),  # gauge needle drops
    (7, 2.2, [(0.0, N, 'Now bring it inside to warm up.', E(1.0, 0.3))]),                                     # by the radiator
    (8, 3.0, [(0.0, N, 'Same ball, same air. And the bounce is back.', E(1.0, 0.3, 23))]),                   # big bounce, fist pump
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cold', 'timeline.json')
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
S = {'story': 'cold', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Your Football Goes Flat in the Cold', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
