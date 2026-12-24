"""Military Short (24 Dec 2026): the Tiger I that drove along the river bed with a snorkel.
Facts: en.wikipedia.org Tiger_I (about 56 t against small bridges rated 35 t; first 495 had the deep-fording system; turret and gun locked forward, inflatable ring seals the turret ring, big snorkel tube raised at the rear,
the two rear compartments with radiators and fans could be flooded; at least 30 minutes to prepare; removed from production August 1943 for high cost and limited practical value) and Deep_wading (four metres; rubber gaskets on all openings; crews of diving tanks
could drown if they broke down). tiger1.info RM5003-snorkel (four segments, nested, rear deck). lonesentry.com infotank (1943: water cools the radiators, watertight partition, bilge pump; it gives 16 feet, we use the lower 4 m figure = 13 ft).
python3 witness/snorkel/make.py   (writes shots.json + script22.json for voice 22)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [   # tank on a river bed -> why -> seal it -> snorkel -> flood it on purpose -> the danger -> why it vanished
    (0, 3.4, 'This Tiger tank is driving along the bottom of a river.'),
    (1, 5.0, 'It had to. It weighed fifty six tons, and many small bridges could only hold thirty five.'),
    (2, 5.6, 'So the crew locked the gun forward, sealed every hatch with rubber, and pumped up a ring under the turret.'),
    (3, 3.6, 'A steel tube went up at the back, so the engine could breathe.'),
    (4, 4.8, 'Then they let the river in. On purpose. The water kept the engine cool.'),
    (5, 4.6, 'Now it could vanish under a river. Only the tube showed. Break down here, and the crew could drown.'),
    (6, 6.2, 'It worked. But it cost too much. After four hundred ninety five Tigers, it was gone. The rest had to find a stronger bridge.'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {4: 0.1, 5: 0.3}.get(i, 0.05)})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'snorkel', 'timeline_t.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'snorkel', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'This Tiger Tank Drove Under a River #shorts', 'speed': 1.08, 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
