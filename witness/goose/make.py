"""What If reel: "What Goosebumps Really Are" (piloerection). Facts: Cleveland Clinic (goosebumps), Harvard Gazette 2020 (Hsu lab:
arrector pili muscle next to each hair follicle, sympathetic nerves contract it on cold or strong emotion, the hair stands up and skin bunches into
a bump; in furry animals it traps warm air / makes them look bigger; humans kept the reflex after losing most fur; chills from music). Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.4, 'Get cold or scared, and your skin turns into a plucked chicken. Why?'),
    (1, 3.0, 'Next to every hair is a tiny muscle, thinner than a thread.'),
    (2, 3.0, 'Cold air or a scary moment sends a signal down your nerves.'),
    (3, 3.0, 'Every tiny muscle pulls, and the hair stands straight up.'),
    (4, 3.0, 'The skin around it bunches into a bump. Goosebumps.'),
    (5, 4.0, 'For furry animals, this trapped warm air, or made them look bigger to scare off enemies.'),
    (6, 2.4, 'We lost the fur, but kept the trick.'),
    (7, 5.0, "So when a song gives you chills, your body is still trying to fluff up fur you don't have."),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'goose', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'goose', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Goosebumps Really Are', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
