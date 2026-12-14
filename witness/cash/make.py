"""AH MARKETS Short: "What Happens If Your Dog Eats Your Cash?" (~40 s, true story + the 50% torn-bill rule).
Facts: Dec 2023, Cecil, a doodle in Pittsburgh PA, ate ~$4,000 in $50/$100 bills from an envelope on the counter; owners
recovered pieces (incl. from his poop), washed them 3-4 times, taped them, bank swapped them; all but ~$500 back
(CBS Pittsburgh 3 Jan 2024; NBC News). Rule: a note with MORE THAN 50% left (identifiable as US currency) is redeemed at
full value; 50% or less only with proof the rest was destroyed; BEP gets 22,000+ requests/yr worth $35M+ (bep.gov).
python3 witness/cash/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.4, [(0.1, N, 'Your dog just ate four thousand dollars.', E(0.85, 0.35, 21))]),     # dog, cash spilling from mouth
    (1, 2.8, [(0.0, N, 'This really happened to a family in Pennsylvania.', E(0.7))]),     # owners find empty envelope
    (2, 2.4, [(0.0, N, 'Every bill, chewed into tiny pieces.', E(0.8))]),                 # x-ray belly full of scraps
    (3, 3.0, [(0.0, N, 'So they waited for it to come out the other end.', E(0.85))]),    # yard, gloves, bag, holding nose
    (4, 2.4, [(0.0, N, 'They washed every scrap. Three times.', E(0.8))]),                # sink, scraps in water
    (5, 2.6, [(0.0, N, 'Then taped them back together like a puzzle.', E(0.7))]),         # tweezers + tape
    (6, 2.4, [(0.0, N, 'Why? Because of one secret rule.', E(0.9))]),                     # glowing bill, push in
    (7, 2.6, [(0.0, N, 'If more than half of a bill survives,', E(0.7))]),                # bill + 50% meter fills green
    (8, 2.4, [(0.0, N, 'you can swap it for a brand new one.', E(0.8))]),                 # bank counter swap
    (9, 2.2, [(0.0, N, 'Half or less? It can be worth nothing.', E(0.9, 0.35, 23))]),     # torn half, red X
    (10, 3.6, [(0.0, N, 'The U.S. government even has experts who rebuild burnt, chewed and rotten cash.', E(0.8))]),  # lab
    (11, 2.4, [(0.0, N, 'Over twenty two thousand cases a year.', E(0.8))]),              # boxes pile up, counter
    (12, 2.6, [(0.0, N, 'The family got almost all of it back.', E(0.85))]),               # owners relieved
    (13, 2.6, [(0.0, N, 'And the dog? Not sorry at all.', E(0.9, 0.35, 23))]),            # dog wags, burps a scrap
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cash', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
sfx = {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
       'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}
S = {'story': 'cash', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens If Your Dog Eats Your Cash', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
