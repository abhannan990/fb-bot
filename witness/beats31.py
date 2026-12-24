"""One beat per script line: witness/<story>/script31.json + previews/witness/<story>/v31/timeline.json -> witness/<story>/shots.json, and shots.json + timeline.json in the 2D engine.
Before the voice is there it guesses the times from the word count, so scenes can be built. python3 witness/beats31.py <story> [engine] [tail seconds]"""
import json, os, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); st = sys.argv[1]; eng = sys.argv[2] if len(sys.argv) > 2 else None; tail = float(sys.argv[3]) if len(sys.argv) > 3 else 1.6
S = json.load(open(f'{R}/witness/{st}/script31.json')); p = f'{R}/previews/witness/{st}/v31/timeline.json'
if os.path.exists(p): tl = json.load(open(p))
else:
    t, L = 0.1, []
    for l in S['lines']:
        w = l['text'].split(); d = len(w) / 3.2; L.append({'id': l['id'], 'text': l['text'], 'start': t, 'end': t + d, 'words': [{'w': x, 's': round(t + i / 3.2, 3), 'e': round(t + (i + 1) / 3.2, 3)} for i, x in enumerate(w)]}); t += d + 0.2
    tl = {'lines': L}
q = lambda x: round(round(x * 24) / 24, 4); L = tl['lines']
s = [0.0] + [q(l['start'] - 0.05) for l in L[1:]]; end = q(L[-1]['end'] + tail)
beats = [{'shot': i, 'start': a, 'dur': round((s[i + 1] if i + 1 < len(s) else end) - a, 4)} for i, a in enumerate(s)]
o = {'story': st, 'res': [720, 1280], 'fps': 24, 'beats': beats}; json.dump(o, open(f'{R}/witness/{st}/shots.json', 'w'), indent=1)
if eng: json.dump(o, open(f'{R}/reels3/{eng}/src/shots.json', 'w'), indent=1); json.dump(tl, open(f'{R}/reels3/{eng}/src/timeline.json', 'w'), indent=1)
print(st, 'reel', end, 's', len(beats), 'beats', '' if os.path.exists(p) else '(guessed times)')
