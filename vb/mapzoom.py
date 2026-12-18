"""Kingsmap-style map zooms for the Villers-Bocage minute v2 (all drawn by code from public AWS terrain tiles).
Shots:  dive     - from the Normandy map (end of maprender 'gap') down into Villers-Bocage, pin slams, white flash
        hill     - the town, the halted British column on the Caen road, POINT 213 ringed, the Tiger waiting
        attack   - the Tiger's red arrow runs down the road through the column, X marks pop
        mini     - corner mini-map frame (small) used inside the 3D shots
python3 vb/mapzoom.py TILEDIR SHOT OUTDIR NFRAMES   (TILEDIR has 13_x_y.png terrarium tiles + geo.txt "z x0 y0 nx ny")
"""
import math, os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maprender as MR
from maprender import font, shadow_text, arrow, smooth_path, FLAGS, ez, cl
W, H = 1920, 1080
TOWN = (49.0807, -0.6547); P213 = (49.0880, -0.6290)
ROAD_W = [(49.106, -0.724), (49.097, -0.700), (49.089, -0.680), (49.0835, -0.664), TOWN]          # the column's way in
ROAD_E = [TOWN, (49.0826, -0.6470), (49.0850, -0.6380), (49.0868, -0.6320), P213, (49.0905, -0.618), (49.096, -0.600)]  # Caen road over Point 213
ROAD_S = [TOWN, (49.072, -0.652), (49.058, -0.645), (49.040, -0.634)]
ROAD_N = [TOWN, (49.090, -0.660), (49.104, -0.662), (49.125, -0.668)]
SC = 4
_D = {}
def detail(td):
    """relief + bocage fields + roads + town blocks, z13 x SC"""
    if "img" in _D: return _D["img"], _D["g"]
    z, x0, y0, nx, ny = map(int, open(f"{td}/geo.txt").read().split())
    E = np.zeros((ny * 256, nx * 256))
    for i in range(nx):
        for j in range(ny):
            a = np.asarray(Image.open(f"{td}/{z}_{x0 + i}_{y0 + j}.png").convert("RGB")).astype(np.float64)
            E[j * 256:(j + 1) * 256, i * 256:(i + 1) * 256] = a[..., 0] * 256 + a[..., 1] + a[..., 2] / 256 - 32768
    from scipy import ndimage
    E = ndimage.zoom(ndimage.gaussian_filter(E, 0.8), SC, order=3)
    gy, gx = np.gradient(E * 1.6); nx_, ny_, nz_ = -gx, -gy, np.full_like(E, 1.2 * 9.55 / SC)
    l = np.sqrt(nx_ ** 2 + ny_ ** 2 + nz_ ** 2); L = np.array([-0.6, -0.6, 0.55]); L /= np.linalg.norm(L)
    hs = np.clip((nx_ * L[0] + ny_ * L[1] + nz_ * L[2]) / l, 0, 1)
    h = np.clip((E - 60) / 180.0, 0, 1)[..., None]
    c_low = np.array([0.40, 0.56, 0.28]); c_mid = np.array([0.52, 0.58, 0.31]); c_hi = np.array([0.66, 0.60, 0.38])
    land = np.where(h < 0.5, c_low + (c_mid - c_low) * (h / 0.5), c_mid + (c_hi - c_mid) * ((h - 0.5) / 0.5))
    # bocage: small fields, each a slightly different green, with dark hedgerows between them
    rng = np.random.default_rng(7); Hh, Ww = E.shape; npt = 16000
    pts = np.c_[rng.random(npt) * Hh, rng.random(npt) * Ww]
    from scipy.spatial import cKDTree
    yy, xx = np.mgrid[0:Hh:2, 0:Ww:2]; d, lab = cKDTree(pts).query(np.c_[yy.ravel(), xx.ravel()], k=2)
    edge = np.clip(1 - (d[:, 1] - d[:, 0]) / 2.2, 0, 1).reshape(yy.shape); lab = lab[:, 0].reshape(yy.shape)
    pal = np.array([[1.0, 1.0, 1.0], [0.95, 0.98, 0.94], [1.04, 1.03, 0.97], [1.13, 1.07, 0.87], [0.97, 1.01, 1.0], [1.07, 1.04, 0.92]])
    pick = rng.choice(len(pal), npt, p=[0.3, 0.25, 0.15, 0.1, 0.12, 0.08])
    tint = pal[pick][lab]; tint = np.kron(tint, np.ones((2, 2, 1)))[:Hh, :Ww]
    edge = ndimage.gaussian_filter(np.kron(edge, np.ones((2, 2)))[:Hh, :Ww], 1.2)
    hedge = np.array([0.16, 0.27, 0.12]); land = land * tint
    land = land * (1 - 0.5 * edge[..., None]) + hedge * 0.5 * edge[..., None]
    img = land * (0.55 + 0.7 * hs[..., None])
    img *= (0.97 + 0.06 * rng.random(img.shape[:2]))[..., None]
    im = Image.fromarray((np.clip(img, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.SMOOTH)
    g = dict(z=z, x0=x0, y0=y0)
    def P(lat, lon):
        n = 2 ** z; x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        return ((x - x0) * 256 * SC, (y - y0) * 256 * SC)
    _D["P"] = P
    d = ImageDraw.Draw(im)
    for r in (ROAD_N, ROAD_S, ROAD_W, ROAD_E):
        sp = [P(*p) for p in smooth_path(r, 16)]; d.line(sp, fill=(70, 60, 45), width=17, joint="curve"); d.line(sp, fill=(236, 226, 196), width=11, joint="curve")
    # town: roofs lining the roads near the centre, turned to face the road
    rr = np.random.default_rng(3); cx, cy = P(*TOWN)
    for r, reach in ((ROAD_W, 0.55), (ROAD_E, 0.45), (ROAD_S, 0.5), (ROAD_N, 0.4)):
        sp = [P(*p) for p in smooth_path(r, 40)]
        if r is not ROAD_W: sp = sp
        else: sp = sp[::-1]
        acc = 0
        for a, b in zip(sp, sp[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); acc += L
            dist = math.hypot(a[0] - cx, a[1] - cy)
            if dist > 190 + 40 * rr.random(): continue
            ux, uy = (b[0] - a[0]) / (L + 1e-6), (b[1] - a[1]) / (L + 1e-6)
            for k in range(int(L / 9) + 1):
                for side in (-1, 1):
                    if rr.random() < 0.18 * (dist / 120): continue
                    for row in range(1 + (dist < 110) + (dist < 60)):
                        off = side * (13 + row * 15 + rr.uniform(0, 3)); x = a[0] + ux * k * 9 - uy * off; y = a[1] + uy * k * 9 + ux * off
                        s_ = rr.uniform(4, 6.5); t_ = rr.uniform(3.2, 5.0)
                        pts = [(x + ux * s_ * u - uy * t_ * v, y + uy * s_ * u + ux * t_ * v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
                        col = (int(rr.uniform(150, 180)), int(rr.uniform(92, 115)), int(rr.uniform(78, 92))) if rr.random() < 0.55 else (int(rr.uniform(138, 156)),) * 2 + (138,)
                        d.polygon([(p[0] + 1.5, p[1] + 2.5) for p in pts], fill=(45, 45, 38)); d.polygon(pts, fill=col)
    for k in range(260):
        r = abs(rr.normal(0, 38)) + 6; a = rr.random() * 2 * math.pi; x, y = cx + r * math.cos(a), cy + r * math.sin(a); s_ = rr.uniform(4, 6.5); t_ = rr.uniform(3.2, 5.0); an = rr.random() * 3.14
        pts = [(x + math.cos(an) * s_ * u - math.sin(an) * t_ * v, y + math.sin(an) * s_ * u + math.cos(an) * t_ * v) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        col = (int(rr.uniform(150, 180)), int(rr.uniform(92, 115)), int(rr.uniform(78, 92))) if rr.random() < 0.55 else (int(rr.uniform(138, 156)),) * 2 + (138,)
        d.polygon([(p[0] + 1.5, p[1] + 2.5) for p in pts], fill=(45, 45, 38)); d.polygon(pts, fill=col)
    c = P(*TOWN); d.ellipse([c[0] - 14, c[1] - 10, c[0] + 14, c[1] + 10], fill=(200, 190, 165))   # the square
    _D["img"], _D["g"] = im, g
    return im, g
def view(td, lat, lon, wkm, rot=0.0, size=(W, H)):
    """detail map view (wkm = visible width in km); for wkm > 11 blends into the Normandy base map"""
    im, g = detail(td); P = _D["P"]; mpp = 40075016.7 * math.cos(math.radians(49.08)) / (2 ** g["z"] * 256 * SC)  # metres per detail px
    vw = wkm * 1000 / mpp; vh = vw * size[1] / size[0]; cx, cy = P(lat, lon)
    big = max(vw, vh) * 1.25
    if wkm >= 13: big = 8
    crop = im.crop((int(cx - big / 2), int(cy - big / 2), int(cx + big / 2), int(cy + big / 2)))
    if rot: crop = crop.rotate(rot, resample=Image.BICUBIC)
    crop = crop.crop((int(big / 2 - vw / 2), int(big / 2 - vh / 2), int(big / 2 + vw / 2), int(big / 2 + vh / 2))).resize(size, Image.LANCZOS)
    if wkm > 9:   # blend the wide base map in so the zoom from the Normandy map is seamless
        bmpp = 40075016.7 * math.cos(math.radians(49.08)) / (2 ** 10 * 512); bw = wkm * 1000 / bmpp; bh = bw * size[1] / size[0]
        bx, by = MR.px(lat, lon); base = MR.BASE.crop((int(bx - bw / 2), int(by - bh / 2), int(bx + bw / 2), int(by + bh / 2))).resize(size, Image.LANCZOS)
        a = cl((wkm - 9) / 4.0)
        # detail map only covers ~12.8 km: outside it fall back to base
        crop = Image.blend(crop, base, a) if a < 1 else base
    sx = size[0] / vw; cr, sr = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    def S(la, lo):
        x, y = P(la, lo); dx, dy = x - cx, y - cy; rx, ry = dx * cr + dy * sr, -dx * sr + dy * cr
        return (size[0] / 2 + rx * sx, size[1] / 2 + ry * sx)
    return crop.convert("RGBA"), S
def pin(img, p, a, label, col=(255, 235, 140), sz=64):
    if a <= 0: return
    s = 1 + 1.2 * (1 - ez(cl(a / 0.25))); lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    r = 16 * s; x, y = p; d.ellipse([x - r, y - r, x + r, y + r], fill=(230, 50, 40, 255), outline=(255, 255, 255, 255), width=5)
    for k in range(2):
        pr = ((a * 1.3 + k * 0.5) % 1.0); R_ = 20 + 90 * pr; d.ellipse([x - R_, y - R_, x + R_, y + R_], outline=(255, 255, 255, int(200 * (1 - pr))), width=4)
    img.alpha_composite(lay); shadow_text(img, (x, y - 40 - 20 * s), label, font("Anton-Regular.ttf", int(sz * s)), col, alpha=min(1, a * 4))
def flag(img, p, a, k, label, lc=(255, 255, 255), dy=-44):
    if a <= 0: return
    fl = FLAGS[k].convert("RGBA"); fl.putalpha(int(255 * min(1, a))); img.alpha_composite(fl, (int(p[0] - 48), int(p[1] - 28 + dy + 30)))
    shadow_text(img, (p[0], p[1] + dy - 14), label, font("Oswald.ttf", 30), lc, alpha=min(1, a))
def column(img, S, a, upto=1.0, hit=0):
    """the British column: blue blocks strung along the Caen road; the first `hit` are knocked out (red X)"""
    sp = smooth_path(ROAD_E[:5], 20); n = 14; d = ImageDraw.Draw(img)
    for i in range(n):
        u = 0.08 + 0.85 * i / (n - 1)
        if u > upto: break
        la, lo = sp[int(u * (len(sp) - 1))]; x, y = S(la, lo); al = int(255 * cl(a * 3 - i * 0.08))
        if al <= 0: continue
        dead = i >= n - hit
        d.rounded_rectangle([x - 13, y - 9, x + 13, y + 9], 4, fill=((40, 40, 40, al) if dead else (40, 110, 230, al)), outline=(255, 255, 255, al), width=3)
        if dead: d.line([x - 16, y - 16, x + 16, y + 16], fill=(255, 60, 40, al), width=7); d.line([x - 16, y + 16, x + 16, y - 16], fill=(255, 60, 40, al), width=7)
def vignette(img):
    a = np.asarray(img.convert("RGB")).astype(np.float32)
    yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]]; v = 1 - 0.35 * np.clip(np.hypot((xx - a.shape[1] / 2) / (a.shape[1] / 2), (yy - a.shape[0] / 2) / (a.shape[0] / 2)) - 0.5, 0, 1) ** 1.5
    return Image.fromarray(np.clip(a * v[..., None], 0, 255).astype(np.uint8))
# ---------------------------------------------------------------- shots
def dive(td, i, n):
    """t 0..1: 50 km -> 1.3 km over the town; pin + white flash at the end"""
    u = i / (n - 1); e = ez(u) * 0.85 + u * 0.15
    lw = math.log(50) + (math.log(2.2) - math.log(50)) * e
    lat = 49.13 + (TOWN[0] - 49.13) * ez(cl(u * 1.6)); lon = -0.68 + (TOWN[1] + 0.68) * ez(cl(u * 1.6))
    img, S = view(td, lat, lon, math.exp(lw), rot=-6 * ez(u))
    sp = [S(*p) for p in smooth_path(ROAD_W, 20)]; arrow(img, sp, cl((u - 0.25) / 0.5), (40, 110, 230), 18, alpha=cl((u - 0.2) * 5))
    pin(img, S(*TOWN), (u + 0.02) / 0.5, "VILLERS-BOCAGE")
    out = vignette(img)
    if u > 0.86: out = Image.blend(out, Image.new("RGB", out.size, (255, 255, 255)), ez(cl((u - 0.86) / 0.14)))
    return out
def hill(td, i, n):
    u = i / (n - 1); c = (49.0845, -0.6415)
    img, S = view(td, c[0], c[1], 4.6 - 0.9 * ez(u), rot=-4 + 3 * u)
    column(img, S, 1.0)
    flag(img, S(49.0828, -0.6440), cl(u * 3), "uk", "BRITISH COLUMN - HALTED", (190, 215, 255), dy=56)
    a = cl((u - 0.25) / 0.3); p = S(*P213)
    if a > 0:
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); r = 80 * (1.5 - 0.5 * ez(a)) + 6 * math.sin(i * 0.5)
        d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=(230, 50, 40, int(255 * a)), width=8); img.alpha_composite(lay)
        shadow_text(img, (p[0] + 10, p[1] - r - 40), "POINT 213", font("Anton-Regular.ttf", 64), (255, 255, 255), alpha=a)
    tg = cl((u - 0.5) / 0.2)
    if tg > 0:
        fl = FLAGS["de"].convert("RGBA").resize((120, 70)); fl.putalpha(int(255 * tg)); img.alpha_composite(fl, (int(p[0] + 30), int(p[1] - 20)))
        shadow_text(img, (p[0] + 90, p[1] + 78), "1 TIGER", font("Anton-Regular.ttf", 48), (255, 120, 100), alpha=tg)
    return vignette(img)
def attack(td, i, n):
    u = i / (n - 1); c = (49.0846, -0.6400)
    img, S = view(td, c[0], c[1], 4.0 - 0.6 * ez(u), rot=-1)
    hits = int(cl((u - 0.2) / 0.7) * 10)
    path = [S(*p) for p in smooth_path([(49.0893, -0.6275), (49.0872, -0.6318), (49.0852, -0.6378), (49.0828, -0.6466), (49.0812, -0.6530)], 30)]
    arrow(img, path, cl((u - 0.08) / 0.85), (220, 40, 35), 14, alpha=0.85)
    column(img, S, 1.0, hit=hits)
    flag(img, S(*P213), 1 - cl((u - 0.3) * 4), "de", "")
    shadow_text(img, (W / 2, 110), "STRAIGHT DOWN THE COLUMN", font("Anton-Regular.ttf", 76), (255, 230, 140), alpha=cl((u - 0.1) * 6))
    return vignette(img)
_MINI = {}
def mini(td, kind, t):
    """corner mini-map 420x280 RGBA: kind 'town' (pulsing dot) or 'hill' (dot on Point 213 too)"""
    k = kind
    if k not in _MINI:
        img, S = view(td, 49.0845, -0.6430, 4.6, size=(420, 280)); _MINI[k] = (img, S)
    img, S = _MINI[k]; im = img.copy(); d = ImageDraw.Draw(im)
    sp = [S(*p) for p in smooth_path(ROAD_W, 12)]; d.line(sp, fill=(40, 110, 230, 255), width=6)
    x, y = S(*TOWN); pr = (t * 1.2) % 1
    d.ellipse([x - 8, y - 8, x + 8, y + 8], fill=(40, 110, 230, 255), outline=(255, 255, 255, 255), width=3)
    R_ = 10 + 30 * pr; d.ellipse([x - R_, y - R_, x + R_, y + R_], outline=(255, 255, 255, int(255 * (1 - pr))), width=3)
    d.text((x - 60, y + 14), "YOU ARE HERE", font=font("Oswald.ttf", 20), fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    if k == "hill":
        x, y = S(*P213); R_ = 10 + 30 * ((t * 1.6) % 1)
        d.ellipse([x - 9, y - 9, x + 9, y + 9], fill=(230, 50, 40, 255), outline=(255, 255, 255, 255), width=3)
        d.ellipse([x - R_, y - R_, x + R_, y + R_], outline=(230, 50, 40, int(255 * (1 - (t * 1.6) % 1))), width=4)
        d.text((x - 30, y - 40), "?", font=font("Anton-Regular.ttf", 34), fill=(255, 80, 60, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
    fr = Image.new("RGBA", (432, 292), (0, 0, 0, 0)); df = ImageDraw.Draw(fr); df.rounded_rectangle([0, 0, 431, 291], 14, fill=(245, 240, 228, 255))
    m = Image.new("L", (420, 280), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, 419, 279], 10, fill=255); fr.paste(im, (6, 6), m)
    return fr
if __name__ == "__main__":
    td, sh, out, n = sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]); os.makedirs(out, exist_ok=True)
    only = [int(x) for x in sys.argv[5].split(",")] if len(sys.argv) > 5 else range(n)
    f = {"dive": dive, "hill": hill, "attack": attack}[sh]
    for i in only: f(td, i, n).save(f"{out}/f{i + 1:04d}.jpg", quality=92)
