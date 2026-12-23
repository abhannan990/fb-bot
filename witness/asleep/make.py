"""What If reel: "What Really Happens When Your Foot Falls Asleep". Facts: Cleveland Clinic Health Essentials ("Should You Worry About
Pins and Needles?"), KidsHealth ("Why Do Feet Fall Asleep?"): pressure from sitting on/crossing a limb squeezes the nerves and the blood
vessels that feed them; nerve signals are blocked and the limb goes numb; when you move, blood rushes back and the nerve signals start firing
all at once = the tingling pins and needles; it fades after a couple of minutes. Ending calls back to the opening (his fizzing foot, now calm).
python3 witness/asleep/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
E = lambda emo=0.75, cfg=0.35, seed=7: {'emo': emo, 'cfg': cfg, 'seed': seed}
BEATS = [
    (0, 3.0, [(0.05, N, 'Kneel on your feet too long, and they fizz like TV static. Why?', E(0.9, 0.3, 3))]),
    (1, 2.6, [(0.0, N, 'Your weight squeezes the nerves running down your leg.', E(0.85))]),
    (2, 2.6, [(0.0, N, 'It also pinches the tiny blood vessels that feed them.', E(0.85, 0.3, 9))]),
    (3, 3.2, [(0.0, N, 'Starved of blood, the nerves stop sending messages. Your foot goes numb.', E(0.9, 0.3, 11))]),
    (4, 2.4, [(0.0, N, 'Then you stand up, and blood rushes back in.', E(0.85, 0.3, 13))]),
    (5, 2.8, [(0.0, N, 'The waking nerves all fire at once, a scrambled mess.', E(0.9))]),
    (6, 2.6, [(0.0, N, 'Your brain hears that noise as pins and needles.', E(0.9, 0.3, 7))]),
    (7, 4.4, [(0.0, N, 'Give it a couple of minutes. The static fades, and your foot comes back online.', E(0.95, 0.3, 5))]),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, ls in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    for off, who, text, ex in ls:
        n += 1; lines.append({'id': f'l{n}', 'who': who, 'text': text, 'at': round(t + off, 3), 'post': 0.05, **ex})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'asleep', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)   # hold the last shot ~2 s while the music fades (rule 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'asleep', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'What Really Happens When Your Foot Falls Asleep', 'duration': round(script_t, 2), 'lines': lines,
          'voices': {N: ['b', 'bm_fable', 1.0]}, 'fx': {}}
json.dump(script, open(os.path.join(H, 'script.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
