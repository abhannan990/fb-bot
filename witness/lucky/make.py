"""Military Short 17 (21 Dec 2026, Cobra King standard): Marine Sherman "Lucky" on Iwo Jima.
Facts: slashgear.com 2196018 + 29palms.marines.mil 4290656 + Osprey "Tanks on Iwo Jima": Japanese tank hunters used magnetic mines
and satchel charges; Marine Shermans got nails welded point-up on top (mines can't sit flush), wooden planks on the sides, track blocks
welded on front/turret. M4A3 "Lucky", C Co 5th Tank Bn; driver Cpl. Leighton Willhite left the tank under fire with Lt. Blake to rescue a
trapped crew (Bronze Star with V). Later left in woods at Camp Lejeune, found 2002 -> Marine Corps museum; curator identified it by archive
research, nail weld scars and battle photos. 15 Aug 2025 reunion, Willhite aged 100: "That tank was my life."
python3 witness/lucky/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/lucky/src/shots.js
BEATS = [   # danger -> trick x3 -> hero moment -> twist (lost) -> proof -> emotional payoff
    (0, 2.6, [(0.1, N, 'On Iwo Jima, Japanese soldiers charged tanks with mines in their hands.', E(1.0, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'So the crew of a Sherman called Lucky turned it into a porcupine.', E(0.9))]),
    (2, 2.4, [(0.0, N, 'Nails on top, so magnetic mines could not sit flat.', E(0.9))]),
    (3, 2.4, [(0.0, N, 'Wood on the sides. Spare tracks on the front.', E(0.9))]),
    (4, 2.8, [(0.0, N, 'Its driver, Leighton Willhite, jumped out under fire to save a trapped crew.', E(1.0))]),
    (5, 2.4, [(0.0, N, 'After the war, Lucky was left to rot in a forest.', E(0.7))]),
    (6, 2.4, [(0.0, N, 'Found in 2002, its nail scars helped prove which tank it was.', E(0.8))]),
    (7, 3.4, [(0.0, N, 'In 2025, Willhite, aged one hundred, touched it again.', E(0.75)), (2.6, 'vet', 'That tank was my life.', E(0.8, 0.3, 17))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'lucky', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'lucky', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Marine Tank That Became a Porcupine", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12], 'vet': ['a', 'am_onyx', 0.92]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
