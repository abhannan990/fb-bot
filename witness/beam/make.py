"""What If reel: "He Put His Head in a Particle Beam". Facts: Wikipedia 'Anatoli Bugorski'; Mental Floss; IFLScience; Discover.
13 July 1978, Institute for High Energy Physics, Protvino (USSR): physicist Anatoli Bugorski leaned into the U-70 synchrotron to check a malfunctioning
part; safety systems failed and the 76 GeV proton beam passed through the back of his head and out near his nose. He saw a flash "brighter than a
thousand suns" and felt no pain. The left side of his face swelled; over the next days skin peeled along the beam's path. Doctors expected him to die.
He survived, lost hearing in his left ear (left face later paralysed) and went on to finish his PhD. Loop line runs into line 1.
python3 witness/beam/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.8, [(0.05, N, 'This scientist stuck his head inside a particle accelerator.', E(0.9, 0.3, 3))]),
    (1, 2.8, [(0.0, N, 'In 1978, Anatoli Bugorski leaned in to check a broken part.', E(0.8))]),
    (2, 1.6, [(0.0, N, 'The beam was still on.', E(0.95, 0.3, 9))]),
    (3, 3.0, [(0.0, N, 'He saw a flash brighter than a thousand suns, but felt no pain.', E(0.9, 0.3, 11))]),
    (4, 2.8, [(0.0, N, 'Days later, the skin along the beam path peeled away.', E(0.85, 0.3, 13))]),
    (5, 2.2, [(0.0, N, "Doctors expected him to die. He didn't.", E(0.9))]),
    (6, 3.0, [(0.0, N, 'He lost hearing in one ear, then went back and finished his PhD.', E(0.85, 0.3, 7))]),
    (7, 1.8, [(0.0, N, 'And it all started when...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'beam', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'beam', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Put His Head in a Particle Beam', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_lewis', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
