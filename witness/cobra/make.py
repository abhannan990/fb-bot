"""Military Short 16 (20 Dec 2026, rebuild of the Jumbo reel after person's review: complete story + twist ending).
Facts: Wikipedia "Cobra King (tank)" + army.mil 17393: M4A3E2 Jumbo "Cobra King", Lt. Charles Boggess, C Co 37th Tank Bn, 4th Armored Div;
26 Dec 1944 led the final push into Bastogne "all guns firing"; 4:50 PM met 326th Airborne Engineer Bn (101st), a soldier shook
Boggess's hand: "Glad to see you." Later gate guard at US bases in Germany (McKee, Ferris, Rose Barracks Vilseck), chalk name
weathered off, identity lost; 2008 Army historians matched serial/registration numbers. Since 2017 in the National Museum of the US Army.
python3 witness/cobra/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.7, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
# (shot, dur, [(offset, who, text, extra)])   shots live in reels3/cobra/src/shots.js
BEATS = [   # hook -> danger -> trick -> action -> payoff -> twist ending
    (0, 2.6, [(0.1, N, 'This tank had one job: break into Bastogne, through German guns.', E(0.9, 0.35, 31))]),
    (1, 2.6, [(0.0, N, 'Inside, the 101st Airborne was trapped and running out of ammo.', E(0.9))]),
    (2, 2.6, [(0.0, N, 'So the Army sent a Jumbo, a Sherman with double armour on the front.', E(0.9))]),
    (3, 2.4, [(0.0, N, 'Lieutenant Charles Boggess drove up the road with all guns firing.', E(1.0))]),
    (4, 2.0, [(0.0, N, 'German shots hit the front and bounced off.', E(0.95))]),
    (5, 3.4, [(0.0, N, 'At ten to five, a trapped soldier walked up and shook his hand.', E(0.8)), (2.6, 'gi', 'Glad to see you.', E(0.9, 0.3, 11))]),
    (6, 2.8, [(0.0, N, 'Then the tank was forgotten. For decades it stood at a base gate in Germany.', E(0.7))]),
    (7, 3.0, [(0.0, N, 'In 2008, historians checked its serial number. It was Cobra King, the first tank into Bastogne.', E(0.85))]),
]
beats, lines, t, n = [], [], 0.0, 0
first = []
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); first.append(n + 1)
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'cobra', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid)
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{first[i]}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.15) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'cobra', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {'dies': [], 'dies_eng': [], 'air': [(0, 0), (t, 0)], 'crackle': [(0, 0), (1, 0)],
     'chimes': [], 'pa': 999, 'sad': [(0, 0), (1, 0)], 'sad_end': 0.0, 'hope': [], 'fade_in': 0.05}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': "The Tank That Broke Into Bastogne", 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_george', 1.12], 'gi': ['a', 'am_onyx', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
