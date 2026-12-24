"""Grant war film: cuts the president out of the Brady portrait (so smoke can drift behind him) and prepares the full-screen photos. python3 witness/grant/film_photos.py"""
import cv2, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__)); P = H + '/photos/'; A = H + '/../../reels3/warfilm/assets/'
def tone(g):   # silver print: cool shadows, faint warm lights
    lo, hi = np.percentile(g, [0.5, 99.5]); v = np.clip((g.astype(np.float32) - lo) / (hi - lo), 0, 1); return np.stack([np.interp(v, [0, .5, 1], c) for c in ([14, 118, 222], [11, 122, 234], [10, 124, 242])], -1).astype(np.uint8)
im = cv2.imread(P + 'brady.jpg'); h, w = im.shape[:2]; m = np.full((h, w), cv2.GC_PR_BGD, np.uint8); m[:, :] = cv2.GC_PR_FGD
m[:110] = cv2.GC_BGD; m[:560, :330] = cv2.GC_BGD; m[:560, 1010:] = cv2.GC_BGD; m[230:740, 480:820] = cv2.GC_FGD; m[1100:, 200:1080] = cv2.GC_FGD
cv2.grabCut(im, m, None, np.zeros((1, 65)), np.zeros((1, 65)), 7, cv2.GC_INIT_WITH_MASK); a = np.where((m == 1) | (m == 3), 255, 0).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(a); a = np.where(lb == 1 + np.argmax(st[1:, 4]), 255, 0).astype(np.uint8); n, lb, st, _ = cv2.connectedComponentsWithStats(255 - a); a = np.where(lb == 1 + np.argmax(st[1:, 4]), 0, 255).astype(np.uint8)   # no holes
a = cv2.GaussianBlur(cv2.erode(a, np.ones((3, 3), np.uint8), iterations=2), (0, 0), 1.6)
cv2.imwrite(A + 'grant_cut.png', np.dstack([tone(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)), a]))
for n, f, (x0, y0, x1, y1) in [('steps', 'family_doc', (62, 52, 1212, 958)), ('last', 'last', (112, 32, 1096, 772)), ('desk', 'library', (292, 172, 1108, 1258)), ('wife', 'porch', (122, 142, 1118, 838)), ('writing', 'writing', (30, 38, 992, 1100)), ('map', 'map', (120, 60, 1160, 780))]:
    i = cv2.imread(P + f + '.jpg', 0)
    if i is not None: cv2.imwrite(A + n + '.jpg', tone(i if x1 == 1 else i[y0:y1, x0:x1]), [1, 93]); print(n, i.shape)
b = cv2.imread(P + 'book.jpg'); h, w = b.shape[:2]; b = b[int(h * .01):int(h * .985), int(w * .02):int(w * .985)].astype(np.float32); b = np.clip((b - 8) * 1.45, 0, 255).astype(np.uint8); cv2.imwrite(A + 'book.jpg', b, [1, 94])   # the real cover keeps its gold
