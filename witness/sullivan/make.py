"""What If reel: "Lightning Hit Him Seven Times" (named real person). Facts: Wikipedia (Roy Sullivan), Guinness World Records:
Roy Sullivan, Shenandoah National Park ranger (Virginia), struck by lightning 7 times 1942-1977 and survived all; 1942 lookout tower, bolt
burned his leg and left a hole in his shoe; 1969 in his truck, eyebrows burned off; 1970 front yard, jumped from a power transformer, burned
left shoulder; 1972, 1973, 1976 hair set on fire (1973 he poured water from his truck over his head); 1977 fishing, hit on the head.
Two of his ranger hats are shown at Guinness World Exhibit halls. US lifetime odds of being struck ~1 in 15,300 (NOAA National Weather Service). Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.6, 'Lightning hit park ranger Roy Sullivan seven times, and he lived through every one.'),
    (1, 3.0, 'The first bolt, in 1942, burned a hole right through his shoe.'),
    (2, 3.2, 'In 1969, it found him in his truck and burned off his eyebrows.'),
    (3, 3.0, 'The next year, it jumped from a power pole to his shoulder.'),
    (4, 2.6, 'Three more bolts set his hair on fire.'),
    (5, 2.6, 'Even out fishing, the seventh bolt found him.'),
    (6, 3.6, 'Most people\'s odds of being hit even once are about one in fifteen thousand.'),
    (7, 4.6, 'Two of his burned ranger hats are now in a museum. Roy survived all seven.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sullivan', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'sullivan', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l2': 'The first bolt, in nineteen forty-two, burned a hole right through his shoe.', 'l3': 'In nineteen sixty-nine, it found him in his truck and burned off his eyebrows.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Lightning Hit Him Seven Times', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
