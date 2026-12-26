"""What If reel: "He Flew a Lawn Chair to 16,000 Feet" (named real person). Facts: Wikipedia (Lawnchair Larry flight), LA Times 1982:
2 July 1982, Larry Walters, San Pedro (Los Angeles) backyard; lawn chair + 42 helium weather balloons; carried a pellet gun, CB radio,
sandwiches, soda, camera; rose to about 16,000 ft, far higher than planned, spotted from two commercial airliners; shot several balloons,
then dropped the gun; drifted down ~45 min flight; cables caught a power line in Long Beach -> 20-minute blackout; landed unhurt;
FAA fine $4,000 cut to $1,500; "It was something I had to do. I had this dream for twenty years." Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.6, 'In 1982, Larry Walters tied forty-two weather balloons to a lawn chair, and took off.'),
    (1, 3.4, 'He packed sandwiches, a soda, and a pellet gun to pop balloons when he wanted to come down.'),
    (2, 2.4, 'But the chair shot up much faster than he planned.'),
    (3, 3.4, 'At sixteen thousand feet, people on two airliners spotted him.'),
    (4, 2.6, 'He shot a few balloons, then dropped the gun.'),
    (5, 4.0, 'He drifted down until his cables caught a power line, and the neighborhood went dark.'),
    (6, 2.8, 'He landed safely, and got a fifteen hundred dollar fine.'),
    (7, 4.2, 'His reason? He said he had dreamed of it for twenty years.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'larry', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'larry', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l1': 'In nineteen eighty-two, Larry Walters tied forty-two weather balloons to a lawn chair, and took off.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'He Flew a Lawn Chair to 16,000 Feet', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
