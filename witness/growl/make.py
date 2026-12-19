"""What If reel: "Why Your Stomach Growls". Facts: Scientific American ("What causes stomach growling?"), Cleveland Clinic / Healthline on
borborygmi; Wikipedia 'Migrating motor complex'. When the stomach and small intestine are empty (roughly 2 hours after a meal) the migrating motor
complex starts: waves of muscle squeezes sweep leftovers onward; with little food inside, the squeezing moves gas and fluid, which is loud.
Hunger hormone ghrelin also boosts these contractions. The rumbling is called borborygmi; it also happens after eating, muffled by food.
python3 witness/growl/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'Why does your stomach growl when you are hungry?', E(0.9, 0.3, 3))]),
    (1, 2.4, [(0.0, N, 'About two hours after you eat, your stomach is empty.', E(0.8))]),
    (2, 3.0, [(0.0, N, 'So its muscles start squeezing, to sweep out every leftover crumb.', E(0.85, 0.3, 9))]),
    (3, 2.8, [(0.0, N, 'With no food inside, they push around air and juices instead.', E(0.85, 0.3, 11))]),
    (4, 2.4, [(0.0, N, 'The gas echoes in the empty space, like a drum.', E(0.9, 0.3, 13))]),
    (5, 2.0, [(0.0, N, 'Doctors call it borborygmi.', E(0.85))]),
    (6, 3.0, [(0.0, N, 'It happens when you are full too, but the food muffles the sound.', E(0.85, 0.3, 7))]),
    (7, 1.8, [(0.0, N, 'So the next time you hear that rumble...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'growl', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'growl', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Your Stomach Growls', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'af_nicole', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
