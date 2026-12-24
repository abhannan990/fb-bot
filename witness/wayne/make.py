"""Rich or Broke reel 20 (24 Dec 2026): Ronald Wayne owned 10% of Apple and sold it for $800. Look: A 1970s COMPUTER SCREEN, everything drawn in big glowing pixels in six colours.
Facts: en.wikipedia.org Ronald_Wayne (10%, signed 1 April 1976, left 12 days later, $800, later $1,500 more; $15,000 credit; contract copy sold for $500; does not regret the shares, regrets the contract);
Fortune ('a house, and a car, and a bank account', $15,000 loan for the Byte Shop order, stake could be worth $75 to $400 billion); Cult of Mac + Computerworld (contract sold for $500, auctioned in 2011 for $1.6 million; the only part he regrets).
He is a living person: no invented words, only what he has said in interviews, in reported speech. python3 witness/wayne/make.py -> script31.json, and shots.json once the voice is there"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    (0, 3.2, 'This man owned ten percent of Apple.'),
    (1, 3.4, 'Twelve days later, he sold it for eight hundred dollars.'),
    (2, 4.0, 'Why? Because Steve Jobs had just borrowed fifteen thousand dollars.'),
    (3, 5.2, 'If Apple failed, the debt could land on Ron Wayne. He had a house, a car and savings to lose.'),
    (4, 2.8, 'So he took his name off the contract.'),
    (5, 3.8, 'Today, that share could be worth hundreds of billions.'),
    (6, 4.0, 'He still had the paper they all signed. He sold that too, for five hundred dollars.'),
    (7, 3.2, 'Years later, it sold for one point six million.'),
    (8, 4.6, 'He says he does not regret selling his share of Apple. He regrets selling the paper.'),
]
POST = {1: 0.1, 4: 0.12, 7: 0.35}
beats, lines, t = [], [], 0.0
for i, (shot, dur, text) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur}); lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': POST.get(i, 0.05)}); t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'wayne', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.0) * 24) / 24, 4)
    for i, b in enumerate(beats): b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'wayne', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Sold 10% of Apple for $800.', 'lines': lines}, open(os.path.join(H, 'script31.json'), 'w'), indent=1)
print('reel', round(t, 2), 's')
