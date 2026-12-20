"""Zack-style animal reel: "Why Do Cats Always Land On Their Feet" (~36 s).
Facts: righting reflex (head turns first to find 'down' with the inner ear/eyes, body bends in the middle,
front half twists one way with front legs tucked while back half counter-twists, then swaps; flexible spine,
loose shoulders with no fixed collarbone; tail helps). Needs ~30 cm of fall. Spread-out cat terminal velocity
~100 km/h (about half a skydiving human). Whitney & Mehlhaff 1987 (JAVMA): 132 cats fell from high-rises in
New York, average 5.5 storeys, ~90% survived; cats falling more than 7 storeys had fewer injuries per cat
(relax + spread once at top speed; survivor bias caveat). Vets call falls "high-rise syndrome".
python3 witness/catland/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, "Your cat slips off the balcony, upside down.", E(0.9, 0.3, 21))]),     # cat slips off rail, falls belly-up
    (1, 2.0, [(0.0, N, 'Watch what happens.', E(0.85))]),                                     # slow-mo, camera orbits falling cat
    (2, 2.6, [(0.0, N, 'First, its head turns to find which way is down.', E(0.8))]),         # head snaps round, inner-ear glow
    (3, 2.8, [(0.0, N, 'Then it bends in the middle, and spins its front half,', E(0.8))]),    # x-ray spine bends, front twists
    (4, 2.4, [(0.0, N, 'while the back half twists the other way.', E(0.8))]),                 # back half counter-twist arrows
    (5, 2.2, [(0.0, N, 'Back legs swing round. Feet down.', E(0.9, 0.3, 9))]),                 # legs swing, lands pose in air
    (6, 2.6, [(0.0, N, 'Then it spreads out, like a furry parachute.', E(0.85))]),            # flying-squirrel spread, wind lines
    (7, 2.6, [(0.0, N, 'Its top speed is about a hundred kilometres an hour.', E(0.8))]),      # speedo gauge 100 vs person 190
    (8, 3.0, [(0.0, N, 'In 1987, vets in New York studied a hundred and thirty-two cats that fell from tall buildings.', E(0.8))]),  # city towers, clipboards
    (9, 2.0, [(0.0, N, 'Nine out of ten survived.', E(0.9))]),                                 # 10 cat icons, 9 light up
    (10, 3.0, [(0.0, N, 'And cats that fell from above seven floors were often hurt less!', E(0.95, 0.3, 5))]),  # floor counter, twist
    (11, 2.6, [(0.0, N, 'At top speed, they relax and spread out to land softer.', E(0.8))]),  # cat relaxes, lands on legs
    (12, 2.8, [(0.0, N, 'But a fall can still badly hurt your cat, so keep those windows shut.', E(0.85, 0.35, 23))]),  # boy shuts window, cat purrs
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'catland', 'timeline.json')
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
WT = {}
if os.path.exists(TL):
    for l in json.load(open(TL))['lines']:
        for w in l.get('words', []): WT.setdefault((l['id'], w['w'].strip('.,?!').lower()), w['s'])
def W(lid, word, beat=None, off=0.0):
    """absolute time of a word (voice timeline); falls back to the beat start"""
    v = WT.get((lid, word))
    return round((v if v is not None else st[beat if beat is not None else 0]) + off, 3)
sfx = {}   # sound is built by reels3/bolt/sound.py
S = {'story': 'catland', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Do Cats Always Land On Their Feet', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
