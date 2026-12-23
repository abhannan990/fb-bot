"""Military Short (24 Dec 2026): why US crews piled sandbags on their Shermans, why it did not really work, and what Patton's crews did instead.
Facts: The Armory Life 'Up-Armoring the M4 Sherman' (Feb 2025): up to 170 sandbags on one tank; sandbags + frame about three tons (Col. Coolidge report, 14th Armored);
crews reported sandbags stopping Panzerfausts; 1st Armored Group tests: Panzerfaust 60 fully penetrated the SIDE of sandbagged Shermans; Patton an outspoken opponent
because of the weight (engines, transmissions); plate cannibalized from derelict M4s / captured tanks, which Patton approved.
We Are The Mighty '5 types of extra armor added to tanks during WWII': Patton banned sandbags on his tanks; crews later allowed to cut armor from destroyed tanks and weld it on.
python3 witness/sandbag/make.py   (writes shots.json + script22.json for voice 22)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [   # fear -> a wall of sand -> it fails -> the smarter fix
    (0, 4.0, 'American crews piled up to a hundred and seventy sandbags on one Sherman.'),
    (1, 3.0, 'They were afraid of one weapon. The Panzerfaust.'),
    (2, 3.2, 'One German soldier could knock out a tank with it, from close range.'),
    (3, 3.2, 'So the crews built walls of sand. Up to three tons of it.'),
    (4, 4.2, 'Some crews swore it saved them. But in tests, a Panzerfaust still punched through the side.'),
    (5, 3.4, 'And General Patton hated the weight. It wore out the engines.'),
    (6, 4.4, 'So his crews cut armour off wrecked tanks, and welded it onto their own.'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {3: 0.25, 4: 0.3}.get(i, 0.05)})
    t += dur
script_t = t
lines[1]['say'] = 'They were afraid of one weapon. The Panzer-fowst.'
lines[4]['say'] = 'Some crews swore it saved them. But in tests, a Panzer-fowst still punched through the side.'
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sandbag', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'sandbag', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Shermans Wore 170 Sandbags #shorts', 'speed': 1.08, 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
