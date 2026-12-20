"""Zack-style football "you" reel for AH FOOTBALL: "Why So Many Goals Come in the Last 15 Minutes" (~33 s).
Facts: the 76-90+ minute period has the highest share of goals in top leagues (e.g. Premier League goal-timing stats);
outfield players run ~10-13 km per match; sweat loss ~1-3 L per match; after a match about half of the thigh muscle fibres
are completely or almost empty of glycogen (Krustrup et al., Med Sci Sports Exerc 2006); late-match fatigue lowers sprint
performance and decision speed. Narrator = Chatterbox emo on a Kokoro reference voice (same as the gum reel).
python3 witness/lategoals/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lategoals/src/shots.js
BEATS = [
    (0, 2.6, [(0.1, N, "You're a defender. It's the eighty-fifth minute.", E(0.85, 0.35, 21))]),   # defender bent over, gasping
    (1, 3.2, [(0.0, N, 'And this is when more goals go in than at any other time.', E(0.8))]),      # goals-per-15-min bars, last one glows
    (2, 1.6, [(0.0, N, "Why? Let's look inside your legs.", E(0.9))]),                               # camera dives into the thigh
    (3, 3.2, [(0.0, N, 'Your muscles run on a fuel called glycogen, packed into every fibre.', E(0.7))]),
    (4, 1.8, [(0.0, N, 'At kick-off, every tank is full.', E(0.8))]),
    (5, 2.4, [(0.0, N, "But you've run eleven kilometres,", E(0.75))]),                              # glowing run trail scribbles the pitch
    (6, 2.2, [(0.0, N, 'and sweated out two litres of water.', E(0.75))]),                           # sweat, bottle drains
    (7, 3.0, [(0.0, N, 'Now half of your muscle fibres are almost empty.', E(0.9))]),                # fibres go red, low-fuel blink
    (8, 2.6, [(0.0, N, 'Your sprint slows down. Your brain gets foggy.', E(0.8))]),                  # x-ray brain fog
    (9, 2.4, [(0.0, N, 'You react a split second too late.', E(0.9))]),                              # striker flies past, slow-mo
    (10, 2.6, [(0.0, N, "That's why coaches bring on fresh legs,", E(0.75))]),                       # sub board, full tanks
    (11, 3.2, [(0.0, N, 'and why the last fifteen minutes are pure chaos.', E(0.95, 0.35, 23))]),   # net bulges, crowd erupts
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'lategoals', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {3: 0.4, 4: 0.4, 7: 0.4, 8: 0.6}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'heart': [], 'silence': [],
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': []}
S = {'story': 'lategoals', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why So Many Goals Come in the Last 15 Minutes', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
