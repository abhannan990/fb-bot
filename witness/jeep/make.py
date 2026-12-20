"""Military reel (15 Dec 2026): "Why WW2 Jeeps Had a Steel Pole on the Front".
Facts: in 1944-45 German troops strung wires across roads at about neck height; US jeeps often drove with the windshield
folded down (no glare, no dust on glass), so the wire could injure or kill the men in front. Units welded a vertical angle-iron
"wire cutter" (wire catcher) to the front bumper, notched at the top to catch and snap the wire.
Sources: Wikipedia - Wire catcher; worldwarwings.com - Why Did WWII-Era Jeeps Have Iron Poles?; 42fordgpw.com - Wire anti-decapitation device.
python3 witness/jeep/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'Why did this jeep have a steel pole sticking up from the front?', E(0.9, 0.35, 21))]),
    (1, 3.5, [(0.0, N, 'Summer, 1944. Two American soldiers race down a French country road.', E(0.85))]),
    (2, 4.0, [(0.0, N, 'Their windshield is folded flat, so the glass can not flash in the sun and give them away.', E(0.8))]),
    (3, 2.5, [(0.0, N, 'But the enemy had a nasty trick.', E(0.95))]),
    (4, 3.5, [(0.0, N, 'A thin steel wire, pulled tight across the road, right at neck height.', E(0.9))]),
    (5, 3.0, [(0.0, N, 'At full speed, it could kill the men in the front seats.', E(0.9))]),
    (6, 3.5, [(0.0, N, 'So mechanics welded a tall iron post to the front bumper.', E(0.8))]),
    (7, 3.5, [(0.0, N, 'It hits the wire first, and the hook at the top snaps it.', E(0.9))]),
    (8, 3.0, [(0.0, N, 'Would you have spotted that wire in time? Tell me in the comments.', E(0.85, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'jeep', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'jeep', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why WW2 Jeeps Had a Steel Pole on the Front', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_onyx', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
