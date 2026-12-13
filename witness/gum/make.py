"""Zack-style "you" reel: "What Happens If You Swallow Gum" (~40 s, everyday-why). Script approved by the person 14 Dec 2026.
Facts: gum base is an indigestible polymer (rubber-like) that passes through the gut in a few days (Mayo Clinic, Cleveland
Clinic); frequent swallowing of many pieces has caused gum bezoars in children (Milov et al., Pediatrics 1998).
Narrator = Chatterbox emo (curious/playful) on a Kokoro reference voice.  python3 witness/gum/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in story4/scenes/gum.py
BEATS = [
    (0, 2.0, [(0.1, N, 'You just swallowed your gum.', E(0.85, 0.35, 21))]),                      # boy chewing -> gulp, eyes wide
    (1, 3.2, [(0.0, N, 'Your mom said it stays inside you for seven years.', E(0.8))]),  # mom wagging finger
    (2, 1.4, [(0.0, N, "Let's follow it.", E(0.9))]),                                  # camera dives into the mouth
    (3, 2.4, [(0.0, N, 'It slides down a tube right behind your heart,', E(0.7))]),    # x-ray: gum down the oesophagus, heart beating
    (4, 1.8, [(0.0, N, 'and drops into your stomach.', E(0.7))]),                       # plop into the stomach
    (5, 3.0, [(0.0, N, 'A bag of acid strong enough to eat through metal.', E(0.85))]), # acid bubbling, a nail fizzing away
    (6, 2.6, [(0.0, N, 'The acid attacks it... and nothing happens.', E(0.9))]),       # bubbles hit the gum, gum unharmed
    (7, 2.8, [(0.0, N, "Gum is made of a rubber your body can't break down.", E(0.7))]),# gum stretches like rubber
    (8, 3.8, [(0.0, N, 'So your stomach squeezes harder, and shoves it into eight metres of twisting intestine.', E(0.8))]),
    (9, 2.4, [(0.0, N, 'For two days it rides along with your food,', E(0.7))]),       # gum rides through the coils
    (10, 2.0, [(0.0, N, 'until it comes out the other end.', E(0.9))]),                 # boy on toilet door, flush
    (11, 2.4, [(0.0, N, 'Seven years? More like three days.', E(0.9, 0.35, 23))]),          # boy grins at mom
    (12, 2.2, [(0.0, N, 'But swallow a whole pack every day,', E(0.7))]),               # boy stuffing many pieces
    (13, 3.0, [(0.0, N, 'and it can glue into one giant ball that blocks everything.', E(0.9))]),  # pieces merge, gut blocked
    (14, 3.2, [(0.0, N, 'Doctors have had to pull them out of kids.', E(0.9))]),        # gloved hands pull out the gum ball
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'gum', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {3: 0.4, 4: 0.4, 5: 0.4, 6: 0.4, 7: 0.4, 8: 0.4, 9: 0.4, 13: 0.4}   # anatomy shots without people render faster
for b_ in beats: b_['cost'] = COST.get(b_['shot'], 1.0)
st = {b['shot']: b['start'] for b in beats}
sfx = {   # mood music follows the story: curious -> tense (acid) -> playful (rides) -> comic (3 days) -> tense (ball) -> hit
    'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
    'score': [(0, 0.07), (st[5], 0.10), (st[9], 0.08), (st[11], 0.05), (st[12], 0.11), (st[14], 0.13)],
    'riser': [[st[2], st[3] + 0.2, 0.12], [st[12], st[13] + 0.2, 0.14]],
    'braams': [[st[6] + 1.2, 0.3], [st[14] + 0.2, 0.35]], 'hit': st[14] + 0.2, 'hit_amp': 0.15,
    'heart': [[st[3], st[4], 90]], 'silence': [[st[6] + 1.0, st[6] + 1.3]],
    'sad': [(0, 0), (1, 0)], 'sad_end': 0.0,
    'hope': [(0, 0), (st[11], 0), (st[11] + 0.3, 0.08), (st[12], 0)], 'fade_in': 0.1,
}
S = {'story': 'gum', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens If You Swallow Gum', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
