# flat cel frame + normal pass -> ink-line drawing (bold outlines, thinner inner lines), muted grade
import sys, numpy as np, cv2
L = cv2.imread(sys.argv[1]); N = cv2.imread(sys.argv[2]); out = sys.argv[3]
H, W = L.shape[:2]; N = cv2.resize(N, (W, H)); s = W / 1920
Nf = cv2.GaussianBlur(N, (0, 0), 1.0 * s).astype(np.float32)
gx = cv2.Sobel(Nf, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Nf, cv2.CV_32F, 0, 1, ksize=3)
g = np.sqrt((gx ** 2 + gy ** 2).sum(2)) / 255.0
soft = np.clip((g - 0.5) / 0.9, 0, 1)
strong = (g > 2.2).astype(np.uint8)
k = max(2, int(round(4 * s))); strong = cv2.dilate(strong, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (k, k))).astype(np.float32)
Lb = cv2.GaussianBlur(L, (0, 0), 0.8).astype(np.float32)
cx = cv2.Sobel(Lb, cv2.CV_32F, 1, 0, ksize=3); cy = cv2.Sobel(Lb, cv2.CV_32F, 0, 1, ksize=3)
c = np.sqrt((cx ** 2 + cy ** 2).sum(2)) / 255.0
e2 = np.clip((c - 1.2) / 1.2, 0, 1) * 0.75
soft = cv2.dilate(soft, np.ones((2, 2), np.uint8))
e = np.maximum(np.maximum(soft, strong), e2)
e = cv2.GaussianBlur(e, (0, 0), 0.8 * s)
hsv = cv2.cvtColor(L, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.08; hsv[..., 2] = hsv[..., 2] * 1.04; G = cv2.cvtColor(hsv.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
ink = np.array((32, 26, 28), np.float32)
o = G * (1 - e[..., None]) + ink * e[..., None]
cv2.imwrite(out, o.clip(0, 255).astype(np.uint8))
