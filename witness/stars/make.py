"""What If reel: "Why You See Stars When You Stand Up Fast" (inside your body). Facts: Live Science (Why do you get dizzy if you stand up
too fast? Dr. Stephen Juraschek: 300-800 cc of blood shifts into the legs on standing; pressure sensors in the arteries to the brain and the
heart's right atrium notice; vessels constrict, muscles squeeze and the heart rate rises; the retina needs a lot of oxygen so even a small
dip affects vision), Cleveland Clinic (dizzy when you stand quickly), Harvard Health (after standing, a fall in blood pressure). Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 4.0, 'The doorbell rings, you jump off the couch, and the room goes dark and sparkly. Why?'),
    (1, 3.6, 'Standing up fast lets gravity pull about half a litre of blood into your legs.'),
    (2, 3.4, 'Your eyes get less oxygen, so your vision greys out and fills with stars.'),
    (3, 2.4, 'But pressure sensors in your neck feel the drop.'),
    (4, 3.0, 'They make your heart beat faster and your blood vessels squeeze.'),
    (5, 2.8, 'Blood rushes back up to your head, and the stars fade.'),
    (6, 3.0, 'A few seconds later, you make it to the door. Pizza!'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'stars', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'stars', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Why You See Stars When You Stand Up Fast', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
