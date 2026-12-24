"""Rich or Broke reel 18 (24 Dec 2026): Ulysses S. Grant, swindled in 1884, writes his memoirs while dying of throat cancer and saves his family.
Facts: NPS 'The Failure of Grant & Ward' (firm failed 4-6 May 1884, Ferdinand Ward's Ponzi scheme, the Grants had $210 in cash together);
History.com 'How Ulysses S. Grant died / memoirs / Mark Twain' (Grant had about $80, Julia $130; throat cancer Oct 1884; as many as 10,000 words in one day; finished 16 July 1885, died seven days later;
over 300,000 copies; Julia received $450,000). python3 witness/grant/make.py -> script31.json, and shots.json once the voice is there"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4.4, 'This man had been President. In eighteen eighty four, he was down to eighty dollars.'),
    (1, 4.0, 'Ulysses Grant had trusted a young banker with his money. It was a swindle.'),
    (2, 3.8, 'Then came worse news. He had throat cancer, and it could not be cured.'),
    (3, 3.6, 'His family would be left with almost nothing. So he picked up a pen.'),
    (4, 4.2, 'He wrote about the war through terrible pain. Up to ten thousand words in one day.'),
    (5, 3.0, 'He finished the book. Seven days later, he died.'),
    (6, 5.0, 'It sold over three hundred thousand copies. His wife received four hundred and fifty thousand dollars.'),
]
POST = {3: 0.35, 5: 0.7}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'grant', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'grant', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Had $80 Left. His Last Book Earned $450,000.', 'take': 2, 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
