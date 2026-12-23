"""What If reel: "The Man Who Lived With No Heartbeat". Facts: NPR 2011 (Texas Heart Institute, "A Heart With No Beat"), ABC News 14 June 2011:
Craig Lewis, 55, amyloidosis destroyed his heart, given about 12 hours to live; in March 2011 Dr. Billy Cohn and Dr. Bud Frazier removed his
whole heart and put in two continuous-flow pumps (spinning rotors) after practising on 38 calves; no heartbeat, no pulse, EKG flat; listening
to his chest you heard a hum; he lived more than a month and died in April of his disease, the pumps worked flawlessly.
Ending calls back to the opening (ear/stethoscope on his chest: no beat, a hum).
python3 witness/pulse/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.05, N, 'Doctors listened to this man\'s chest and heard no heartbeat at all.', E(0.9, 0.3, 3))]),
    (1, 2.8, [(0.0, N, 'But Craig Lewis was awake, and talking.', E(0.85))]),
    (2, 3.2, [(0.0, N, 'A rare disease had wrecked his heart. He had about twelve hours left.', E(0.85, 0.3, 9))]),
    (3, 2.6, [(0.0, N, 'So two Texas surgeons took his whole heart out.', E(0.9, 0.3, 11))]),
    (4, 3.2, [(0.0, N, 'In its place, two small pumps with spinning blades.', E(0.85, 0.3, 13))]),
    (5, 3.0, [(0.0, N, 'They don\'t beat. They push blood in one smooth, nonstop stream.', E(0.9))]),
    (6, 3.0, [(0.0, N, 'His heart line went flat. No pulse at his wrist.', E(0.9, 0.3, 7))]),
    (7, 4.6, [(0.0, N, 'He lived over a month like that. Put an ear to his chest, and you heard no beat. Just a hum.', E(0.95, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'pulse', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)   # hold the last shot ~2 s while the music fades (rule 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'pulse', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'The Man Who Lived With No Heartbeat', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'am_onyx', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
