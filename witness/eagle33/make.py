"""Rich or Broke reel 28 (25 Dec 2026): the 1933 $20 gold coin that was illegal to own. Look: BLACK-AND-WHITE CRIME FILM IN 3D, only the gold has colour.
Facts: SOURCES.txt. python3 witness/eagle33/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 5, 'This twenty dollar coin was illegal to own. Then it sold for almost nineteen million.'),
    (1, 6, 'In 1933, America made almost half a million of them. But none were ever released. Nearly all were melted down.'),
    (2, 4, 'A few slipped out of the Mint. One went to the king of Egypt.'),
    (3, 3, 'Then it vanished. For forty years.'),
    (4, 5, 'In 1996, a dealer brought one to a New York hotel. The buyers were secret agents.'),
    (5, 6, 'After five years in court, just one could be sold. The buyer paid seven million, plus twenty dollars extra.'),
    (6, 4, 'Why the extra twenty? To make it real money at last.'),
]
POST = {6: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'eagle33', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
lines[1]['say'] = lines[1]['text'].replace('1933', 'nineteen thirty-three')
lines[4]['say'] = lines[4]['text'].replace('1996', 'nineteen ninety-six')
json.dump({'story': 'eagle33', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'Why This $20 Coin Was Illegal to Own', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
