"""Military Short (16 Dec 2026, growth rules: 18-25 s loop): "The Toy That Saved Paratroopers on D-Day".
Facts: on the night of D-Day (6 June 1944) US paratroopers, mainly the 101st Airborne, landed scattered across Normandy in the dark.
Many were issued a brass toy "cricket" clicker: one click-clack was answered by two (click-clack, click-clack) = friend.
Password backup: "Flash" / "Thunder". Sources: warfarehistorynetwork.com (The Airborne Infantry Cricket); americanheritage.com
(original cricket clicker); history.howstuffworks.com (Lost Clickers of D-Day).
python3 witness/clicker/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line (runs into the first line)
    (0, 3.2, [(0.15, N, 'Two soldiers aim at each other in the dark.', E(0.9, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'Friend, or enemy? One wrong guess kills.', E(0.9))]),
    (2, 4.6, [(0.0, N, 'On D-Day, paratroopers landed scattered across Normandy, at night, far from their units.', E(0.8))]),
    (3, 2.4, [(0.0, N, 'Shouting a name could get you shot.', E(0.85))]),
    (4, 3.4, [(0.0, N, 'So many carried a cheap brass toy. A cricket clicker.', E(0.85))]),
    (5, 2.2, [(0.0, N, 'One click asks: who is there?', E(0.85))]),
    (6, 2.0, [(0.0, N, 'Two clicks back mean: friend.', E(0.9))]),
    (7, 3.6, [(0.0, N, 'No clicker? Then the password. Flash. And the answer: Thunder.', E(0.85))]),
    (8, 3.6, [(0.0, N, "A child's toy helped paratroopers find each other in the dark.", E(0.8))]),
    (9, 2.2, [(0.0, N, 'Because one night in nineteen forty-four,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'clicker', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'clicker', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Toy That Saved Paratroopers on D-Day', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_eric', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
