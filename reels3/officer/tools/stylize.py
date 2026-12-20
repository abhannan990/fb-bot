# Turns the officer render passes (/tmp/off/pass/*.png from shoot.sh) into many animation looks.
# usage: python3 -I stylize.py PASS_DIR OUT_DIR
import sys, os, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy.spatial import Delaunay

PD, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT, exist_ok=True)
W, H = 540, 960
def load(n, alpha=False):
    im = cv2.imread(os.path.join(PD, n + '.png'), cv2.IMREAD_COLOR)
    return cv2.resize(im, (W, H), interpolation=cv2.INTER_AREA)
B = load('beauty'); A = load('albedo'); N = load('normal'); D = load('depth'); O = load('toon'); T = load('thermal'); X = load('xray')
M = (N.astype(int).sum(2) > 12).astype(np.uint8)
M = cv2.morphologyEx(M, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8)); Mf = cv2.GaussianBlur(M.astype(np.float32), (3, 3), 0)[..., None]
lum = cv2.cvtColor(B, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
rng = np.random.default_rng(7)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'

def edges(thick=1, lo=40, hi=110, use_alb=True):
    n = cv2.Canny(cv2.GaussianBlur(N, (3, 3), 0), lo, hi)
    d = cv2.Canny(cv2.normalize(D, None, 0, 255, cv2.NORM_MINMAX), 20, 60)
    e = n | d
    if use_alb: e |= cv2.Canny(cv2.GaussianBlur(A, (5, 5), 0), 60, 150)
    e |= cv2.Canny(M * 255, 50, 150)
    if thick > 1: e = cv2.dilate(e, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (thick, thick)))
    return e > 0
def comp(fg, bg, m=None):
    m = Mf if m is None else m
    return (fg.astype(np.float32) * m + bg.astype(np.float32) * (1 - m)).clip(0, 255).astype(np.uint8)
def grad_bg(top, bot):
    t = np.linspace(0, 1, H)[:, None, None]; c = np.array(top, np.float32) * (1 - t) + np.array(bot, np.float32) * t
    return np.repeat(c, W, 1).astype(np.uint8)
def paper(base=(232, 240, 246), amt=10):
    n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H))
    p = np.array(base, np.float32)[None, None] + n[..., None] * amt
    return p.clip(0, 255).astype(np.uint8)
def shade():
    s = cv2.cvtColor(B, cv2.COLOR_BGR2GRAY).astype(np.float32); a = cv2.cvtColor(A, cv2.COLOR_BGR2GRAY).astype(np.float32) + 8
    return np.clip(s / a, 0, 2)
S = shade()

R = {}
# 1 realistic 3D
R['Realistic 3D'] = B
# 2 cel-shaded
c = O.copy(); c[edges(2, use_alb=False)] = (20, 20, 20); R['Cel-shaded 3D'] = comp(c, grad_bg((200, 160, 120), (120, 90, 60)))
# 3 anime cel: 2 tones from light, saturated sky, thin lines, white rim
sh = cv2.GaussianBlur(S, (0, 0), 2); tone = np.where(sh > 0.72, 1.0, 0.68)[..., None]
hsv = cv2.cvtColor(A, cv2.COLOR_BGR2HSV).astype(np.float32); hsv[..., 1] *= 1.35; hsv[..., 2] = np.minimum(255, hsv[..., 2] * 1.15)
an = (cv2.cvtColor(hsv.clip(0, 255).astype(np.uint8), cv2.COLOR_HSV2BGR).astype(np.float32) * tone)
an = cv2.bilateralFilter(an.clip(0, 255).astype(np.uint8), 9, 60, 9); an[edges(1, 30, 90, False)] = (40, 30, 30)
bg = grad_bg((250, 190, 120), (255, 235, 200)); R['Anime cel'] = comp(an, bg)
# 4 flat vector cartoon: k-means 9 colours, thick outline
sm = cv2.pyrMeanShiftFiltering(cv2.convertScaleAbs(A.astype(np.float32) * np.clip(S, 0.55, 1.2)[..., None]), 12, 30)
Z = sm.reshape(-1, 3).astype(np.float32); _, lab, cen = cv2.kmeans(Z, 9, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 3, cv2.KMEANS_PP_CENTERS)
fv = cen[lab.flatten()].reshape(B.shape).astype(np.uint8); fv = cv2.medianBlur(fv, 7); fv[edges(4, use_alb=False)] = (40, 35, 30)
R['Flat vector cartoon'] = comp(fv, np.full_like(B, (110, 200, 245)))
# 5 comic book: halftone + ink + red burst
ys, xs = np.mgrid[0:H, 0:W]; cell = 7; cx = (xs % cell) - cell / 2; cy = (ys % cell) - cell / 2
dark = 1 - np.clip(S / 1.1, 0, 1); dots = (np.hypot(cx, cy) < dark * cell * 0.62)
cm = cv2.convertScaleAbs(A, alpha=1.25); cm = (cv2.pyrMeanShiftFiltering(cm, 8, 30)).astype(np.float32)
cm[dots] *= 0.35; cm = cm.astype(np.uint8); cm[edges(3)] = (15, 15, 15)
ang = np.arctan2(ys - H * 0.3, xs - W * 0.5); burst = (np.sin(ang * 18) > 0)
bg = np.where(burst[..., None], np.array((40, 60, 230), np.uint8), np.array((50, 200, 255), np.uint8)).astype(np.uint8)
R['Comic book'] = comp(cm, bg)
# 6 pencil sketch
g = cv2.cvtColor(B, cv2.COLOR_BGR2GRAY); inv = 255 - g; bl = cv2.GaussianBlur(inv, (0, 0), 9)
sk = cv2.divide(g, 255 - bl, scale=255).astype(np.float32); sk = sk * (0.6 + 0.4 * M) + 255 * (1 - M) * 0.4
pen = paper((236, 240, 242), 6)[..., 0].astype(np.float32); out = np.minimum(sk, pen) * (1 - 0.55 * edges(1, use_alb=False))
R['Pencil sketch'] = cv2.cvtColor(out.clip(0, 255).astype(np.uint8), cv2.COLOR_GRAY2BGR)
# 7 engraving / woodcut hatching
L = cv2.GaussianBlur(lum, (0, 0), 1.5)
h1 = (np.sin((xs * 0.7 + ys * 0.7) * 0.9) * 0.5 + 0.5); h2 = (np.sin((xs * 0.7 - ys * 0.7) * 0.9) * 0.5 + 0.5)
ink = (h1 > L * 1.25 + 0.15) | ((h2 > L * 1.6 + 0.35) & (L < 0.35)) | edges(2, use_alb=False)
ink &= M.astype(bool); ink |= edges(2, use_alb=False)
eng = np.where(ink[..., None], np.array((40, 30, 20), np.uint8), paper((205, 225, 238), 5)).astype(np.uint8)
R['Engraving'] = eng
# 8 blueprint
bp = np.full_like(B, (140, 70, 20)); bp[(xs % 36 == 0) | (ys % 36 == 0)] = (175, 105, 50)
e = edges(2); bp[e] = (255, 240, 225); bp[edges(1, 20, 60, True) & ~e] = (220, 190, 160)
cv2.putText(bp, 'OFFICER  M1  REV.A', (24, H - 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 240, 225), 1, cv2.LINE_AA)
R['Blueprint'] = bp
# 9 whiteboard marker
wb = np.full_like(B, (250, 250, 248)); e = edges(3, use_alb=True); wb[e] = (40, 30, 30)
hat = ((xs + ys) % 9 < 2) & (L < 0.33) & M.astype(bool); wb[hat] = (90, 80, 80)
wb[(L > 0.0) & M.astype(bool) & (np.abs(xs - W * 0.47) < 1e9) & (A[..., 1] > A[..., 2] + 15) & ((xs + ys) % 14 < 2)] = (60, 140, 60)
R['Whiteboard'] = wb
# 10 watercolour
wc = cv2.stylization(B, sigma_s=60, sigma_r=0.45).astype(np.float32)
wc = wc * 0.75 + 255 * 0.25; edge_dark = cv2.GaussianBlur(edges(1).astype(np.float32), (0, 0), 1.5)[..., None]
pp = paper((235, 242, 246), 12).astype(np.float32); wcm = cv2.GaussianBlur(Mf[..., 0], (0, 0), 6)[..., None]
wc = (wc * (1 - edge_dark * 0.5)) * wcm + pp * (1 - wcm); wc *= (pp / 240)
R['Watercolour'] = wc.clip(0, 255).astype(np.uint8)
# 11 oil painting
BF = cv2.imread(os.path.join(PD, 'beauty.png')); oil = cv2.xphoto.oilPainting(BF, 5, 1); oil = cv2.resize(oil, (W, H), interpolation=cv2.INTER_AREA); oil = cv2.detailEnhance(oil, sigma_s=6, sigma_r=0.15); R['Oil painting'] = oil
# 12 paper cut-out
q = (np.clip(S, 0, 1.3) * 3).astype(int).clip(0, 3); base = cv2.medianBlur(fv, 11).astype(np.float32)
pc = base * (0.62 + 0.13 * q[..., None]); pc = cv2.medianBlur(pc.clip(0, 255).astype(np.uint8), 9)
sh_m = np.roll(np.roll(M, 10, 0), 8, 1).astype(np.float32); bgp = paper((120, 170, 215), 8).astype(np.float32) * (1 - 0.35 * cv2.GaussianBlur(sh_m, (0, 0), 5)[..., None])
pc = pc.astype(np.float32) * (paper((255, 255, 255), 14).astype(np.float32) / 255)
R['Paper cut-out'] = comp(pc, bgp)
# 13 pixel art 16-bit
small = cv2.resize(comp(B, np.full_like(B, (170, 120, 80))), (90, 160), interpolation=cv2.INTER_AREA)
Z = small.reshape(-1, 3).astype(np.float32); _, lab, cen = cv2.kmeans(Z, 20, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 20, 1), 3, cv2.KMEANS_PP_CENTERS)
small = cen[lab.flatten()].reshape(small.shape).astype(np.uint8); R['Pixel art'] = cv2.resize(small, (W, H), interpolation=cv2.INTER_NEAREST)
# 14 low poly
gx = cv2.Canny(cv2.GaussianBlur(B, (5, 5), 0), 40, 120); pts = np.argwhere(gx > 0); pts = pts[rng.choice(len(pts), 900, replace=False)]
grid = np.array([[y, x] for y in range(0, H + 1, 80) for x in range(0, W + 1, 90)]); P = np.vstack([pts, grid, [[0, 0], [0, W - 1], [H - 1, 0], [H - 1, W - 1]]])
P[:, 0] = P[:, 0].clip(0, H - 1); P[:, 1] = P[:, 1].clip(0, W - 1); tri = Delaunay(P)
lp = np.zeros_like(B); src = comp(B, grad_bg((160, 120, 90), (90, 60, 40)))
for s in tri.simplices:
    poly = P[s][:, ::-1].astype(np.int32); cxy = poly.mean(0).astype(int); col = src[cxy[1], cxy[0]].tolist()
    cv2.fillConvexPoly(lp, poly, col, cv2.LINE_AA)
R['Low poly'] = lp
# 15 thermal (ironbow)
tg = cv2.GaussianBlur(cv2.cvtColor(T, cv2.COLOR_BGR2GRAY), (0, 0), 2.2)
th = cv2.applyColorMap(tg, cv2.COLORMAP_INFERNO); th = cv2.addWeighted(th, 1, (rng.normal(0, 6, th.shape)).astype(np.int16).clip(-20, 20).astype(np.uint8), 0, 0)
cv2.putText(th, '36.8 C', (W - 150, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.9, (255, 255, 255), 2, cv2.LINE_AA); cv2.drawMarker(th, (W // 2, int(H * 0.27)), (255, 255, 255), cv2.MARKER_CROSS, 40, 2)
R['Thermal camera'] = th
# 16 night vision
nv = comp(B, np.full_like(B, 25)).astype(np.float32); l = cv2.cvtColor(nv.astype(np.uint8), cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
l = np.clip(l * 1.6, 0, 1) + rng.normal(0, 0.07, l.shape); l *= 0.85 + 0.15 * (ys % 4 < 2)
vig = np.clip(1.25 - np.hypot((xs - W / 2) / (W * 0.55), (ys - H / 2) / (H * 0.42)), 0, 1)
R['Night vision'] = (np.stack([l * 0.25, l * 1.0, l * 0.35], -1) * 255 * vig[..., None]).clip(0, 255).astype(np.uint8)
# 17 x-ray
R['X-ray'] = X
# 18 sand art (backlit glass)
sa = cv2.GaussianBlur(lum, (0, 0), 1.2); sa = sa * M + (1 - M) * 1.05; grain = rng.random((H, W))
dens = np.clip(1 - sa * 1.15, 0, 1); sand = (grain < dens * 0.95 + 0.04).astype(np.float32); sand = cv2.GaussianBlur(sand, (0, 0), 0.8)
glow = np.array((150, 215, 255), np.float32); dk = np.array((25, 45, 75), np.float32)
R['Sand art'] = (glow * (1 - sand[..., None]) + dk * sand[..., None]).astype(np.uint8)
# 19 silhouette / shadow puppet
sil = grad_bg((40, 90, 230), (120, 200, 255)); sun = (np.hypot(xs - W * 0.2, ys - H * 0.16) < 95); sil[sun] = (150, 230, 255)
R['Silhouette'] = comp(np.full_like(B, 12), sil)
# 20 rotoscope (traced footage, flat shadows)
rs = cv2.pyrMeanShiftFiltering(B, 10, 35); rl = cv2.cvtColor(rs, cv2.COLOR_BGR2GRAY)
rs = (rs.astype(np.float32) * np.where(rl < 70, 0.55, 1.0)[..., None]).astype(np.uint8); rs = cv2.medianBlur(rs, 5); rs[edges(2)] = (25, 20, 20)
R['Rotoscope'] = rs
# 21 neon lines
e = edges(2).astype(np.float32); ne = np.zeros((H, W, 3), np.float32)
col = np.where(A[..., 1:2] > A[..., 2:3], np.array((255, 220, 60), np.float32), np.array((200, 80, 255), np.float32))
ne = e[..., None] * col; ne = ne + cv2.GaussianBlur(ne, (0, 0), 6) * 2.2 + cv2.GaussianBlur(ne, (0, 0), 18) * 1.5
R['Neon glow'] = (ne + np.array((25, 8, 12))).clip(0, 255).astype(np.uint8)
# 22 kinetic typography portrait (made of words)
im = Image.new('RGB', (W, H), (10, 10, 13)); dr = ImageDraw.Draw(im); words = 'DUTY HONOR COURAGE 1944 CAPTAIN ORDERS HOLD THE LINE '.split()
f = ImageFont.truetype(FONT, 15); y = 0; k = 0
lumg = cv2.GaussianBlur(lum, (0, 0), 1.5); colb = B
while y < H:
    x = 0
    while x < W:
        wd = words[k % len(words)]; k += 1; w_ = int(dr.textlength(wd + ' ', font=f)); cy, cx = min(H - 1, y + 7), min(W - 1, x + w_ // 2)
        v = float(lumg[cy, cx]) if M[cy, cx] else 0.08; c0 = colb[cy, cx][::-1].astype(float)
        fill = tuple(int(min(255, 70 + c * 1.5 + 120 * v)) for c in c0) if M[cy, cx] else (24, 24, 30)
        dr.text((x, y), wd, font=f, fill=fill); x += w_
    y += 16
R['Typography portrait'] = cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)
# 23 archive film (sepia, scratches)
sp = cv2.cvtColor(B, cv2.COLOR_BGR2GRAY).astype(np.float32); sp = np.stack([sp * 0.72, sp * 0.9, sp * 1.05], -1)
sp += rng.normal(0, 10, sp.shape);
for _ in range(6): x0 = rng.integers(0, W); sp[:, x0:x0 + 1] += 60
R['Archive film'] = (sp * (0.6 + 0.4 * vig[..., None])).clip(0, 255).astype(np.uint8)
# 24 Sketch to Life (our idea): ink drawing on the left half turning into the real 3D render, with a glowing wipe
pen = R['Pencil sketch'].astype(np.float32) * np.array((1.0, 0.92, 0.8)); ink_b = pen.copy(); ink_b[edges(2)] = (150, 60, 20)
wipe = 0.5 * W + np.sin(ys / 70) * 40; t = np.clip((xs - wipe) / 18, -1, 1)
mix = ((t + 1) / 2)[..., None]; stl = ink_b * (1 - mix) + B.astype(np.float32) * mix
gl = np.exp(-((xs - wipe) / 6) ** 2)[..., None] * np.array((120, 220, 255)); R['Sketch to Life'] = (stl + gl).clip(0, 255).astype(np.uint8)

order = list(R.keys())
for i, k in enumerate(order):
    cv2.imwrite(os.path.join(OUT, f'{i + 1:02d}_' + k.lower().replace(' ', '_').replace('(', '').replace(')', '') + '.jpg'), R[k], [cv2.IMWRITE_JPEG_QUALITY, 90])
# sheets: 6 looks per sheet (3 x 2), big labels for a phone screen
TW, TH = 540, 960
for si in range(0, len(order), 6):
    sheet = Image.new('RGB', (TW * 3 + 40, (TH + 90) * 2 + 20), (12, 12, 14)); dr = ImageDraw.Draw(sheet); f = ImageFont.truetype(FONT, 40)
    for j, k in enumerate(order[si:si + 6]):
        x, y = 10 + (j % 3) * (TW + 10), 10 + (j // 3) * (TH + 90)
        sheet.paste(Image.fromarray(cv2.cvtColor(R[k], cv2.COLOR_BGR2RGB)), (x, y))
        dr.text((x + 8, y + TH + 18), f'{si + j + 1}. {k}', font=f, fill=(255, 225, 80))
    sheet.save(os.path.join(OUT, f'sheet_{si // 6 + 1}.jpg'), quality=88)
print(len(order), 'looks')
