"""What If reel: "She Survived All Three Sinking Ships" (named real person). Facts: Wikipedia (Violet Jessop), National Geographic, Mental Floss:
Violet Jessop (1887-1971), stewardess on RMS Olympic from 1911; 20 Sept 1911 Olympic collided with the cruiser HMS Hawke (no deaths); stewardess
on Titanic (sank 15 April 1912), in lifeboat 16 Sixth Officer Moody handed her a baby to look after; rescued by Carpathia; VAD nurse on HMHS
Britannic (third Olympic-class sister) 21 Nov 1916, hit a German mine, sank in 55 min; lifeboats drawn into the turning propellers, she jumped,
head injury, survived; kept working at sea (until 1950); popular nickname "Miss Unsinkable". Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.6, 'Three giant sister ships met disaster, and one woman, Violet Jessop, was on board all three.'),
    (1, 3.2, 'In 1911, she was a stewardess on the Olympic when a warship rammed it.'),
    (2, 2.6, 'A year later, she sailed on its sister, the Titanic.'),
    (3, 3.4, 'As it sank, an officer put her in a lifeboat and handed her a baby to keep safe.'),
    (4, 3.2, 'In 1916, she was a nurse on the third sister, the Britannic, when it hit a mine.'),
    (5, 3.2, 'Her lifeboat was dragged toward the giant propellers, so she jumped into the sea.'),
    (6, 2.4, 'She hit her head, but she survived.'),
    (7, 3.6, 'And she went back to work at sea for decades. They called her Miss Unsinkable.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'jessop', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'jessop', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l2': 'In nineteen eleven, she was a stewardess on the Olympic when a warship rammed it.', 'l5': 'In nineteen sixteen, she was a nurse on the third sister, the Britannic, when it hit a mine.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'She Survived All Three Sinking Ships', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
