"""python ctyfix.py DIR FROM: clears the soft ghost dome behind the golden palace roof in the CTY pictures"""
import cv2, sys, numpy as np, glob
D, F = sys.argv[1], int(sys.argv[2])
for p in sorted(glob.glob(D + '/CTY_*.jpg')):
    if int(p[-8:-4]) < F: continue
    i = cv2.imread(p).astype(np.float32); s = (i.max(2) - i.min(2)) / np.maximum(i.max(2), 1); g = (cv2.GaussianBlur(s, (0, 0), 1) > .42); g = cv2.morphologyEx(g.astype(np.uint8), cv2.MORPH_OPEN, np.ones((3, 25), np.uint8))
    g[330:] = 0; n, lab, st, _ = cv2.connectedComponentsWithStats(g); k = 1 + np.argmax(st[1:, 4]); m = lab == k; ys = np.where(m.any(1))[0]; ay = ys[0]; ax = int(np.median(np.where(m[ay + 3])[0])); W = 330; a, b = ax - W, ax + W
    out = i.copy(); L = i[:, a - 30:a].mean(1); R = i[:, b:b + 30].mean(1); L, R = [cv2.GaussianBlur(q[:, None], (1, 0), 0, sigmaY=9)[:, 0] if 0 else np.stack([np.convolve(np.pad(q[:, c], 15, 'edge'), np.ones(31) / 31, 'valid') for c in range(3)], 1) for q in (L, R)]
    sky = np.zeros_like(i[:, a:b]); t = np.linspace(0, 1, b - a)[None, :, None]; Le, Re = L.copy(), R.copy(); lim = ay + 60; Le[lim:] = Le[lim]; Re[lim:] = Re[lim]; sky = Le[:, None] * (1 - t) + Re[:, None] * t + np.random.default_rng(1).normal(0, 1.2, (i.shape[0], b - a, 1))
    M = np.zeros(i.shape[:2], np.float32)
    for x in range(a, b):
        c = np.where(m[:, x])[0]
        if len(c): M[max(0, ay - 60):c[0] - 1, x] = 1
    M = cv2.GaussianBlur(M, (0, 0), 1)[:, a:b, None]; M[:ay - 90] = 0; out[:, a:b] = i[:, a:b] * (1 - M) + sky * M; cv2.imwrite(p, np.clip(out, 0, 255).astype(np.uint8), [1, 95])
    if '-v' in sys.argv: print(p, ax, ay)
