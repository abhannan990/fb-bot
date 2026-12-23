"""Military Short (23 Dec 2026): why German tank crews wore black (feeling: a laugh -> the scary uniform was about laundry).
Facts: panzerworld.com 'Introduction to Heer Panzer Crew Uniforms' (black adopted so oil and gasoline spills did not show as badly as on field grey;
uniform from late 1934); 'Heer Panzer Crew Headgear' (the black panzer beret was a padded crash helmet under a black wool cover, to protect crews'
heads from injury when the vehicle moved over rough terrain; abolished by order HM 41 No. 64 of 15 January 1941). python3 witness/black/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [   # one feeling: a laugh -> the most feared uniform was about laundry
    (0, 3.0, [(0.1, N, 'German tank crews wore black. It was not to look scary.', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'Inside a tank, oil and petrol splashed on everything.', E(0.85))]),
    (2, 3.4, [(0.0, N, 'On a grey uniform, every stain showed. On black, nobody could see it.', E(0.85))]),
    (3, 3.6, [(0.0, N, 'Their black beret even hid a padded crash helmet, so their heads did not crack on the steel.', E(0.85))]),
    (4, 2.6, [(0.0, N, 'The army dropped that beret in nineteen forty-one.', E(0.8))]),
    (5, 3.4, [(0.0, N, 'So the most feared uniform of the war was really about laundry.', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'black', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'black', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why German Tank Crews Wore Black', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
