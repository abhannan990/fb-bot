"""Closes the holes in a voice 31 take so he never stops inside a sentence (abdul, 24 Dec: "it stops between the sentence, that broke the flow").
python3 witness/flow31.py <story> [--dry]   previews/witness/<story>/v31/{voice.flac,timeline.json} -> same files (first original kept as raw.flac / raw.json)
Inside a sentence a gap is cut to 0.08 s, after a comma 0.14 s, between sentences 0.30 s, between sentences with a script "post" of 0.3+ 0.45 s."""
import json, os, re, subprocess, sys
import numpy as np
H = os.path.dirname(os.path.abspath(__file__)); S = sys.argv[1]; D = os.path.join(H, '..', 'previews', 'witness', S, 'v31'); DRY = '--dry' in sys.argv; SR = 48000
raw, rj = os.path.join(D, 'raw.flac'), os.path.join(D, 'raw.json')
src, sj = (raw, rj) if os.path.exists(raw) else (os.path.join(D, 'voice.flac'), os.path.join(D, 'timeline.json'))
tl = json.load(open(sj)); a = np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', src, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True).stdout, np.float32).copy()
post = {l['id']: l.get('post', 0) for l in json.load(open(os.path.join(H, S, 'script31.json')))['lines']}
h = SR // 100; n = len(a) // h; db = 20 * np.log10(np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)) + 1e-6); quiet = db < np.percentile(db, 90) - 24
W = []   # (start, end, token, last word of its line, line id)
for l in tl['lines']:
    ks = [k for k in l['words'][0]] if isinstance(l['words'][0], dict) else None; toks = l['text'].split(); ws = [tuple(w.values()) if ks else tuple(w) for w in l['words']]
    ws = [(min(x for x in w if not isinstance(x, str)), max(x for x in w if not isinstance(x, str)), next(x for x in w if isinstance(x, str))) for w in ws]
    for i, w in enumerate(ws): W.append((w[0], w[1], toks[i] if len(toks) == len(ws) else w[2], i == len(ws) - 1, l['id']))
cuts, i = [], 0
while i < n:
    if not quiet[i]: i += 1; continue
    j = i
    while j < n and quiet[j]: j += 1
    s, e = i / 100, j / 100; i = j
    if e - s < 0.1 or s < W[0][0] or e > W[-1][1]: continue
    m = (s + e) / 2; p = max((w for w in W if (w[0] + w[1]) / 2 < m), key=lambda w: w[0], default=None)
    if not p: continue
    if (p[0] >= s or p[1] > e - 0.03) and W.index(p): p = W[W.index(p) - 1]   # the hole sits before this word, not after it
    t = p[2]; cap = 0.08
    if re.search(r'[.!?]$', t): cap = 0.45 if p[3] and post.get(p[4], 0) >= 0.3 else 0.30
    elif re.search(r'[,:;]$', t): cap = 0.14
    if e - s > cap + 0.05: cuts.append((s + cap / 2, e - cap / 2)); print(f'{s:6.2f} gap {e - s:.2f} -> {cap:.2f}  after "{t}"')
print(S, 'removed', round(sum(b - a for a, b in cuts), 2), 's')
if DRY: sys.exit()
f = int(0.006 * SR); parts = []; pos = 0
for s, e in cuts + [(len(a) / SR, None)]:
    seg = a[pos:int(s * SR)].copy()
    if pos: seg[:f] *= np.linspace(0, 1, f)
    if e: seg[-f:] *= np.linspace(1, 0, f); pos = int(e * SR)
    parts.append(seg)
out = np.concatenate(parts); mp = lambda t: round(t - sum(max(0, min(t, e) - s) for s, e in cuts), 3)
if not os.path.exists(raw): os.rename(os.path.join(D, 'voice.flac'), raw); os.rename(os.path.join(D, 'timeline.json'), rj)
for l in tl['lines']:
    l['start'], l['end'] = mp(l['start']), mp(l['end'])
    l['words'] = [{k: (mp(v) if isinstance(v, (int, float)) else v) for k, v in w.items()} if isinstance(w, dict) else [mp(v) if isinstance(v, (int, float)) else v for v in w] for w in l['words']]
tl['duration'] = round(len(out) / SR, 3)
json.dump(tl, open(os.path.join(D, 'timeline.json'), 'w'), indent=1)
for x in ('voice.flac', 'voice.mp3'): subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', os.path.join(D, x)], input=out.astype(np.float32).tobytes(), check=True)
