"""Military reel (three.js pipeline): "The Submarine That Was Sunk by Its Own Toilet" (U-1206, 14 Apr 1945). 14 Dec 2026.
Facts (Wikipedia 'German submarine U-1206', The Scotsman, IFLScience, War History Online, uboat.net): new deep-water toilet with a strict
valve sequence; per the commander's (Karl-Adolf Schlitt) report a toilet malfunction / wrong valve flooded the forward section; seawater reached
the batteries below -> chlorine gas; forced to surface ~8 nm off Peterhead at 61 m depth; British patrols bombed it; scuttled; 3 drowned
(4 dead incl. 1 illness the day before), 46 captured. Ends with a comment question. Narrator only.
python3 witness/flush/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'This German submarine was sunk by its own toilet.', E(0.9, 0.35, 21))]),
    (1, 2.6, [(0.0, N, 'April nineteen forty-five. U-boat twelve-oh-six is hunting, sixty metres under the sea off Scotland.', E(0.75))]),
    (2, 2.6, [(0.0, N, 'Its brand new toilet works deep underwater, but only if every valve is turned in the right order.', E(0.8))]),
    (3, 2.4, [(0.0, N, 'The captain uses it, and something goes wrong.', E(0.85))]),
    (4, 2.4, [(0.0, N, 'An engineer comes to help, and opens the wrong valve.', E(0.9))]),
    (5, 2.2, [(0.0, N, 'Seawater blasts into the boat!', E(1.0))]),
    (6, 2.8, [(0.0, N, 'Right under the floor are the batteries. Salt water hits them, and they start making poison gas.', E(0.9))]),
    (7, 2.4, [(0.0, N, 'Chlorine. The crew can barely breathe.', E(0.95))]),
    (8, 2.4, [(0.0, N, 'The captain has no choice. He takes the boat up to the surface.', E(0.85))]),
    (9, 2.4, [(0.0, N, 'British patrols spot them, and the bombs start falling.', E(0.95))]),
    (10, 2.8, [(0.0, N, 'The crew sink their own boat and jump. Three men drown. Forty-six are captured.', E(0.85))]),
    (11, 2.0, [(0.0, N, 'All because of one flush.', E(0.8))]),
    (12, 2.6, [(0.0, N, 'Would you have known which valve to turn?', E(0.85, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'flush', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'flush', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Submarine That Was Sunk by Its Own Toilet', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.06]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
