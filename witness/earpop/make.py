"""What If reel: "Why Your Ears Pop on a Plane" (inside your body). Facts: NHS / Mayo Clinic (airplane ear, ear barotrauma): cabin pressure
falls on the climb, air in the middle ear expands and bulges the eardrum outward; swallowing/yawning opens the Eustachian tube to the
throat and equalises the pressure; chewing gum or sucking sweets makes you swallow more. Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.4, 'Your ears pop on a plane because the air is pushing on your eardrum.'),
    (1, 3.0, 'As the plane climbs, the air in the cabin gets thinner.'),
    (2, 3.2, 'But behind your eardrum, a tiny pocket of air stays the same.'),
    (3, 3.4, 'So it pushes your eardrum outward, like a drum skin pulled tight.'),
    (4, 2.6, 'That is the full, muffled feeling in your ears.'),
    (5, 3.6, 'Then you swallow or yawn, and a tiny tube to your throat opens.'),
    (6, 3.2, 'Air slips through, the pressure evens out, and pop.'),
    (7, 4.4, 'That is why chewing gum on a plane really works. Every chew is a swallow.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'earpop', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'earpop', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Why Your Ears Pop on a Plane', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
