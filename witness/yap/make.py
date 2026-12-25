"""Rich or Broke reel 26 (25 Dec 2026): Yap stone money, a stone at the bottom of the sea is still money. Look: PAINTED STONE RELIEF.
Facts: SOURCES.txt. python3 witness/yap/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'This money is at the bottom of the sea. It still works.'),
    (1, 5.5, 'On the island of Yap, big money was made of stone. The biggest piece weighs four tons.'),
    (2, 4.5, 'Men cut the stones on another island, and brought them home by canoe.'),
    (3, 3.6, 'One sank in a storm. Nobody ever saw it again.'),
    (4, 4.5, 'But everyone agreed it was still down there. So its owner stayed rich.'),
    (5, 5, 'Then the Germans wanted better roads. So they painted black crosses on the stones.'),
    (6, 5, 'Suddenly the island was poor. The roads were fixed, and the crosses washed off.'),
    (7, 3, 'And everyone was rich again.'),
]
POST = {7: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'yap', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'yap', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'This Money Is at the Bottom of the Sea. It Still Works.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
