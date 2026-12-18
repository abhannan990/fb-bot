"""Military Short (18 Dec 2026, rule 13 named real person): "He Fell 18,000 Feet Without a Parachute and Lived".
Facts (RAF Museum blog "The Indestructible Alkemade"): night of 24/25 March 1944, Flight Sergeant Nicholas Alkemade, rear gunner of
Lancaster DS664 (115 Sqn), aircraft on fire, his parachute burned, he jumped from about 18,000 ft without it; young pine branches and
~18 in of snow broke his fall; burns, cuts, twisted knee, no broken bones. The Gestapo accused him of being a spy who hid his chute;
the wreckage showed his parachute's ripcord still stowed (burned) and his harness was found, which proved his story.
python3 witness/fall/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/flush/src/shots.js
BEATS = [   # rule 0: question -> answer steps -> payoff -> loop line
    (0, 2.6, [(0.15, N, 'His parachute was on fire. So he jumped without it.', E(0.9, 0.35, 31))]),
    (1, 3.4, [(0.0, N, 'March nineteen forty-four. Nicholas Alkemade, rear gunner of a burning Lancaster bomber.', E(0.85))]),
    (2, 2.4, [(0.0, N, 'Eighteen thousand feet. Burn, or fall.', E(0.9))]),
    (3, 2.6, [(0.0, N, 'He fell at two hundred kilometres an hour.', E(0.85))]),
    (4, 3.0, [(0.0, N, 'Young pine branches bent and slowed him down.', E(0.85))]),
    (5, 2.4, [(0.0, N, 'Then deep snow caught him.', E(0.85))]),
    (6, 2.8, [(0.0, N, 'He woke up with a twisted knee. Not one broken bone.', E(0.85))]),
    (7, 3.2, [(0.0, N, 'The Germans called him a liar, a spy who hid his parachute.', E(0.85))]),
    (8, 3.4, [(0.0, N, 'Then they found it in the wreck, burned, still packed.', E(0.85))]),
    (9, 2.0, [(0.0, N, 'Because that night,', E(0.8))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'fall', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'fall', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'He Fell 18,000 Feet Without a Parachute and Lived', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_lewis', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
