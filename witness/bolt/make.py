"""Zack-style "you" reel: "What Happens If You Get Struck By Lightning" (~40 s, what-if/survival).
Facts: hair standing up = charge building, strike imminent (NOAA/NWS); a bolt is ~30,000 C, about 5x the Sun's surface (NOAA);
much of the current can flash over wet skin ("flashover"), vaporising water and blowing off shoes/clothes; cardiac arrest is the
main cause of death; Lichtenberg "lightning flowers" fern marks appear within hours and fade; ~90% of victims survive (NWS/CDC).
Narrator = Chatterbox emo on a Kokoro reference voice.  python3 witness/bolt/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.2, [(0.1, N, "You're out in a storm, and your hair starts to rise.", E(0.85, 0.35, 21))]),  # man, umbrella, hair lifting
    (1, 1.8, [(0.0, N, 'That means lightning is about to hit you.', E(0.9))]),                  # sky above glows, charge
    (2, 1.6, [(0.0, N, 'And it does.', E(0.95, 0.3, 5))]),                                     # BOLT, white flash
    (3, 2.6, [(0.0, N, 'A bolt five times hotter than the surface of the sun.', E(0.85))]),  # slow-mo bolt touching head, heat glow
    (4, 2.6, [(0.0, N, 'But most of it races over your wet skin, not through you.', E(0.75))]),# x-ray body, current flows over skin
    (5, 2.4, [(0.0, N, 'The rain on you turns to steam so fast,', E(0.8))]),                   # steam bursts off body
    (6, 2.0, [(0.0, N, 'it blasts your shoes right off.', E(0.9))]),                           # shoes fly off
    (7, 2.4, [(0.0, N, 'Some of it gets inside, and hits your heart.', E(0.85))]),            # x-ray: current reaches heart
    (8, 2.2, [(0.0, N, 'For a moment, it can stop beating.', E(0.9, 0.3, 9))]),              # heart stops, flatline beep
    (9, 2.4, [(0.0, N, 'Hours later, red ferns grow across your skin.', E(0.8))]),           # Lichtenberg figure spreads on arm/back
    (10, 2.2, [(0.0, N, "It's a map of where the lightning flowed.", E(0.75))]),              # camera follows the branches
    (11, 2.6, [(0.0, N, 'But here is the crazy part.', E(0.9))]),                              # man waking up, blinking
    (12, 2.6, [(0.0, N, 'Nine out of ten people survive.', E(0.95, 0.35, 23))]),               # man sits up, grins
    (13, 3.0, [(0.0, N, 'So if your hair ever stands up in a storm, get inside. Fast.', E(0.9))]),  # man runs into a house, door slams, bolt hits outside
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'bolt', 'timeline.json')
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
S = {'story': 'bolt', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': sfx}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Happens If You Get Struck By Lightning', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_michael', 1.08]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
