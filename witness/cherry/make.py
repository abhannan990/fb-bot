"""How It's Made reel (Factory Inside 3D): "How Do They Get LIQUID Inside a Chocolate Cherry?" (~38 s).
Facts: cherry cordials are made by wrapping a cherry in solid fondant that contains the enzyme invertase, then coating it in
chocolate; over days to about two weeks the invertase splits sucrose into glucose + fructose (invert sugar), which dissolves
in the moisture from the cherry, so the solid fondant turns into liquid syrup inside the sealed shell
(Wikipedia "Cordial (candy)"; LorAnn Oils "Secret to oozy cherry cordials"; Saveur cherry cordial recipe).
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/cherry/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.0, [(0.1, N, 'You bite into a chocolate cherry,', E(0.8, 0.35, 21))]),                 # girl bites
    (1, 1.6, [(0.0, N, 'and sweet syrup gushes out.', E(0.9))]),                                 # macro: syrup bursts out
    (2, 3.0, [(0.0, N, "But there's no hole. So how did the liquid get in?", E(0.85))]),         # shell spins, no hole, ?
    (3, 1.4, [(0.0, N, "Here's the trick.", E(0.9, 0.3, 5))]),                                   # fly into the factory
    (4, 2.2, [(0.0, N, 'At the factory, cherries roll down a belt,', E(0.7))]),                  # red cherries on a conveyor
    (5, 2.6, [(0.0, N, 'and each one gets wrapped in thick white sugar paste.', E(0.75))]),     # paste blobs wrap cherries
    (6, 2.2, [(0.0, N, "It's totally solid. No liquid at all.", E(0.85))]),                      # worker knocks on it, hard
    (7, 2.2, [(0.0, N, 'A waterfall of chocolate seals it shut,', E(0.8))]),                     # enrober waterfall
    (8, 1.8, [(0.0, N, 'and it goes into a box.', E(0.7))]),                                     # boxes
    (9, 2.8, [(0.0, N, 'But hidden in that paste is a tiny worker. An enzyme.', E(0.9))]),       # x-ray: glowing enzyme
    (10, 2.8, [(0.0, N, 'It chops every sugar into two smaller sugars,', E(0.8))]),              # molecule chopping
    (11, 3.0, [(0.0, N, 'and those dissolve in the cherry juice, turning the paste into syrup.', E(0.8))]),  # paste melts
    (12, 2.2, [(0.0, N, 'It takes about two weeks.', E(0.8))]),                                  # calendar flips
    (13, 3.2, [(0.0, N, 'So nobody poured the liquid in. It made itself, inside the box.', E(0.9, 0.35, 23))]),  # girl grins
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cherry', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'cherry', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [],
     'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
             'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'pluck': [], 'score': [(0, 0), (t, 0)]}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How Do They Get Liquid Inside a Chocolate Cherry?', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
