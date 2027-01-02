"""python prep.py DIR : S_fg.png = what stands in front of the people, from the distance picture"""
import sys, cv2, numpy as np; D = sys.argv[1]
FG = dict(BK1=[(3.2, (0, .6, 1, 1))], BK2=[(2.6, (0, .55, 1, 1))], DIN=[(5.35, (.31, .46, .69, .715)), (4.1, (.28, .55, .72, 1))], BKN=[(7.6, (.68, 0, 1, 1))], ROM=[(3.45, (0, .55, 1, 1))])
for s, L in FG.items():
    import os
    if not os.path.exists(f'{D}/{s}_z.png'): continue
    im = cv2.imread(f'{D}/{s}_0000.jpg'); z = cv2.imread(f'{D}/{s}_z.png', -1).astype(np.float32) / 500; z[z == 0] = 1e3; z = cv2.medianBlur(z, 5); m = np.zeros_like(z); h, w = z.shape
    for zm, r in L: k = np.zeros_like(z); k[int(r[1] * h):int(r[3] * h), int(r[0] * w):int(r[2] * w)] = 1; m = np.maximum(m, (z < zm) * k)
    big = cv2.resize(im, (1920, 1080), interpolation=cv2.INTER_LANCZOS4); m = cv2.resize(m.astype(np.float32), (1920, 1080), interpolation=cv2.INTER_LINEAR); m = np.clip((cv2.GaussianBlur(m, (0, 0), 1.2) - .5) * 2.2 + .5, 0, 1); cv2.imwrite(f'{D}/{s}_fg.png', np.dstack([big, m * 255]).astype(np.uint8)); print(s, round(float(m.mean()), 3))
