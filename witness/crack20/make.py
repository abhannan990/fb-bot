"""Military reel, object-only mystery style (16 Dec 2026): "You Hear the Bullet Before the Gun. Why?"
Facts: speed of sound ~343 m/s at 20 C; rifle bullets (e.g. 7.62x51 ~840 m/s muzzle) are supersonic and trail a conical
shock wave (Mach cone) heard as a sharp crack as it passes; the muzzle blast ("thump") follows at the speed of sound.
The crack's apparent direction is misleading (it reaches you from the cone, roughly at right angles to the bullet path).
Crack-thump method: about one second between crack and thump -> shooter roughly 600 m away (physics: gap = d(1/343-1/~750)).
Sources: maxvelocitytactical.com/crack-thump; Wikipedia - Sonic boom; Wikipedia - Speed of sound.
python3 witness/crack20/make.py  (20 s cut of witness/crack)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # 16 Dec growth rules: 18-25 s explainer, loop ending (last line runs into the first)
    (0, 2.3, [(0.15, N, 'You hear the bullet before the gun.', E(0.9, 0.35, 21))]),
    (1, 2.6, [(0.0, N, 'Sound moves at three hundred forty metres a second.', E(0.75))]),
    (2, 2.4, [(0.0, N, 'A rifle bullet flies more than twice as fast.', E(0.85))]),
    (3, 1.6, [(0.0, N, 'So it outruns its own bang,', E(0.9))]),
    (4, 2.2, [(0.0, N, 'and drags a cone of shock wave behind it.', E(0.8))]),
    (5, 2.0, [(0.0, N, 'That cone hits you first. Crack!', E(0.95))]),
    (6, 2.1, [(0.0, N, 'The real bang, the thump, comes later.', E(0.85))]),
    (7, 3.0, [(0.0, N, 'One second gap? The shooter is six hundred metres away.', E(0.85))]),
    (8, 1.4, [(0.0, N, "That's why, under fire,", E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'crack20', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'crack20', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why You Hear a Bullet Before the Gun', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_daniel', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
