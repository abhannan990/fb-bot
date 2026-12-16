"""Military reel, object-only mystery style (16 Dec 2026): "You Hear the Bullet Before the Gun. Why?"
Facts: speed of sound ~343 m/s at 20 C; rifle bullets (e.g. 7.62x51 ~840 m/s muzzle) are supersonic and trail a conical
shock wave (Mach cone) heard as a sharp crack as it passes; the muzzle blast ("thump") follows at the speed of sound.
The crack's apparent direction is misleading (it reaches you from the cone, roughly at right angles to the bullet path).
Crack-thump method: about one second between crack and thump -> shooter roughly 600 m away (physics: gap = d(1/343-1/~750)).
Sources: maxvelocitytactical.com/crack-thump; Wikipedia - Sonic boom; Wikipedia - Speed of sound.
python3 witness/crack/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [
    (0, 4.0, [(0.3, N, 'Under fire, you hear the bullet before you hear the gun that fired it. How?', E(0.9, 0.35, 21))]),
    (1, 3.0, [(0.0, N, 'Sound moves at about three hundred and forty metres a second.', E(0.75))]),
    (2, 3.0, [(0.0, N, 'But a rifle bullet flies more than twice as fast.', E(0.85))]),
    (3, 2.0, [(0.0, N, 'It outruns its own bang.', E(0.9))]),
    (4, 4.0, [(0.0, N, 'As it rips through the air, it drags a cone of shock wave behind it, like the wake of a boat.', E(0.8))]),
    (5, 3.0, [(0.0, N, 'When that cone sweeps over you, you hear a sharp crack.', E(0.9))]),
    (6, 3.0, [(0.0, N, 'The real bang from the muzzle, the thump, is still on its way.', E(0.85))]),
    (7, 3.5, [(0.0, N, 'And the crack lies. It seems to come from the side, not from the gun.', E(0.9))]),
    (8, 3.0, [(0.0, N, 'So soldiers wait for the thump, and count the gap.', E(0.8))]),
    (9, 4.0, [(0.0, N, 'One second between crack and thump? The shooter is about six hundred metres away.', E(0.85))]),
    (10, 2.0, [(0.0, N, 'No gap at all? Then the shooter is close.', E(0.95))]),
    (11, 3.5, [(0.0, N, 'Would you trust the crack, or wait for the thump? Tell me in the comments.', E(0.85, 0.35, 23))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'crack', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'crack', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'You Hear the Bullet Before the Gun. Why?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_daniel', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
