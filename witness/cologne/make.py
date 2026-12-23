"""Military Short (23 Dec 2026): the Cologne tank duel, 6 March 1945, and the reunion 68 years later (feeling: lump in the throat).
Facts: army.mil 'Hero of Cologne receives Bronze Star' (19 Sep 2019): 6 March 1945 in Cologne a Panther took out an American Sherman; Clarence Smoyer, 21,
fired three 90 mm rounds, three direct hits; filmed by Tech. Sgt. Jim Bates, 165th Photo Signal Company; Bronze Star in 2019 at 96.
historynet 'A Conversation with Clarence Smoyer': 3rd Armored Division, Pershing, commander Sgt Bob Earley; the Panther had just knocked out two Shermans;
Smoyer fired first; newsreels; 2013 met German tank crewman Gustav Schaefer at Cologne Cathedral: "The war is over, now we can be friends."
python3 witness/cologne/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # one feeling: lump in the throat -> enemies in a filmed duel become friends 68 years later
    (0, 3.4, [(0.1, N, 'In nineteen forty-five, this tank duel was filmed in front of Cologne Cathedral.', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'A German Panther had just knocked out two American Shermans.', E(0.85))]),
    (2, 3.6, [(0.0, N, 'Then a new Pershing rolled in. Its gunner was Clarence Smoyer, age twenty-one.', E(0.85))]),
    (3, 2.8, [(0.0, N, 'He fired first. Three hits. The Panther burned.', E(0.95))]),
    (4, 3.0, [(0.0, N, 'An Army cameraman filmed it, and the world saw it.', E(0.85))]),
    (5, 4.2, [(0.0, N, 'Sixty-eight years later, Clarence came back to Cologne. He met a German tank man from that same fight.', E(0.8))]),
    (6, 3.4, [(0.0, N, 'He told him: the war is over. Now we can be friends.', E(0.75))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cologne', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.6) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'cologne', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Lucky Shot That Captured a Tiger Tank", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
