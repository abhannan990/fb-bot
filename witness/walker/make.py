"""Rich or Broke reel 32 (26 Dec 2026): Madam C. J. Walker, from washerwoman to a mansion. Look: PRINTS ON BED SHEETS ON A WASHING LINE.
Facts: SOURCES.txt. python3 witness/walker/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'She washed clothes for a dollar fifty a day. Then she built a mansion.'),
    (1, 4, 'Sarah Breedlove was an orphan at seven. Then a widow, with a little girl.'),
    (2, 4, 'For years, she washed other people\'s clothes. Then her hair began to fall out.'),
    (3, 3, 'She started selling a hair cream for another woman.'),
    (4, 4, 'In 1905, she moved to Denver and made her own. She started with a dollar twenty-five.'),
    (5, 3, 'She put a new name on the tin. Madam C. J. Walker.'),
    (6, 3.5, 'And she did not sell alone. About forty thousand people sold for her.'),
    (7, 3.5, 'In her last year, sales passed half a million dollars.'),
    (8, 3, 'And it all began with a dollar twenty-five.'),
]
SAY = {4: 'In nineteen oh five, she moved to Denver and made her own. She started with a dollar twenty-five.', 5: 'She put a new name on the tin. Madam See Jay Walker.'}
POST = {8: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
for i, w in SAY.items(): lines[i]['say'] = w
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'walker', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'walker', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'She Washed Clothes for $1.50 a Day. Then She Built a Mansion.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
