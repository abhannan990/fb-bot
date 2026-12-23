"""What If reel: "Why Your Stomach Doesn't Digest Itself". Facts: Live Science ("Why doesn't stomach acid burn through our stomachs?"),
Scientific American ("Why don't our digestive acids eat through our stomachs?"), Univ. of Alaska Fairbanks Alaska Science Forum: hydrochloric acid
strong enough to dissolve metal; thick sticky alkaline mucus rich in bicarbonate (baking soda = sodium bicarbonate) buffers the acid; mucus constantly
renewed; the surface lining cells are replaced every few days (3-5); when the barrier breaks, acid + pepsin make ulcers.
python3 witness/acid/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.4, [(0.05, N, "Your stomach acid can dissolve metal. So why doesn't it eat you?", E(0.9, 0.3, 3))]),
    (1, 2.6, [(0.0, N, 'Your stomach is lined with a thick, slimy wall of mucus.', E(0.8))]),
    (2, 2.8, [(0.0, N, "That mucus is packed with bicarbonate. Basically, baking soda.", E(0.85, 0.3, 9))]),
    (3, 2.2, [(0.0, N, 'It neutralizes the acid before it touches you.', E(0.9, 0.3, 11))]),
    (4, 2.6, [(0.0, N, 'But some acid still gets through, and burns the cells below.', E(0.85, 0.3, 13))]),
    (5, 2.4, [(0.0, N, 'So your stomach grows a brand new lining every few days.', E(0.9))]),
    (6, 2.4, [(0.0, N, "If the shield breaks, the acid burns a hole. That's an ulcer.", E(0.9, 0.3, 7))]),
    (7, 4.4, [(0.0, N, "Your stomach isn't acid-proof. It just rebuilds faster than it gets eaten.", E(0.95, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'acid', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)   # hold the last shot ~2 s while the music fades (rule 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'acid', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Your Stomach Doesn’t Digest Itself', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'af_nova', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
