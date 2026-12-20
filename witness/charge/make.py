"""What If reel: "Should You Charge Your Phone Overnight?" (~30 s, thermal-camera look + morning sun, phone UI screens). python3 witness/charge/make.py
One real MakeHuman teen, his bedroom (thermal-camera night + warm morning), phone UI screens, swipe cuts ~2.4 s, looping end.
python3 witness/charge/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.05, N, 'This is your phone at three A M.', E(0.8, 0.3, 3))]),            # thermal cam: bed, white-hot rectangle under pillow
    (1, 1.8, [(0.0, N, 'Charging. Under your pillow.', E(0.85))]),                        # thermal push-in, cable glows
    (2, 2.6, [(0.0, N, 'Everyone says charging all night kills your battery.', E(0.7))]), # boy plugs phone in, normal view, lamp
    (3, 2.4, [(0.0, N, "It doesn't. At one hundred percent, it stops.", E(0.75))]),       # phone UI 100%, current arrow stops
    (4, 2.8, [(0.0, N, 'What wears a battery out is sitting full... and hot.', E(0.8))]), # x-ray battery cells, ions jam, warm glow
    (5, 2.6, [(0.0, N, "That's why your phone waits at eighty percent...", E(0.7))]),     # UI: charging on hold 80%
    (6, 2.0, [(0.0, N, 'and finishes right before you wake up.', E(0.7))]),               # UI: finish by 6:40, alarm clock
    (7, 2.0, [(0.0, N, 'The real danger is the pillow.', E(0.95, 0.3, 9))]),             # thermal: pillow turns red
    (8, 2.2, [(0.0, N, 'The heat has nowhere to go.', E(0.85))]),                         # thermal macro, heat shimmer
    (9, 2.8, [(0.0, N, 'Phone makers warn: never sleep on your phone or charger.', E(0.8))]),  # manual page highlight
    (10, 2.4, [(0.0, N, 'So keep it on the nightstand. Out in the open.', E(0.7))]),      # morning sun, phone on nightstand, cool thermal inset
    (11, 3.0, [(0.0, N, "Where's your phone charging right now? Tell me in the comments.", E(0.85, 0.3, 23))]),  # boy wakes, looks at camera; loop to thermal
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'charge', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {}
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
WT = {}
if os.path.exists(TL):
    for l in json.load(open(TL))['lines']:
        for w in l.get('words', []): WT.setdefault((l['id'], w['w'].strip('.,?!').lower()), w['s'])
def W(lid, word, beat=None, off=0.0):
    """absolute time of a word (voice timeline); falls back to the beat start"""
    v = WT.get((lid, word))
    return round((v if v is not None else st[beat if beat is not None else 0]) + off, 3)
sfx = {}   # sound is built by reels3/night/sound.py
S = {'story': 'charge', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Should You Charge Your Phone Overnight?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
