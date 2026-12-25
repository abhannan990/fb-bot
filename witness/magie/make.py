"""Rich or Broke reel 27 (25 Dec 2026): Lizzie Magie, the woman behind Monopoly, got $500. Look: A 3D BOARD GAME ON A LAMP-LIT TABLE.
Facts: SOURCES.txt. python3 witness/magie/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'She invented the game behind Monopoly. She got five hundred dollars.'),
    (1, 5, 'In 1904, Lizzie Magie patented a board game. Players bought land, and charged rent.'),
    (2, 5, 'But she made it as a warning. One player gets rich, and everyone else goes broke.'),
    (3, 4, 'People loved it. For thirty years, they copied it by hand.'),
    (4, 5, 'Then Charles Darrow sold a version, and said the idea was his. He became a millionaire.'),
    (5, 4, 'And Lizzie? They bought her patent for five hundred dollars.'),
    (6, 5, 'Her game showed how one player takes everything. Then it happened to her.'),
]
POST = {6: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'magie', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
lines[1]['say'] = 'In nineteen oh four, Lizzie Magie patented a board game. Players bought land, and charged rent.'
json.dump({'story': 'magie', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'The Woman Who Got $500 for Monopoly', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
