"""Military Short (25 Dec 2026): why T-34 crews carried a spare gearbox into battle. Facts: SOURCES.txt. python3 witness/gearbox/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3, 'Why did this tank carry a spare gearbox on its back?'),
    (1, 4.5, 'In 1941, the T-34 shocked the Germans. Their shells bounced right off.'),
    (2, 2.5, 'But its own gearbox kept breaking.'),
    (3, 3.8, 'Just changing gear could take over a hundred kilos of force.'),
    (4, 4, 'And when it failed, there were hardly any recovery trucks to help.'),
    (5, 6, 'So crews tied a spare one on the back, drove into battle, and swapped it in the field.'),
    (6, 5, 'In 1943, a better gearbox arrived. This time, with five speeds.'),
]
POST = {6: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'gearbox', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
lines[1]['say'] = 'In nineteen forty-one, the T thirty-four shocked the Germans. Their shells bounced right off.'
lines[6]['say'] = 'In nineteen forty-three, a better gearbox arrived. This time, with five speeds.'
json.dump({'story': 'gearbox', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'Why T-34 Crews Carried a Spare Gearbox Into Battle', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
