"""Military Short 12 (20 Dec 2026, danger vs tank): "Why Germany's Tiny Bomb Tank Stopped on D-Day" (Goliath tracked mine).
Facts (Wikipedia Goliath tracked mine): Sd.Kfz. 302 1.5 m long, 60 kg explosive, steered by a joystick box through a 650 m triple-strand
cable (steering + detonation), top speed 6 km/h, 7,564 built; used at Anzio, Warsaw, the D-Day beaches; in Normandy most were made
useless when artillery blasts cut their command cables; weak points: slow, low ground clearance, vulnerable cable, thin armour.
python3 witness/goliath/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/goliath/src/shots.js
BEATS = [   # rule 0: hook -> problem -> trick steps -> payoff -> loop line
    (0, 2.4, [(0.1, N, 'This tiny German tank was a bomb on tracks.', E(0.9, 0.35, 31))]),
    (1, 2.2, [(0.0, N, 'Sixty kilos of explosive, and no crew inside.', E(0.85))]),
    (2, 3.2, [(0.0, N, 'A soldier steered it with a joystick, through a wire up to six hundred and fifty metres long.', E(0.9))]),
    (3, 2.2, [(0.0, N, 'It crawled under the enemy and blew itself up.', E(0.9))]),
    (4, 2.2, [(0.0, N, 'But it was slow. Slower than a jogger.', E(0.85))]),
    (5, 3.0, [(0.0, N, 'On D-Day, shellfire cut the wires, and most Goliaths just stopped dead.', E(0.9))]),
    (6, 2.2, [(0.0, N, 'The wire that steered it was its weakness.', E(0.85))]),
    (7, 1.6, [(0.0, N, 'And that is why,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'goliath', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'goliath', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "Why Germany's Tiny Bomb Tank Stopped on D-Day", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_daniel', 1.1]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
