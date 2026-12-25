"""Rich or Broke reel 23 (25 Dec 2026): Germany 1923, money cheaper than firewood. Look: 1920s POSTER, cream, black and red flat shapes.
Facts: Wikipedia 'Hyperinflation in the Weimar Republic': a loaf in Berlin about 160 marks at the end of 1922, 200 billion marks by late 1923; one US dollar = 4.2105 trillion marks in Nov 1923; Rentenmark 16 Nov 1923, twelve zeros cut. Burning notes, children with bundles, pay every day (PBS Commanding Heights): see SOURCES.txt. python3 witness/weimar/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'This woman is lighting her stove with money. It is not even worth saving.'),
    (1, 4, 'Germany, nineteen twenty-three. The government kept printing money.'),
    (2, 5, 'So prices ran away. In nineteen twenty-two, a loaf of bread cost a hundred and sixty marks.'),
    (3, 3.4, 'One year later, it cost two hundred billion.'),
    (4, 5, 'Workers were paid every day, and ran to the shops before prices went up again.'),
    (5, 3, 'Children built towers with bundles of cash.'),
    (6, 3, 'One dollar was worth four trillion marks.'),
    (7, 5.5, 'Then came a new money, with twelve zeros cut off. And the old notes were just paper.'),
]
POST = {7: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'weimar', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'weimar', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'Why This Woman Burned Her Money', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
