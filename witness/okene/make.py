"""What If reel: "Trapped 3 Days in an Air Bubble Under the Sea" (named real person: Harrison Okene). Facts: National Geographic (Dec 2013,
The Science Behind Man Surviving Underwater for Three Days), PBS NewsHour (Dec 2013), AP via Philadelphia Inquirer (Nigerian survivor almost missed
rescue diver): tug Jascon-4 capsized May 2013 off Nigeria and sank ~100 ft; 12 crew; cook Harrison Okene survived ~60 hours in an air pocket in an
upturned cabin, one bottle of Coke, flashlights died; divers came to recover bodies, a diver radioed "corpse", then Okene grabbed his hand ->
"He's alive!"; only survivor. Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.4, 'A diver searches a sunken tugboat for bodies. Then a hand grabs him.'),
    (1, 3.6, 'In 2013, this tugboat flipped over off the coast of Nigeria and sank a hundred feet.'),
    (2, 3.4, 'Twelve men were aboard. The cook, Harrison Okene, was trapped in a small cabin.'),
    (3, 3.2, 'But the boat was upside down, so a bubble of air was stuck at the top.'),
    (4, 3.6, 'For almost three days, he waited in cold, black water, with one bottle of Coke.'),
    (5, 3.0, 'Then, a light. Divers had come for the bodies. He grabbed a hand.'),
    (6, 3.0, 'The diver thought he was a corpse. Then he heard, he is alive!'),
    (7, 3.0, 'Of twelve men, Harrison was the only one who came home.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'okene', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'okene', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l2': 'In twenty thirteen, this tugboat flipped over off the coast of Nigeria and sank a hundred feet.', 'l3': 'Twelve men were aboard. The cook, Harrison Okeneh, was trapped in a small cabin.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Trapped 3 Days in an Air Bubble Under the Sea', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
