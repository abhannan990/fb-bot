"""Military FB (Asma 6) veteran story 1 v2 (feeling-led remake) (21 Dec 2026): Wojtek, the soldier bear, archive light-table look (engine reels3/wojtek).
Facts (en.wikipedia Wojtek, citing Orr 2010 / Wojtek Memorial Trust): Syrian brown bear cub bought by Polish soldiers in Iran, April 1942;
fed condensed milk from a vodka bottle; British transport ships to Italy banned mascots/pets, so he was enlisted as a private in the
22nd Artillery Supply Company (2nd Polish Corps) with paybook, rank and serial number; at Monte Cassino 1944 he is said to have carried
crates of 25-pounder shells; loved beer, ate cigarettes, wrestled soldiers, saluted; 22nd Company demobilised in Scotland 1947, Wojtek to Edinburgh Zoo, visited by former Polish soldiers, still responded to Polish and recognised many of his unit, never dropping one (one British witness account); company emblem = bear carrying a shell; promoted to
corporal; Edinburgh Zoo from 1947 until death 2 Dec 1963; still responded to Polish.
python3 witness/wojtek2/make.py
VOICE NOTE: line 4 audio is spliced from witness/wojtek (v2 take slurred 'Monte' -> 'Mati'); same voice/settings."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [   # v2 (person 21 Dec: reels are only information, nobody rewatches): one FEELING - funny start, sad ending that calls back to his friends
    (0, 3.6, [(0.1, N, 'This Polish soldier loved beer, ate cigarettes, and wrestled his friends for fun.', E(0.95, 0.35, 31))]),
    (1, 4.2, [(0.0, N, 'He was a bear. Wojtek. Bought as a cub in Iran, in nineteen forty-two.', E(0.8))]),
    (2, 3.6, [(0.0, N, 'When British ships banned pets, the army made him a private.', E(0.85))]),
    (3, 6.2, [(0.0, N, 'At Monte Cassino in nineteen forty-four, soldiers say he carried crates of shells, and never dropped one.', E(0.85))]),
    (4, 4.0, [(0.0, N, 'After the war, his company broke up. Wojtek went to Edinburgh Zoo.', E(0.7))]),
    (5, 5.4, [(0.0, N, 'For years, old soldiers came and called to him in Polish. And he still came to them.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'wojtek2', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'wojtek2', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Bear Who Never Forgot His Soldiers", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
