"""Rich or Broke reel 31 (26 Dec 2026): Stefan Mandel, who tried to buy every lottery ticket. Look: NEON SIGNS AT NIGHT.
Facts: SOURCES.txt. python3 witness/mandel/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3.5, 'He found a way to win the lottery. Buy every ticket.'),
    (1, 4, 'Stefan Mandel did the maths. In Virginia, there were seven million combinations.'),
    (2, 3.5, 'One dollar each. And the jackpot was twenty-seven million.'),
    (3, 4, 'So thirty computers in Australia printed the tickets. A ton of paper.'),
    (4, 3, 'His team had only days to pay for them all.'),
    (5, 3.5, 'Then a big store chain stopped selling. They ran out of time.'),
    (6, 2.5, 'Many numbers were still missing.'),
    (7, 3, 'And they won anyway. Twenty-seven million dollars.'),
    (8, 4.5, 'But over two thousand investors had to share it. Three years later, he was bankrupt.'),
    (9, 3, 'He beat the lottery. And still went broke.'),
]
SAY = {}
POST = {9: 0.45}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
for i, w in SAY.items(): lines[i]['say'] = w
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'mandel', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'mandel', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Bought Almost Every Lottery Ticket', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
