"""What If reel: "He Dove 830 Feet on One Breath". Facts: History.com (Dave Roos), Wikipedia (Herbert Nitsch), Guinness World Records:
Austrian freediver Herbert Nitsch rode a weighted sled feet-first down a rope; 2007 No Limits record 214 m (702 ft); 6 June 2012 off Santorini
he reached 253.2 m (830 ft); past ~600 ft the pressure squeezes the lungs to about the size of lemons; on the way up he fell asleep at his
planned stop (~60 ft) from nitrogen narcosis; decompression sickness, nitrogen bubbles caused a series of small strokes, ~a week in a coma;
doctors expected a wheelchair for life; months relearning to walk and speak; about two years later back in the water, "just for fun".
python3 witness/nitsch/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.8, [(0.05, N, 'This man dove eight hundred and thirty feet on a single breath.', E(0.9, 0.3, 3))]),
    (1, 2.8, [(0.0, N, 'Herbert Nitsch rode a heavy sled down a rope, into the dark.', E(0.8))]),
    (2, 2.6, [(0.0, N, 'Down there, the water squeezed his lungs to the size of lemons.', E(0.85, 0.3, 9))]),
    (3, 2.8, [(0.0, N, 'On the way up, nitrogen in his blood put him to sleep underwater.', E(0.9, 0.3, 11))]),
    (4, 2.4, [(0.0, N, 'Bubbles reached his brain, causing a series of small strokes.', E(0.85, 0.3, 13))]),
    (5, 2.0, [(0.0, N, "Doctors said he'd never walk again.", E(0.9))]),
    (6, 2.4, [(0.0, N, 'He spent months learning to walk and talk again.', E(0.9, 0.3, 7))]),
    (7, 4.4, [(0.0, N, 'Two years later, he went back into the sea. Just for fun.', E(0.95, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'nitsch', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)   # hold the last shot ~2 s while the music fades (rule 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'nitsch', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Dove 830 Feet on One Breath', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'am_eric', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
