"""Rich or Broke reel 17 (24 Dec 2026), Charles Goodyear: voice 22; python3 witness/goodyear/make.py writes shots.json + script22.json.
Facts: Lemelson-MIT (jailed for debts, 1839 hot stove in Woburn, patent 3,633 in 1844, died 1860 owing $200,000, "Nor did Goodyear have anything to do with the
Goodyear Tire & Rubber Company", founded Akron 1898, named in his honor); American Heritage 'Charles Goodyear' (began experiments in debtors' prison, sold his children's
schoolbooks for five dollars, did not melt but charred, about $200,000 in debt at death); ConnecticutHistory.org (same debt, 1898); PBS They Made America (summer heat
turned rubber into sticky gum, patent battles)."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); N = 'narrator'
BEATS = [
    'This name is on millions of tires. But the man behind it died two hundred thousand dollars in debt.',
    'Charles Goodyear was obsessed with rubber. In summer heat, it turned into sticky gum.',
    'He was jailed for his debts. So he kept experimenting in his cell.',
    "He even sold his children's schoolbooks, for five dollars.",
    'Then in eighteen thirty nine, some rubber and sulfur landed on a hot stove. It did not melt.',
    'He had found the secret of modern rubber. But he spent years fighting people who copied it.',
    'The tire company came thirty eight years after he died. It only borrowed his name.',
]
lines = [{'id': f'l{i + 1}', 'who': N, 'text': x, 'at': 0.1 if i == 0 else 0, 'post': {3: 0.45, 5: 0.4}.get(i, 0.05)} for i, x in enumerate(BEATS)]
json.dump({'title': 'His Name Is on Millions of Tires. He Died $200,000 in Debt.', 'speed': 1.08, 'duration': 32, 'lines': lines}, open(os.path.join(H, 'script22.json'), 'w'), indent=1)
TL = os.path.join(H, '..', '..', 'previews', 'witness', 'goodyear', 'v31', 'timeline.json')
if os.path.exists(TL):
    tl = json.load(open(TL))['lines']; r = lambda t: round(round(t * 24) / 24, 4)
    st = [0.0] + [r(l['start'] - 0.05) for l in tl[1:]] + [r(tl[-1]['end'] + 2.1)]
    json.dump({'story': 'goodyear', 'fps': 24, 'beats': [{'shot': i, 'start': st[i], 'dur': round(st[i + 1] - st[i], 4)} for i in range(len(tl))]}, open(os.path.join(H, 'shots.json'), 'w'), indent=1)
    print('reel', st[-1], 's', st)
