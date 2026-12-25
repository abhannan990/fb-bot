"""What If reel: "Why Your Teeth Chatter When You're Cold" (inside your body). Facts: Cleveland Clinic / Scientific American (shivering):
the hypothalamus acts as the body's thermostat; when core temperature drops it triggers rapid involuntary muscle contractions (shivering),
including the jaw muscles, which makes teeth chatter; muscle work releases heat; shivering can raise heat production several-fold (up to ~5x). Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.4, 'Your teeth chatter in the cold because your body is making heat.'),
    (1, 3.2, 'Deep in your brain, a tiny thermostat notices you are getting cold.'),
    (2, 3.2, 'It sends a signal to your muscles: squeeze and relax, really fast.'),
    (3, 3.0, 'Your jaw muscles do it many times a second.'),
    (4, 2.4, 'So your teeth bang together.'),
    (5, 3.0, 'Every tiny squeeze burns fuel, and turns it into heat.'),
    (6, 3.4, 'Shivering can make up to five times more heat than sitting still.'),
    (7, 4.6, 'So the chattering is not the problem. It is your body keeping you warm.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'chatter', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'chatter', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': "Why Your Teeth Chatter When You're Cold", 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
