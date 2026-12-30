"""voice timeline -> timeline.json (scene cuts) + words.json. Without a voice yet: estimate from the script."""
import json, os, sys
N = sys.argv[1]
H = os.path.dirname(os.path.abspath(__file__)); R = f'{H}/../..'; p = f'{R}/previews/witness/{N}/v31/timeline.json'; q = lambda v: round(round(v * 24) / 24, 4)
v = f'{H}/{N}/voice.json'
if os.path.exists(v): W = json.load(open(v))
elif os.path.exists(p): W = [[[w['s'], w['e'], w['w']] for w in l['words']] for l in json.load(open(p))['lines']]
else:
    W, t = [], .1
    for l in json.load(open(f'{R}/witness/{N}/script31.json'))['lines']:
        r = []
        for x in l['text'].split(): d = .13 + .045 * len(x); r.append([round(t, 3), round(t + d, 3), x]); t += d + (.22 if x[-1] in '.,!?' else .03)
        W.append(r); t += .15
S = [0.] + [q(w[0][0] - .08) for w in W[1:]]; end = q(W[-1][-1][1] + .9)
json.dump([[a, b] for a, b in zip(S, S[1:] + [end])], open(f'{H}/{N}/timeline.json', 'w')); json.dump(W, open(f'{H}/{N}/words.json', 'w')); print('end', end, 'frames', round(end * 24), [round(b - a, 2) for a, b in zip(S, S[1:] + [end])])
