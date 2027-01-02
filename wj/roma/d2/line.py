"""Voices -> one tight track. python line.py WORK : voice.wav, plan.json (words with film seconds, end), mouth.json (loudness per film frame), who.json"""
import sys, os, json, subprocess, numpy as np, soundfile as sf; H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(os.path.dirname(H))); sys.path.insert(0, os.path.dirname(H)); from story import S; from scipy.signal import butter, sosfilt
W = sys.argv[1]; os.makedirs(W, exist_ok=True); SR = 48000; VO = os.environ.get('VO', '/tmp/vo')
def load(p): return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True, check=True).stdout, np.float32)
nw = lambda w: ''.join(c for c in w.lower() if c.isalnum())
def rmsn(a, t=.085): q = a[np.abs(a) > .02]; return a * t / np.sqrt((q ** 2).mean())
# characters: (take, start, end)
CH = {'rm01.2': ('L_3', 0, 1.02), 'rm01.5': ('L_3', 1.60, 3.72), 'rm02.5': ('L_3', 4.2, 7.4), 'rm03.3': ('S_21', 0, 3.72), 'rm04.1': ('L_3', 7.84, 11.5), 'rm05.3': ('E_11', 0, 6.4), 'rm05.6': ('E_11', 8.78, 12.45), 'rm06.2': ('S_21', 4.0, 5.75), 'rm06.5': ('L_3', 12.04, 13.5), 'rm06.7': ('G_3', 0, 1.05), 'rm06.8': ('L_3', 13.88, 15.85), 'rm06.9': ('G_3', 1.5, 2.85)}
GAIN = {'E': 1.05, 'G': 1.1, 'S': 1.0, 'L': 1.0}
# extra room before a line (pictures act, music and sounds carry it): seconds of silence
BEAT = json.load(open(H + '/beats.json')); GAP, GC, KEEP = .24, .40, .26
out, words, who = [], [], []; t = .30; out.append(np.zeros(int(t * SR), np.float32))
def silent(a):       # inner silences longer than KEEP -> KEEP
    h = SR // 100; n = len(a) // h; r = np.sqrt((a[:n * h].reshape(n, h) ** 2).mean(1)); q = r < np.maximum(.0025, np.abs(a).max() * .012); c = []; i = 0
    while i < n:
        if q[i]:
            j = i
            while j < n and q[j]: j += 1
            if i == 0: c.append((0, max(0, (j - 2)) / 100))
            elif j >= n: c.append(((i + 5) / 100, len(a) / SR))
            elif (j - i) / 100 > KEEP: c.append((i / 100 + KEEP * .45, j / 100 - KEEP * .55))
            i = j
        else: i += 1
    return [x for x in c if x[1] > x[0]]
for c in S:
    d = f'{R}/previews/witness/{c}/v31'; real = os.path.exists(d + '/timeline.json'); k = 0
    if real: A = load(d + '/voice.flac'); TL = json.load(open(d + '/timeline.json'))['lines']
    for i, x in enumerate(S[c]):
        key = f'{c}.{i}'; sp = x[0] if x[1] == ':' else 'N'
        if sp != 'N':
            f, a, b = CH[key]; y = load(f'{VO}/{f}.flac')[int(a * SR):int(b * SR)]; y = rmsn(y) * GAIN[sp]; ws = [(nw(w['w']), w['s'] - a) for w in json.load(open(f'{VO}/{f}.json'))['words'] if a - .05 <= w['s'] < b]
        else:
            if real:
                l = TL[k]; e1 = TL[k + 1]['start'] - .06 if k + 1 < len(TL) else len(A) / SR; s = max(0, l['start'] - .10); e = min(e1, l['end'] + .42); y = A[int(s * SR):int(e * SR)]; ws = [(nw(w['w']), max(0, w['s'] - s)) for w in l['words']]
            else: q = x.split(); y = np.random.default_rng(1).normal(0, .05, int(len(q) * .33 * SR)).astype(np.float32); ws = [(nw(w), j * .33) for j, w in enumerate(q)]
            y = rmsn(y); k += 1
        cut = silent(y) if real or sp != 'N' else []; keep = []; p = 0
        for a, b in cut: keep.append((p, a)); p = b
        keep.append((p, len(y) / SR)); z = []; mp = []; o = 0
        for a, b in keep:
            g = y[int(a * SR):int(b * SR)].copy()
            if len(g) < 200: continue
            n = min(240, len(g) // 2); g[:n] *= np.linspace(0, 1, n); g[-n:] *= np.linspace(1, 0, n); z.append(g); mp.append((a, b, o)); o += b - a
        def M(u):
            for a, b, q in mp:
                if u < a: return q
                if u <= b: return q + u - a
            return o
        g = BEAT.get(key, GC if i == 0 and c != 'rm01' else 0 if c == 'rm01' and i == 0 else GAP)
        out.append(np.zeros(int(g * SR), np.float32)); t += g; z = np.concatenate(z); out.append(z); words.append([key, round(t, 3), round(t + len(z) / SR, 3), [(w, round(t + M(u), 2)) for w, u in ws]]); who.append([sp, round(t, 3), round(t + len(z) / SR, 3)]); t += len(z) / SR
    print(c, 'real' if real else 'STAND-IN', round(t, 1))
END = round(t + BEAT['end'], 2); v = np.concatenate(out + [np.zeros(int((BEAT['end'] + 1) * SR), np.float32)]); sf.write(f'{W}/voice.wav', v, SR)
n = int(END * 30) + 2; h = SR // 30; e = np.array([np.sqrt((v[i * h:(i + 1) * h] ** 2).mean()) if (i + 1) * h <= len(v) else 0 for i in range(n)]); e = np.clip(e / .11, 0, 1) ** .8; e[e < .12] = 0
json.dump(dict(words=words, end=END, who=who), open(f'{W}/plan.json', 'w')); json.dump([round(float(x), 2) for x in e], open(f'{W}/mouth.json', 'w')); print('END', END)
for l in words: print(l[0], l[1], ' '.join(f'{w}@{u}' for w, u in l[3]))
