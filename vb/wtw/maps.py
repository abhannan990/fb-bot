"""Real-map shots (Natural Earth, public domain) for WTW ep1. Data: DATA dir with ne_50m_admin_0_countries.geojson + adm1.geojson."""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from gfx import *
DATA = os.environ.get("WTW_DATA", "/tmp/wtw/data")
def merc(lat, lon):
    x = (lon + 180) / 360; y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2
    return x * 100000, y * 100000
_C = {}
def countries():
    if "c" in _C: return _C["c"]
    D = json.load(open(f"{DATA}/ne_50m_admin_0_countries.geojson")); out = []
    for f in D["features"]:
        nm = f["properties"]["NAME"]; g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for P in polys:
            ring = np.array(P[0])
            if ring[:, 0].max() < -30 or ring[:, 0].min() > 70 or ring[:, 1].max() < 25 or ring[:, 1].min() > 75: continue
            out.append((nm, [merc(la, lo) for lo, la in ring]))
    _C["c"] = out; return out
def regions():
    if "r" in _C: return _C["r"]
    D = json.load(open(f"{DATA}/adm1.geojson")); out = []
    for f in D["features"]:
        nm = f["properties"]["name"]; a3 = f["properties"]["adm0_a3"]; g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
        for P in polys: out.append((a3, nm, [merc(la, lo) for lo, la in np.array(P[0])]))
    _C["r"] = out; return out

class Cam:
    def __init__(s, lat, lon, vw): s.cx, s.cy = merc(lat, lon); s.s = W / vw
    def __call__(s, p): return ((p[0] - s.cx) * s.s + W / 2, (p[1] - s.cy) * s.s + H / 2)
def camlerp(a, b, u):   # a, b = (lat, lon, viewwidth) ; log zoom
    return Cam(lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.exp(lerp(math.log(a[2]), math.log(b[2]), u)))

SEA = (22, 34, 48); LANDC = (64, 70, 76); EDGE = (120, 130, 138)
def base(cam, hi=None, hi_a=1.0, glow=None):
    img = Image.new("RGBA", (W, H), (*SEA, 255)); d = ImageDraw.Draw(img)
    # graticule
    for lo in range(-30, 75, 5):
        pts = [cam(merc(la, lo)) for la in range(30, 75, 5)]; d.line(pts, fill=(40, 54, 70, 255), width=1)
    for la in range(30, 75, 5):
        pts = [cam(merc(la, lo)) for lo in range(-30, 75, 5)]; d.line(pts, fill=(40, 54, 70, 255), width=1)
    order = sorted(countries(), key=lambda r: 1 if (hi and r[0] in hi) else 0)
    for nm, ring in order:
        pts = [cam(p) for p in ring]; xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
        if max(xs) < -50 or min(xs) > W + 50 or max(ys) < -50 or min(ys) > H + 50 or len(pts) < 3: continue
        col = LANDC
        if hi and nm in hi: col = tuple(int(lerp(LANDC[i], hi[nm][i], hi_a)) for i in range(3))
        d.polygon(pts, fill=(*col, 255), outline=(*EDGE, 255))
    return img

def glow_line(img, pts, col, width=6, blur=8, alpha=1.0):
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.line(pts, fill=(*col, int(255 * alpha)), width=width * 3, joint="curve")
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))
    dl = ImageDraw.Draw(img); dl.line(pts, fill=(*col, int(255 * alpha)), width=width, joint="curve")

def pin(img, p, t, col=RED, r=14):
    d = ImageDraw.Draw(img); pr = (t * 1.2) % 1; R_ = r + 60 * pr
    d.ellipse([p[0] - R_, p[1] - R_, p[0] + R_, p[1] + R_], outline=(*col, int(230 * (1 - pr))), width=4)
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(*col, 255), outline=(255, 255, 255, 255), width=4)

SUMY_FRONT = (51.30, 34.20)   # Sumy region border sector (roughly the north-east border of the oblast)
# ---------- S08: modern Europe -> Ukraine -> Sumy region on the Russian border
def m_zoom(t, dur):
    A = (50.0, 18.0, 26000); B = (49.0, 31.5, 9500); C = (51.0, 34.0, 2600)
    u1 = ez(t / (dur * 0.45)); u2 = ez((t - dur * 0.5) / (dur * 0.42))
    cam = camlerp(A, B, u1) if u2 <= 0 else camlerp(B, C, u2)
    img = base(cam, {"Ukraine": (98, 112, 88)}, ez(t / 0.8))
    d = ImageDraw.Draw(img)
    # Ukraine outline glow
    for nm, ring in countries():
        if nm == "Ukraine": glow_line(img, [cam(p) for p in ring] + [cam(ring[0])], AMB, 4, 6, ez(t / 0.8))
    # Sumy oblast + Russia border
    ra = ez((t - dur * 0.55) / 0.6)
    if ra > 0:
        for a3, nm, ring in regions():
            if nm == "Sumy":
                lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon([cam(p) for p in ring], fill=(*RED, int(90 * ra)))
                img.alpha_composite(lay); glow_line(img, [cam(p) for p in ring] + [cam(ring[0])], RED, 5, 8, ra)
    la = 1 - ez((t - dur * 0.35) / 0.4)
    for s_, ll, big in (("UKRAINE", (49.0, 31.2), True), ("RUSSIA", (53.5, 40.0), False), ("BELARUS", (53.4, 28.0), False), ("POLAND", (52.0, 19.5), False), ("GERMANY", (51.0, 10.4), False)):
        p = cam(merc(*ll)); txt(img, p, s_, font("Anton-Regular.ttf" if big else "Oswald.ttf", 80 if big else 38), AMB if big else (200, 205, 210), la if not big else 1 - ez((t - dur * 0.75) / 0.3))
    if ra > 0:
        for s_, ll in (("SUMY REGION", (50.75, 33.6)), ("RUSSIA", (52.2, 36.6))):
            p = cam(merc(*ll)); txt(img, p, s_, font("Anton-Regular.ttf", 64 if s_ == "SUMY REGION" else 70), WHITE if s_ == "SUMY REGION" else (235, 190, 185), ra)
        pin(img, cam(merc(*SUMY_FRONT)), t)
    mt(img, (W / 2, 120), "NORTH-EAST UKRAINE", "Oswald.ttf", 44, WHITE, t - dur * 0.5, "type", 0.6, dur - t)
    return img

# ---------- S36: 1,000-prisoner swap through Belarus
def m_swap(t, dur):
    cam = camlerp((52.0, 31.0, 5200), (52.3, 30.0, 4400), ez(t / dur))
    img = base(cam, {"Ukraine": (98, 112, 88), "Belarus": (110, 100, 70), "Russia": (90, 70, 70)}, 1)
    for s_, ll in (("UKRAINE", (50.95, 32.3)), ("BELARUS", (52.6, 26.6)), ("RUSSIA", (54.0, 36.0))):
        txt(img, cam(merc(*ll)), s_, font("Anton-Regular.ttf", 56), (235, 235, 225), ez(t / 0.5))
    # two streams of dots meeting at a point in Belarus near the border
    meet = cam(merc(51.9, 29.6)); ua = cam(merc(50.45, 30.52)); ru = cam(merc(54.6, 33.0))
    d = ImageDraw.Draw(img); n = 26
    for k in range(n):
        ph = (t * 0.45 + k / n) % 1
        for a_, b_, col in ((ua, meet, (120, 200, 255)), (meet, ru, (255, 120, 110)), (ru, meet, (255, 120, 110)), (meet, ua, (120, 200, 255))):
            pass
    for k in range(n):
        ph = ((t * 0.5 + k / n) % 1)
        # blue dots: Ukrainians coming home  (Russia -> meet -> Ukraine)
        p = (lerp(ru[0], meet[0], ph * 2), lerp(ru[1], meet[1], ph * 2)) if ph < 0.5 else (lerp(meet[0], ua[0], ph * 2 - 1), lerp(meet[1], ua[1], ph * 2 - 1))
        d.ellipse([p[0] - 7, p[1] - 7, p[0] + 7, p[1] + 7], fill=(110, 190, 255, 255))
        ph2 = (ph + 0.5 / n) % 1
        q = (lerp(ua[0], meet[0], ph2 * 2), lerp(ua[1], meet[1], ph2 * 2)) if ph2 < 0.5 else (lerp(meet[0], ru[0], ph2 * 2 - 1), lerp(meet[1], ru[1], ph2 * 2 - 1))
        d.ellipse([q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7], fill=(255, 120, 100, 255))
    pin(img, meet, t, AMB, 12)
    n_ = int(1000 * eo((t - 0.4) / (dur * 0.6)))
    band = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(band).rectangle([0, 0, W, 330], fill=(8, 10, 14, 150)); img.alpha_composite(band)
    mt(img, (W / 2, 140), f"{n_:,}", "Anton-Regular.ttf", 150, AMB, t - 0.3, "slam", 0.3, dur - t)
    mt(img, (W / 2, 262), "PRISONERS OF WAR SWAPPED", "Oswald.ttf", 50, WHITE, t - 0.7, "rise", 0.4, dur - t)
    tag(img, (60, H - 360), "UKRAINIANS GOING HOME", t - 1.6, dur - t, (110, 190, 255), 30)
    tag(img, (60, H - 290), "RUSSIANS GOING HOME", t - 1.9, dur - t, (255, 120, 100), 30)
    tag(img, (meet[0] + 40, meet[1] + 30), "SWAP IN BELARUS", t - 1.2, dur - t, AMB, 32)
    return img
