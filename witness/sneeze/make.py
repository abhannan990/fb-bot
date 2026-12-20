"""Zack-style "you" reel: "What Happens If You Hold In A Sneeze" (~38 s, body/everyday).
Facts: a sneeze can leave the nose at ~160 km/h (often quoted; measured ~4.5 m/s average in studies, so say "up to");
holding it in by pinching the nose and closing the mouth multiplies pressure in the airways (~5-24x); a 34-year-old man in
Leicester, UK tore the back of his throat doing this (BMJ Case Reports, 2018) and spent a week in hospital fed by a tube;
rare risks: ruptured eardrum, burst blood vessels in the eyes. Safer: let it out into a tissue or your elbow.
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/sneeze/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, "You feel a sneeze coming, and you hold it in.", E(0.85, 0.35, 21))]),   # girl, nose twitch, pinches nose, mouth shut
    (1, 2.0, [(0.0, N, 'Bad idea.', E(0.95, 0.3, 5))]),                                         # face swells, cheeks puff
    (2, 2.6, [(0.0, N, 'A sneeze blasts air out at up to a hundred and sixty kilometres an hour.', E(0.8))]),  # x-ray: air ball shooting up from lungs
    (3, 2.4, [(0.0, N, 'With your nose and mouth shut, it has nowhere to go.', E(0.8))]),        # air slams into closed nose/mouth, bounces
    (4, 2.6, [(0.0, N, 'So the pressure in your head shoots up, over twenty times higher.', E(0.85))]),  # pressure gauge needle, head glows red
    (5, 2.4, [(0.0, N, 'It pushes into your ears,', E(0.8))]),                                  # x-ray ear canal, eardrum bulges
    (6, 2.0, [(0.0, N, 'and the tiny blood vessels in your eyes.', E(0.8))]),                   # eye macro, red veins pop
    (7, 2.8, [(0.0, N, 'In 2018, a man in England held in a sneeze...', E(0.85))]),           # man in a car, holds sneeze
    (8, 2.4, [(0.0, N, 'and tore a hole in the back of his throat.', E(0.95, 0.3, 9))]),       # x-ray throat tear, crack
    (9, 2.6, [(0.0, N, 'He could barely swallow, and spent a week in hospital.', E(0.8))]),    # hospital bed, tube
    (10, 2.6, [(0.0, N, 'So next time, let it out.', E(0.85))]),                               # girl lets go
    (11, 2.6, [(0.0, N, 'Into a tissue, or your elbow.', E(0.9, 0.35, 23))]),                  # big sneeze into elbow, droplets, relief
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'sneeze', 'timeline.json')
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
sfx = {}   # sound is built by reels3/bolt/sound.py
S = {'story': 'sneeze', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens If You Hold In A Sneeze', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
