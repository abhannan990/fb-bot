"""What If reel: "Why the Room Spins After You Spin" (inside your body). Facts: Cleveland Clinic / NIDCD (vestibular system), Britannica
(semicircular canals): three fluid-filled semicircular canals in each inner ear; turning makes the fluid (endolymph) lag and bend the
cupula with its hair cells, which signal rotation to the brain; during steady spinning the fluid catches up (within ~20-30 s) and the
signal fades; when you stop, the fluid keeps moving and bends the hairs the other way, so the brain feels spinning in the opposite
direction; eyes and body disagree with the ears -> dizziness, eyes flick (nystagmus), staggering. Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.4, 'Spin around ten times, stop, and the whole room keeps spinning. Why?'),
    (1, 3.0, 'Deep inside each ear are three tiny loops filled with fluid.'),
    (2, 3.8, 'When you turn, the fluid sloshes and bends tiny hairs, and they tell your brain you are spinning.'),
    (3, 2.6, 'Keep spinning, and the fluid catches up and turns with you.'),
    (4, 2.8, 'The hairs stand straight again, and your brain thinks you stopped.'),
    (5, 3.4, 'Then you really stop. But the fluid keeps swirling, and bends the hairs the other way.'),
    (6, 3.4, 'Your ears say you are turning, your eyes say you are not, and you stagger.'),
    (7, 3.4, 'So the spinning room is just the fluid in your ears, still going round.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'spin', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'spin', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Why the Room Spins After You Spin', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
