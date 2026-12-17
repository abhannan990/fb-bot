# people-only flat + normal passes (green background) -> inked people with alpha -> over a painted background
# usage: hybrid.py flat.png normal.png bg.png out.png [scale] [dx] [dy]
import sys, numpy as np, cv2
F = cv2.imread(sys.argv[1]); N = cv2.imread(sys.argv[2]); BG = cv2.imread(sys.argv[3]); out = sys.argv[4]
sc = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0; dx = int(sys.argv[6]) if len(sys.argv) > 6 else 0; dy = int(sys.argv[7]) if len(sys.argv) > 7 else 0
H, W = F.shape[:2]; BG = cv2.resize(BG, (W, H), interpolation=cv2.INTER_CUBIC); N = cv2.resize(N, (W, H))
key = (F[..., 1].astype(int) > 200) & (F[..., 0] < 60) & (F[..., 2] < 60)
A = (~key).astype(np.float32); A = cv2.erode(A, np.ones((2, 2), np.uint8)); A = cv2.GaussianBlur(A, (0, 0), 0.8)
# ink from normals + silhouette from alpha
Nf = cv2.GaussianBlur(N, (0, 0), 1.0).astype(np.float32); gx = cv2.Sobel(Nf, cv2.CV_32F, 1, 0, ksize=3); gy = cv2.Sobel(Nf, cv2.CV_32F, 0, 1, ksize=3)
g = np.sqrt((gx ** 2 + gy ** 2).sum(2)) / 255.0; soft = np.clip((g - 0.5) / 0.9, 0, 1) * (A > 0.5)
sil = cv2.morphologyEx((A > 0.5).astype(np.uint8), cv2.MORPH_GRADIENT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5))).astype(np.float32)
Lb = cv2.GaussianBlur(F, (0, 0), 0.8).astype(np.float32); cx = cv2.Sobel(Lb, cv2.CV_32F, 1, 0, ksize=3); cy = cv2.Sobel(Lb, cv2.CV_32F, 0, 1, ksize=3)
e2 = np.clip((np.sqrt((cx ** 2 + cy ** 2).sum(2)) / 255.0 - 1.2) / 1.2, 0, 1) * 0.75 * (cv2.erode((A > 0.5).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0)
e = cv2.GaussianBlur(np.maximum(np.maximum(soft, sil), e2), (0, 0), 0.7)
# colour: saturate a little and pull towards the background's warm light
hsv = cv2.cvtColor(F, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.12; P = cv2.cvtColor(hsv.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32)
mean_bg = BG.reshape(-1, 3).mean(0); P = P * 0.9 + mean_bg * 0.1
P = P * (1 - e[..., None]) + np.array((30, 24, 26), np.float32) * e[..., None]
A2 = np.maximum(A, e * (A > 0.05))
# soft contact shadow under the feet
ys, xs = np.where(A > 0.5)
sh = np.zeros((H, W), np.float32)
if len(ys):
    for xx0 in range(xs.min(), xs.max(), 40):
        col = ys[(xs >= xx0) & (xs < xx0 + 40)]
        if len(col): cv2.ellipse(sh, (xx0 + 20, int(col.max())), (40, 10), 0, 0, 360, 1, -1)
sh = cv2.GaussianBlur(sh, (0, 0), 12) * 0.35
# transform people layer
M = np.float32([[sc, 0, dx + W * (1 - sc) / 2], [0, sc, dy + H * (1 - sc)]])
P = cv2.warpAffine(P, M, (W, H)); A2 = cv2.warpAffine(A2, M, (W, H)); sh = cv2.warpAffine(sh, M, (W, H))
o = BG.astype(np.float32) * (1 - sh[..., None]) ; o = o * (1 - A2[..., None]) + P * A2[..., None]
cv2.imwrite(out, o.clip(0, 255).astype(np.uint8))
