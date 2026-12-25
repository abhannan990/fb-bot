"""Rich or Broke reel 24 (25 Dec 2026): Kyle MacDonald swaps one red paperclip for a house. Look: STICKER ALBUM.
Facts: Wikipedia 'One red paperclip', see SOURCES.txt. python3 witness/clipswap/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'This man had one red paperclip. One year later, he had a house.'),
    (1, 4.5, 'In two thousand five, he put the paperclip on the internet. Who wants to swap?'),
    (2, 6.5, 'He got a pen. He swapped it for a doorknob. The doorknob for a stove. The stove for a generator.'),
    (3, 4.5, 'Then a snowmobile. A truck. And one afternoon with a rock star.'),
    (4, 4, 'And he swapped that, for a snow globe. It looked like a terrible deal.'),
    (5, 4, 'But one movie actor collected snow globes. He gave him a part in a film.'),
    (6, 5, 'And a small town in Canada wanted that part so much, they gave him a house.'),
    (7, 3.5, 'Fourteen trades. One paperclip.'),
]
POST = {7: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'clipswap', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'clipswap', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Swapped a Paperclip for a House', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
