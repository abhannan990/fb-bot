"""Football reel 9 for AH FOOTBALL: "Why Football Pitches Have Stripes" (~25 s, loops). Bright stadium, drone orbit, groundsman + roller mower, macro blades.
Facts: stripes come from mowing/rolling in alternate directions; a roller bends the blades; blades bent away from the viewer look lighter (more of the lit flat blade surface), bent toward look darker; same grass, no paint; seen from the other end the stripes swap. python3 witness/stripes/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cold/src/shots.js
BEATS = [
    (0, 2.4, [(0.0, N, "Watch these stripes swap colours as we turn around.", E(1.0, 0.3, 21))]),          # FRAME 1: drone orbit, stripes flip light/dark
    (1, 2.2, [(0.0, N, "It's all the same grass. There's no paint.", E(0.9, 0.3, 31))]),                     # macro on a stripe edge
    (2, 3.0, [(0.0, N, 'The mower drags a heavy roller that bends the blades flat.', E(1.0, 0.3))]),         # groundsman + mower, roller bending blades
    (3, 3.2, [(0.0, N, 'Blades bent away from you show their shiny flat side, so they look light.', E(1.0, 0.3))]),
    (4, 3.0, [(0.0, N, 'Blades bent toward you show their shadowy tips, so they look dark.', E(1.0, 0.3))]),
    (5, 2.6, [(0.0, N, 'Mow up and down in rows, and you get stripes.', E(1.0, 0.3))]),                      # top-down, stripes appear behind the mower
    (6, 2.0, [(0.0, N, 'Now walk to the other end of the pitch...', E(1.0, 0.3, 23))]),                     # loop -> line 1
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'stripes', 'timeline.json')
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
S = {'story': 'stripes', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Football Pitches Have Stripes', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
