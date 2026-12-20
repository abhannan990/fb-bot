"""AH CRICKET (cooking) reel 3: "Why Onions Make You Cry" (~32 s, kitchen-science, gum-reel pipeline, comedy ending).
Facts: cutting breaks onion cells; the enzyme alliinase meets sulfur compounds (isoalliin) kept in separate compartments ->
sulfenic acid -> lachrymatory-factor synthase (Imai et al., Nature 2002) makes syn-propanethial-S-oxide, a volatile gas, within
about 30 s; it reaches the eye and triggers sensory nerves (TRPA1) in the cornea -> reflex tears from the lacrimal glands. Sharp knife =
fewer crushed cells; chilling slows the enzyme and the gas evaporating; ventilation carries it away; goggles block it.
python3 witness/onion/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.85, cfg=0.4, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/onion/src/shots.js
BEATS = [
    (0, 2.6, [(0.1, N, "You start chopping an onion, and ten seconds later you're crying.", E(0.9, 0.4, 21))]),   # girl chops, tears roll
    (1, 1.9, [(0.0, N, "But you're not sad. You're under attack!", E(0.95, 0.4, 23))]),     # close on her streaming eyes
    (2, 2.6, [(0.0, N, 'Every onion cell is a tiny bomb, with two chemicals kept apart.', E(0.8))]),  # x-ray cells, two colours
    (3, 2.2, [(0.0, N, 'Your knife smashes the walls, and they mix.', E(0.9))]),              # blade through the cells
    (4, 2.4, [(0.0, N, 'In seconds, they turn into a stinging gas.', E(0.85))]),               # green gas rises
    (5, 2.4, [(0.0, N, 'It floats up and lands right on your eyes.', E(0.85))]),               # follow the gas to the eye
    (6, 2.8, [(0.0, N, 'Nerves in your eye feel it burn, and fire a warning to your brain.', E(0.85))]),  # eye cut-away, nerve glows
    (7, 2.4, [(0.0, N, 'So your brain floods your eyes with tears, to wash it out.', E(0.85))]),  # tear gland pumps
    (8, 2.2, [(0.0, N, 'A dull knife crushes more cells, and makes more gas.', E(0.8))]),      # dull vs sharp
    (9, 2.0, [(0.0, N, 'A sharp one slices cleanly.', E(0.8))]),                               # grandma's sharp knife
    (10, 2.4, [(0.0, N, 'Chilling the onion first slows the reaction down.', E(0.8))]),        # onion from the fridge, frost, gauge
    (11, 2.2, [(0.0, N, 'And a fan blows the gas away from your face.', E(0.8))]),             # fan, gas pushed sideways
    (12, 3.0, [(0.0, N, "Or you could just do what grandma does... and wear swimming goggles!", E(0.9, 0.4, 23))]),  # grandma in goggles, girl laughs
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'onion', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.8) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
COST = {2: 0.4, 3: 0.4, 4: 0.5, 6: 0.4, 7: 0.4}   # x-ray shots without people render faster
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
sfx = {   # base keys for witness.sfx; the real cues (groove, foley) are added by reels3/onion/sound.py
    'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)], 'chimes': [], 'pa': 999,
    'pluck': [], 'score': [(0, 0.0), (t, 0.0)], 'riser': [], 'braams': [], 'hit': 999, 'hit_amp': 0.0,
    'heart': [], 'silence': [], 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05, 'foley': [],
}
S = {'story': 'onion', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Onions Make You Cry', 'channel': 'AH CRICKET', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
