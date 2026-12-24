"""Military Short (24 Dec 2026): the swimming (Duplex Drive) Shermans of D-Day, Omaha Beach, 6 June 1944.
Facts: dday-overlord.com 'Did all the American amphibious tanks really sink at Omaha Beach?': 741st Tank Battalion launched 29 DD tanks (13 of B Co., 16 of C Co.), 27 sank when the swell
swamped their canvas screens, two swam in (Sgt George Geddes, Sgt Turner Sheppard); waves up to about two metres; most crews of the sunk tanks were saved, several men drowned;
Captain Ned Elder (743rd) ordered his tanks landed directly on the beach, by 7:45 am more than 40 Shermans were operational there.
normandyamericanheroes.com 'Duplex Drive amphibious tanks on Omaha Beach': launched 6,000 yards out (about three miles). archeologie.culture.gouv.fr 'Des chars qui flottent': canvas skirt,
rubber tubes filled with compressed air, two propellers.
python3 witness/swim/make.py   (writes shots.json + script22.json for voice 22)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [   # a tank that swims -> how -> propellers -> launched too far -> they sink -> the captain who said no -> the end
    (0, 4.4, 'This tank is swimming to D-Day. A thin canvas wall is all that keeps it up.'),
    (1, 4.6, 'The trick was simple. Fill the tubes with air, the canvas rises, and thirty tons can float.'),
    (2, 3.0, 'Two propellers at the back push it to the beach.'),
    (3, 5.0, 'Off Omaha Beach, twenty nine were launched, about three miles out. The waves were six feet high.'),
    (4, 4.4, 'The canvas folded. One after another, twenty seven tanks went down.'),
    (5, 4.8, 'But one captain looked at that sea and said no. He ordered his tanks landed right on the sand.'),
    (6, 4.6, 'Two tanks swam to the beach. His rolled straight onto it, ready to fight.'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {3: 0.1, 4: 0.4}.get(i, 0.05)})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'swim', 'timeline_t.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'swim', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': '27 Swimming Tanks Sank on D-Day #shorts', 'speed': 1.08, 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
