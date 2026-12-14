"""Football reel 2 for AH FOOTBALL: "Why Do Footballers Spit So Much?" (~25 s).
Facts: hard exercise activates the sympathetic (fight-or-flight) system -> less watery saliva, more protein-rich thick mucin saliva
(saliva research, e.g. Chicharro et al. 1998 Sports Med "Saliva composition and exercise"); elite players breathe ~100+ L/min at
maximal effort, much of it through the mouth; dry/cold air and heavy breathing increase airway mucus; swallowing while
breathing hard is awkward, so players spit. python3 witness/spit/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/spit/src/shots.js
BEATS = [
    (0, 2.4, [(0.1, N, "Footballers spit all the time. Gross? There's a reason.", E(1.0, 0.3, 21))]),     # player spits, camera catches it
    (1, 2.8, [(0.0, N, 'When you sprint, your body flips into fight-or-flight mode.', E(1.0, 0.3))]),          # x-ray runner, heart pounds, red pulse
    (2, 3.0, [(0.0, N, 'Your mouth makes less watery spit, and more thick, sticky slime.', E(1.0, 0.3))]),       # inside the mouth: glands squeeze goo
    (3, 2.8, [(0.0, N, "At the same time, you're gulping up to a hundred litres of air a minute,", E(1.0, 0.3))]),  # lungs pump, litre counter
    (4, 2.8, [(0.0, N, 'and that dry air makes your airways pump out even more mucus.', E(1.0, 0.3))]),         # airway tube, goo builds up
    (5, 2.4, [(0.0, N, 'Try swallowing while you gasp for breath.', E(1.0, 0.3))]),                              # player gasps, throat jams
    (6, 1.6, [(0.0, N, 'Almost impossible.', E(1.0, 0.3, 23))]),
    (7, 2.4, [(0.0, N, 'So the fastest way to clear it...', E(1.0, 0.3))]),                                        # slow-mo wind-up
    (8, 1.6, [(0.0, N, 'is to spit it out.', E(1.0, 0.3, 23))]),                                            # spit flies in slow-mo
    (9, 3.0, [(0.0, N, 'And that is why the TV camera always catches them.', E(1.0, 0.3))]),                     # broadcast frame, player caught
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'spit', 'timeline.json')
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
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'heart': [], 'silence': [],
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': []}
S = {'story': 'spit', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Do Footballers Spit So Much', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
