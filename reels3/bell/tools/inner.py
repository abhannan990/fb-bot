# add thin inner crease lines (from the normal pass) on top of a hull-outlined flat render
import sys, numpy as np, cv2
F = cv2.imread(sys.argv[1]); N = cv2.imread(sys.argv[2]); out = sys.argv[3]; thr = float(sys.argv[4]) if len(sys.argv) > 4 else 1.25
H, W = F.shape[:2]; N = cv2.resize(N, (W, H)); s = W / 1920
Nf = cv2.GaussianBlur(N, (0, 0), 1.0 * s).astype(np.float32); gx = cv2.Sobel(Nf, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Nf, cv2.CV_32F, 0, 1, ksize=3)
g = np.sqrt((gx ** 2 + gy ** 2).sum(2)) / 255.0
e = np.clip((g - thr) / 0.6, 0, 1); e = cv2.GaussianBlur(e, (0, 0), 0.6 * s) * 0.85
o = F.astype(np.float32) * (1 - e[..., None]) + np.array((28, 20, 24), np.float32) * e[..., None]
cv2.imwrite(out, o.clip(0, 255).astype(np.uint8))
