"""Rich or Broke reel 25 (25 Dec 2026): Nauru, the island that got rich from bird droppings and went broke. Look: PAPER TOY THEATRE.
Facts: SOURCES.txt. python3 witness/nauru/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3, 'This tiny island got rich from bird droppings.'),
    (1, 5.5, 'Over thousands of years, the droppings turned to rock. And farms all over the world wanted it.'),
    (2, 5, 'By nineteen seventy-five, only one country was richer per person. Saudi Arabia.'),
    (3, 4.2, 'They bought Lamborghinis, for an island with nineteen miles of road.'),
    (4, 5, 'They bought planes, ships, hotels. And a London musical about Leonardo da Vinci.'),
    (5, 4, 'It ran for nearly four hours. It closed in five weeks.'),
    (6, 5.5, 'Then the rock was almost gone. And in two thousand five, the bank took their only plane.'),
    (7, 3.5, 'They dug up their own island, and spent it.'),
]
POST = {7: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'nauru', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'nauru', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'This Island Got Rich From Bird Droppings', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
