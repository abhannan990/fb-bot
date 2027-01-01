"""Whole film, tight voice: cuts every silence of full_voice.wav to KEEP seconds (KC between chapters). Writes WORK/voice.wav, map.json (old second -> new), plan.json (new shot times + words)"""
import sys, json, numpy as np, soundfile as sf, os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import film2
W = sys.argv[1]; v, sr = sf.read('/tmp/spy/full_voice.wav'); v = v if v.ndim == 1 else v.mean(1); TL, LN, _, END = film2.build(True); h = sr // 100; KEEP, KC = .27, .42
ch = [min(s for c, i, s, e, x, w in LN if c == k) for k in sorted({l[0] for l in LN})]                     # first word of each chapter
r = np.sqrt((v[:len(v) // h * h].reshape(-1, h) ** 2).mean(1)); loud = np.convolve(r, np.ones(40) / 40, 'same'); q = r < np.maximum(.0022, np.abs(v).max() * .009); cuts = []; i = 0
while i < len(q):
    if q[i]:
        j = i
        while j < len(q) and q[j]: j += 1
        if (j - i) / 100 > KEEP + .04 and i > 60 and j < len(q) - 5: cuts.append((i / 100, j / 100))
        i = j
    else: i += 1
out, mp, p, t = [], [], 0., 0.; last = LN[-1][3] + .25
for a, b in cuts + [(last, None)]:
    if b is None: e = last
    else: k = KC if any(a - .2 < c < b + .3 for c in ch) else KEEP; e = a + k * .45
    s = v[int(p * sr):int(e * sr)].copy(); n = 240; s[:n] *= np.linspace(0, 1, n); s[-n:] *= np.linspace(1, 0, n); out.append(s); mp.append((p, e, t)); t += e - p
    if b: p = b - k * .55
y = np.concatenate(out); HOLD = 3.0; END2 = t - .25 + HOLD
def M(x):
    for a, b, o in mp:
        if x < a: return o
        if x <= b: return o + x - a
    return mp[-1][2] + x - mp[-1][0]
sf.write(f'{W}/voice.wav', np.concatenate([y, np.zeros(int(4 * sr))]).astype(np.float32), sr); L1 = json.load(open('/tmp/spy/master.json'))['lines']
src = open(film2.H + '/shots.py').read(); exec(next(l for l in src.split('\n') if l.startswith('T = [')))
S = [(s, round(M(t_), 3)) for t_, s in T[:-1]] + [(s, round(M(t_), 3)) for t_, s in TL]; wd = [(l['id'], M(l['start']), M(l['end']), [(film2.nw(w['w']), round(M(w['s']), 2)) for w in l['words']]) for l in L1] + [(f'{c}.{i}', M(s), M(e), [(w, round(M(u), 2)) for w, u in ws]) for c, i, s, e, x, ws in LN]
json.dump(mp, open(f'{W}/map.json', 'w')); json.dump(dict(shots=S, end=END2, words=wd), open(f'{W}/plan.json', 'w'))
r2 = np.sqrt((y[:len(y) // h * h].reshape(-1, h) ** 2).mean(1)) < .0022; m = c = 0; big = []
for i, k in enumerate(r2):
    if k: c += 1
    else:
        if c > 32: big.append((round(i / 100, 1), c / 100))
        c = 0
print('old', round(END, 1), 'new', round(END2, 1), 'cuts', len(cuts), 'longest', big)
for (s, a), (_, b) in zip(S, S[1:] + [('', END2)]): print(f'{s}:{a:.2f}+{b - a:.2f}', end='  ')
print()
for l in wd: print(l[0], f'{l[1]:.2f}', ' '.join(f'{w}@{u}' for w, u in l[3]))
