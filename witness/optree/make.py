"""Military Short (24 Dec 2026): the fake dead tree of World War One, with a soldier inside.
Pattern: "How X became Y" + a hidden person (outlier scan 24 Dec); own story and wording.
Facts: IWM 'Why the British Army built fake trees' (artist sketched the real tree in No Man's Land at night / first light; steel cylinder in sections, painted canvas skin; the original cut down and the replica put
in its place in the dark while artillery fire covered the noise; about 45 British trees known) + Wikipedia 'Camouflage tree' (March 1916, a dead willow, replaced in one night; periscope; French first, May 1915).
python3 witness/optree/make.py   (writes shots.json + script22.json for voice 22)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [   # soldier inside the tree -> why -> nobody looks at a dead tree -> the sketch -> the copy -> the guns -> the swap -> the morning
    (0, 4.2, 'There is a soldier hiding inside this dead tree. And he is watching the enemy.'),
    (1, 4.4, 'World War One. If you looked over the trench, a sniper shot you.'),
    (2, 4.4, 'But out in the mud stood dead trees. And nobody looks twice at a dead tree.'),
    (3, 4.4, 'So one night, an army artist crawled out and sketched one. Every crack, every branch.'),
    (4, 4.6, 'Then a workshop built an exact copy. Painted canvas outside, and a steel tube inside.'),
    (5, 4.0, 'Next, the big guns opened fire. Not to hit anything. Just to make noise.'),
    (6, 4.4, 'Because under that noise, soldiers cut down the real tree, and put up the fake one.'),
    (7, 4.6, 'In the morning, nothing had changed. Except now, the tree was looking back.'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {0: 0.15, 6: 0.1}.get(i, 0.05)})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'optree', 'timeline_t.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'optree', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How a Dead Tree Became a Spy #shorts', 'speed': 1.08, 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
