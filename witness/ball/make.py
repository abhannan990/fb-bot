"""Military reel (three.js gum pipeline): "Why Did Bomber Gunners Fly Curled Up Inside a Glass Ball?" (~45 s). 14 Dec 2026.
Facts: B-17 Sperry ball turret ~4 ft across, smallest crewman, fetal position, missions up to ~10 h, parachute left outside
(warhistoryonline 'Was Ball Turret Gunner the Worst Position'; EAA 'Life From Below a Bomber': '40 below outside', electric suit,
'could not take a parachute with me', 'very lonesome down there'); NMUSAF Gunners fact sheet (shortest crewmen, fetal position);
entry with guns pointed down; belly landing: sphere hits the ground first. Narrator only.  python3 witness/ball/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/ball/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'Why did this gunner fly curled up inside a glass ball?', E(0.85, 0.35, 21))]),
    (1, 2.8, [(0.0, N, 'Nineteen forty-four. A B-17 bomber, seven kilometres up.', E(0.75))]),
    (2, 3.2, [(0.0, N, 'Enemy fighters loved to attack from below, where nobody could see them.', E(0.85))]),
    (3, 2.8, [(0.0, N, 'So engineers hung a steel and glass ball under the belly.', E(0.75))]),
    (4, 1.8, [(0.0, N, 'Only four feet wide.', E(0.9))]),
    (5, 3.4, [(0.0, N, 'So the smallest man on the crew squeezed inside, knees to his chest.', E(0.8))]),
    (6, 3.4, [(0.0, N, 'There was no room for his parachute. He left it up in the plane.', E(0.85))]),
    (7, 3.6, [(0.0, N, 'Outside, it was forty below. Only an electric suit kept him from freezing.', E(0.8))]),
    (8, 3.2, [(0.0, N, 'For up to ten hours, he spun the ball, hunting fighters.', E(0.9))]),
    (9, 2.8, [(0.0, N, 'To get in or out, the guns had to point straight down.', E(0.75))]),
    (10, 3.0, [(0.0, N, 'And if the wheels jammed, the ball would hit the runway first.', E(0.9))]),
    (11, 2.2, [(0.0, N, 'So he had to climb out, fast.', E(0.9))]),
    (12, 3.4, [(0.0, N, 'The smallest man, in the loneliest seat of the whole war.', E(0.8, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'ball', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'ball', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Did Bomber Gunners Fly Curled Up Inside a Glass Ball?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
