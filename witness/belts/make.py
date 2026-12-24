"""Military Short, war-map kind no. 2 (25 Dec 2026): in 1658 a Swedish army walked across the frozen sea to Copenhagen. Facts: SOURCES.txt.
python3 witness/belts/make.py times shots.json from the voice timeline."""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); L = json.load(open(os.path.join(H, 'script31.json')))['lines']
TL = os.path.join(H, '..', '..', 'previews', 'witness', os.path.basename(H), 'v31', 'timeline.json'); q = lambda v: round(round(v * 24) / 24, 4)
if os.path.exists(TL): tl = {l['id']: l for l in json.load(open(TL))['lines']}; S = [0.0] + [q(tl[l['id']]['start'] - 0.05) for l in L[1:]]; end = q(tl[L[-1]['id']]['end'] + 1.4)
else:
    S, t = [], 0.0
    for l in L: S.append(q(t)); t += len(l['text'].split()) / 3.15 + 0.3
    end = q(t + 1.2)
beats = [{'shot': i, 'start': s, 'dur': round((S[i + 1] if i + 1 < len(S) else end) - s, 4)} for i, s in enumerate(S)]
json.dump({'story': os.path.basename(H), 'res': [720, 1280], 'fps': 24, 'beats': beats}, open(os.path.join(H, 'shots.json'), 'w'), indent=1); print('reel', end, 's')
