"""Time line of the long film: voices -> plan2.json (length of every shot, camera jumps) + TL (absolute times). python3 film2.py prints it"""
import json, os
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(os.path.dirname(H)); FPS = 30; O = 36.3
MAP = {  # chapter: per story line, the shots and the share of the line each one gets ('word' = starts on that word)
 'spy02': ['B1', 'B2', ('B3', 'one', 'B4', 'selling', 'B5'), 'B6', 'B7', 'B8'],
 'spy03': ['C1', 'C2', ('C3', 'You+1', 'C4'), 'C5', 'C6'],
 'spy04': ['D1', 'D2', ('D3', 'drives', 'D4'), ('D5', 'He+1', 'D8'), 'D6', 'D7', 'D9'],
 'spy05': ['E1', ('E2', 'every+1', 'E3', 'nothing', 'E4'), 'E5', ('E6', 'there', 'E7'), 'E8', 'E9', 'E10', ('E11', 'he+1', 'E12')],
 'spy06': ['F1', 'F2', 'F3', ('F4', 'the+1', 'F5'), 'F6'],
 'spy07': ['G1', 'G2', 'G3', 'G4', 'G5', ('G6', 'then', 'G7'), 'G8', 'G9', ('G11', 'you+1', 'G10'), ('G12',), 'G13', 'G14', 'G15', ('G16', 'your', 'G17'), ('G18', 'two', 'G19'), ('G21', 'then', 'G20')],
 'spy08': ['H1', 'H2', 'H3', 'H4', 'H5', 'H6', 'H7', 'H8']}
import re, sys
import numpy as np
SR = 48000; MOM = [(0, 1.24), (2.28, 3.32), (4.14, 5.14), (6.02, 11.24), (12.3, 20.34)]   # seconds of the mother's five lines in mom.flac
nw = lambda s: re.sub(r'[^a-z0-9]', '', s.lower())
def build(voice=True):
    sys.path.insert(0, H); import story, soundfile as sf
    t, TL, LINES, parts = O + .12, [], [], []; mom, r = (sf.read(f'{H}/mom.flac') if voice else (None, 24000)); mi = 0
    if voice and r != SR: from scipy.signal import resample_poly; mom = resample_poly(mom, SR // r, 1)
    for c, L in story.S.items():
        d = f'{R}/previews/witness/{c}/v31'; tl = json.load(open(f'{d}/timeline.json'))['lines']; a = sf.read(f'{d}/voice.flac')[0] if voice else None; sr = sf.info(f'{d}/voice.flac').samplerate if voice else 1; ni = 0
        if voice and sr != SR: from scipy.signal import resample_poly; a = resample_poly(a, SR // sr, 1)
        for i, x in enumerate(L):
            if x[:2] == 'M:':
                s, e = MOM[mi]; mi += 1; seg = mom; W = [dict(w=w, s=s + (e - s) * k / len(x.split()), e=s + (e - s) * (k + 1) / len(x.split())) for k, w in enumerate(x[2:].split())]
                if 'footprints' in x: W = [dict(q, s=6.02 + .24 * k if k < 9 else 9.04 + .31 * (k - 9)) for k, q in enumerate(W)]
                if 'Seventeen' in x: W = [dict(q, s=12.3 + .33 * k if k < 11 else 16.76 + .28 * (k - 11)) for k, q in enumerate(W)]
            else: l = tl[ni]; ni += 1; s, e, W, seg = l['start'], l['end'], l['words'], a
            prev = i and L[i - 1]; g = .0 if i == 0 else .55 if (x[:2] == 'M:') != (prev[:2] == 'M:') else .5
            if c == 'spy07' and i == 1: g = .9
            g = {('spy07', 2): 1.0, ('spy07', 8): .6, ('spy07', 9): .8, ('spy05', 4): .85, ('spy05', 7): .75, ('spy08', 7): .9, ('spy02', 4): .8, ('spy07', 14): .8}.get((c, i), g)
            t += g; WW = [(nw(q['w']), t + q['s'] - s) for q in W]; st, en = t, t + e - s
            if voice: p0, p1 = int((s - .05) * SR), int((e + .14) * SR); q = seg[max(0, p0):p1].astype(np.float32).copy(); n = 480; q[:n] *= np.linspace(0, 1, n); q[-n * 4:] *= np.linspace(1, 0, n * 4); parts.append((st - .05, q * (1.0 if x[:2] != 'M:' else 1.0), x[:2] == 'M:'))
            M = MAP[c][i]; M = (M,) if isinstance(M, str) else M; cur = st - (.12 if i or c == 'spy02' else .45); TL.append((cur if TL else O, M[0])); rest = list(M[1:])
            while rest:
                k = rest.pop(0); nm_ = rest.pop(0); key_, no = (k.split('+') + ['0'])[:2]; hit = [u for v, u in WW if v == key_.lower()]
                if len(hit) <= int(no): raise SystemExit(f'{c} line {i}: word {k} not in {[v for v, _ in WW]}')
                TL.append((hit[int(no)] - .1, nm_))
            LINES.append((c, i, st, en, x, WW)); t = en
        t += 1.0
    END = LINES[-1][3] + 3.2; return TL, LINES, parts, END
def plan(TL, LINES, END):
    F = [round(a * FPS) for a, _ in TL] + [round(END * FPS)]; ws = sorted(u for l in LINES for _, u in l[5]); P, C = {}, {}
    for (a, s), f0, f1 in zip(TL, F, F[1:]):
        n = f1 - f0; P[s] = n + 2; d = n / FPS; cu = [] if d < 2.7 else [.5] if d < 5.2 else [.36, .70] if d < 8 else [.26, .5, .76]
        if s in ('B6', 'F2', 'D4', 'D6', 'E2', 'H3', 'E4', 'D8'): cu = []
        if s == 'C6': cu = [.52]
        C[s] = [round(min((u - .07 for u in ws if abs(u - .07 - (f0 / FPS + q * d)) < .5), key=lambda u: abs(u - (f0 / FPS + q * d)), default=f0 / FPS + q * d) * FPS) - f0 for q in cu]
    return dict(P, cuts={k: v for k, v in C.items() if v}), F
if __name__ == '__main__':
    TL, LN, parts, END = build('v' in sys.argv); P, F = plan(TL, LN, END); json.dump(P, open(f'{H}/plan2.json', 'w'), indent=0)
    for (a, s), f0, f1 in zip(TL, F, F[1:]): print(f'{a:7.2f} {s:4} {(f1 - f0) / FPS:5.2f}s', P['cuts'].get(s, ''))
    print('END', round(END, 1), 'frames', F[-1] - F[0], 'shots', len(TL), 'pictures', len(TL) + sum(map(len, P['cuts'].values())))
