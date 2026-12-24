"""Rich or Broke reel 16 (23 Dec 2026), first reel in the MIXED look (dark documentary backbone + one comic-panel turn + one 3D-actor scene), voice 22.
Frank W. Woolworth worked 3 months for free to get a shop job (Augsbury & Moore, Watertown, 1873), was rated "too green", ran the five-cent table,
opened his own five-cent store in 1879 which soon failed, reopened in Lancaster (sold $128 on day one), and in 1913 paid $13.5 million in cash
for the Woolworth Building, the tallest in the world. Facts: Woolworths Museum 'Augsbury & Moore' (unpaid 3-month apprenticeship, $3.50 a week from
month 4, "too green", five-cent table); Encyclopedia.com (Utica 1879 'soon failed'; $13.5 million, tallest skyscraper 1913); Library of Congress
Inside Adams 2022 (Lancaster, $128 first day, 1901 Tribune interview); American Heritage 'Woolworth's Cathedral' (paid in cash, $13,500,000, 792 ft).
python3 witness/wool/make.py  -> shots.json + script22.json (voice 22: push script22.json only)"""
import json, os
H = os.path.dirname(os.path.abspath(__file__))
N = 'narrator'
BEATS = [
    # (shot, dur, text, tone) all serious (abdul 24 Dec: happy/excited sound too casual); feeling comes from pauses + music
    (0, 4.0, 'In eighteen seventy three, Frank Woolworth worked three months for free, just to get a job in a shop.', 'serious'),
    (1, 2.8, 'His boss said he was too green to sell.', 'serious'),
    (2, 3.6, 'Then the shop tried a table where everything cost five cents. It was a hit.', 'serious'),
    (3, 3.4, 'So he opened his own five cent store. Within months, it failed.', 'serious'),
    (4, 3.8, 'He tried again in Lancaster. On the first day, he sold a hundred and twenty eight dollars.', 'serious'),
    (5, 3.0, 'Thirty four years later, he built the tallest building in the world.', 'serious'),
    (6, 3.6, 'And he paid for all of it, thirteen and a half million dollars, in cash.', 'serious'),
]
beats, lines, t = [], [], 0.0
for i, (shot, dur, text, tone) in enumerate(BEATS):
    beats.append({'shot': shot, 'start': round(t, 3), 'dur': dur})
    lines.append({'id': f'l{i + 1}', 'who': N, 'text': text, 'style': tone, 'at': round(t + (0.1 if i == 0 else 0), 3), 'post': {3: 0.75, 5: 0.5}.get(i, 0.05)})
    t += dur
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'wool', 'v31', 'timeline.json')
if os.path.exists(TL):   # real voice timing -> every beat starts where its line starts (frame grid), 2.4 s end hold
    tl = {l['id']: l for l in json.load(open(TL))['lines']}
    starts = [0.0] + [round(round((tl[f'l{i + 1}']['start'] - 0.05) * 24) / 24, 4) for i in range(1, len(BEATS))]
    end = round(round((tl[f'l{len(BEATS)}']['end'] + 2.4) * 24) / 24, 4)
    for i, b in enumerate(beats):
        b['start'] = starts[i]; b['dur'] = round((starts[i + 1] if i + 1 < len(beats) else end) - starts[i], 4)
    t = end
json.dump({'story': 'wool', 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
json.dump({'title': 'He Worked for Free. Then He Paid Cash for a Skyscraper.', 'speed': 1.08, 'lines': lines},
          open(os.path.join(H, 'script22.json'), 'w'), indent=1)
print('reel', round(t, 2), 's', len(beats), 'beats')
