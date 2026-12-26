"""Rich or Broke reel 33 (26 Dec 2026): Ida and Isidor Straus of Macy's, Titanic money series 1. Look: REAL PHOTOS FILLING THE SCREEN.
Facts: SOURCES.txt. python3 witness/straus/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3.5, 'She could have left the Titanic. She stayed.'),
    (1, 4, 'Ida Straus was rich. Her husband, Isidor, was an owner of Macy\'s.'),
    (2, 4, 'As the ship went down, the lifeboats took women first. Ida would not get in.'),
    (3, 5, 'A friend who lived remembered her answer. "As we have lived, so we will die. Together."'),
    (4, 4, 'She gave her fur coat to her maid, and sent her to the lifeboat.'),
    (5, 3.5, 'The couple were seen on deck, arm in arm.'),
    (6, 4.5, 'The maid lived. She tried to give the coat back. The family told her to keep it.'),
    (7, 3.5, 'They owned one of the biggest stores in the world. She chose him.'),
]
SAY = {1: 'Ida Straus was rich. Her husband, Isidor, was an owner of Macy\'s.'}
POST = {3: 0.35, 7: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
for i, w in SAY.items(): lines[i]['say'] = w
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'straus', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'straus', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'She Could Have Left the Titanic. She Stayed.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
