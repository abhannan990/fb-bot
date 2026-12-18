"""What If reel: "He Lost 25 Days in a Cave" (Michel Siffre, French geologist, born 1939). Facts (Wikipedia; IFLScience 2024):
16 July 1962 he went 130 m down the Scarasson abyss (Maritime Alps), 63 days with no clock or daylight, below freezing, 98% humidity;
counting to 120 took him about 5 minutes; his sleep-wake day drifted to ~24.5 h; when his team told him it was over (14 Sept)
he believed it was 20 August. Founding experiment of human chronobiology. Loop line runs into line 1.
python3 witness/cave/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'This man lost twenty five days. Inside a cave.', E(0.9, 0.3, 3))]),
    (1, 3.6, [(0.0, N, 'In nineteen sixty two, Michel Siffre went a hundred thirty metres underground.', E(0.8))]),
    (2, 2.4, [(0.0, N, 'No clock. No sunlight. Just freezing ice.', E(0.85))]),
    (3, 2.6, [(0.0, N, 'Counting to a hundred twenty took him five whole minutes.', E(0.85))]),
    (4, 2.8, [(0.0, N, 'Without the sun, his body clock drifted. Every day got longer.', E(0.8))]),
    (5, 3.0, [(0.0, N, 'When his team called him up, he thought it was August twentieth.', E(0.85))]),
    (6, 1.8, [(0.0, N, 'It was September fourteenth.', E(1.0, 0.3, 9))]),
    (7, 2.6, [(0.0, N, "Your brain can't count days without the sun. That's how...", E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cave', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'cave', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Lost 25 Days in a Cave', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_fenrir', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
