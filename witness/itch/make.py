"""What If reel: "Why Mosquito Bites Itch" (inside your body). Facts: Cleveland Clinic (mosquito bites), CDC, Harvard Health:
only female mosquitoes bite (they need blood for their eggs); the proboscis pierces the skin and saliva with anticoagulants goes in;
the immune system reacts, mast cells release histamine; histamine makes small blood vessels leaky (the bump, wheal) and stimulates
itch nerves; scratching irritates the skin and triggers more histamine release, so it itches more (itch-scratch cycle). Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.2, 'A mosquito bite itches because of something she leaves behind.'),
    (1, 3.6, 'Only female mosquitoes bite. She slides her needle mouth into your skin.'),
    (2, 3.2, 'Then she spits in saliva that stops your blood from clotting.'),
    (3, 2.6, 'Your body spots the saliva as an invader.'),
    (4, 3.0, 'Tiny guard cells burst open and release histamine.'),
    (5, 5.0, 'Histamine makes your blood vessels leak, so a bump swells up, and it wakes up your itch nerves.'),
    (6, 3.0, 'And when you scratch, the cells release even more histamine.'),
    (7, 4.0, 'So the more you scratch it, the more it itches.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'itch', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'itch', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Why Mosquito Bites Itch', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
