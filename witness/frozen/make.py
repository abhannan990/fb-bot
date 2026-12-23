"""What If reel: "Her Heart Stopped for Over Two Hours". Facts: Wikipedia (Anna Bagenholm), ScienceAlert, CBS News: 20 May 1999,
Anna Bagenholm (29, Swedish doctor training as a surgeon in Narvik, Norway) skiing with colleagues, fell head-first through ice into a stream;
only her feet and skis stuck out; found an air pocket and stayed conscious ~40 min, then her circulation stopped; ~80 min under the ice;
cut out at 19:40; flown to Tromso University Hospital; body temperature 13.7 C (56.7 F), lowest survived accidental hypothermia then;
heart-lung machine warmed her blood; 100+ doctors and nurses in shifts for 9 hours; first heartbeat 22:15 (no heartbeat ~2 h 35 min);
recovered almost fully and later worked as a radiologist at the same hospital. The cold slowed her body so the brain needed far less oxygen.
Ending calls back to the opening (the flat heart line -> it beats).
python3 witness/frozen/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.05, N, 'Her heart stopped for over two hours. And she lived.', E(0.9, 0.3, 3))]),
    (1, 2.6, [(0.0, N, 'In 1999, doctor Anna Bagenholm went skiing in Norway.', E(0.85))]),
    (2, 3.0, [(0.0, N, 'She fell head first through the ice, into a freezing stream.', E(0.9, 0.3, 9))]),
    (3, 3.4, [(0.0, N, 'She found an air pocket and fought for forty minutes. Then her heart stopped.', E(0.9, 0.3, 11))]),
    (4, 3.2, [(0.0, N, 'Rescuers cut her out after eighty minutes. Her body was down to fifty-seven degrees.', E(0.85, 0.3, 13))]),
    (5, 2.8, [(0.0, N, 'But the cold had slowed everything, so her brain needed almost no oxygen.', E(0.9))]),
    (6, 3.0, [(0.0, N, 'Over a hundred doctors and nurses warmed her blood in a machine, for nine hours.', E(0.9, 0.3, 7))]),
    (7, 4.4, [(0.0, N, 'Then her heart beat again. She went on to work as a doctor at the hospital that saved her.', E(0.95, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'frozen', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 1.8) * 24) / 24, 4)   # hold the last shot ~2 s while the music fades (rule 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'frozen', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Her Heart Stopped for Over Two Hours', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'af_river', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
