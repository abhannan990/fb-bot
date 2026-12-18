"""What If reel: "Why You Can't Tickle Yourself". Facts (UCL news 2016, Prof Sarah-Jayne Blakemore; Scientific American 'Why can't a person
tickle himself?'; Blakemore, Wolpert & Frith 1998-2000): the cerebellum predicts the touch your own movement will make and damps the brain's
response to it (touch cortex + anterior cingulate less active); another person's touch is unpredictable. Robot studies: you move a handle, a
robot strokes your palm; adding a small delay makes it feel more tickly (longer delay = more tickly). Loop line runs into line 1.
python3 witness/tickle/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 1.9, [(0.05, N, "Why can't you tickle yourself?", E(0.9, 0.3, 3))]),
    (1, 1.5, [(0.0, N, 'Your brain is cheating.', E(0.9, 0.3, 9))]),
    (2, 3.2, [(0.0, N, 'A part at the back, the cerebellum, predicts every move you make.', E(0.8))]),
    (3, 3.0, [(0.0, N, 'So it knows exactly when your touch will land, and turns the feeling down.', E(0.8))]),
    (4, 2.4, [(0.0, N, "Someone else's fingers? No warning. Full tickle.", E(0.95, 0.3, 11))]),
    (5, 2.6, [(0.0, N, 'Scientists built a tickle robot that you control yourself.', E(0.85))]),
    (6, 2.2, [(0.0, N, 'Add a tiny delay, and suddenly it tickles.', E(0.9, 0.3, 13))]),
    (7, 1.8, [(0.0, N, 'So next time someone asks you...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'tickle', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'tickle', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why You Can't Tickle Yourself", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
