"""What If reel: "The Man With a Window in His Stomach". Facts (Wikipedia Alexis St. Martin + William Beaumont; Smithsonian
'grisly story of human guinea pig Alexis St. Martin'): 6 June 1822, Mackinac Island fur post, voyageur Alexis St. Martin (20) shot by
accident at close range by a musket; the wound healed into a permanent gastric fistula. Army surgeon William Beaumont tied food on a string,
put it into the stomach through the hole and pulled it out later to see how much was digested; 238 experiments 1825-1833; showed digestion
is chemical (gastric juice / hydrochloric acid), published 1833. St. Martin died 24 June 1880 aged 78; family delayed burial until the body
decomposed so doctors could not take it for an autopsy. Loop line runs into line 1.
python3 witness/stomach/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.4, [(0.05, N, "In 1822, a musket blast tore a hole in this man's stomach.", E(0.9, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'Alexis survived, but the hole never closed.', E(0.85, 0.3, 9))]),
    (2, 2.2, [(0.0, N, 'So his doctor tied food to a string...', E(0.8))]),
    (3, 1.8, [(0.0, N, 'and dropped it right inside.', E(0.9, 0.3, 11))]),
    (4, 2.8, [(0.0, N, 'Hours later, he pulled it out to see what was left.', E(0.8))]),
    (5, 3.6, [(0.0, N, '238 experiments proved that acid, not grinding, digests your food.', E(0.85))]),
    (6, 3.4, [(0.0, N, 'Alexis lived to 78. When he died, his family let his body rot first,', E(0.85, 0.3, 13))]),
    (7, 2.6, [(0.0, N, 'so no doctor could ever take the stomach with a window...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'stomach', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'stomach', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Man With a Window in His Stomach', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
