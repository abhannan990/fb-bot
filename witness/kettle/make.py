"""Military Short (25 Dec 2026): why British tanks have a kettle inside. Facts: SOURCES.txt. python3 witness/kettle/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3.2, 'Why does a British tank have a kettle inside?'),
    (1, 5.2, 'In World War Two, crews climbed out to make tea, on a fire in an old petrol can.'),
    (2, 7.5, 'That was dangerous. In Normandy, a Tiger surprised men standing beside their tanks. Fourteen tanks were lost in fifteen minutes.'),
    (3, 6, 'The army counted. Late in the war, over a third of tank unit casualties were outside their vehicles.'),
    (4, 4.5, 'Then came a new tank, the Centurion, with an electric box inside.'),
    (5, 3.8, 'It boils water, heats dinner, and nobody opens the hatch.'),
    (6, 3.5, 'British tanks still carry one today.'),
]
POST = {6: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'kettle', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'kettle', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'Why Do British Tanks Have a Kettle Inside?', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
