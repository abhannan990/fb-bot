"""Rich or Broke reel 30 (26 Dec 2026): John Sutter, ruined by the gold on his own land. Look: SAND ON A LIGHT TABLE.
Facts: SOURCES.txt. python3 witness/sutter/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3, 'They found gold on his land. And it ruined him.'),
    (1, 4.5, 'John Sutter owned fifty thousand acres in California, and twenty thousand cattle.'),
    (2, 4.5, 'In January 1848, a worker brought him some yellow flakes. He tested them. Real gold.'),
    (3, 3.5, 'Sutter asked his men to keep it secret for six weeks.'),
    (4, 2, 'It leaked in two.'),
    (5, 3.5, 'His workers ran off to dig. Even the cook.'),
    (6, 4.5, 'Then strangers camped all over his land, and his herds disappeared.'),
    (7, 2.5, 'By 1852, he was bankrupt.'),
    (8, 5, 'He asked Congress to pay him back. They went home without a vote. Two days later, he died.'),
    (9, 3, 'All that gold. And it ruined him.'),
]
SAY = {2: 'In January, eighteen forty-eight, a worker brought him some yellow flakes. He tested them. Real gold.', 7: 'By eighteen fifty-two, he was bankrupt.'}
POST = {9: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
for i, w in SAY.items(): lines[i]['say'] = w
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sutter', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'sutter', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'Gold on His Land Made Him Poor', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
