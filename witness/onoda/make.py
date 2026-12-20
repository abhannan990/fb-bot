"""Military reel (three.js pipeline): "He Kept Fighting World War 2 for 29 Years After It Ended" (Hiroo Onoda, Lubang). 14 Dec 2026.
Facts (Wikipedia 'Hiroo Onoda', HistoryNet, History Hit, Nippon.com): sent to Lubang Dec 1944, orders never to surrender or take his own life;
leaflets from late 1945 judged enemy propaganda; companions left/killed (alone from Oct 1972); locals raided and feared him; student Norio Suzuki
found him 20 Feb 1974; refused until his commander ordered it; ex-Major Taniguchi flew to Lubang 9 Mar 1974 and relieved him. Narrator only.
python3 witness/onoda/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/onoda/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'World War Two ended in nineteen forty-five. This soldier kept fighting until nineteen seventy-four.', E(0.9, 0.35, 21))]),
    (1, 2.6, [(0.0, N, 'December nineteen forty-four. Hiroo Onoda lands on a small island in the Philippines.', E(0.75))]),
    (2, 2.6, [(0.0, N, 'His orders: never surrender. Never take your own life.', E(0.85))]),
    (3, 2.4, [(0.0, N, 'A year later, planes drop leaflets. The war is over.', E(0.8))]),
    (4, 2.4, [(0.0, N, 'He reads them, and decides they are an enemy trick.', E(0.85))]),
    (5, 2.8, [(0.0, N, 'So he stays in the jungle. Rain, heat, bananas, and stolen rice.', E(0.8))]),
    (6, 2.6, [(0.0, N, 'His men are gone, one by one. By nineteen seventy-two, he is alone.', E(0.9))]),
    (7, 2.8, [(0.0, N, 'Then a young traveller from Japan walks into the jungle, looking for him.', E(0.8))]),
    (8, 2.6, [(0.0, N, 'Onoda says he will only stop if his commander orders it.', E(0.85))]),
    (9, 2.4, [(0.0, N, 'So Japan flies his old commander to the island.', E(0.8))]),
    (10, 2.8, [(0.0, N, 'He reads the order out loud. And Onoda finally lowers his rifle.', E(0.9))]),
    (11, 3.0, [(0.0, N, 'Twenty-nine years, fighting a war that was already over.', E(0.85, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'onoda', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'onoda', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Kept Fighting World War 2 for 29 Years After It Ended', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
