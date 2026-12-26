"""What If reel: "Why Your Face Turns Red When You're Embarrassed" (inside your body). Facts: Mental Floss (Why do people blush),
Scientific American (Bering, Why we blush), Wikipedia (Blushing): embarrassment triggers the sympathetic "fight or flight" system; the adrenal
glands (on top of the kidneys) release adrenaline; it widens blood vessels and facial veins react by opening, so more blood flows to the
cheeks and they turn red; University of Groningen study (Dijk et al.): blushing faces scored higher in likeability and trustworthiness and were
forgiven more; blushing signals genuine regret. Voice 31."""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    (0, 3.4, 'Your phone rings in a silent room, and your face turns bright red. Why?'),
    (1, 2.8, 'The moment you feel embarrassed, your brain sounds an alarm.'),
    (2, 3.2, 'Two small glands on top of your kidneys release adrenaline.'),
    (3, 2.6, 'It races through your blood in seconds.'),
    (4, 3.2, 'And the veins in your face react in a special way. They open wide.'),
    (5, 2.6, 'Extra warm blood rushes in, and your cheeks glow red.'),
    (6, 3.0, 'Scientists think it is a signal that says, sorry, I know I messed up.'),
    (7, 3.2, 'And in tests, people forgive and trust someone who blushes more.'),
]
beats, lines, t, n = [], [], 0.0, 0
for shot, dur, text in BEATS:
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    n += 1; lines.append({'id': f'l{n}', 'who': N, 'text': text, 'at': round(t + (0.1 if n == 1 else 0.0), 3), 'post': 0.05})
    t += dur
script_t = t
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'blush', 'timeline.json')
if os.path.exists(TL) and len(json.load(open(TL))['lines']) == n:
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{n}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
for b_ in beats: b_['cost'] = 1.0
S = {'story': 'blush', 'res': [720, 1280], 'canvas': [1080, 1920], 'no_subs': True, 'fps': 24, 'end_card': 0.0,
     'end_title': ['', ''], 'beats': beats, 'titles': [], 'sfx': {}}
json.dump(S, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
SAY = {}
for l in lines:
    if l['id'] in SAY: l['say'] = SAY[l['id']]
script = {'title': 'Why Your Face Turns Red When You Are Embarrassed', 'duration': round(script_t, 2), 'lines': lines}
json.dump(script, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats', len(lines), 'lines')
