"""Rich or Broke reel 3 (22 Dec 2026): Victor Lustig sold the Eiffel Tower. Archive light-table look (engine reels3/lustig).
Facts (en.wikipedia Victor Lustig, Smithsonian 'The Man Who Sold the Eiffel Tower. Twice.'): 1925 Paris newspaper article on costly upkeep of the tower;
forged government stationery; scrap dealers at an expensive hotel, posed as Deputy Director-General of Posts and Telegraphs; said the city would sell it for scrap, in secret;
Andre Poisson paid the price plus a bribe; Lustig fled to Austria; Poisson too ashamed to go to police; Lustig returned to sell it again, police were told, he fled to the US;
later counterfeiting, sentenced 1935 to 15 years on Alcatraz.
python3 witness/lustig/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/read/src/shots.js
BEATS = [
    (0, 3.6, [(0.0 if 0 else 0.1, N, 'This man sold the Eiffel Tower. Then he came back, and tried to sell it again.', E(0.95, 0.35, 31))]),
    (1, 4.0, [(0.0 if 1 else 0.1, N, 'Paris, nineteen twenty-five. Victor Lustig read that the tower cost too much to repair.', E(0.8, 0.35, 7))]),
    (2, 4.0, [(0.0 if 2 else 0.1, N, 'He forged government letters, and invited scrap metal dealers to a fancy hotel.', E(0.8, 0.35, 7))]),
    (3, 3.4, [(0.0 if 3 else 0.1, N, 'He told them Paris would secretly sell the tower, for scrap.', E(0.85, 0.35, 7))]),
    (4, 4.4, [(0.0 if 4 else 0.1, N, 'One dealer paid him for it, plus a bribe. Lustig fled to Austria with the money.', E(0.85, 0.35, 7))]),
    (5, 4.4, [(0.0 if 5 else 0.1, N, 'The dealer was too ashamed to tell the police. So Lustig came back, to do it again.', E(0.85, 0.35, 7))]),
    (6, 3.4, [(0.0 if 6 else 0.1, N, 'He ended up on Alcatraz. The tower is still standing.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'lustig', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.2) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'lustig', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Sold the Eiffel Tower for Scrap', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
