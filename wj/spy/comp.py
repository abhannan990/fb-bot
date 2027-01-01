"""passes -> picture: the room keeps its film light, people become flat cel paint with ink lines. python3 comp.py in.exr out.jpg LOOK [ex]"""
import sys, os, numpy as np, cv2, OpenEXR
L = dict(night=dict(haze=(.020, .034, .055), amt=.30, ex=1.5, sat=.95, warm=(.95, 1.0, 1.08)), warm=dict(haze=(.9, .75, .55), amt=.12, ex=1.15, sat=1.05, warm=(1.03, 1.0, .96)), day=dict(haze=(.7, .75, .8), amt=.3, ex=1.1, sat=1.0, warm=(1, 1, 1)))
def rd(p):
    O = {}
    for q in OpenEXR.File(p, separate_channels=True).parts:
        for k, c in q.channels.items(): O[k.split('.', 1)[-1]] = np.nan_to_num(c.pixels.astype(np.float32))
    return O
def film(x): return np.clip((x * (2.51 * x + .03)) / (x * (2.43 * x + .59) + .14), 0, 1) ** (1 / 2.2)
def st3(O, n, ks): return np.stack([O[f'{n}.{k}'] for k in ks], -1)
def toonize(O, ex, lw=.62, lo=.06, hi=.34, floor=.030):
    rgb = st3(O, 'Combined', 'RGB') * ex; h, w = rgb.shape[:2]; s = w / 1920; m = np.clip(O.get('toon.X', O.get('toon.V', O.get('toon'))), 0, 1)
    if m.max() < .01: return rgb
    alb = st3(O, 'Diffuse Color' if 'Diffuse Color.R' in O else 'DiffCol', 'RGB'); N = st3(O, 'Normal', 'XYZ'); P = st3(O, 'part', 'RGB'); Z = O.get('Depth.Z', O.get('Depth.V', O.get('Z.Z')))
    def mb(x, r):       # blur that stays inside the same drawn part
        q = np.round(P[..., 0] * 200).astype(int) * (m > .98); out = x.copy()
        for v in np.unique(q):
            if v == 0: continue
            k = (q == v).astype(np.float32); d = cv2.GaussianBlur(k, (0, 0), r); b = cv2.GaussianBlur(x * k[..., None], (0, 0), r) / (d[..., None] + 1e-5); out = np.where((k > 0)[..., None], b, out)
        return out
    il = np.clip(rgb / (alb + .012), 0, 40); il = mb(il, 5 * s); Y = il @ np.array([.3, .59, .11], np.float32); hue = il / (Y[..., None] + 1e-4); hue = cv2.GaussianBlur(hue, (0, 0), 12 * s); hue = 1 + (hue - 1) * .75
    sm = lambda a, e, d: np.clip((Y - a) / (e - a + 1e-6), 0, 1) ** 1 if d else 0
    def edge(t): return np.clip((Y / t - 1) / .10 + .5, 0, 1)      # crisp terminator
    base = np.maximum(floor, lo * .55); val = base + (hi * .62 - base) * edge(lo) + (hi * 1.75 - hi * .62) * edge(hi); hiL = edge(hi * 5.0); val = val + hi * 2.4 * hiL
    val = val * (.72 + .28 * np.clip(Y / (val + 1e-4), .35, 1.9)) ; cool = np.array([.78, .92, 1.22], np.float32); sh = (1 - edge(lo))[..., None]; c = alb * val[..., None] * hue * (1 - sh + sh * cool)
    k = np.ones((3, 3), np.uint8)
    def g(a): a = a.astype(np.float32); a = a if a.ndim == 3 else a[..., None]; return sum(np.abs(cv2.Sobel(a[..., i], cv2.CV_32F, 1, 0, ksize=3)) + np.abs(cv2.Sobel(a[..., i], cv2.CV_32F, 0, 1, ksize=3)) for i in range(a.shape[-1])) / 4
    Pm = P * m[..., None]; e1 = np.clip(g(Pm) * 3.2 - .2, 0, 1); z = np.where(m > .5, Z, 0); e2 = np.clip(g(np.where(m > .98, Z, cv2.erode(Z, k))) / (Z + .1) * 22 - .8, 0, 1) * (m > .98); e3 = np.clip(g(mb(N, 1.5 * s)) * 1.3 - 1.15, 0, 1) * (m > .98) * .8
    th = np.clip(O.get('thin.X', m), 0, 1); th = np.where(m > .5, th / np.maximum(m, .5), 1); e2, e3 = e2 * (th > .75), e3 * (th > .75)
    e = np.maximum(np.maximum(e1, e2), e3); r = max(1, int(round(3.0 * s * lw))); e = cv2.dilate(e, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))); e = cv2.GaussianBlur(e, (0, 0), .7 * max(.6, s))[..., None]; ink = np.array([.010, .008, .014], np.float32) + rgb * .03
    x = rgb * (1 - m[..., None]) + c * m[..., None]; near = cv2.dilate(m, np.ones((3, 3), np.uint8))[..., None]; return x * (1 - e * near) + ink * e * near
def look(p, name, ex=1.0, seed=0, **k):
    C = L[name]; O = rd(p); x = toonize(O, C['ex'] * ex, **k); h, w = x.shape[:2]; mk = [v for q, v in O.items() if 'Mist' in q][0]; m = cv2.GaussianBlur(cv2.medianBlur(np.clip(mk, 0, 1), 5), (0, 0), w / 1600)[..., None]; a = (1 - np.exp(-2.2 * m)) * C['amt']; x = x * (1 - a) + np.array(C['haze'], np.float32) * a
    b = np.clip(x - .8, 0, 6); x = x + .30 * cv2.GaussianBlur(b, (0, 0), w / 70) + .22 * cv2.GaussianBlur(b, (0, 0), w / 200); x = film(x); l = x @ np.array([.3, .59, .11], np.float32); x = (l[..., None] + (x - l[..., None]) * C['sat']) * np.array(C['warm'], np.float32); x = x + (x - cv2.GaussianBlur(x, (0, 0), w / 1100)) * .3
    yy, xx = np.mgrid[0:h, 0:w]; x *= (1 - .30 * np.clip((((xx / w - .5) ** 2 + (yy / h - .5) ** 2) * 2 - .2), 0, 1))[..., None]; x += np.random.default_rng(seed).normal(0, .008, (h, w, 1)); return (np.clip(x, 0, 1)[..., ::-1] * 255).astype(np.uint8)
if __name__ == '__main__': cv2.imwrite(sys.argv[2], look(sys.argv[1], sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 1), [1, 95])
