"""Woolworth, the climb: colours the public-domain 1913 tower photo like dusk and makes a mask of the tower's windows (they light up gold). python3 witness/wool/climb_photo.py"""
import cv2, numpy as np, os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'reels3'); im = cv2.imread(R + '/wool/assets/src_bldg.jpg', 0); H, W = im.shape
g = im.astype(np.float32) / 255; y = np.linspace(0, 1, H)[:, None]
stops = np.array([0, .25, .5, .75, 1.]); col = np.array([[34, 18, 14], [74, 48, 58], [96, 92, 150], [140, 170, 226], [205, 226, 248]], np.float32)   # BGR: navy shadows, rose mids, cream lights
out = np.stack([np.interp(g, stops, col[:, c]) for c in range(3)], -1)
sky = cv2.GaussianBlur(((g > .72) & (y < .62)).astype(np.float32), (0, 0), 1.2)
pts = (np.array([[272, 45], [300, 115], [316, 118], [326, 230], [328, 345], [388, 372], [396, 405], [396, 640], [208, 580], [208, 370], [226, 360], [226, 215], [236, 110], [254, 105]]) * H / 900).astype(np.int32)
tower = np.zeros((H, W), np.uint8); cv2.fillPoly(tower, [pts], 255)
inn, outr = cv2.erode(tower, np.ones((3, 3), np.uint8), iterations=11), cv2.dilate(tower, np.ones((3, 3), np.uint8), iterations=5)   # exact outline: grabcut in the band around the rough one
gm = np.where(inn > 0, cv2.GC_FGD, np.where(outr > 0, cv2.GC_PR_FGD, cv2.GC_BGD)).astype(np.uint8); gm[(outr > 0) & (im > 226) & (inn == 0)] = cv2.GC_PR_BGD
cv2.grabCut(cv2.cvtColor(im, cv2.COLOR_GRAY2BGR), gm, None, np.zeros((1, 65)), np.zeros((1, 65)), 6, cv2.GC_INIT_WITH_MASK); tower = np.where((gm == 1) | (gm == 3), 255, 0).astype(np.uint8)
f_ = im.astype(np.float32); sd = np.sqrt(np.maximum(cv2.blur(f_ * f_, (5, 5)) - cv2.blur(f_, (5, 5)) ** 2, 0)); smooth = ((sd < 5) & (im > 195)).astype(np.uint8)   # leftover sky wedges: bright + smooth + joined to the open sky
n_, lb = cv2.connectedComponents(smooth); tower[cv2.dilate((lb == lb[200, 200]).astype(np.uint8), np.ones((5, 5), np.uint8)) > 0] = 0; tf = cv2.GaussianBlur(tower, (0, 0), .9).astype(np.float32) / 255; sky *= 1 - tf
top, hor = np.array([92, 52, 40], np.float32), np.array([120, 160, 240], np.float32); k = np.clip(y / .62, 0, 1)[..., None] ** 1.3; grad = np.broadcast_to(top * (1 - k) + hor * k, (H, W, 3)) * (.75 + .3 * g[..., None])
out = out * (1 - sky[..., None]) + grad * sky[..., None]
cv2.imwrite(R + '/climb/assets/tower.jpg', np.clip(out, 0, 255).astype(np.uint8), [1, 94])
loc = cv2.GaussianBlur(g, (0, 0), 7); win = ((g < loc - .05) & (tower > 0)).astype(np.float32); win = cv2.GaussianBlur(win, (0, 0), .8)
rgba = np.zeros((H, W, 4), np.uint8); rgba[..., :3] = (90, 200, 255); rgba[..., 3] = np.clip(win * 235, 0, 255); cv2.imwrite(R + '/climb/assets/windows.png', rgba)
f = cv2.imread(R + '/wool/assets/src_frank.jpg', 0).astype(np.float32) / 255; o = np.stack([np.interp(f, [0, .5, 1], c) for c in ([22, 96, 196], [30, 122, 222], [44, 150, 240])], -1); cv2.imwrite(R + '/climb/assets/frank.jpg', o.astype(np.uint8), [1, 92])
