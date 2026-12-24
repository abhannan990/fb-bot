"""Rich or Broke reel 21 (24 Dec 2026), first MONEY MYSTERY reel: a girl was sent to the police for paying with a real $2 bill.
Look: THE BANKNOTE, the whole film is engraved in green ink lines like the art on a bill.
Facts: ABC13 Houston, 'Lunchroom Lunacy' (2016): 13-year-old eighth grader; lunch line said the $2 bill was fake; the school's counterfeit pen did not work on it;
she says an officer told her she could be in big trouble; the officer traced it to the convenience store that gave it to her grandmother, then took it to a bank; real, dating back to 1953;
no charges, bill returned; the grandmother says she did not eat lunch that day because they took her money. The girl is never named and her face is never shown.
Wikipedia 'United States two-dollar bill' + yahoo/abc27: still printed, few people spend them. python3 witness/twobill/make.py -> script31.json, and shots.json once the voice is there"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 4.0, 'A girl paid for lunch with this, and ended up with the police.'),
    (1, 3.0, 'The lunch line said her two-dollar bill was fake.'),
    (2, 3.0, 'They tried the counterfeit pen. It did not work.'),
    (3, 3.2, 'She says an officer told her she could be in big trouble.'),
    (4, 5.4, 'He traced the bill to the shop that gave it to her grandmother. Then he took it to a bank.'),
    (5, 4.4, 'The bank said it was real. It dated back to nineteen fifty-three.'),
    (6, 5.0, 'America still prints two-dollar bills. So few people spend them that they look fake.'),
    (7, 5.0, 'In the end, she got no charges, and the bill was returned. But that day, she never got her lunch.'),
]
POST = {2: 0.1, 5: 0.12}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'twobill', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    starts[2] = round(starts[2] + 8 / 24, 4)   # FAKE stays on screen a moment longer
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'twobill', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'She Paid With a $2 Bill. They Called the Police.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
