"""Military Short (19 Dec 2026, tank trick + named real person): Sgt Curtis G. Culin (102nd Cavalry Recon Sqn) welded
steel prongs cut from German beach obstacles onto a Sherman so it could punch through Normandy hedgerows instead of climbing them
and exposing its thin belly. About three in five First Army Shermans had cutters for Operation Cobra (Wikipedia Curtis G. Culin, Rhino tank).
python3 witness/culin/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line
    (0, 2.6, [(0.1, N, 'How did a Sherman tank smash straight through a wall of earth?', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Normandy, nineteen forty-four. Every field is boxed in by hedges on banks of earth.', E(0.85))]),
    (2, 2.6, [(0.0, N, 'A tank that climbs over shows its thin belly to German guns.', E(0.85))]),
    (3, 2.2, [(0.0, N, 'Then Sergeant Curtis Culin had an idea.', E(0.85))]),
    (4, 2.6, [(0.0, N, 'Cut the steel from German beach obstacles.', E(0.85))]),
    (5, 2.6, [(0.0, N, 'Weld it to the front of the tank, like teeth.', E(0.85))]),
    (6, 2.6, [(0.0, N, 'The teeth dig in, and the tank bursts through the hedge.', E(0.9))]),
    (7, 2.8, [(0.0, N, 'Soon, three in five Shermans had teeth, made from German steel.', E(0.9))]),
    (8, 1.6, [(0.0, N, 'So that is how,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'culin', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'culin', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Sergeant Who Gave Sherman Tanks Teeth', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_daniel', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
