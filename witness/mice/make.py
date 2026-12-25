"""Military Short (25 Dec 2026): the mice that stopped German tanks near Stalingrad. Facts: SOURCES.txt. python3 witness/mice/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 2.5, 'How did mice stop German tanks?'),
    (1, 5, 'Near Stalingrad, in 1942, a German tank division was running short of fuel.'),
    (2, 5, 'So the crews parked their tanks, and covered them with straw against the frost.'),
    (3, 5, 'Field mice moved in. And inside the tanks, they chewed through the wires.'),
    (4, 6, 'Then the Soviets attacked. The crews ran to their tanks. Many would not start.'),
    (5, 4.5, 'Out of about a hundred tanks, only about thirty were ready to fight.'),
    (6, 4.5, 'Weeks later came an order. This must never happen again.'),
]
POST = {6: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'mice', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
lines[1]['say'] = 'Near Stalingrad, in nineteen forty-two, a German tank division was running short of fuel.'
json.dump({'story': 'mice', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'Mice Stopped These German Tanks', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
