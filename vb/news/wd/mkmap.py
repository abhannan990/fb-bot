"""Paper staff map (Normandy -> Aachen) for the wd3d maptable set. Out wd3d/assets/map.png (2048x1536) + route px in wd/route.json."""
import json, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
W, H = 2048, 1536; LAT0, LON0, VW = 49.9, 2.7, 11.5   # centre, view width in degrees of longitude
def merc(la, lo): return lo, math.degrees(math.log(math.tan(math.radians(45 + la / 2))))
cx, cy = merc(LAT0, LON0); S = W / VW
def P(la, lo): x, y = merc(la, lo); return ((x - cx) * S + W / 2, -(y - cy) * S + H / 2)
img = Image.new("RGB", (W, H), (196, 206, 205)); d = ImageDraw.Draw(img)
D = json.load(open("/tmp/wtw/data/ne_50m_admin_0_countries.geojson"))
for f in D["features"]:
    g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
    for poly in polys:
        pts = [P(la, lo) for lo, la in poly[0]]
        if max(p[0] for p in pts) < -50 or min(p[0] for p in pts) > W + 50 or max(p[1] for p in pts) < -50 or min(p[1] for p in pts) > H + 50: continue
        d.polygon(pts, fill=(226, 214, 184), outline=(120, 100, 76))
        d.line(pts + [pts[0]], fill=(110, 92, 70), width=3)
# grid + paper texture
for lo in range(-4, 11): d.line([P(la, lo) for la in (46, 53)], fill=(150, 140, 120), width=1)
for la in range(46, 54): d.line([P(la, lo) for lo in (-6, 12)], fill=(150, 140, 120), width=1)
a = np.asarray(img).astype(np.float32); rng = np.random.default_rng(3)
n = rng.normal(0, 7, (H // 4, W // 4)); n = np.array(Image.fromarray(n.astype(np.float32)).resize((W, H), Image.BILINEAR))
a += n[..., None]; a *= (0.92 + 0.08 * np.clip(1 - ((np.mgrid[0:H, 0:W][1] / W - .5) ** 2 + (np.mgrid[0:H, 0:W][0] / H - .5) ** 2) * 1.6, 0, 1))[..., None]
img = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(img)
F = lambda s: ImageFont.truetype("/home/user/wtw/vb/news/wd3d/fonts/Oswald.ttf", s)
for nm, la, lo in [("FRANCE", 47.6, 1.8), ("BELGIUM", 50.7, 4.6), ("GERMANY", 51.3, 7.6), ("ENGLAND", 51.5, -1.3), ("NETH.", 52.2, 5.6)]:
    x, y = P(la, lo); d.text((x, y), nm, font=F(60), fill=(110, 92, 70), anchor="mm")
d.text(P(50.15, -0.6), "ENGLISH CHANNEL", font=F(44), fill=(90, 110, 120), anchor="mm")
route = [(49.12, -1.09), (48.72, -0.17), (48.55, 1.2), (48.6, 2.48), (49.6, 3.4), (50.45, 3.95), (50.63, 5.57), (50.77, 6.23)]
marks = {"VILLIERS-FOSSARD": (49.15, -1.05), "FROMENTAL": (48.72, -0.17), "MONS": (50.45, 3.95), "STOLBERG": (50.77, 6.23)}
img.save("/home/user/wtw/vb/news/wd3d/assets/map.png")
json.dump(dict(route=[[round(c) for c in P(*p)] for p in route], marks={k: [round(c) for c in P(*v)] for k, v in marks.items()}), open("/home/user/wtw/vb/news/wd/route.json", "w"))
print(open("/home/user/wtw/vb/news/wd/route.json").read())
