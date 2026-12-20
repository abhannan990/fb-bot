"""What If reel: "How He Held His Breath for 29 Minutes". Facts: Guinness World Records news 10 Sep 2025 (Vitomir Maricic, Croatia, 29 min 3 s
underwater, 14 June 2025, beat Budimir Sobat's 24:37.36 from 2021; breathed from an oxygen tank first; diaphragm contractions got worse; CO2 rise is what makes
the brain signal to breathe; mammalian dive reflex slows the heart). Loop line runs into line 1. Safety line: never practise breath-holds in water.
python3 witness/breath/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 2.6, [(0.05, N, 'This man held his breath underwater for 29 minutes.', E(0.9, 0.3, 3))]),
    (1, 3.0, [(0.0, N, 'Most of us give up in a minute, and not because oxygen runs out.', E(0.8))]),
    (2, 2.8, [(0.0, N, 'Carbon dioxide builds up in your blood, and your brain sounds the alarm.', E(0.9, 0.3, 9))]),
    (3, 2.4, [(0.0, N, 'Your diaphragm starts jumping, begging you to breathe.', E(0.9, 0.3, 11))]),
    (4, 2.8, [(0.0, N, 'In 2025, Vitomir Maricic breathed pure oxygen, then went under.', E(0.85, 0.3, 13))]),
    (5, 2.8, [(0.0, N, 'His heart slowed, and he fought those spasms for 29 minutes.', E(0.9))]),
    (6, 2.2, [(0.0, N, 'Never try this in water. Blackouts kill.', E(0.9, 0.3, 7))]),
    (7, 1.8, [(0.0, N, 'And yes, this man really...', E(0.85, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'breath', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 0.25) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'breath', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'How He Held His Breath for 29 Minutes', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['a', 'am_puck', 1.05]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
