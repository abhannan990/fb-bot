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
    (7, 2.8, [(0.0, N, "Gum is made of a rubber your body cannot break down.", E(0.7))]),# gum stretches like rubber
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
WT = {}
if os.path.exists(TL):
    for l in json.load(open(TL))['lines']:
        for w in l.get('words', []): WT.setdefault((l['id'], w['w'].strip('.,?!').lower()), w['s'])
def W(lid, word, beat=None, off=0.0):
    """absolute time of a word (voice timeline); falls back to the beat start"""
    v = WT.get((lid, word))
    return round((v if v is not None else st[beat if beat is not None else 0]) + off, 3)
sfx = {   # music follows the story: curious plucks -> tense drone (acid) -> playful plucks (ride, 3 days) -> tense (ball) -> hit
    'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
    'pluck': [[0.0, st[5], 104, 0.05, 262.0], [st[9], st[12], 116, 0.05, 294.0]],
    'score': [(0, 0.0), (st[5] - 0.3, 0.0), (st[5], 0.09), (st[9] - 0.3, 0.09), (st[9], 0.0), (st[12], 0.0), (st[12] + 0.3, 0.11), (t, 0.12)],
    'riser': [[st[2], st[3] + 0.2, 0.10], [st[12] + 0.5, st[13] + 0.2, 0.14]],
    'braams': [[W('l14', 'blocks', 13), 0.3], [W('l15', 'pull', 14), 0.25]], 'hit': W('l14', 'blocks', 13), 'hit_amp': 0.15,
    'heart': [[st[3], st[4], 96], [st[13], st[14], 120]], 'silence': [[W('l7', 'nothing', 6, -0.15), W('l7', 'nothing', 6, 0.1)]],
    'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05,
    'foley': [
        [W('l1', 'swallowed', 0, 0.2), 'gulp', 0.5],
        [st[2] + 0.5, 'whoosh', 0.35], [st[3], 'whoosh', 0.3], [st[3] + 0.4, 'squelch', 0.15],
        [W('l5', 'stomach', 4, 0.1), 'plop', 0.45],
        [W('l6', 'acid', 5), 'fizz', 0.25, 2.6],
        [W('l7', 'attacks', 6), 'fizz', 0.3, 1.0], [W('l7', 'nothing', 6, 0.15), 'pop', 0.3],
        [W('l8', 'rubber', 7), 'stretch', 0.5],
        [W('l9', 'squeezes', 8), 'squelch', 0.2], [W('l9', 'shoves', 8), 'whoosh', 0.35], [W('l9', 'shoves', 8, 0.15), 'squelch', 0.12],
        [W('l10', 'rides', 9), 'squelch', 0.15], [W('l10', 'food', 9), 'squelch', 0.12],
        [W('l11', 'end', 10, 0.1), 'flush', 0.3],
        [W('l12', 'three', 11), 'ding', 0.25], [W('l12', 'three', 11, 0.12), 'ding', 0.2], [W('l12', 'days', 11), 'ding', 0.25],
    ] + [[W('l13', 'whole', 12) + 0.13 * k, 'pop', 0.18] for k in range(8)] + [
        [W('l14', 'glue', 13), 'squelch', 0.3],
        [W('l15', 'pull', 14), 'squelch', 0.3], [W('l15', 'pull', 14, 0.6), 'pop', 0.3],
    ],
}
S = {'story': 'gum', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens If You Swallow Gum', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
