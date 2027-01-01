"""rooms -> full size pictures + things in front of the people (from the distance picture). python3 d2/prep.py SRC OUT"""
import sys, glob, os, cv2, numpy as np
SRC, OUT = sys.argv[1:3]; os.makedirs(OUT, exist_ok=True)
exec(open(os.path.dirname(os.path.abspath(__file__)) + '/fg.py').read())
for p in sorted(glob.glob(f'{SRC}/*_p*.jpg')):
    b = os.path.basename(p); s, f = b.split('_p'); f = f[:4]; fr = sorted(glob.glob(f'{SRC}/{s}_p*.jpg')); im = cv2.imread(p)
    if s in ('D4',) or (s in ('S6', 'S7') and p != fr[0]): continue
    big = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_LANCZOS4) if im.shape[1] != 1920 else im; n = s if s != 'G18' else ('G18a' if p == fr[0] else 'G18b'); cv2.imwrite(f'{OUT}/{n}.jpg', big, [1, 95])
    for T_, tag in ((FG, 'fg'), (FG2, 'fg2')):
        if s not in T_: continue
        z = cv2.imread(f'{SRC}/{s}_z{f}.png', -1).astype(np.float32) / 500; z[z == 0] = 1e3; z = cv2.medianBlur(z, 5); m = np.zeros_like(z); h, w = z.shape
        for zm, r in T_[s]:
            q = (z < zm).astype(np.float32); r = r or (0, 0, 1, 1); k = np.zeros_like(q); k[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)] = 1; m = np.maximum(m, q * k)
        m = cv2.resize(m, (1920, 1080), interpolation=cv2.INTER_LINEAR); m = cv2.GaussianBlur(m, (0, 0), 1.2); m = np.clip((m - .5) * 2.2 + .5, 0, 1); cv2.imwrite(f'{OUT}/{s}_{tag}.png', np.dstack([big, m * 255]).astype(np.uint8))
