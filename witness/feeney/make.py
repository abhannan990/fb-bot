"""Rich or Broke reel 22 (25 Dec 2026): Chuck Feeney gave his duty-free fortune away in secret. Look: an airport SPLIT-FLAP departure board.
Facts: Wikipedia 'Chuck Feeney': Duty Free Shoppers 1960; 1984 secretly moved his whole 38.75% stake, about $500 million, to Atlantic Philanthropies, partners did not know; public in 1997; coach until 75, papers in a plastic bag, no car or house, $10 Casio; gave more than $8 billion; about $2 million left in 2016, rented flat; Atlantic closed 14 Sept 2020; died 9 Oct 2023. python3 witness/feeney/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4, 'This billionaire flew economy, with his papers in a plastic bag.'),
    (1, 5, 'His name was Chuck Feeney. He sold duty-free at airports, and it made him a fortune.'),
    (2, 3.4, 'Then, in nineteen eighty-four, he did something strange.'),
    (3, 5, 'He secretly gave his whole share of the company to charity. About five hundred million dollars.'),
    (4, 3, 'Not even his business partners knew.'),
    (5, 4.4, 'He owned no car, and no house. His watch cost ten dollars.'),
    (6, 4, 'In the end, he gave away more than eight billion dollars.'),
    (7, 5, 'In twenty twenty, the money was finally gone. And that was the plan.'),
]
POST = {7: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'feeney', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'feeney', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Gave Away $8 Billion. His Watch Cost $10.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
