"""What If reel: "The Man Who Didn't Believe the Missile Alarm" (Stanislav Petrov). Facts: Wikipedia (Stanislav Petrov; 1983 Soviet nuclear
false alarm incident), BBC 2013: 26 Sep 1983, duty officer at the Serpukhov-15 early-warning bunker; the Oko satellite system reported one, then
five US Minuteman launches; he judged it a false alarm (a real first strike would use many missiles, ground radar showed nothing) and did not
pass it on as an attack; cause: sunlight on high clouds; he was not rewarded; later honoured (UN 2006, Dresden Peace Prize 2013). Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.8, "One man's screen said nuclear missiles were coming. He decided not to believe it."),
    (1, 3.4, 'September 1983. Stanislav Petrov was on duty in a Soviet bunker.'),
    (2, 3.6, 'Suddenly the alarm screamed. The computer said America had launched five missiles.'),
    (3, 3.4, 'His job was to report it, and the Soviets could fire back.'),
    (4, 3.4, 'But Petrov thought: a real attack would send hundreds, not five.'),
    (5, 2.8, 'He called it a false alarm, and waited.'),
    (6, 3.4, 'Minutes passed. Nothing hit. Sunlight on clouds had fooled the satellites.'),
    (7, 5.0, 'He got no medal that night. Years later, the world called him the man who saved it.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'petrov', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'petrov', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {'l2': 'September, nineteen eighty-three. Stanislav Petrov was on duty in a Soviet bunker.'}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': "The Man Who Didn't Believe the Missile Alarm", 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
