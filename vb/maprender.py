"""Animated Kingsmap-style map shots. python vb/maprender.py SHOT OUTDIR [fps] [w h] -> OUTDIR/f_00001.png ...
Base: vb/map/base.png (vb/mapbase.py). Everything drawn by code: labels, arrows that draw themselves, zones, unit flags."""
import json, math, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.abspath(__file__)); FD = f"{R}/../reels3/tiger/fonts"
BASE = Image.open(f"{R}/map/base.png").convert("RGB"); LAND = Image.open(f"{R}/map/land.png").convert("L"); G = json.load(open(f"{R}/map/base.json"))
def px(lat, lon):
    n = 2 ** G["z"]; x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return ((x - G["x0"]) * 256 * G["scale"], (y - G["y0"]) * 256 * G["scale"])
ez = lambda t: t * t * (3 - 2 * t)
cl = lambda t: max(0.0, min(1.0, t))
def font(n, s): return ImageFont.truetype(f"{FD}/{n}", s)
def lerp(a, b, t): return a + (b - a) * t
def cam_at(keys, t):
    """keys: [(t, lat, lon, width_px_of_base_visible)] -> eased"""
    if t <= keys[0][0]: return keys[0][1:]
    for a, b in zip(keys, keys[1:]):
        if t <= b[0]:
            u = ez((t - a[0]) / (b[0] - a[0])); return tuple(lerp(x, y, u) for x, y in zip(a[1:], b[1:]))
    return keys[-1][1:]
def union_jack(w, h):
    im = Image.new("RGB", (w, h), (1, 33, 105)); d = ImageDraw.Draw(im)
    for a, b in [((0, 0), (w, h)), ((0, h), (w, 0))]: d.line([a, b], fill=(255, 255, 255), width=int(h * 0.3)); d.line([a, b], fill=(200, 16, 46), width=int(h * 0.1))
    d.rectangle([w / 2 - h * 0.17, 0, w / 2 + h * 0.17, h], fill=(255, 255, 255)); d.rectangle([0, h / 2 - h * 0.17, w, h / 2 + h * 0.17], fill=(255, 255, 255))
    d.rectangle([w / 2 - h * 0.1, 0, w / 2 + h * 0.1, h], fill=(200, 16, 46)); d.rectangle([0, h / 2 - h * 0.1, w, h / 2 + h * 0.1], fill=(200, 16, 46)); return im
def german_cross(w, h):
    im = Image.new("RGB", (w, h), (60, 62, 58)); d = ImageDraw.Draw(im); c = (w / 2, h / 2); a = h * 0.36; b = h * 0.1
    d.rectangle([c[0] - a, c[1] - b - 4, c[0] + a, c[1] + b + 4], fill=(255, 255, 255)); d.rectangle([c[0] - b - 4, c[1] - a, c[0] + b + 4, c[1] + a], fill=(255, 255, 255))
    d.rectangle([c[0] - a + 4, c[1] - b, c[0] + a - 4, c[1] + b], fill=(10, 10, 10)); d.rectangle([c[0] - b, c[1] - a + 4, c[0] + b, c[1] + a - 4], fill=(10, 10, 10)); return im
FLAGS = {"uk": union_jack(96, 56), "de": german_cross(96, 56)}
def shadow_text(img, xy, txt, f, fill=(255, 255, 255), anchor="mm", sh=4, alpha=1.0):
    if alpha <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.text((xy[0] + sh * 0.6, xy[1] + sh), txt, font=f, fill=(0, 0, 0, int(170 * alpha)), anchor=anchor)
    lay = lay.filter(ImageFilter.GaussianBlur(sh * 0.8)); d = ImageDraw.Draw(lay)
    d.text(xy, txt, font=f, fill=(*fill, int(255 * alpha)), anchor=anchor, stroke_width=2, stroke_fill=(20, 20, 20, int(200 * alpha)))
    img.alpha_composite(lay)
def arrow(img, pts, prog, col, width=22, alpha=1.0):
    """pts screen coords polyline (smoothed); draws first prog fraction with a head"""
    if prog <= 0 or alpha <= 0: return
    P = np.array(pts, float); seg = np.linalg.norm(np.diff(P, axis=0), axis=1); L = seg.sum(); cut = L * prog
    out = [tuple(P[0])]; acc = 0
    for i, s in enumerate(seg):
        if acc + s >= cut: u = (cut - acc) / s; out.append(tuple(P[i] + (P[i + 1] - P[i]) * u)); break
        out.append(tuple(P[i + 1])); acc += s
    if len(out) < 2: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    tip = np.array(out[-1]); back = np.array(out[-2]); k = len(out) - 2
    while np.linalg.norm(tip - back) < width * 1.6 and k > 0: k -= 1; back = np.array(out[k])
    dv = tip - back; dv /= (np.linalg.norm(dv) + 1e-6); nv = np.array([-dv[1], dv[0]])
    hl, hw = width * 2.0, width * 1.5; base = tip - dv * hl
    body = out[:-1] + [tuple(base)]
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0)); ds = ImageDraw.Draw(sh)
    ds.line([(x + 5, y + 7) for x, y in body], fill=(0, 0, 0, int(120 * alpha)), width=width + 6, joint="curve")
    ds.polygon([tuple(tip + (5, 7)), tuple(base + nv * hw + (5, 7)), tuple(base - nv * hw + (5, 7))], fill=(0, 0, 0, int(120 * alpha)))
    img.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
    d.line(body, fill=(255, 255, 255, int(255 * alpha)), width=width + 8, joint="curve")
    d.polygon([tuple(tip + dv * 5), tuple(base + nv * (hw + 5) - dv * 3), tuple(base - nv * (hw + 5) - dv * 3)], fill=(255, 255, 255, int(255 * alpha)))
    d.line(body, fill=(*col, int(255 * alpha)), width=width, joint="curve")
    d.polygon([tuple(tip), tuple(base + nv * hw), tuple(base - nv * hw)], fill=(*col, int(255 * alpha)))
    img.alpha_composite(lay)
def smooth_path(pts, n=60):
    """Catmull-Rom through lat/lon points"""
    P = [np.array(p, float) for p in pts]; P = [P[0]] + P + [P[-1]]; out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for k in range(n):
            t = k / n; out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (-p0 + 3 * p1 - 3 * p2 + p3) * t ** 3))
    out.append(P[-2]); return out
# ------------------------------------------------------------------ shots
W, H = 1920, 1080
SHOTS = {}
def shot(f): SHOTS[f.__name__] = f; return f
TOWNS = {"CAEN": (49.183, -0.370), "BAYEUX": (49.277, -0.703), "VILLERS-BOCAGE": (49.080, -0.655), "TILLY": (49.176, -0.622), "CAUMONT": (49.090, -0.800),
         "ST-LO": (49.116, -1.091), "CHERBOURG": (49.640, -1.620), "LIVRY": (49.105, -0.770)}
BEACH = {"GOLD": (49.345, -0.56), "JUNO": (49.335, -0.40), "SWORD": (49.30, -0.27), "OMAHA": (49.37, -0.87), "UTAH": (49.42, -1.18)}
@shot
def gap(t, dur):
    """13 June 1944: the hole in the German line and the British hook to Villers-Bocage"""
    keys = [(0, 49.35, -0.75, 2600), (6.5, 49.22, -0.66, 1500), (dur, 49.13, -0.68, 1000)]
    lat, lon, vw = cam_at(keys, t); cx, cy = px(lat, lon); vh = vw * H / W
    crop = BASE.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.LANCZOS)
    img = crop.convert("RGBA"); sx = W / vw
    S = lambda la, lo: ((px(la, lo)[0] - (cx - vw / 2)) * sx, (px(la, lo)[1] - (cy - vh / 2)) * sx)
    # beachhead (blue) appears first
    a = ez(cl(t / 1.2))
    bh = smooth_path([(49.42, -1.30), (49.30, -1.10), (49.25, -0.98), (49.22, -0.80), (49.20, -0.68), (49.205, -0.55), (49.218, -0.45), (49.228, -0.37), (49.245, -0.30), (49.28, -0.18)], 12)   # Caen (49.183) stays OUTSIDE: it was still German
    poly = [S(*p) for p in bh] + [S(49.6, -0.10), S(49.6, -1.40)]
    land = LAND.crop((int(cx - vw / 2), int(cy - vh / 2), int(cx + vw / 2), int(cy + vh / 2))).resize((W, H), Image.BILINEAR)
    m = Image.new("L", img.size, 0); ImageDraw.Draw(m).polygon(poly, fill=int(95 * a)); m = Image.fromarray((np.asarray(m, np.float32) * np.asarray(land, np.float32) / 255).astype(np.uint8))
    lay = Image.new("RGBA", img.size, (40, 90, 210, 0)); lay.putalpha(m); img.alpha_composite(lay)
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).line([S(*p) for p in bh][3:-3], fill=(60, 120, 255, int(230 * a)), width=7, joint="curve"); img.alpha_composite(lay)
    shadow_text(img, S(49.27, -0.95), "ALLIED BEACHHEAD", font("Oswald.ttf", 34), (170, 205, 255), alpha=a * (1 - cl((t - 5) / 1)))
    # German line (red) with a GAP near Caumont
    a2 = ez(cl((t - 4.6) / 1.0))
    for seg in ([(49.222, -0.30), (49.212, -0.40), (49.19, -0.50), (49.175, -0.58), (49.16, -0.66)], [(49.15, -0.92), (49.14, -1.05), (49.17, -1.20), (49.25, -1.35)]):
        sp = [S(*p) for p in smooth_path(seg, 12)]
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); d.line(sp, fill=(200, 30, 30, int(235 * a2)), width=9, joint="curve")
        for k in range(0, len(sp) - 1, 3): d.ellipse([sp[k][0] - 7, sp[k][1] - 7, sp[k][0] + 7, sp[k][1] + 7], fill=(200, 30, 30, int(235 * a2)))
        img.alpha_composite(lay)
    # GAP label pulses
    g = ez(cl((t - 6.0) / 0.6))
    if g > 0:
        p = S(49.15, -0.79); r = 60 + 10 * math.sin(t * 6)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([p[0] - r, p[1] - r * 0.6, p[0] + r, p[1] + r * 0.6], outline=(255, 220, 60, int(255 * g)), width=6); img.alpha_composite(lay)
        shadow_text(img, (p[0], p[1] - r * 0.6 - 34), "A GAP", font("Anton-Regular.ttf", 54), (255, 220, 60), alpha=g)
    # towns
    for i, (n, ll) in enumerate(TOWNS.items()):
        al = ez(cl((t - 0.3 - i * 0.12) / 0.5)); p = S(*ll)
        if not (-50 < p[0] < W + 50 and -50 < p[1] < H + 50): continue
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay); big = n == "VILLERS-BOCAGE"
        rr = 11 if big else 7; d.ellipse([p[0] - rr, p[1] - rr, p[0] + rr, p[1] + rr], fill=(255, 255, 255, int(255 * al)), outline=(20, 20, 20, int(255 * al)), width=3); img.alpha_composite(lay)
        shadow_text(img, (p[0], p[1] - 30), n, font("Oswald.ttf", 44 if big else 32), (255, 235, 140) if big else (255, 255, 255), alpha=al)
    for n, ll in BEACH.items():
        p = S(*ll); shadow_text(img, p, n, font("Oswald.ttf", 26), (200, 225, 255), alpha=0.8 * a)
    # British hook through the gap (draws itself), unit flag rides the tip
    path = smooth_path([(49.255, -0.72), (49.20, -0.80), (49.13, -0.80), (49.095, -0.73), (49.083, -0.672)], 30)
    pr = ez(cl((t - 7.6) / 3.0)); sp = [S(*p) for p in path]
    arrow(img, sp, pr, (40, 110, 230), 20)
    if pr > 0:
        k = min(len(sp) - 1, int(pr * (len(sp) - 1))); fx, fy = sp[k]; fl = FLAGS["uk"]
        img.alpha_composite(fl.convert("RGBA"), (int(fx - 48), int(fy - 110))); shadow_text(img, (fx, fy - 128), "7TH ARMOURED", font("Oswald.ttf", 28))
    # German Tiger company waiting at the edge
    tg = ez(cl((t - 11.0) / 0.6))
    if tg > 0:
        p = S(49.10, -0.60); fl = FLAGS["de"].convert("RGBA"); fl.putalpha(int(255 * tg)); img.alpha_composite(fl, (int(p[0] - 48), int(p[1] - 28)))
        shadow_text(img, (p[0], p[1] - 52), "TIGER TANKS", font("Oswald.ttf", 30), (255, 130, 120), alpha=tg)
    # date card
    shadow_text(img, (W / 2, 90), "13 JUNE 1944", font("Anton-Regular.ttf", 78), alpha=ez(cl(t / 0.6)) * (1 - cl((t - 3.2) / 0.6)))
    shadow_text(img, (W / 2, 160), "NORMANDY, ONE WEEK AFTER D-DAY", font("Oswald.ttf", 36), (230, 230, 230), alpha=ez(cl((t - 0.4) / 0.6)) * (1 - cl((t - 3.2) / 0.6)))
    # vignette
    return img.convert("RGB")
if __name__ == "__main__":
    name, out = sys.argv[1], sys.argv[2]; fps = int(sys.argv[3]) if len(sys.argv) > 3 else 24; dur = float(sys.argv[4]) if len(sys.argv) > 4 else 9.0
    only = sys.argv[5] if len(sys.argv) > 5 else None
    os.makedirs(out, exist_ok=True)
    if only:
        for tt in only.split(","): SHOTS[name](float(tt), dur).save(f"{out}/still_{tt}.jpg", quality=90)
    else:
        for i in range(int(dur * fps)): SHOTS[name](i / fps, dur).save(f"{out}/f_{i + 1:05d}.png")
