"""Football reel 5 for AH FOOTBALL: "Why Does a Football Curve in the Air?" (~26 s). Real cast, sunny training ground.
Facts: Magnus effect (spinning ball deflects the airflow/wake one way -> force the other way); Roberto Carlos free kick v France, Tournoi de France, 3 June 1997, ~35 m. python3 witness/curve/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cold/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, "He shoots straight at the wall... and the ball bends right around it.", E(1.0, 0.3, 21))]),   # free kick at dummy wall, ball curves into the net
    (1, 1.8, [(0.0, N, "That's not magic. It's spin.", E(1.0, 0.3))]),                                          # replay, slow-mo ball spinning
    (2, 2.6, [(0.0, N, 'Hit the ball off-centre, and it spins as it flies.', E(1.0, 0.3))]),                    # boot strikes side of ball, contact marker
    (3, 3.2, [(0.0, N, 'One side spins with the air rushing past. The other side spins against it.', E(1.0, 0.3))]),   # x-ray airflow lines around ball
    (4, 2.6, [(0.0, N, 'So the air gets flung off the back, to one side.', E(1.0, 0.3))]),                     # wake deflected
    (5, 2.6, [(0.0, N, 'Push air one way... and the air pushes the ball the other way.', E(1.0, 0.3))]),       # force arrow, path bends
    (6, 1.8, [(0.0, N, 'Scientists call it the Magnus effect.', E(1.0, 0.3))]),                                  # label
    (7, 3.2, [(0.0, N, 'Roberto Carlos used it in 1997 to bend a free kick from thirty-five metres.', E(1.0, 0.3))]),   # top-down path of a 35 m curve
    (8, 2.4, [(0.0, N, 'Could you bend one like that? Tell me below.', E(1.0, 0.3, 23))]),                     # teen grins, ball in hands
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'curve', 'timeline.json')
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
S = {'story': 'curve', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Does a Football Curve in the Air?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
