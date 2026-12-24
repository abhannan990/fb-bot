"""What If reel: "She Fell Two Miles and Walked Out of the Jungle" (Juliane Koepcke). Facts: Wikipedia (Juliane Koepcke; LANSA Flight 508),
BBC 2012, her memoir: 24 Dec 1971, aged 17, LANSA 508 over the Peruvian Amazon hit by lightning, broke up at ~3,000 m; she fell still strapped to her
row of seats into the rainforest; broken collarbone, cuts, lost her glasses and one sandal; her father had taught her to follow water downstream;
11 days wading streams, found a hut, found by loggers; only survivor of 92; later a biologist who runs the Panguana reserve. Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.6, 'She fell two miles from the sky, still buckled into her seat. And she lived.'),
    (1, 3.6, 'Christmas Eve, 1971. Seventeen-year-old Juliane Koepcke was flying over the Amazon.'),
    (2, 2.8, 'Lightning hit the plane, and it broke apart in the air.'),
    (3, 3.6, 'Her row of seats fell into the rainforest, and the thick trees broke her fall.'),
    (4, 3.0, 'She woke up alone, with a broken collarbone and one sandal.'),
    (5, 3.6, 'Her father had taught her: find water, and follow it downstream. People live by rivers.'),
    (6, 3.8, 'For eleven days she waded through streams, until she found a hut, and loggers found her.'),
    (7, 5.0, 'She was the only survivor. Years later, she came back to that same jungle, to protect it.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'koepcke', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'koepcke', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l2': 'Christmas Eve, nineteen seventy-one. Seventeen-year-old Yoo-lee-ahna Kup-keh was flying over the Amazon.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'She Fell Two Miles and Walked Out of the Jungle', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
