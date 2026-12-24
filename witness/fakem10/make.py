"""Military Short (24 Dec 2026): the German Panthers disguised as American M10 tank destroyers in the Battle of the Bulge.
Facts: US War Dept. 'Tactical and Technical Trends' no. 57 (lonesentry.com 'Germans Disguise Panthers'): four disguised Panthers examined after being knocked out near Malmedy
(numbers B-4, B-5, B-7, B-10); olive drab paint, US stars on both sides and turret top, cupola removed, turret/bow/rear copied in sheet metal; giveaways hard to hide:
the bogie suspension (wheels), the muzzle brake, the wide track.
HistoryNet 'A Bridge to Victory' (Malmedy, 21 Dec 1944): the lead Panther crossed the Warche bridge; 2nd Lt. Arnold Snyder hit it in the engine compartment with a bazooka, it burned; another hit a mine.
Panzerbrigade 150's order (Operation Greif): get behind the American lines and seize the Meuse bridges; none of these tanks got there.
python3 witness/fakem10/make.py   (writes shots.json + script22.json for voice 22)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [   # looks American -> it is a Panther -> how -> the plan -> what gave it away -> the hit -> the end
    (0, 4.2, 'This tank has American stars, and American paint. But the crew inside is German.'),
    (1, 4.0, 'It is a German Panther in disguise. December nineteen forty four, the Battle of the Bulge.'),
    (2, 3.6, 'Workers covered it in thin sheet metal, to copy an American tank destroyer.'),
    (3, 4.0, 'The plan? Drive past the American lines, and grab the big river bridges behind them.'),
    (4, 5.0, 'But three things were hard to hide. The wheels, the wide tracks, and the tip of the gun.'),
    (5, 4.2, 'At Malmedy, an American lieutenant hit one in the engine with a bazooka. It burned.'),
    (6, 3.6, 'Four were knocked out there. Not one ever reached the river.'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {4: 0.2, 5: 0.35}.get(i, 0.05)})
    t += dur
script_t = t
lines[5]['say'] = 'At Mal-muh-dee, an American lieutenant hit one in the engine with a bazooka. It burned.'
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'fakem10', 'timeline_t.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'fakem10', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'This American Tank Was Secretly German #shorts', 'speed': 1.08, 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
