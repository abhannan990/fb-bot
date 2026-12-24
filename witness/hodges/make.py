"""What If reel: "The Space Rock That Hit Her on the Couch" (Ann Hodges). Facts: Wikipedia (Sylacauga meteorite), Alabama Museum of
Natural History: 30 Nov 1954, Sylacauga, Alabama; ~3.9 kg meteorite crashed through the roof of the house she rented, bounced off a big console
radio and hit her hip while she napped on the couch; huge bruise; landlady Birdie Guy claimed it, settled (Hodges paid ~$500); donated 1956 to
the Alabama Museum of Natural History, on display. Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.6, 'A rock from space crashed through her roof, and hit her on the couch.'),
    (1, 3.4, 'November 1954, Alabama. Ann Hodges was taking an afternoon nap.'),
    (2, 3.2, 'A meteorite the size of a grapefruit punched through the ceiling.'),
    (3, 3.4, 'It bounced off her big wooden radio, and slammed into her hip.'),
    (4, 3.6, 'She woke up with a huge black bruise, and a space rock on the floor.'),
    (5, 3.8, 'Her landlady said the rock was hers, so Ann had to pay her to keep it.'),
    (6, 3.4, 'She is the first person known to be hit by a meteorite.'),
    (7, 4.6, 'She gave the rock to a museum in Alabama, where it still sits today.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'hodges', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'hodges', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l2': 'November, nineteen fifty-four, Alabama. Ann Hodges was taking an afternoon nap.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'The Space Rock That Hit Her on the Couch', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
