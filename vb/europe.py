"""Opening map for the Villers-Bocage minute v3: today's Europe (modern borders + names, Natural Earth public domain data),
then a zoom across the Channel onto Normandy that lands exactly on the first view of maprender 'gap' at time GAP_T.
python3 vb/europe.py ne_50m_admin_0_countries.geojson OUTDIR NFRAMES"""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import maprender as MR
from maprender import font, shadow_text, ez, cl
W, H = 1920, 1080; GAP_T = 4.2
def gpx(lat, lon):   # global pixel in the base map's frame (z10 x2)
    return MR.px(max(-85, min(85, lat)), lon)
COL = {"France": (233, 196, 120), "United Kingdom": (186, 170, 205), "Germany": (170, 170, 162), "Spain": (214, 190, 160), "Italy": (200, 214, 170),
       "Belgium": (205, 186, 170), "Netherlands": (214, 184, 150), "Switzerland": (220, 200, 200), "Ireland": (170, 205, 170), "Portugal": (190, 205, 175)}
NAMES = {"UNITED KINGDOM": (52.8, -1.6), "FRANCE": (46.6, 2.4), "GERMANY": (51.0, 10.2), "SPAIN": (40.6, -3.8), "IRELAND": (53.2, -8.0), "BELGIUM": (50.6, 4.6),
         "NETHERLANDS": (52.3, 5.6), "SWITZERLAND": (46.8, 8.2), "ITALY": (44.0, 11.0), "ENGLISH CHANNEL": (50.1, -2.6)}
def load(path):
    D = json.load(open(path)); out = []
    for f in D["features"]:
        nm = f["properties"]["NAME"]; g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for P in polys:
            ring = np.array(P[0])
            if ring[:, 0].max() < -30 or ring[:, 0].min() > 45 or ring[:, 1].max() < 30 or ring[:, 1].min() > 72: continue
            out.append((nm, [gpx(la, lo) for lo, la in ring]))
    return out
def render(polys, t, dur):
    g0 = MR.cam_at([(0, 49.35, -0.75, 2600), (6.5, 49.22, -0.66, 1500), (12.6, 49.13, -0.68, 1000)], GAP_T)   # gap's view at GAP_T
    u = ez(cl((t - 0.9) / (dur - 0.9)))
    lat = 48.5 + (g0[0] - 48.5) * u; lon = 2.0 + (g0[1] - 2.0) * u
    vw = math.exp(math.log(60000) + (math.log(g0[2]) - math.log(60000)) * u)
    cx, cy = gpx(lat, lon); s = W / vw; vh = vw * H / W
    S = lambda p: ((p[0] - cx) * s + W / 2, (p[1] - cy) * s + H / 2)
    img = Image.new("RGBA", (W, H), (34, 72, 112, 255)); d = ImageDraw.Draw(img)
    for nm, ring in polys:
        pts = [S(p) for p in ring]
        xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) < -50 or min(xs) > W + 50 or max(ys) < -50 or min(ys) > H + 50: continue
        c = COL.get(nm, (196, 190, 172)); d.polygon(pts, fill=c)
    sh = img.copy()
    for nm, ring in polys:
        pts = [S(p) for p in ring]
        if len(pts) > 2: d.line(pts + [pts[0]], fill=(255, 255, 255, 230), width=3 if nm != "France" else 5, joint="curve")
    # France glows once the zoom starts
    fa = cl((t - 0.3) / 0.5) * (1 - cl((u - 0.5) / 0.3))
    if fa > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        for nm, ring in polys:
            if nm == "France": dl.line([S(p) for p in ring] + [S(ring[0])], fill=(255, 200, 60, int(255 * fa)), width=9, joint="curve")
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(3)))
    la = 1 - cl((u - 0.25) / 0.25)
    for nm, ll in NAMES.items():
        p = S(gpx(*ll)); big = nm == "FRANCE"
        shadow_text(img, p, nm, font("Anton-Regular.ttf" if big else "Oswald.ttf", (64 if big else 34) if nm != "ENGLISH CHANNEL" else 30),
                    (255, 235, 140) if big else ((200, 225, 255) if nm == "ENGLISH CHANNEL" else (40, 40, 40)), alpha=la * (1 if big else 0.9), sh=2 if not big else 4)
    # Normandy pin
    pa = cl((t - 0.6) / 0.3); p = S(gpx(49.2, -0.6))
    if pa > 0:
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); r = 14 * (1 + 0.8 * (1 - ez(pa)))
        pr = (t * 1.3) % 1; R_ = 18 + 70 * pr
        dl.ellipse([p[0] - R_, p[1] - R_, p[0] + R_, p[1] + R_], outline=(255, 255, 255, int(220 * (1 - pr))), width=4)
        dl.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(230, 50, 40, 255), outline=(255, 255, 255, 255), width=4); img.alpha_composite(lay)
        shadow_text(img, (p[0], p[1] - 60), "NORMANDY", font("Anton-Regular.ttf", 60), (255, 255, 255), alpha=pa * (1 - cl((u - 0.6) / 0.3)))
    shadow_text(img, (W / 2, 90), "13 JUNE 1944", font("Anton-Regular.ttf", 78), alpha=ez(cl(t / 0.5)))
    shadow_text(img, (W / 2, 160), "ONE WEEK AFTER D-DAY", font("Oswald.ttf", 36), (230, 230, 230), alpha=ez(cl((t - 0.3) / 0.5)))
    out = img.convert("RGB")
    # last frames dissolve into the relief map's matching frame (rendered by maprender at GAP_T)
    if u > 0.42:
        g = MR.SHOTS["gap"](GAP_T, 12.6); out = Image.blend(out, g, ez((u - 0.42) / 0.5) ** 0.6 if u < 0.92 else 1.0)
    return out
if __name__ == "__main__":
    P = load(sys.argv[1]); od = sys.argv[2]; n = int(sys.argv[3]); os.makedirs(od, exist_ok=True)
    only = [int(x) for x in sys.argv[4].split(",")] if len(sys.argv) > 4 else range(n)
    for i in only: render(P, i / 24, (n - 1) / 24).save(f"{od}/f{i + 1:04d}.jpg", quality=92)
