"""Military Short (24 Dec 2026): the Churchill Ark, a tank with no turret that other tanks drove over.
Pattern: "How X became Y" (outlier scan 24 Dec: 608x and 300x the channel's normal views); own story and wording.
Facts: historyofwar.org weapons_churchill_ark (turretless Churchill, folding ramps at both ends, raised for travel; army workshops in Italy fitted American ramps to a Churchill III; its own tracks/trackways were the middle of the bridge;
two Arks could be stacked for deeper gaps; expected to be expendable, stayed in place until a permanent bridge was built). Wikimedia/IWM caption: an Achilles 17-pounder tank destroyer crossed the River Savio on a Churchill Ark driven into the river, 24 October 1944.
python3 witness/arkbridge/make.py   (writes shots.json + script22.json for voice 22)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [   # tank drives into a river -> why -> turret off -> ramps on -> into the gap -> driven over -> stacked -> the real crossing
    (0, 4.0, 'This tank just drove into a river. And it was built to stay there.'),
    (1, 5.0, 'Italy, nineteen forty four. The Germans were blowing up the bridges, and the tanks were stuck.'),
    (2, 4.6, 'So army workshops took a Churchill tank, and lifted the turret off. Gun and all.'),
    (3, 4.2, 'Then they put a steel ramp on the front, and another one on the back.'),
    (4, 4.4, 'The crew drove it straight into the gap, and dropped the ramps.'),
    (5, 4.4, 'The tank was now a bridge. And the whole army drove over its back.'),
    (6, 3.8, 'Too deep? They parked a second one on top of the first.'),
    (7, 5.2, 'That is how these tank destroyers crossed the Savio River. On top of a tank with no gun.'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {0: 0.15, 6: 0.1}.get(i, 0.05)})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'arkbridge', 'timeline_t.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'arkbridge', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How a Tank Became a Bridge #shorts', 'speed': 1.08, 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
