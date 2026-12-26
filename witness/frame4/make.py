"""Rich or Broke reel 29 (26 Dec 2026): the $4 picture that hid a first printing of the Declaration of Independence. Look: EMBROIDERY.
Facts: SOURCES.txt. python3 witness/frame4/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'He paid four dollars for an old picture. He only wanted the frame.'),
    (1, 5, 'It was a flea market in Pennsylvania, in 1989. The painting was torn.'),
    (2, 4.5, 'So at home, he tried to take it out. And the frame fell apart.'),
    (3, 4, 'But behind the canvas, there was a folded sheet of paper.'),
    (4, 5, 'It looked like the Declaration of Independence. A friend said, get it checked.'),
    (5, 6, 'It was real. Printed in July 1776, in the very first batch.'),
    (6, 4, 'In 1991, it sold for 2.4 million dollars.'),
    (7, 4, 'Nine years later, it sold again. For eight million.'),
    (8, 3, 'All because he wanted the frame.'),
]
SAY = {1: 'It was a flea market in Pennsylvania, in nineteen eighty-nine. The painting was torn.', 5: 'It was real. Printed in July, seventeen seventy-six, in the very first batch.', 6: 'In nineteen ninety-one, it sold for two point four million dollars.'}
POST = {8: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
for i, w in SAY.items(): lines[i]['say'] = w
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'frame4', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'frame4', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Paid $4 for a Frame. A Fortune Was Behind It.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
