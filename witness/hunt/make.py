"""Rich or Broke reel 19 (24 Dec 2026): Walter Hunt owed $15, bent a wire into the safety pin and sold it for $400. Look: ONE WIRE that bends into every picture.
Facts: Smithsonian 'The Inventive Mind of Walter Hunt' (three hours, $15 owed to a draftsman, $400 for the rights); Lemelson-MIT (patent 10 April 1849, sold for $400, never earned more; died 8 June 1859);
Wikipedia 'Walter Hunt (inventor)' (lockstitch sewing machine in the 1830s, not patented for fear of putting seamstresses out of work; Elias Howe patented 1846; Singer agreed to $50,000 in 1858, Hunt died before it was completed).
Sources disagree on who bought the pin, so the buyer is not named. python3 witness/hunt/make.py -> script31.json, and shots.json once the voice is there"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4.0, 'This man owed fifteen dollars. So he sat down with a piece of wire.'),
    (1, 3.2, 'Three hours later, he had invented the safety pin.'),
    (2, 3.6, 'He sold the rights for four hundred dollars. Others made the fortune.'),
    (3, 4.4, 'And it had happened before. Years earlier, Walter Hunt built a sewing machine.'),
    (4, 4.8, 'But he feared it would take work from women who sewed by hand. So he never patented it.'),
    (5, 3.0, 'Another man did, and he became a millionaire.'),
    (6, 5.0, 'At last, Hunt was promised fifty thousand dollars. He died before the deal was paid.'),
    (7, 4.4, 'He never got rich. But his pin is probably in your house right now.'),
]
POST = {1: 0.1, 5: 0.15, 6: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hunt', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'hunt', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Owed $15. So He Invented the Safety Pin.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
