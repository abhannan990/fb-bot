"""Rich or Broke reel 15 (23 Dec 2026): Henry J. Heinz went bankrupt at 31 (Heinz & Noble, Dec 1875), was arrested on a false charge, kept a
'Debt of Honor' list and paid back his share with interest from his salary; the new family firm F. & J. Heinz (Feb 1876) made tomato ketchup.
Archive light-table look (engine reels3/heinz). Facts: American Heritage 'The Good Provider' (filed Dec 1875, ~$110,000 assets vs $170,000
liabilities, mortgaged his house and his father's brick kiln, Debt of Honor list, paid his three-eighths share with interest from his salary by 1879,
F. & J. Heinz Feb 1876 with $3,000, ketchup 1876); Archbridge Institute 'H.J. Heinz' (arrested on a false charge of moving inventory away from
creditors, reported in the papers). Born 11 Oct 1844. python3 witness/heinz/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.4, [(0.1, N, 'In eighteen seventy five, Henry Heinz went bankrupt at thirty one.', E(0.9, 0.35, 31))]),
    (1, 3.0, [(0.0, N, 'He had even mortgaged his father\'s brickyard.', E(0.85, 0.35, 7))]),
    (2, 3.2, [(0.0, N, 'Then he was falsely accused, and arrested. It made the papers.', E(0.85, 0.35, 7))]),
    (3, 3.4, [(0.0, N, 'So he wrote down every debt, and called the list his Debt of Honor.', E(0.85, 0.35, 7))]),
    (4, 3.0, [(0.0, N, 'Out of his own pay, he paid back his share, with interest.', E(0.8, 0.35, 7))]),
    (5, 3.2, [(0.0, N, 'And at the new family company, he tried one new product.', E(0.8, 0.35, 7))]),
    (6, 3.0, [(0.0, N, 'Tomato ketchup. Today, his name is on the bottle.', E(0.75, 0.35, 7))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'heinz', 'v31', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.4) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'heinz', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Bankrupt and Arrested at 31. Then Came Ketchup.', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.03]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
