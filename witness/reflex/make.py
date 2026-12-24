"""What If reel: "Why Your Leg Kicks When the Doctor Taps It" (knee-jerk / patellar reflex). Facts: Cleveland Clinic (patellar reflex),
Britannica (knee-jerk reflex): a tap on the patellar tendon stretches the quadriceps; stretch receptors (muscle spindles) send a signal along a
sensory nerve to the spinal cord, which connects straight to the motor nerve, so the quadriceps contracts and the lower leg kicks, without the
brain; the brain learns of it afterwards. The stretch reflex helps keep you upright (knee buckling). Doctors use it to check nerves/spinal cord.
Voice 31 (script31.json -> previews/witness/reflex/v31/). python3 witness/reflex/make.py"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.6, 'Your leg just kicked, and your brain had nothing to do with it.'),
    (1, 3.8, 'A tap below the knee stretches a tendon, and the big muscle on your thigh.'),
    (2, 2.8, 'Tiny sensors in that muscle think you are falling.'),
    (3, 3.4, 'They fire a signal up a nerve, but it never reaches your brain.'),
    (4, 3.4, 'It stops at your spinal cord, which fires straight back: tighten!'),
    (5, 3.6, 'Your thigh snaps tight and your leg kicks, faster than you can blink.'),
    (6, 2.8, 'Only then does your brain find out what happened.'),
    (7, 5.6, 'That shortcut catches you when your knee buckles. So when your leg kicks, your spine got there first.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'reflex', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'reflex', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
script = {'title': 'Why Your Leg Kicks When the Doctor Taps It', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
