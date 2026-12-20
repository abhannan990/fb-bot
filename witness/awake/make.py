"""What If reel: "He Stayed Awake for 11 Days Straight" (Randy Gardner, Dec 1963 - Jan 1964, 264.4 h; NPR 2024 + Wikipedia). ~38 s.
One real MakeHuman teen (17), his 1964 bedroom-den (wood panels, CRT, pinball, chalkboard), warm 60s film grade, Kimodo mocap only.
python3 witness/awake/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.05, N, 'In 1964, a seventeen year old stayed awake for eleven days straight.', E(0.85, 0.3, 3))]),  # red eyes, clock spinning, DAY 11
    (1, 2.2, [(0.0, N, 'It was his science fair project.', E(0.7))]),                       # poster board HOW LONG CAN YOU STAY AWAKE?
    (2, 2.4, [(0.0, N, 'By day three, he was forgetting things.', E(0.75))]),             # sticky notes everywhere, rubs eyes
    (3, 2.6, [(0.0, N, 'Then came the mood swings... the paranoia...', E(0.85))]),       # looks over his shoulder, dutch
    (4, 1.8, [(0.0, N, 'and hallucinations.', E(0.95, 0.3, 9))]),                         # room warps, shadow on the wall
    (5, 3.0, [(0.0, N, 'On day ten, he still beat a sleep scientist at pinball.', E(0.8))]),  # pinball lights
    (6, 2.8, [(0.0, N, 'On day eleven, they asked him to count down from one hundred by sevens.', E(0.75))]),  # chalkboard 100 93 86
    (7, 2.8, [(0.0, N, "He stopped at sixty five. He'd forgotten what he was doing.", E(0.9))]),   # chalk stops, blank stare
    (8, 2.6, [(0.0, N, 'After two hundred sixty four hours... he finally slept.', E(0.8))]),       # collapses onto the bed
    (9, 2.0, [(0.0, N, 'For almost fifteen hours.', E(0.75))]),                           # clock time-lapse over the sleeper
    (10, 2.8, [(0.0, N, 'Guinness stopped tracking this record. Too dangerous.', E(0.8))]),  # record book, stamp
    (11, 3.2, [(0.0, N, "What's the longest you've ever stayed awake? Tell me in the comments.", E(0.85, 0.3, 23))]),  # red eyes again (loop)
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'awake', 'timeline.json')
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
S = {'story': 'awake', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Stayed Awake for 11 Days', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
