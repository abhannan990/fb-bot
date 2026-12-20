"""Military reel SAMPLE with real MakeHuman people (15 Dec 2026): "The Real Reason Fighter Pilots Wore Silk Scarves".
Facts: WWI open-cockpit pilots constantly scanned for enemies (most kills came from unseen attackers); wool collars chafed the neck
raw, silk scarves prevented it; rotary engines (Gnome/Le Rhone/Clerget) threw castor oil back at the pilot, the scarf wiped goggles.
Sources: Smithsonian Air & Space, RAF Museum, Imperial War Museums. python3 witness/scarf/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [
    (0, 3.0, [(0.1, N, 'Fighter pilots did not wear silk scarves to look cool.', E(0.9, 0.35, 21))]),
    (1, 3.0, [(0.0, N, 'Up here, the enemy you never see is the one that kills you.', E(0.85))]),
    (2, 4.0, [(0.0, N, 'So the pilot keeps turning his head. Left. Right. Behind. Up. Again and again, for hours.', E(0.85))]),
    (3, 3.0, [(0.0, N, 'His stiff wool collar rubs his neck raw, until it bleeds.', E(0.9))]),
    (4, 3.0, [(0.0, N, 'Silk is smooth. It slides across the skin instead of scraping.', E(0.75))]),
    (5, 4.0, [(0.0, N, 'And the engine sprays hot castor oil back onto his goggles.', E(0.9))]),
    (6, 3.0, [(0.0, N, 'One wipe with the scarf, and he can see again.', E(0.85))]),
    (7, 2.6, [(0.0, N, 'Just in time. Check your six!', E(1.0))]),
    (8, 3.0, [(0.0, N, 'Would you last one mission up here? Tell me in the comments.', E(0.85, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'scarf', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'scarf', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Real Reason Fighter Pilots Wore Silk Scarves', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
