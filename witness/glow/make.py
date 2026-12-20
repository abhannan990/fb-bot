"""How It's Made reel (Factory Inside 3D): "Why You Have to SNAP a Glow Stick" (~38 s).
Facts: a glow stick is a plastic tube holding a phenyl oxalate ester (e.g. CPPO) + fluorescent dye, with a thin sealed glass
ampoule of hydrogen peroxide inside. Bending breaks the glass, the chemicals mix, and the energy released excites the dye,
which emits light (chemiluminescence, little heat). Cold slows the reaction, so a frozen stick glows longer but dimmer.
(ACS / Cyalume.)  python3 witness/glow/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': min(1.0, emo + 0.2), 'cfg': 0.3, 'seed': seed}   # rule 14 Dec: more emotional narrator
BEATS = [
    (0, 2.4, [(0.1, N, 'You bend a glow stick, hear a crack, and it lights up!', E(0.85, 0.35, 51))]),          # boy at night snaps it
    (1, 2.6, [(0.0, N, "No battery. No plug. So where does the light come from?", E(0.85))]),                    # stick turned, x-ray no battery
    (2, 2.0, [(0.0, N, 'Inside the plastic tube floats a thin glass tube.', E(0.8))]),                            # x-ray: glass vial inside
    (3, 2.8, [(0.0, N, 'The glass holds one chemical. The plastic holds another, mixed with a dye.', E(0.8))]),  # two liquids labelled
    (4, 2.4, [(0.0, N, 'At the factory, the glass vials are filled and sealed shut with a flame,', E(0.8))]),     # flame seals vial
    (5, 2.4, [(0.0, N, 'then dropped into plastic tubes, which are filled and capped.', E(0.8))]),               # vials drop, caps press
    (6, 2.4, [(0.0, N, 'When you snap it, the glass breaks, and the two liquids mix.', E(0.95))]),              # x-ray crack, swirl
    (7, 2.4, [(0.0, N, 'The reaction gives off energy, and the dye turns it into light.', E(0.9))]),            # molecules flash
    (8, 2.2, [(0.0, N, "No heat. No fire. It's called chemiluminescence.", E(0.85))]),                          # boy holds stick to cheek
    (9, 2.0, [(0.0, N, "And here's a trick: put it in the freezer.", E(0.9))]),                                  # freezer door
    (10, 2.4, [(0.0, N, 'Cold slows the reaction down, so it glows for much longer.', E(0.85))]),               # frosty slow molecules
    (11, 2.4, [(0.0, N, 'Next morning? Still glowing.', E(1.0, 0.3, 53))]),                                       # boy wakes, stick glows
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'glow', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'glow', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why You Have to SNAP a Glow Stick', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
