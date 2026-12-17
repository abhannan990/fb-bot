# Clean 2D cel look for people: flat region colours, crisp 2-tone shadow shapes, bold uniform outline, thin inner lines.
# usage: celchar.py flat.png normal.png out.png [bg_hex]
import sys, numpy as np, cv2
F = cv2.imread(sys.argv[1]); N = cv2.imread(sys.argv[2]); out = sys.argv[3]; bgc = sys.argv[4] if len(sys.argv) > 4 else 'e8dcc8'
H, W = F.shape[:2]; N = cv2.resize(N, (W, H)); s = W / 1920
key = (F[..., 1].astype(int) > 200) & (F[..., 0] < 60) & (F[..., 2] < 60); M = (~key).astype(np.uint8)
M = cv2.morphologyEx(M, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
# 1) flat colour regions: mean-shift style smoothing then per-region colour quantisation
sm = cv2.pyrMeanShiftFiltering(F, int(10 * s) + 4, 18)
lab = cv2.cvtColor(sm, cv2.COLOR_BGR2LAB).astype(np.float32)
Lc = lab[..., 0]
# shading: luminance vs local region brightness (large blur of the region's max), crisp threshold, cleaned
reg = cv2.dilate(Lc, np.ones((int(41 * s) | 1,) * 2, np.uint8))
reg = cv2.GaussianBlur(reg, (0, 0), 12 * s)
shadow = ((Lc < reg * 0.86) & (M > 0)).astype(np.uint8)
shadow = cv2.morphologyEx(shadow, cv2.MORPH_OPEN, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * s) | 1,) * 2))
shadow = cv2.morphologyEx(shadow, cv2.MORPH_CLOSE, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(9 * s) | 1,) * 2))
shadow = cv2.medianBlur(shadow * 255, int(11 * s) | 1) > 127
# base colour = light tone of each region (raise L to region level), shadow = cooler darker
base = lab.copy(); base[..., 0] = np.maximum(Lc, reg * 0.95)
col = cv2.cvtColor(base.clip(0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
hsv = cv2.cvtColor(col.astype(np.uint8), cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] = (hsv[..., 1] * 1.15).clip(0, 255); col = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
shade = col * np.array((0.80, 0.72, 0.70), np.float32)          # BGR: warm-purple shadow like painted cel
C = np.where(shadow[..., None], shade, col)
# 2) lines: bold silhouette + inner creases from normals + colour borders (thin)
sil = cv2.morphologyEx(M, cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (int(7 * s) | 1,) * 2)).astype(np.float32)
Nf = cv2.GaussianBlur(N, (0, 0), 1.2 * s).astype(np.float32); gx = cv2.Sobel(Nf, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Nf, cv2.CV_32F, 0, 1, ksize=3)
g = np.sqrt((gx ** 2 + gy ** 2).sum(2)) / 255.0; inner = (g > 1.0).astype(np.uint8)
cb = cv2.Canny(sm, 40, 110); inner = np.maximum(inner, (cb > 0).astype(np.uint8))
inner = inner * 255
inner = cv2.dilate(inner, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (max(2, int(3 * s)),) * 2)).astype(np.float32) / 255
inner *= cv2.erode(M, np.ones((5, 5), np.uint8))
e = np.maximum(sil, inner * 0.9); e = cv2.GaussianBlur(e, (0, 0), 0.8 * s)
ink = np.array((28, 22, 24), np.float32)
C = C * (1 - e[..., None]) + ink * e[..., None]
bg = np.array([int(bgc[4:6], 16), int(bgc[2:4], 16), int(bgc[0:2], 16)], np.float32)
A = np.maximum(cv2.GaussianBlur(M.astype(np.float32), (0, 0), 0.7), sil)
o = bg * (1 - A[..., None]) + C * A[..., None]
cv2.imwrite(out, o.clip(0, 255).astype(np.uint8))
