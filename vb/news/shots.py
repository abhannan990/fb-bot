"""Daily military news: 2D motion-graphic + map shot library (PIL). Every shot: f(t, dur, **p) -> RGBA 1920x1080.
Look: dark 'war-room desk' slate, amber highlight, cyan data, neutral grey for every side (no colour favours a country)."""
import math, os, sys, json
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "wtw"))
from gfx import *
CY = (90, 205, 235); GREY = (150, 156, 162); DK = (10, 13, 18); PAPER = (236, 232, 220); POST = (196, 28, 32)
A = "Anton-Regular.ttf"; O = "Oswald.ttf"; M = "PermanentMarker-Regular.ttf"; BO = "BlackOpsOne-Regular.ttf"; CV = "Caveat.ttf"
_K = {}
def cached(k, fn):
    if k not in _K: _K[k] = fn()
    return _K[k]
def rgba(c, a=255): return (*c[:3], int(a))

# ---------------- backgrounds: each story has its own tint, grid drifts, dust floats
TINT = {"s1": (24, 30, 44), "s2": (30, 30, 26), "s3": (22, 32, 36), "s4": (26, 24, 34), "s5": (34, 28, 24), "s5b": (24, 30, 30), "s6": (30, 26, 26), "s7": (24, 30, 44)}
def bg(t, tint=(24, 30, 44), seed=1, grid=True):
    def mk():
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.sqrt(((xx - W * 0.5) / W) ** 2 + ((yy - H * 0.45) / H) ** 2)
        g = np.clip(1.25 - r * 1.3, 0.25, 1.2)[..., None] * np.array(tint, np.float32)[None, None]
        return Image.fromarray(np.clip(g, 0, 255).astype(np.uint8)).convert("RGBA")
    img = cached(("bg", tint), mk).copy()
    d = ImageDraw.Draw(img)
    if grid:
        off = (t * 22 + seed * 37) % 80
        for x in np.arange(-80 + off, W + 80, 80): d.line([(x, 0), (x, H)], fill=(255, 255, 255, 10), width=1)
        for y in np.arange(-80 + off * 0.6, H + 80, 80): d.line([(0, y), (W, y)], fill=(255, 255, 255, 10), width=1)
    rng = np.random.default_rng(seed)
    for k in range(40):
        x = (rng.uniform(0, W) + t * rng.uniform(8, 30)) % W; y = (rng.uniform(0, H) - t * rng.uniform(5, 20)) % H; r = rng.uniform(1, 3)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(20, 70))))
    return img

def label(img, xy, s, u, left=99, col=AMB, size=34, kind="slide_l"): tag(img, xy, s, u, left, col, size, kind)
def source(img, s, u, left):
    """source chip bottom-right, every story"""
    if u < 0 or left <= 0: return
    a = min(1, u / 0.3) * min(1, left / 0.3); f = font(O, 26); w = f.getlength("SOURCE: " + s) + 40
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rounded_rectangle([W - 60 - w, 40, W - 60, 88], 6, fill=(8, 10, 14, 200), outline=(*CY, 200), width=2)
    d.text((W - 60 - w + 20, 64), "SOURCE: ", font=f, fill=(*CY, 255), anchor="lm")
    d.text((W - 60 - w + 20 + f.getlength("SOURCE: "), 64), s, font=f, fill=(*WHITE, 255), anchor="lm")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(lay)

def stamp(img, xy, s, u, col=RED, size=120, rot=-8, box=True):
    """rubber stamp: slams in big + rotated, ink texture"""
    if u < 0: return
    size = min(size, 1400 / (0.75 * max(1, len(s))))
    p = eob(u / 0.22, 2.4); sc = 1.9 - 0.9 * p; a = min(1, u / 0.08)
    f = font(BO, int(size)); tw = int(f.getlength(s)) + 60; th = int(size * 1.35)
    lay = Image.new("RGBA", (tw + 20, th + 20), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if box: d.rounded_rectangle([10, 10, tw + 10, th + 10], 14, outline=rgba(col), width=10)
    d.text(((tw + 20) / 2, (th + 20) / 2), s, font=f, fill=rgba(col), anchor="mm")
    rng = np.random.default_rng(len(s)); m = (rng.random((lay.size[1], lay.size[0])) > 0.18).astype(np.uint8) * 255
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), Image.fromarray(m).filter(ImageFilter.GaussianBlur(0.6))))
    lay = lay.rotate(rot, expand=True, resample=Image.BICUBIC)
    lay = lay.resize((max(1, int(lay.size[0] * sc)), max(1, int(lay.size[1] * sc))), Image.BICUBIC)
    if a < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a)))
    img.alpha_composite(lay, (int(xy[0] - lay.size[0] / 2), int(xy[1] - lay.size[1] / 2)))

def shadowed(img, lay, xy, blur=18, off=(0, 18), op=150):
    sh = Image.new("RGBA", lay.size, (0, 0, 0, 0)); sh.putalpha(lay.getchannel("A").point(lambda v: int(v * op / 255)))
    pad = blur * 3; big = Image.new("RGBA", (lay.size[0] + 2 * pad, lay.size[1] + 2 * pad), (0, 0, 0, 0)); big.alpha_composite(sh, (pad, pad))
    big = big.filter(ImageFilter.GaussianBlur(blur))
    img.alpha_composite(big, (int(xy[0] - pad + off[0]), int(xy[1] - pad + off[1]))); img.alpha_composite(lay, (int(xy[0]), int(xy[1])))

# ---------------- story opener: big number + headline (the series frame)
def header(t, dur, num="01", title="", sub="", tint=(24, 30, 44), seed=1):
    img = bg(t, tint, seed); d = ImageDraw.Draw(img); left = dur - t
    # sweeping amber bar
    u = eo(t / 0.5); d.rectangle([0, 420, W * u, 432], fill=rgba(AMB))
    mt(img, (190, 330), num, A, 300, AMB, t - 0.05, "slam", 0.3, left, anchor="mm")
    mt(img, (380, 520), title, A, 120, WHITE, t - 0.25, "slide_l", 0.35, left, anchor="lm")
    mt(img, (384, 640), sub, O, 50, (200, 206, 212), t - 0.55, "rise", 0.35, left, anchor="lm")
    mt(img, (390, 300), "MILITARY WORLD TODAY", O, 40, CY, t - 0.4, "type", 0.6, left, anchor="lm")
    return img

# ---------------- maps (Natural Earth, whole world)
DATA = os.environ.get("WTW_DATA", "/tmp/wtw/data")
def merc(lat, lon):
    lat = max(-84, min(84, lat)); x = (lon + 180) / 360; y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2
    return x * 100000, y * 100000
def countries():
    def mk():
        D = json.load(open(f"{DATA}/ne_50m_admin_0_countries.geojson")); out = []
        for f in D["features"]:
            nm = f["properties"]["NAME"]; g = f["geometry"]; polys = g["coordinates"] if g["type"] == "MultiPolygon" else [g["coordinates"]]
            for P in polys:
                ring = np.array(P[0]); xy = np.array([merc(la, lo) for lo, la in ring])
                out.append((nm, xy, xy.min(0), xy.max(0)))
        return out
    return cached("countries", mk)
class Cam:
    def __init__(s, lat, lon, vw): s.cx, s.cy = merc(lat, lon); s.s = W / vw
    def __call__(s, p): return ((p[0] - s.cx) * s.s + W / 2, (p[1] - s.cy) * s.s + H / 2)
    def arr(s, xy): return (xy - np.array([s.cx, s.cy])) * s.s + np.array([W / 2, H / 2])
    def ll(s, lat, lon): return s(merc(lat, lon))
def camlerp(a, b, u): return Cam(lerp(a[0], b[0], u), lerp(a[1], b[1], u), math.exp(lerp(math.log(a[2]), math.log(b[2]), u)))
SEA = (14, 24, 36); LANDC = (52, 60, 68); EDGE = (98, 110, 120)
def mapbase(cam, hi=(), hi_a=1.0, hicol=(150, 135, 95)):
    img = Image.new("RGBA", (W, H), (*SEA, 255)); d = ImageDraw.Draw(img)
    for lo in range(-180, 181, 10):
        d.line([cam.ll(la, lo) for la in range(-80, 81, 10)], fill=(30, 44, 60, 255), width=1)
    for la in range(-80, 81, 10):
        d.line([cam.ll(la, lo) for lo in range(-180, 181, 10)], fill=(30, 44, 60, 255), width=1)
    lo_ = np.array([cam.cx - W / 2 / cam.s, cam.cy - H / 2 / cam.s]); hi_ = np.array([cam.cx + W / 2 / cam.s, cam.cy + H / 2 / cam.s])
    rest, top = [], []
    for nm, xy, mn, mx in countries():
        if (mx < lo_).any() or (mn > hi_).any() or len(xy) < 3: continue
        (top if nm in hi else rest).append((nm, xy))
    for nm, xy in rest + top:
        pts = [tuple(p) for p in cam.arr(xy)]
        col = LANDC if nm not in hi else tuple(int(lerp(LANDC[i], hicol[i], hi_a)) for i in range(3))
        d.polygon(pts, fill=(*col, 255), outline=(*EDGE, 255))
    if top and hi_a > 0:   # one blur for all highlighted rings (USA has dozens of islands)
        lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); rings = []
        for nm, xy in top:
            pts = [tuple(p) for p in cam.arr(xy)] + [tuple(cam.arr(xy)[0])]; rings.append(pts); dl.line(pts, fill=(*AMB, int(255 * hi_a)), width=9, joint="curve")
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(6))); d = ImageDraw.Draw(img)
        for pts in rings: d.line(pts, fill=(*AMB, int(255 * hi_a)), width=3, joint="curve")
    return img
def glow_line(img, pts, col, width=6, blur=8, alpha=1.0):
    if alpha <= 0: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    dl.line(pts, fill=(*col, int(255 * alpha)), width=width * 3, joint="curve")
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(img).line(pts, fill=(*col, int(255 * alpha)), width=width, joint="curve")
def pin(img, p, t, col=AMB, r=14):
    d = ImageDraw.Draw(img); pr = (t * 1.2) % 1; R_ = r + 60 * pr
    d.ellipse([p[0] - R_, p[1] - R_, p[0] + R_, p[1] + R_], outline=(*col, int(230 * (1 - pr))), width=4)
    d.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(*col, 255), outline=(255, 255, 255, 255), width=4)
def km_px(cam, lat, km): return km / (40075 * math.cos(math.radians(lat))) * 100000 * cam.s * (1 / math.cos(math.radians(lat))) * math.cos(math.radians(lat)) / math.cos(math.radians(lat))

def mapshot(t, dur, a=(50, 10, 30000), b=(50, 10, 10000), hi=(), names=(), pins=(), ring=None, arcs=(), title=None, sub=None, spark=None, cnt=None):
    """camera move a->b (lat, lon, view width in merc units); hi = countries lit amber; names = (text, lat, lon, size);
    pins = (lat, lon, label, delay); ring = (lat, lon, km, delay, label); arcs = (lat0, lon0, lat1, lon1, delay, col)"""
    cam = camlerp(a, b, ez(t / dur)); img = mapbase(cam, hi, ez(t / 0.7)); left = dur - t
    for (la0, lo0, la1, lo1, dl, col) in arcs:
        u = eo((t - dl) / 1.1)
        if u <= 0: continue
        p0 = cam.ll(la0, lo0); p1 = cam.ll(la1, lo1); mx = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2 - 0.28 * math.dist(p0, p1))
        pts = [((1 - s) ** 2 * p0[0] + 2 * (1 - s) * s * mx[0] + s * s * p1[0], (1 - s) ** 2 * p0[1] + 2 * (1 - s) * s * mx[1] + s * s * p1[1]) for s in np.linspace(0, u, 40)]
        glow_line(img, pts, col, 5, 8)
        d = ImageDraw.Draw(img); e = pts[-1]; d.ellipse([e[0] - 10, e[1] - 10, e[0] + 10, e[1] + 10], fill=rgba(col))
    if ring:
        la, lo, km, dl, lab = ring; u = eo((t - dl) / 1.2)
        if u > 0:
            c = cam.ll(la, lo); e = cam.ll(la, lo + km / (111.32 * math.cos(math.radians(la)))); r = (e[0] - c[0]) * u
            lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); dl_ = ImageDraw.Draw(lay)
            dl_.ellipse([c[0] - r, c[1] - r * 1.0, c[0] + r, c[1] + r], fill=(*AMB, 45), outline=(*AMB, 255), width=5)
            img.alpha_composite(lay); ImageDraw.Draw(img).line([c, (c[0] + r, c[1])], fill=rgba(WHITE), width=3)
            txt(img, (c[0] + r / 2, c[1] - 30), lab, font(A, 54), WHITE, u)
    for (s_, la, lo, sz) in names:
        p = cam.ll(la, lo); txt(img, p, s_, font(A if sz >= 60 else O, sz), (230, 232, 225), ez((t - 0.2) / 0.5))
    for (la, lo, lab, dl) in pins:
        if t > dl:
            p = cam.ll(la, lo); pin(img, p, t - dl); label(img, (p[0] + 34, p[1] - 20), lab, t - dl - 0.15, left, AMB, 34)
    if title: mt(img, (W / 2, 130), title, A, 96, WHITE, t - 0.3, "drop", 0.35, left)
    if sub: mt(img, (W / 2, 220), sub, O, 46, CY, t - 0.6, "type", 0.6, left)
    return img

# ---------------- objects drawn in code
def postbox_img(scale=1.0):
    """classic British pillar box, front view, 600x1100 at scale 1"""
    w, h = int(600 * scale), int(1100 * scale); im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im); s = scale
    body = POST
    # dome cap
    d.ellipse([20 * s, 0, 580 * s, 220 * s], fill=rgba((170, 22, 26))); d.rectangle([40 * s, 110 * s, 560 * s, 200 * s], fill=rgba((176, 24, 28)))
    d.rectangle([60 * s, 160 * s, 540 * s, 1020 * s], fill=rgba(body))
    # shading columns
    for k in range(60):
        x = 60 * s + k * (480 * s / 60); sh = math.cos((k / 59 - 0.38) * math.pi * 0.95)
        c = tuple(int(v * (0.55 + 0.6 * max(0, sh))) for v in body); d.rectangle([x, 160 * s, x + 480 * s / 60 + 1, 1020 * s], fill=rgba(c))
    d.rectangle([30 * s, 1010 * s, 570 * s, 1100 * s], fill=rgba((120, 16, 20)))
    d.rectangle([40 * s, 200 * s, 560 * s, 230 * s], fill=rgba((140, 18, 22)))
    # slot
    d.rounded_rectangle([150 * s, 300 * s, 450 * s, 350 * s], 10, fill=rgba((20, 8, 8)))
    d.rectangle([140 * s, 280 * s, 460 * s, 296 * s], fill=rgba((150, 20, 24)))
    # plate + door
    d.rounded_rectangle([190 * s, 430 * s, 410 * s, 560 * s], 12, fill=rgba((240, 236, 226)));
    for k in range(4): d.line([(215 * s, (460 + k * 26) * s), (385 * s, (460 + k * 26) * s)], fill=rgba((60, 60, 60)), width=max(1, int(4 * s)))
    d.rounded_rectangle([170 * s, 640 * s, 430 * s, 900 * s], 14, outline=rgba((120, 14, 18)), width=max(2, int(6 * s)))
    txt(im, (300 * s, 760 * s), "ER", font(BO, 90 * s), (236, 190, 70), 1, "mm", 2, False)
    return im
def envelope_img(w=700, h=420, addr=True, stamp_=True, back=False, seed=1):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    pt = paper_tex(w, h, seed).convert("RGBA"); m = Image.new("L", (w, h), 0); ImageDraw.Draw(m).rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=255)
    im.paste(pt, (0, 0), m)
    if back:
        d.polygon([(0, 0), (w / 2, h * 0.55), (w, 0)], outline=rgba((180, 175, 160)), fill=rgba((228, 224, 210))); return im
    if stamp_:
        d.rectangle([w - 150, 24, w - 34, 160], fill=rgba((250, 248, 240)), outline=rgba((200, 196, 185)), width=2)
        d.rectangle([w - 140, 34, w - 44, 150], fill=rgba((150, 40, 60)))
        d.ellipse([w - 120, 60, w - 64, 124], fill=rgba((235, 225, 210)))
        for k in range(5): d.arc([w - 230 + k * 8, 50, w - 90 + k * 8, 170], 200, 330, fill=rgba((40, 40, 50)), width=3)
    if addr:
        f = font(CV, 46); f2 = font(CV, 40)
        d.text((80, 200), "Embassy of the Russian Federation", font=f, fill=rgba((25, 30, 60)))
        d.text((80, 256), "Kensington Palace Gardens", font=f2, fill=rgba((25, 30, 60)))
        d.text((80, 304), "London", font=f2, fill=rgba((25, 30, 60)))
    return im

def s_postbox(t, dur, mode="push", seed=1):
    """mode push: hand pushes envelope into slot (close); drop: a new envelope falls in; wide: box on a street at night"""
    left = dur - t
    img = bg(t, (34, 30, 30), seed, grid=False)
    d = ImageDraw.Draw(img)
    # brick wall + pavement
    for r in range(0, 14):
        y = r * 70 - (t * 6) % 70
        for c in range(-1, 12):
            x = c * 180 + (90 if r % 2 else 0)
            tone = 60 + (hash((r, c)) % 25); d.rectangle([x + 4, y + 4, x + 176, y + 66], fill=(tone + 18, tone - 8, tone - 16, 255))
    d.rectangle([0, 860, W, H], fill=(48, 50, 54, 255))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([W * 0.2, -400, W * 1.1, 700], fill=(255, 200, 140, 70)); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(120)))
    if mode == "wide":
        z = lerp(0.72, 0.8, ez(t / dur)); pb = postbox_img(z); shadowed(img, pb, (W / 2 - pb.size[0] / 2, 960 - pb.size[1]), 26, (30, 10), 120)
        return img
    z = lerp(1.55, 1.68, ez(t / dur)); pb = postbox_img(z); bx = W / 2 - pb.size[0] / 2; by = 980 - pb.size[1] + 260 * z
    shadowed(img, pb, (bx, by), 26, (30, 10), 120)
    sx0, sy0 = bx + 150 * z, by + 300 * z; sw = 300 * z
    if mode == "push":
        u = ez((t - 0.3) / max(0.6, dur * 0.65)); env = envelope_img(560, 340, True, True, False, seed).rotate(0, expand=True)
        env = env.resize((int(sw * 0.96), int(sw * 0.96 * 340 / 560)))
        ey = sy0 - env.size[1] * 0.95 + env.size[1] * 0.98 * u
        # clip: only the part above the slot bottom shows
        crop_h = int(max(0, sy0 + 25 * z - ey))
        if crop_h > 0:
            part = env.crop((0, 0, env.size[0], min(env.size[1], crop_h))); shadowed(img, part, (sx0 + sw * 0.02, ey), 10, (8, 10), 110)
        # hand (simple glove-shape: fingers on top edge)
        if u < 0.98:
            hx, hy = sx0 + sw * 0.35, ey - 40 * z
            hd = ImageDraw.Draw(img); skin = (196, 150, 120, 255)
            hd.rounded_rectangle([hx - 10 * z, hy - 160 * z, hx + 150 * z, hy + 30 * z], 40 * z, fill=(40, 44, 60, 255))
            for k in range(4): hd.rounded_rectangle([hx + k * 34 * z, hy + 10 * z, hx + k * 34 * z + 30 * z, hy + 80 * z], 14 * z, fill=skin)
            hd.rounded_rectangle([hx - 30 * z, hy - 10 * z, hx + 10 * z, hy + 60 * z], 16 * z, fill=skin)
        d2 = ImageDraw.Draw(img); d2.rectangle([sx0 - 10 * z, sy0 + 25 * z, sx0 + sw + 10 * z, sy0 + 60 * z], fill=(150, 20, 24, 255))
    else:   # drop: envelope already in, a second one slides in faster
        u = ez((t - 0.6) / 1.0); env = envelope_img(560, 340, False, True, False, seed + 7).resize((int(sw * 0.96), int(sw * 0.96 * 340 / 560)))
        ey = sy0 - env.size[1] * 0.9 + env.size[1] * u; crop_h = int(max(0, sy0 + 25 * z - ey))
        if crop_h > 0: shadowed(img, env.crop((0, 0, env.size[0], min(env.size[1], crop_h))), (sx0 + sw * 0.02, ey), 10, (8, 10), 110)
        ImageDraw.Draw(img).rectangle([sx0 - 10 * z, sy0 + 25 * z, sx0 + sw + 10 * z, sy0 + 60 * z], fill=(150, 20, 24, 255))
    return img

def s_envelope(t, dur, mode="address", seed=2, words=()):
    """envelope on a desk under a lamp. address: slow push to the address; flip: turns to the back; reply: second envelope slides in"""
    left = dur - t; img = Image.new("RGBA", (W, H), (58, 44, 34, 255))
    wood = cached("wood", lambda: Image.fromarray(np.clip(np.stack([(np.sin(np.linspace(0, 80, W))[None, :] * 9 + np.random.default_rng(3).normal(0, 6, (H, W)) + v) for v in (70, 52, 38)], -1), 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)).convert("RGBA"))
    img = wood.copy()
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([300, -200, 1700, 1000], fill=(255, 220, 160, 80)); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(140)))
    z = lerp(1.0, 1.12, ez(t / dur)) if mode != "address" else lerp(1.0, 1.45, ez(t / dur))
    e = envelope_img(1000, 600, mode != "reply", True, False, seed).resize((int(1000 * z), int(600 * z)))
    e = e.rotate(-4 + 2 * ez(t / dur), expand=True, resample=Image.BICUBIC)
    x = W / 2 - e.size[0] / 2 + (lerp(0, 220, ez(t / dur)) if mode == "address" else 0); y = H / 2 - e.size[1] / 2 + (lerp(0, -40, ez(t / dur)) if mode == "address" else 0)
    shadowed(img, e, (x, y), 24, (20, 30), 150)
    if mode == "reply":
        u = eo((t - 0.5) / 0.7); e2 = envelope_img(900, 540, False, True, False, seed + 3)
        dd = ImageDraw.Draw(e2); dd.text((80, 250), "To: Lt Col B. Tyner", font=font(CV, 54), fill=(25, 30, 60, 255))
        e2 = e2.rotate(7, expand=True, resample=Image.BICUBIC); shadowed(img, e2, (lerp(W + 50, W / 2 - 300, u), 330), 24, (20, 30), 150)
        stamp(img, (W / 2 + 330, 250), "REPLY", t - 1.3, (40, 120, 200), 90, 10)
    for (wt, w, kind) in words: mt(img, (W / 2, 150), w, A, 110, WHITE, t - wt, kind, 0.3, left)
    return img

def s_letter(t, dur, n_lines=12, hl=(), stamp_s=None, seed=5, title=None):
    """typed letter page; lines type out as grey bars (content withheld), highlighted bars carry a label"""
    left = dur - t; img = bg(t, (30, 28, 26), seed, grid=False)
    pw, ph = 980, 1300; pg = paper_tex(pw, ph, seed).convert("RGBA"); d = ImageDraw.Draw(pg)
    d.text((80, 90), "To the Embassy of the Russian Federation", font=font("Oswald.ttf", 36), fill=(40, 40, 46, 255))
    rng = np.random.default_rng(seed); nshow = int(n_lines * eo(t / max(0.5, dur * 0.7)))
    for k in range(nshow):
        y = 190 + k * 62; wln = rng.uniform(0.55, 0.95) * (pw - 160)
        d.rounded_rectangle([80, y, 80 + wln, y + 26], 6, fill=(58, 60, 66, 255))
    for (k, lab, dl) in hl:
        if k < nshow and t > dl:
            y = 190 + k * 62; u = eo((t - dl) / 0.4); d.rectangle([70, y - 10, 70 + (pw - 140) * u, y + 36], fill=(255, 210, 60, 110))
    z = lerp(0.78, 0.86, ez(t / dur)); pg2 = pg.resize((int(pw * z), int(ph * z))).rotate(2.5, expand=True, resample=Image.BICUBIC)
    shadowed(img, pg2, (W / 2 - pg2.size[0] / 2 - 160, 40 - lerp(0, 120, ez(t / dur))), 24, (20, 30), 150)
    for (k, lab, dl) in hl:
        if t > dl + 0.2: label(img, (1260, 260 + hl.index((k, lab, dl)) * 90), lab, t - dl - 0.2, left, AMB, 38)
    if title: mt(img, (1500, 150), title, A, 80, WHITE, t - 0.2, "slam", 0.3, left)
    if stamp_s: stamp(img, (W / 2 - 160, H / 2), stamp_s, t - dur * 0.45, RED, 120)
    txt(img, (W / 2 - 160, H - 40), "ILLUSTRATION · LETTER TEXT NOT PUBLISHED", font(O, 24), (210, 210, 200), 0.7, "mm", 2, False)
    return img

def silhouette_head(w=420, h=520, col=(18, 20, 26)):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.ellipse([w * 0.28, h * 0.05, w * 0.72, h * 0.52], fill=rgba(col)); d.rounded_rectangle([w * 0.42, h * 0.45, w * 0.58, h * 0.62], 10, fill=rgba(col))
    d.pieslice([w * 0.02, h * 0.55, w * 0.98, h * 1.45], 180, 360, fill=rgba(col))
    d.polygon([(w * 0.24, h * 0.2), (w * 0.76, h * 0.2), (w * 0.82, h * 0.27), (w * 0.18, h * 0.27)], fill=rgba(col))   # beret/cap brim
    return im
def s_dossier(t, dur, fields=(), seed=3, stamp_s=None, title="SUBJECT"):
    left = dur - t; img = bg(t, (22, 28, 40), seed)
    cw, ch = 1500, 820; card = Image.new("RGBA", (cw, ch), (232, 228, 214, 255)); d = ImageDraw.Draw(card)
    card.alpha_composite(paper_tex(cw, ch, seed).convert("RGBA"))
    d.rectangle([0, 0, cw, 90], fill=(40, 46, 58, 255)); d.text((40, 45), f"FILE · {title}", font=font(O, 44), fill=(240, 236, 220, 255), anchor="lm")
    d.rectangle([60, 150, 500, 700], fill=(150, 160, 170, 255)); card.alpha_composite(silhouette_head(440, 550, (32, 36, 44)), (60, 150))
    d.text((280, 740), "NO PHOTO USED", font=font(O, 26), fill=(90, 90, 90, 255), anchor="mm")
    for k, (kk, vv) in enumerate(fields):
        u = t - 0.4 - k * 0.45
        if u <= 0: continue
        y = 170 + k * 120; d.text((570, y), kk, font=font(O, 32), fill=(110, 110, 110, 255))
        n = int(len(vv) * cl(u / 0.5)); d.text((570, y + 40), vv[:n], font=font(A, 58), fill=(24, 26, 32, 255))
    z = lerp(0.96, 1.02, ez(t / dur)); c2 = card.resize((int(cw * z), int(ch * z))).rotate(-1.5, expand=True, resample=Image.BICUBIC)
    u = eo(t / 0.4); shadowed(img, c2, (W / 2 - c2.size[0] / 2, H / 2 - c2.size[1] / 2 + 80 * (1 - u)), 30, (20, 30), 160)
    if stamp_s: stamp(img, (W / 2 + 420, H / 2 + 260), stamp_s, t - dur * 0.5, RED, 90, -12)
    return img

def s_bignum(t, dur, value=1000, prefix="", suffix="", label_s="", sub="", col=AMB, dec=0, seed=4, tint=(24, 30, 44), icon=None):
    left = dur - t; img = bg(t, tint, seed); u = eo((t - 0.2) / max(0.6, dur * 0.5)); v = value * u
    s = f"{prefix}{v:,.{dec}f}{suffix}"
    f = font(A, 260); txt(img, (W / 2, H / 2 - 40), s, f, col, min(1, t / 0.2), "mm", 4)
    # ticks ring
    d = ImageDraw.Draw(img)
    for k in range(60):
        a = k / 60 * 2 * math.pi - math.pi / 2; on = k / 60 < u; r0, r1 = 470, 500 if k % 5 else 520
        d.line([(W / 2 + r0 * math.cos(a), H / 2 - 40 + r0 * 0.55 * math.sin(a)), (W / 2 + r1 * math.cos(a), H / 2 - 40 + r1 * 0.55 * math.sin(a))], fill=rgba(col if on else (70, 76, 84)), width=4)
    mt(img, (W / 2, H / 2 + 150), label_s, A, 76, WHITE, t - 0.5, "rise", 0.35, left)
    mt(img, (W / 2, H / 2 + 240), sub, O, 46, (200, 206, 212), t - 0.8, "rise", 0.35, left)
    return img

def s_quote(t, dur, text="", who="", seed=6, tint=(24, 30, 36), side=0, emph=()):
    """quote card: words appear one by one, emphasised words amber"""
    left = dur - t; img = bg(t, tint, seed); words = text.split(); f = font(A, 92)
    lines, cur = [], ""
    for w in words:
        if f.getlength(cur + " " + w) > 1450 and cur: lines.append(cur); cur = w
        else: cur = (cur + " " + w).strip()
    lines.append(cur); n_show = int(len(words) * cl((t - 0.3) / max(0.6, dur * 0.55))) + 1
    y0 = H / 2 - (len(lines) - 1) * 60 - 40; k = 0
    txt(img, (W / 2 - 760, y0 - 120), "“", font(A, 260), AMB, ez(t / 0.3), "mm", 0, False)
    for i, ln in enumerate(lines):
        x = W / 2 - f.getlength(ln) / 2
        for w in ln.split():
            if k < n_show:
                c = AMB if w.strip('.,“”"').lower() in emph else WHITE
                txt(img, (x, y0 + i * 120), w, f, c, cl((n_show - k) / 1.5), "lm", 3)
            x += f.getlength(w + " "); k += 1
    mt(img, (W / 2, y0 + len(lines) * 120 + 40), "— " + who, O, 46, CY, t - 0.5, "slide_l", 0.4, left)
    return img

def s_split(t, dur, l=("", ""), r=("", ""), seed=7):
    left = dur - t; img = bg(t, (26, 28, 32), seed); d = ImageDraw.Draw(img)
    u = eo(t / 0.5); d.line([(W / 2, H / 2 - 400 * u), (W / 2, H / 2 + 400 * u)], fill=rgba(GREY), width=4)
    for k, (who, q) in enumerate((l, r)):
        cx = W / 4 + k * W / 2; uu = t - 0.3 - k * 0.6
        mt(img, (cx, 260), who, A, 70, WHITE, uu, "drop", 0.35, left)
        f = font(O, 54); words = q.split(); lines, cur = [], ""
        for w in words:
            if f.getlength(cur + " " + w) > 760 and cur: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        lines.append(cur)
        for i, ln in enumerate(lines): mt(img, (cx, 420 + i * 76), ln, O, 54, (220, 224, 228), uu - 0.2 - i * 0.12, "rise", 0.35, left)
    txt(img, (W / 2, H - 200), "BOTH SIDES, IN THEIR OWN WORDS", font(O, 34), GREY, ez((t - 1.4) / 0.4), "mm", 2)
    return img

def s_check(t, dur, items=(), known=True, seed=8, head="KNOWN", upto=None):
    left = dur - t; img = bg(t, (24, 28, 34) if known else (30, 28, 30), seed)
    col = (110, 210, 140) if known else GREY
    mt(img, (W / 2, 150), head, A, 120, col, t - 0.05, "slam", 0.3, left)
    for k, it in enumerate(items):
        if upto is not None and k > upto: break
        u = (t - 0.4 - k * 0.35) if upto is None else (9.0 if k < upto else t - 0.3)
        if u <= 0: continue
        y = 330 + k * 150; d = ImageDraw.Draw(img); p = eob(u / 0.3)
        bx = 300; s = 1.4 - 0.4 * p
        d.rounded_rectangle([bx - 40 * s, y - 40 * s, bx + 40 * s, y + 40 * s], 10, outline=rgba(col), width=6)
        if known: d.line([(bx - 22, y), (bx - 4, y + 20), (bx + 28, y - 24)], fill=rgba(col), width=9)
        else: txt(img, (bx, y + 2), "?", font(A, 70), col, 1, "mm", 0, False)
        mt(img, (400, y), it, O, 58, WHITE, u, "slide_l", 0.3, left, anchor="lm")
    return img

def jet_poly(kind="j35"):
    """top-view fighter outline, unit coords (nose at -1, tail at +1)"""
    if kind == "j35":
        return [(0, -1), (0.06, -0.78), (0.1, -0.45), (0.12, -0.2), (0.62, 0.22), (0.64, 0.38), (0.16, 0.36), (0.14, 0.62), (0.36, 0.88), (0.36, 1.0), (0.08, 0.95), (0, 1.0)]
    if kind == "bomber":
        return [(0, -1), (0.07, -0.7), (0.09, -0.35), (0.95, 0.25), (0.95, 0.33), (0.1, 0.25), (0.09, 0.72), (0.34, 0.92), (0.34, 1.0), (0, 0.98)]
    if kind == "heli":
        return [(0, -1), (0.12, -0.8), (0.14, -0.3), (0.08, 0.2), (0.04, 0.95), (0.18, 1.0), (0, 1.0)]
    if kind == "cargo":
        return [(0, -1), (0.1, -0.85), (0.11, -0.2), (1.0, 0.05), (1.0, 0.14), (0.11, 0.12), (0.08, 0.75), (0.42, 0.92), (0.42, 1.0), (0, 0.98)]
    return [(0, -1), (0.08, -0.6), (0.1, -0.1), (0.7, 0.3), (0.7, 0.4), (0.1, 0.35), (0.08, 0.8), (0.3, 0.95), (0.3, 1.0), (0, 1.0)]
def draw_jet(d, cx, cy, size, rot=0.0, kind="j35", fill=(200, 205, 210, 255), outline=None):
    half = jet_poly(kind); pts = half + [(-x, y) for x, y in reversed(half)]
    c, s = math.cos(rot), math.sin(rot)
    P = [(cx + size * (x * c - y * s), cy + size * (x * s + y * c)) for x, y in pts]
    d.polygon(P, fill=fill, outline=outline)
def s_jet(t, dur, mode="hero", seed=9, stamp_s=None, title=None, sub=None):
    left = dur - t; img = bg(t, (26, 24, 34), seed); d = ImageDraw.Draw(img)
    if mode == "hero":
        rot = -0.5 + 0.35 * ez(t / dur); size = lerp(380, 430, ez(t / dur)); cx, cy = W / 2 + 200, H / 2 + 20
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); draw_jet(dl, cx + 40, cy + 70, size, rot, "j35", (0, 0, 0, 140))
        img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(20)))
        draw_jet(d, cx, cy, size, rot, "j35", (86, 94, 104, 255), (170, 180, 190, 255))
        # panel lines
        for k in range(6):
            yy = -0.7 + k * 0.28; c, s = math.cos(rot), math.sin(rot)
            p0 = (cx + size * (-0.1 * c - yy * s), cy + size * (-0.1 * s + yy * c)); p1 = (cx + size * (0.1 * c - yy * s), cy + size * (0.1 * s + yy * c))
            d.line([p0, p1], fill=(60, 66, 74, 255), width=3)
        label(img, (130, 760), "J-35 · CHINA'S STEALTH FIGHTER", t - 0.5, left, AMB, 40)
    elif mode == "pair":   # J-20 bigger next to J-35
        for k, (nm, sz, x) in enumerate((("J-20", 330, W * 0.32), ("J-35", 270, W * 0.68))):
            u = eob((t - 0.2 - k * 0.4) / 0.4)
            if u <= 0: continue
            draw_jet(d, x, H / 2 + 40 + 60 * (1 - u), sz, 0, "j35" if k else "other", (90 + 20 * k, 96 + 20 * k, 108 + 20 * k, 255), (180, 188, 196, 255))
            mt(img, (x, 180), nm, A, 96, AMB if k else WHITE, t - 0.3 - k * 0.4, "drop", 0.35, left)
        mt(img, (W * 0.32, H - 120), "FIRST", O, 44, GREY, t - 0.6, "rise", 0.3, left); mt(img, (W * 0.68, H - 120), "SECOND", O, 44, GREY, t - 1.0, "rise", 0.3, left)
    elif mode == "carrier":   # carrier deck seen from above, jet rolls along it
        dk = [(W * 0.15, H * 0.62), (W * 0.9, H * 0.5), (W * 0.95, H * 0.62), (W * 0.2, H * 0.8)]
        d.polygon([(0, H * 0.55), (W, H * 0.4), (W, H), (0, H)], fill=(20, 40, 60, 255))
        d.polygon(dk, fill=(70, 74, 78, 255)); d.line([(W * 0.2, H * 0.71), (W * 0.9, H * 0.56)], fill=(230, 230, 220, 255), width=4)
        u = ez(t / dur); x = lerp(W * 0.3, W * 0.75, u); y = lerp(H * 0.69, H * 0.59, u)
        draw_jet(d, x, y, 110, -1.78, "j35", (200, 205, 212, 255))
        label(img, (120, 160), "BUILT FOR CARRIERS AND AIR BASES", t - 0.3, left, AMB, 40)
    elif mode == "hangar":   # air show vs hangar
        for k, nm in enumerate(("AT AN AIR SHOW", "IN YOUR HANGAR")):
            cx = W / 4 + k * W / 2; u = t - 0.2 - k * 0.9
            d.rounded_rectangle([cx - 400, 220, cx + 400, 860], 20, outline=rgba(GREY), width=4)
            if k == 0:
                for j in range(5): d.polygon([(cx - 380 + j * 160, 840), (cx - 300 + j * 160, 760), (cx - 220 + j * 160, 840)], fill=(70, 80, 90, 255))
                draw_jet(d, cx, 520 + 15 * math.sin(t * 2), 200, -0.3, "j35", (180, 188, 196, 255))
            elif u > 0.3:
                d.polygon([(cx - 360, 420), (cx, 270), (cx + 360, 420)], outline=rgba(GREY), width=4)
                txt(img, (cx, 600), "?", font(A, 260), GREY, ez((u - 0.3) / 0.3))
            mt(img, (cx, 930), nm, A, 64, WHITE if k == 0 else AMB, u, "rise", 0.35, left)
    if title: mt(img, (W / 2, 140), title, A, 100, WHITE, t - 0.2, "drop", 0.35, left)
    if sub: mt(img, (W / 2, 240), sub, O, 46, CY, t - 0.5, "type", 0.5, left)
    if stamp_s: stamp(img, (W / 2 - 40, H / 2 + 230), stamp_s, t - dur * 0.45, RED, 110, -10)
    return img

def s_feed(t, dur, seed=10):
    """phone scrolling hype videos; then NO CONTRACT stamp"""
    left = dur - t; img = bg(t, (26, 24, 30), seed)
    pw, ph = 600, 1060; phone = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); d = ImageDraw.Draw(phone)
    d.rounded_rectangle([0, 0, pw, ph], 60, fill=(12, 12, 14, 255)); d.rounded_rectangle([20, 20, pw - 20, ph - 20], 44, fill=(28, 28, 32, 255))
    heads = ["40 J-35 NEXT MONTH!!", "PAKISTAN GETS STEALTH JETS", "DEAL DONE?!", "J-35 ARRIVING SOON", "INDIA SHOCKED", "IT'S CONFIRMED!!"]
    scroll = t * 260
    for k in range(10):
        y = 60 + k * 300 - scroll % 1800 + (0 if k < 6 else 0)
        if y < -300 or y > ph: continue
        c = [(160, 40, 40), (40, 80, 150), (150, 120, 30), (60, 120, 70), (120, 50, 120), (40, 40, 40)][k % 6]
        d.rounded_rectangle([40, y, pw - 40, y + 200], 18, fill=(*c, 255))
        draw_jet(d, pw / 2 + 120, y + 110, 70, -0.6, "j35", (230, 230, 230, 255))
        d.text((70, y + 40), heads[k % 6], font=font(A, 40), fill=(255, 255, 255, 255)); d.text((70, y + 230), "1.2M views · 2 days ago", font=font(O, 22), fill=(170, 170, 170, 255))
    m = Image.new("L", (pw, ph), 0); ImageDraw.Draw(m).rounded_rectangle([20, 20, pw - 20, ph - 20], 44, fill=255); m2 = Image.new("L", (pw, ph), 255); m2.paste(0, (0, 0), m)
    frame = Image.new("RGBA", (pw, ph), (0, 0, 0, 0)); ImageDraw.Draw(frame).rounded_rectangle([0, 0, pw, ph], 60, outline=(80, 80, 90, 255), width=8)
    phone.alpha_composite(frame); rot = phone.rotate(-6 + 4 * ez(t / dur), expand=True, resample=Image.BICUBIC)
    shadowed(img, rot, (W / 2 - rot.size[0] / 2 - 380, H / 2 - rot.size[1] / 2), 30, (20, 40), 170)
    mt(img, (1350, 380), "THUMBNAILS.", A, 100, WHITE, t - 0.3, "slam", 0.3, left)
    mt(img, (1350, 520), "COUNTDOWNS.", A, 100, WHITE, t - 1.0, "slam", 0.3, left)
    mt(img, (1350, 660), "\"40 JETS NEXT MONTH\"", A, 84, AMB, t - 1.7, "slam", 0.3, left)
    return img

def truck(d, x, y, s=1.0, raise_=0.0, col=(92, 98, 84, 255)):
    """side view launcher truck (generic 8x8 + pod); raise_ 0..1 tilts the pod"""
    d.rounded_rectangle([x, y - 140 * s, x + 820 * s, y - 50 * s], 10, fill=col)
    d.polygon([(x + 640 * s, y - 140 * s), (x + 700 * s, y - 250 * s), (x + 860 * s, y - 250 * s), (x + 880 * s, y - 140 * s), (x + 880 * s, y - 50 * s), (x + 640 * s, y - 50 * s)], fill=col)
    d.polygon([(x + 720 * s, y - 240 * s), (x + 840 * s, y - 240 * s), (x + 860 * s, y - 170 * s), (x + 705 * s, y - 170 * s)], fill=(40, 52, 60, 255))
    for k in range(4):
        wx = x + (120 + k * 170) * s if k < 3 else x + 760 * s
        d.ellipse([wx - 60 * s, y - 110 * s, wx + 60 * s, y + 10 * s], fill=(24, 24, 26, 255)); d.ellipse([wx - 28 * s, y - 78 * s, wx + 28 * s, y - 22 * s], fill=(70, 72, 70, 255))
    a = -math.radians(55) * raise_; px, py = x + 600 * s, y - 150 * s; Lp, Hp = 560 * s, 120 * s
    pts = [(0, 0), (-Lp, 0), (-Lp, -Hp), (0, -Hp)]; c, si = math.cos(a), math.sin(a)
    P = [(px + (u_ * c - v * si) * -1 + 0, py + (u_ * si + v * c)) for u_, v in pts]
    P = [(px - (u_ * c - v * si), py - (u_ * -si) + v * c * 1) for u_, v in pts]
    P = [(px + u_ * math.cos(math.pi + a) - v * math.sin(math.pi + a) * 0, py + u_ * math.sin(math.pi + a) * -1 + v) for u_, v in pts]
    # simpler: rotate around hinge at the rear
    hx, hy = x + 40 * s, y - 150 * s; A_ = math.radians(52) * raise_
    def rot(px_, py_): dx, dy = px_ - hx, py_ - hy; return (hx + dx * math.cos(A_) + dy * math.sin(A_), hy - dx * math.sin(A_) + dy * math.cos(A_))
    box = [rot(hx, hy), rot(hx + Lp, hy), rot(hx + Lp, hy - Hp), rot(hx, hy - Hp)]
    d.polygon(box, fill=(74, 80, 68, 255), outline=(150, 156, 140, 255))
    for k in range(1, 4): d.line([rot(hx + Lp * k / 4, hy), rot(hx + Lp * k / 4, hy - Hp)], fill=(50, 54, 46, 255), width=3)
    return rot(hx + Lp, hy - Hp / 2), A_
def s_launcher(t, dur, mode="raise", seed=11):
    left = dur - t; img = bg(t, (30, 30, 26), seed, grid=False); d = ImageDraw.Draw(img)
    # dusk sky + hills
    sky = cached("sky", lambda: Image.fromarray(np.clip(np.linspace([70, 80, 96], [190, 150, 110], H)[:, None, :].repeat(W, 1), 0, 255).astype(np.uint8)).convert("RGBA"))
    img = sky.copy(); d = ImageDraw.Draw(img)
    off = t * 30
    for k, (yy, c) in enumerate(((700, (60, 66, 62)), (780, (44, 48, 44)))):
        pts = [(x, yy - 60 * math.sin(x * 0.004 + k * 2 + off * 0.002 * (k + 1)) - 30 * math.sin(x * 0.011 + k)) for x in range(0, W + 40, 40)]
        d.polygon(pts + [(W, H), (0, H)], fill=(*c, 255))
    d.rectangle([0, 900, W, H], fill=(36, 38, 34, 255))
    s = 1.25 if mode != "fire" else 1.05; x0 = W / 2 - 450 * s - lerp(60, -60, ez(t / dur)); y0 = 930
    rz = ez((t - 0.3) / max(0.8, dur * 0.6)) if mode == "raise" else 1.0
    nose, ang = truck(d, x0, y0, s, rz)
    if mode == "fire":
        u = (t - 0.4) / 1.6
        if u > 0:
            # missile flies along the pod direction, curving up, with smoke trail
            pts = []
            for k in range(30):
                q = min(u, 1) * k / 29; dist = 2400 * q ** 1.6
                pts.append((nose[0] + dist * math.cos(ang), nose[1] - dist * math.sin(ang) - 400 * q * q))
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
            for k, p in enumerate(pts): r = 10 + k * 1.6; dl.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=(220, 220, 215, 150))
            img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(10)))
            e = pts[-1]; d = ImageDraw.Draw(img); d.ellipse([e[0] - 18, e[1] - 18, e[0] + 18, e[1] + 18], fill=(255, 230, 160, 255))
            if u < 0.25: img = flash(img, 0.5 * (1 - u / 0.25)).convert("RGBA")
    label(img, (110, 140), "ROCKET LAUNCHER (ILLUSTRATION)", t - 0.4, left, AMB, 36)
    return img

def s_factory(t, dur, seed=12, title="MADE IN GERMANY", sub="NEW MISSILE LINE"):
    left = dur - t; img = bg(t, (30, 30, 26), seed); d = ImageDraw.Draw(img)
    u = eob((t - 0.2) / 0.5); by = 820
    if u > 0:
        s = u; x = W / 2 - 500
        d.polygon([(x, by), (x, by - 260 * s), (x + 200, by - 360 * s), (x + 200, by - 260 * s), (x + 400, by - 360 * s), (x + 400, by - 260 * s), (x + 600, by - 360 * s), (x + 600, by - 260 * s), (x + 1000, by - 260 * s), (x + 1000, by)], fill=(70, 76, 82, 255))
        d.rectangle([x + 760, by - 560 * s, x + 840, by - 260 * s], fill=(80, 86, 92, 255))
        for k in range(6): d.rectangle([x + 60 + k * 150, by - 170 * s, x + 150 + k * 150, by - 90 * s], fill=(255, 210, 120, 255) if int(t * 3 + k) % 4 else (120, 110, 90, 255))
        for k in range(8):   # smoke
            q = (t * 0.6 + k / 8) % 1; sx = x + 800 + 160 * q; sy = by - 580 * s - 120 * q; r = 30 + 70 * q
            d.ellipse([sx - r, sy - r, sx + r, sy + r], fill=(200, 200, 200, int(120 * (1 - q))))
        # conveyor of missiles
        for k in range(9):
            mx = (x - 300 + ((t * 160 + k * 180) % 1800));
            if mx > x + 1000 or mx < x - 300: continue
            d.rounded_rectangle([mx, by + 40, mx + 150, by + 70], 14, fill=(200, 200, 190, 255)); d.polygon([(mx + 150, by + 40), (mx + 190, by + 55), (mx + 150, by + 70)], fill=(200, 200, 190, 255))
        d.rectangle([x - 300, by + 76, x + 1000, by + 90], fill=(50, 52, 54, 255))
    mt(img, (W / 2, 140), title, A, 110, WHITE, t - 0.3, "slam", 0.3, left)
    mt(img, (W / 2, 250), sub, O, 48, CY, t - 0.6, "type", 0.5, left)
    return img

def s_contracts(t, dur, seed=13):
    """two timeline bars: 4 years vs 10 years"""
    left = dur - t; img = bg(t, (30, 30, 26), seed); d = ImageDraw.Draw(img)
    for k, (yrs, lab) in enumerate(((4, "CONTRACT 1"), (10, "CONTRACT 2"))):
        y = 420 + k * 260; u = eo((t - 0.3 - k * 0.7) / 0.9)
        if u <= 0: continue
        x0 = 200; full = 1250; d.rounded_rectangle([x0, y, x0 + full * yrs / 10 * u, y + 90], 14, fill=rgba(AMB if k else CY))
        for j in range(0, 11): d.line([(x0 + full * j / 10, y + 100), (x0 + full * j / 10, y + 120)], fill=rgba(GREY), width=3)
        txt(img, (x0, y - 40), lab, font(O, 40), WHITE, u, "lm", 2)
        txt(img, (x0 + full * yrs / 10 * u + 30, y + 45), f"{int(round(yrs * u))} YEARS", font(A, 72), WHITE, u, "lm", 3)
    mt(img, (W / 2, 180), "HOW LONG THE DEALS RUN", A, 90, WHITE, t - 0.1, "drop", 0.35, left)
    return img

def s_shield(t, dur, seed=14):
    """Arrow 3: interceptor meets a ballistic arc above the atmosphere band"""
    left = dur - t; img = bg(t, (14, 18, 30), seed, grid=False); d = ImageDraw.Draw(img)
    rng = np.random.default_rng(seed)
    for k in range(160): x, y = rng.uniform(0, W), rng.uniform(0, 600); r = rng.uniform(0.6, 2.2); d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 255, 255, int(rng.uniform(80, 220))))
    # earth curve + atmosphere band
    d.ellipse([-1200, 760, W + 1200, 3400], fill=(30, 60, 90, 255));
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([-1300, 640, W + 1300, 3500], outline=(90, 170, 240, 160), width=60); img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(20)))
    txt(img, (W - 300, 700), "ATMOSPHERE", font(O, 36), CY, ez(t / 0.6))
    u = cl(t / (dur * 0.8)); d = ImageDraw.Draw(img)
    # ballistic arc from left
    arc = [(lerp(-100, 1300, s), 900 - 1500 * s * (1 - s) * 1.1) for s in np.linspace(0, 0.55 + 0.4 * u, 40)]
    glow_line(img, arc, (255, 120, 90), 4, 8)
    up = cl((t - 0.8) / (dur * 0.6));
    if up > 0:
        it = [(lerp(1500, 1050, s), lerp(950, 380, s)) for s in np.linspace(0, up, 30)]; glow_line(img, it, CY, 4, 8)
        if up >= 0.98:
            e = it[-1]; ImageDraw.Draw(img).ellipse([e[0] - 60, e[1] - 60, e[0] + 60, e[1] + 60], outline=(255, 255, 255, 255), width=6)
    label(img, (110, 140), "ARROW 3 · BOUGHT BY GERMANY", t - 0.4, left, AMB, 38)
    mt(img, (W / 2, H - 200), "STOPS MISSILES ABOVE THE ATMOSPHERE", O, 44, WHITE, t - 0.7, "rise", 0.35, left)
    return img

def s_flags(t, dur, items=(), big=None, seed=15, total=None):
    """country cards (name only, neutral colour), last one grows"""
    left = dur - t; img = bg(t, (22, 32, 36), seed); n = len(items)
    for k, nm in enumerate(items):
        u = t - 0.3 - k * 0.45
        if u <= 0: continue
        p = eob(u / 0.35); isbig = (nm == big and t > 0.3 + n * 0.45 + 0.4)
        x = W / 2 + (k - (n - 1) / 2) * 520; y = 560 + 40 * (1 - p)
        s = 1.0 + (0.25 * ez((t - 0.3 - n * 0.45 - 0.4) / 0.4) if isbig else 0)
        d = ImageDraw.Draw(img); w2, h2 = max(170, font(A, 62).getlength(nm) / 2 + 30) * s, 110 * s
        d.rounded_rectangle([x - w2, y - h2, x + w2, y + h2], 14, fill=(46, 54, 62, 255), outline=rgba(AMB if isbig else GREY), width=5)
        txt(img, (x, y), nm, font(A, int(62 * s)), WHITE, min(1, u / 0.2))
    if total: mt(img, (W / 2, 230), total, A, 130, AMB, t - 0.1, "slam", 0.3, left)
    return img

def s_capitol(t, dur, seed=16, title=None, sub=None, gavel=False):
    """US Capitol silhouette at dusk; optional title"""
    left = dur - t; img = bg(t, (22, 32, 36), seed, grid=False); d = ImageDraw.Draw(img)
    s = lerp(1.0, 1.06, ez(t / dur)); cx, by = W / 2, 900
    def R(x0, y0, x1, y1): d.rectangle([cx + x0 * s, by - y1 * s, cx + x1 * s, by - y0 * s], fill=(14, 18, 24, 255))
    R(-760, 0, 760, 160); R(-300, 160, 300, 260); R(-220, 260, 220, 320)
    d.ellipse([cx - 200 * s, by - 520 * s, cx + 200 * s, by - 160 * s], fill=(14, 18, 24, 255)); R(-30, 520, 30, 600); d.ellipse([cx - 40 * s, by - 640 * s, cx + 40 * s, by - 580 * s], fill=(14, 18, 24, 255))
    for k in range(-14, 15): d.rectangle([cx + k * 50 * s - 8, by - 150 * s, cx + k * 50 * s + 8, by - 10 * s], fill=(40, 50, 60, 255))
    for k in range(18): d.rectangle([cx - 600 * s + k * 70 * s, by - 120 * s, cx - 570 * s + k * 70 * s, by - 80 * s], fill=(255, 210, 120, 200) if (k * 7) % 3 else (60, 60, 60, 255))
    if title: mt(img, (W / 2, 140), title, A, 100, WHITE, t - 0.2, "drop", 0.35, left)
    if sub: mt(img, (W / 2, 240), sub, O, 46, CY, t - 0.5, "type", 0.5, left)
    if gavel: stamp(img, (W / 2 + 420, 360), "HOLD", t - 0.8, RED, 100, -12)
    return img

def s_calendar(t, dur, month="DECEMBER", day="18", stamp_s=None, sub=None, seed=17, flips=3):
    left = dur - t; img = bg(t, (24, 28, 36), seed); d = ImageDraw.Draw(img)
    cx, cy = W / 2, H / 2 + 20; w2, h2 = 340, 380
    d.rounded_rectangle([cx - w2 + 14, cy - h2 + 20, cx + w2 + 14, cy + h2 + 20], 30, fill=(0, 0, 0, 120))
    d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy + h2], 30, fill=(240, 236, 226, 255)); d.rounded_rectangle([cx - w2, cy - h2, cx + w2, cy - h2 + 170], 30, fill=(180, 40, 40, 255)); d.rectangle([cx - w2, cy - h2 + 120, cx + w2, cy - h2 + 170], fill=(180, 40, 40, 255))
    txt(img, (cx, cy - h2 + 90), month, font(A, 90), WHITE, 1, "mm", 0, False); txt(img, (cx, cy + 90), day, font(A, 330), (30, 30, 36), 1, "mm", 0, False)
    u = t / 0.25
    if u < flips:   # flipping pages
        q = u % 1; d = ImageDraw.Draw(img); hh = (h2 * 2 - 170) * (1 - q)
        d.rectangle([cx - w2, cy - h2 + 170, cx + w2, cy - h2 + 170 + hh], fill=(225, 220, 208, 255))
    if stamp_s: stamp(img, (cx + 60, cy + 120), stamp_s, t - max(0.8, flips * 0.25 + 0.2), RED, 110, -14)
    if sub: mt(img, (W / 2, 110), sub, O, 44, WHITE, t - 0.6, "rise", 0.35, left)
    return img

def s_wave(t, dur, seed=18, title="RECORDING", bubbles=True, who=("HIM", "\"RUSSIAN\" (MI5)")):
    """intercept screen: live waveform + chat bubbles with withheld text"""
    left = dur - t; img = bg(t, (14, 22, 30), seed); d = ImageDraw.Draw(img)
    d.rounded_rectangle([140, 120, W - 140, H - 120], 20, outline=rgba(CY, 160), width=3)
    if int(t * 2) % 2 == 0: d.ellipse([190, 160, 220, 190], fill=(240, 50, 50, 255))
    d.text((236, 175), title, font=font(O, 34), fill=rgba(CY), anchor="lm")
    tm = t + 3600 * 2 + 1234; d.text((W - 190, 175), f"{int(tm // 3600):02d}:{int(tm % 3600 // 60):02d}:{int(tm % 60):02d}", font=font(O, 34), fill=rgba(CY), anchor="rm")
    rng = np.random.default_rng(seed); xs = np.arange(200, W - 200, 6)
    for i, x in enumerate(xs):
        a = (0.3 + 0.7 * abs(math.sin(i * 0.11 + t * 6))) * (0.4 + 0.6 * abs(math.sin(i * 0.031 - t * 2))) * 140
        d.line([(x, 400 - a), (x, 400 + a)], fill=rgba(CY, 200), width=3)
    d.line([(W / 2 + 200 * math.sin(t), 260), (W / 2 + 200 * math.sin(t), 540)], fill=rgba(AMB), width=3)
    if bubbles:
        for k in range(4):
            u = t - 0.4 - k * 0.6
            if u <= 0: continue
            mine = k % 2 == 0; x = 260 if mine else W - 260 - 700; y = 600 + (k // 2) * 0 + (k % 2) * 0 + k * 0
            y = 600 + (k % 2) * 160; x = 260 + (k // 2) * 720
            p = eob(u / 0.3); ww = 640 * p
            d.rounded_rectangle([x, y, x + ww, y + 120], 24, fill=(40, 60, 76, 255) if mine else (70, 50, 40, 255))
            if p > 0.8:
                d.text((x + 24, y + 30), who[0] if mine else who[1], font=font(O, 28), fill=rgba(AMB if not mine else CY), anchor="lm")
                for j in range(2): d.rounded_rectangle([x + 24, y + 58 + j * 26, x + 24 + (560 - j * 180), y + 72 + j * 26], 6, fill=(150, 160, 170, 160))
    txt(img, (W / 2, H - 80), "ILLUSTRATION · CONTENTS NOT PUBLISHED", font(O, 26), (200, 200, 190), 0.75, "mm", 2, False)
    return img

def s_eras(t, dur, seed=19):
    """split: 1950s (letter, stamp, typewriter) vs 2026 (satellite, code)"""
    left = dur - t; img = bg(t, (30, 28, 26), seed, grid=False); d = ImageDraw.Draw(img)
    u = eo(t / 0.5); d.rectangle([0, 0, W / 2 * u, H], fill=(70, 60, 46, 255)); d.rectangle([W - W / 2 * u, 0, W, H], fill=(16, 24, 36, 255))
    if t > 0.3:
        e = envelope_img(560, 340, False, True, False, 3).rotate(-8, expand=True); shadowed(img, e, (W / 4 - e.size[0] / 2, H / 2 - e.size[1] / 2 + 40), 20, (10, 20), 150)
        rng = np.random.default_rng(1)
        for k in range(80):   # code rain right side
            x = W / 2 + 40 + (k % 16) * 56; y = (rng.uniform(0, H) + t * 300) % H
            ImageDraw.Draw(img).text((x, y), rng.choice(list("01ABCDEF")), font=font(O, 30), fill=(90, 205, 235, 150))
        # satellite
        sx, sy = W * 0.75 + 60 * math.sin(t * 0.8), 420; dd = ImageDraw.Draw(img)
        dd.rectangle([sx - 40, sy - 40, sx + 40, sy + 40], fill=(200, 200, 210, 255)); dd.rectangle([sx - 220, sy - 30, sx - 60, sy + 30], fill=(40, 70, 140, 255)); dd.rectangle([sx + 60, sy - 30, sx + 220, sy + 30], fill=(40, 70, 140, 255))
    mt(img, (W / 4, 180), "1950s", A, 140, (250, 220, 170), t - 0.4, "slam", 0.3, left)
    mt(img, (W * 0.75, 180), "2026", A, 140, CY, t - 0.8, "slam", 0.3, left)
    mt(img, (W / 4, H - 260), "A LETTER AND A STAMP", O, 48, WHITE, t - 1.0, "rise", 0.3, left)
    mt(img, (W * 0.75, H - 260), "SATELLITES · CYBER", O, 48, WHITE, t - 1.3, "rise", 0.3, left)
    return img

def s_grid(t, dur, n=53, grey=41, seed=20, title=None, sub=None, start_grey=0.4):
    """aircraft silhouettes; `grey` of them go grey one by one"""
    left = dur - t; img = bg(t, (34, 28, 24), seed); d = ImageDraw.Draw(img)
    cols = 11; rows = math.ceil(n / cols); kinds = ["j35", "bomber", "heli", "cargo", "other"]
    rng = np.random.default_rng(seed); order = rng.permutation(n)[:grey]; gset = {}
    for j, k in enumerate(order): gset[k] = start_grey + j * (dur * 0.6 - start_grey) / max(1, grey)
    for k in range(n):
        r, c = divmod(k, cols); x = 210 + c * 150; y = 260 + r * 128; u = eob((t - k * 0.012) / 0.3)
        if u <= 0: continue
        g = k in gset and t > gset[k]; col = (80, 84, 88, 255) if g else (*AMB, 255)
        draw_jet(d, x, y, 52 * u, 0, kinds[k % 5], col)
    n_g = sum(1 for k in gset if t > gset[k])
    if title: mt(img, (W / 2, 120), title, A, 96, WHITE, t - 0.1, "drop", 0.35, left)
    if grey and t > start_grey: txt(img, (W / 2, H - 200), f"{n_g} NEVER MET THEIR GOAL", font(A, 70), (230, 230, 225), 1, "mm", 3)
    elif sub: mt(img, (W / 2, H - 200), sub, A, 70, WHITE, t - 0.3, "rise", 0.35, left)
    return img

def s_lines(t, dur, seed=21, title="MORE MONEY. LESS FLYING."):
    left = dur - t; img = bg(t, (34, 28, 24), seed); d = ImageDraw.Draw(img)
    x0, x1, y0, y1 = 240, W - 240, 300, 900
    d.line([(x0, y1), (x1, y1)], fill=rgba(GREY), width=3); d.line([(x0, y0), (x0, y1)], fill=rgba(GREY), width=3)
    for k, yr in enumerate(range(2016, 2026)): txt(img, (x0 + (x1 - x0) * k / 9, y1 + 36), str(yr), font(O, 28), GREY, 1, "mm", 0, False)
    u = cl((t - 0.3) / (dur * 0.6)); n = max(2, int(40 * u))
    cost = [(x0 + (x1 - x0) * s, y1 - 120 - 420 * s ** 1.2 - 15 * math.sin(s * 20)) for s in np.linspace(0, u, n)]
    hrs = [(x0 + (x1 - x0) * s, y0 + 100 + 300 * s ** 1.1 + 12 * math.sin(s * 17)) for s in np.linspace(0, u, n)]
    glow_line(img, cost, AMB, 6, 8); glow_line(img, hrs, CY, 6, 8)
    if u > 0.2:
        txt(img, (cost[-1][0] - 20, cost[-1][1] - 50), "COST  +$3.8B", font(A, 54), AMB, ez((u - 0.2) / 0.2), "rm", 3)
        txt(img, (hrs[-1][0] - 20, hrs[-1][1] + 54), "FLYING HOURS  −14%", font(A, 54), CY, ez((u - 0.2) / 0.2), "rm", 3)
    mt(img, (W / 2, 160), title, A, 100, WHITE, t - 0.2, "drop", 0.35, left)
    return img

def s_bomber(t, dur, mode="parts", seed=22):
    """B-1 top view; parts move from one bomber to another (cannibalisation)"""
    left = dur - t; img = bg(t, (34, 28, 24), seed); d = ImageDraw.Draw(img)
    def b1(cx, cy, s, col):
        half = [(0, -1), (0.07, -0.75), (0.1, -0.3), (0.85, 0.12), (0.85, 0.2), (0.12, 0.2), (0.1, 0.7), (0.38, 0.92), (0.38, 1.0), (0, 0.97)]
        pts = half + [(-x, y) for x, y in reversed(half)]; d.polygon([(cx + s * x, cy + s * y) for x, y in pts], fill=col, outline=(170, 176, 182, 255))
    if mode == "parts":
        b1(W * 0.3, H / 2 + 60, 330, (90, 96, 104, 255)); b1(W * 0.7, H / 2 + 60, 330, (90, 96, 104, 255))
        for k in range(3):
            u = cl((t - 0.5 - k * 0.6) / 0.9); p = (lerp(W * 0.3 + (k - 1) * 90, W * 0.7 + (k - 1) * 90, ez(u)), H / 2 + 60 - 120 * math.sin(math.pi * ez(u)))
            d = ImageDraw.Draw(img); d.rounded_rectangle([p[0] - 34, p[1] - 22, p[0] + 34, p[1] + 22], 8, fill=rgba(AMB));
        txt(img, (W * 0.3, H - 100), "GROUNDED", font(A, 56), GREY, ez((t - 0.4) / 0.3)); txt(img, (W * 0.7, H - 100), "FLYING", font(A, 56), AMB, ez((t - 0.4) / 0.3))
        mt(img, (W / 2, 140), "PARTS TAKEN FROM OTHER BOMBERS", A, 80, WHITE, t - 0.2, "drop", 0.35, left)
    else:
        b1(W / 2, H / 2 + 60, lerp(400, 440, ez(t / dur)), (90, 96, 104, 255))
        label(img, (120, 160), "B-1 BOMBER", t - 0.2, left, AMB, 44)
        stamp(img, (W / 2 + 380, H / 2 + 250), "PART NOT MADE ANYMORE", t - dur * 0.4, RED, 64, -8)
    return img

def s_bars(t, dur, a=("CHINA", 158), b=("USA", 152), unit="$ BILLION", title="NEW WEAPONS, 2024 (ESTIMATE)", seed=23, sub=None):
    left = dur - t; img = bg(t, (24, 30, 30), seed); d = ImageDraw.Draw(img); mx = max(a[1], b[1])
    for k, (nm, v) in enumerate((a, b)):
        u = eo((t - 0.3 - k * 0.4) / 1.0); y = 420 + k * 240; L = 1200 * v / mx * u
        d.rounded_rectangle([420, y, 420 + L, y + 140], 16, fill=rgba(AMB if k == 0 else (150, 160, 170)))
        txt(img, (380, y + 70), nm, font(A, 76), WHITE, min(1, u * 3), "rm", 3)
        txt(img, (400 + L, y + 70), f"{v * u:,.0f}", font(A, 80), (20, 20, 24), min(1, u * 3), "rm", 0, False) if L > 300 else None
    mt(img, (W / 2, 150), title, A, 84, WHITE, t - 0.1, "drop", 0.35, left)
    mt(img, (W / 2, 250), unit, O, 44, CY, t - 0.4, "type", 0.5, left)
    if sub: mt(img, (W / 2, H - 200), sub, O, 46, GREY, t - 1.2, "rise", 0.35, left)
    return img

def s_pie(t, dur, seed=24, title="WHERE THE MONEY GOES"):
    """two stacked bars: US mostly upkeep, China mostly new kit (illustrative split, labelled)"""
    left = dur - t; img = bg(t, (24, 30, 30), seed); d = ImageDraw.Draw(img)
    for k, (nm, keep) in enumerate((("USA", 0.7), ("CHINA", 0.4))):
        u = eo((t - 0.3 - k * 0.5) / 0.9); y = 400 + k * 260; x0 = 420; L = 1200
        d.rounded_rectangle([x0, y, x0 + L * keep * u, y + 130], 12, fill=(120, 128, 136, 255))
        d.rounded_rectangle([x0 + L * keep * u, y, x0 + L * u, y + 130], 12, fill=rgba(AMB))
        txt(img, (380, y + 65), nm, font(A, 72), WHITE, min(1, u * 3), "rm", 3)
        if u > 0.7:
            txt(img, (x0 + L * keep / 2, y + 65), "RUNNING + REPAIRS", font(O, 40), WHITE, 1, "mm", 2)
            txt(img, (x0 + L * keep + L * (1 - keep) / 2, y + 65), "NEW KIT", font(A, 44), (20, 20, 24), 1, "mm", 0, False)
    mt(img, (W / 2, 160), title, A, 96, WHITE, t - 0.1, "drop", 0.35, left)
    txt(img, (W / 2, H - 190), "SIMPLIFIED PICTURE OF THE REPORT'S POINT, NOT EXACT SHARES", font(O, 30), GREY, ez((t - 1) / 0.4), "mm", 2)
    return img

def s_warehouse(t, dur, seed=25, n=181):
    left = dur - t; img = bg(t, (30, 26, 26), seed, grid=False); d = ImageDraw.Draw(img)
    # warehouse interior: floor perspective
    for k in range(14): d.line([(W / 2, 300), (W / 2 + (k - 6.5) * 400, H)], fill=(70, 66, 60, 255), width=2)
    for k in range(10): y = 300 + (H - 300) * (k / 10) ** 1.6; d.line([(0, y), (W, y)], fill=(70, 66, 60, 255), width=2)
    from math import ceil
    u = cl((t - 0.2) / (dur * 0.7)); show = int(n * u); cols = 20
    for k in range(show):
        r, c = divmod(k, cols); y = 1000 - r * 62; x = 200 + c * 80 + (r % 2) * 30
        s = 0.85 - r * 0.03; dd = d
        for j in range(4):
            a = math.pi / 4 + j * math.pi / 2; ax, ay = x + 22 * s * math.cos(a), y + 14 * s * math.sin(a)
            dd.line([(x, y), (ax, ay)], fill=(200, 200, 190, 255), width=3); dd.ellipse([ax - 9 * s, ay - 5 * s, ax + 9 * s, ay + 5 * s], outline=(200, 200, 190, 255), width=2)
        dd.rectangle([x - 7, y - 5, x + 7, y + 5], fill=(220, 220, 210, 255))
    txt(img, (W / 2, 160), f"{show}", font(A, 200), AMB, 1, "mm", 4)
    mt(img, (W / 2, 290), "DRONES SEIZED", A, 70, WHITE, t - 0.3, "rise", 0.35, left)
    label(img, (110, 380), "THREE WAREHOUSES · OUTSKIRTS OF BAGHDAD", t - 0.6, left, AMB, 36)
    return img

def s_icons(t, dur, items=(), seed=26, title=None):
    """row of target icons: factory, drone, base, power"""
    left = dur - t; img = bg(t, (30, 26, 26), seed); n = len(items)
    for k, (kind, lab) in enumerate(items):
        u = t - 0.3 - k * 0.5
        if u <= 0: continue
        p = eob(u / 0.35); x = W / 2 + (k - (n - 1) / 2) * 420; y = 520; d = ImageDraw.Draw(img); s = p
        d.rounded_rectangle([x - 170, y - 170, x + 170, y + 170], 30, fill=(40, 44, 50, 255), outline=rgba(AMB), width=4)
        if kind == "factory":
            d.polygon([(x - 110 * s, y + 90 * s), (x - 110 * s, y - 20 * s), (x - 40 * s, y - 70 * s), (x - 40 * s, y - 20 * s), (x + 30 * s, y - 70 * s), (x + 30 * s, y - 20 * s), (x + 110 * s, y - 20 * s), (x + 110 * s, y + 90 * s)], fill=rgba(WHITE)); d.rectangle([x + 60 * s, y - 120 * s, x + 90 * s, y - 20 * s], fill=rgba(WHITE))
        elif kind == "drone":
            for j in range(4):
                a = math.pi / 4 + j * math.pi / 2; ax, ay = x + 80 * s * math.cos(a), y + 80 * s * math.sin(a)
                d.line([(x, y), (ax, ay)], fill=rgba(WHITE), width=10); d.ellipse([ax - 34 * s, ay - 34 * s, ax + 34 * s, ay + 34 * s], outline=rgba(WHITE), width=6)
            d.rectangle([x - 26 * s, y - 26 * s, x + 26 * s, y + 26 * s], fill=rgba(WHITE))
        elif kind == "base":
            d.polygon([(x - 100 * s, y + 90 * s), (x - 100 * s, y - 10 * s), (x, y - 90 * s), (x + 100 * s, y - 10 * s), (x + 100 * s, y + 90 * s)], outline=rgba(WHITE), width=10)
            draw_jet(d, x, y + 20 * s, 60 * s, 0, "other", rgba(WHITE))
        elif kind == "power":
            d.polygon([(x + 20 * s, y - 120 * s), (x - 70 * s, y + 10 * s), (x - 5 * s, y + 10 * s), (x - 25 * s, y + 120 * s), (x + 70 * s, y - 20 * s), (x + 5 * s, y - 20 * s)], fill=rgba(AMB))
        elif kind == "explosive":
            d.rounded_rectangle([x - 90 * s, y - 40 * s, x + 90 * s, y + 80 * s], 10, fill=rgba(WHITE)); d.line([(x + 60 * s, y - 40 * s), (x + 110 * s, y - 120 * s)], fill=rgba(WHITE), width=8)
            d.ellipse([x + 100 * s, y - 140 * s, x + 130 * s, y - 110 * s], fill=rgba(AMB))
        mt(img, (x, y + 240), lab, A, 52, WHITE, u, "rise", 0.3, left)
    if title: mt(img, (W / 2, 150), title, A, 96, WHITE, t - 0.1, "drop", 0.35, left)
    return img

def s_beam(t, dur, mode="rail", seed=27):
    left = dur - t; img = bg(t, (14, 16, 26), seed, grid=False); d = ImageDraw.Draw(img)
    # ship/ground mount at left
    d.polygon([(0, 820), (620, 820), (560, 900), (0, 900)], fill=(50, 56, 64, 255)); d.rectangle([260, 700, 420, 820], fill=(70, 76, 84, 255))
    ang = -0.12; L = 520; bx, by = 400, 720
    if mode == "rail":
        for k in (-1, 1): d.line([(bx, by + k * 18), (bx + L * math.cos(ang), by + L * math.sin(ang) + k * 18)], fill=(170, 176, 184, 255), width=16)
        u = ((t - 0.6) % 1.6) / 0.25
        if 0 <= u <= 1.5:
            px = bx + L + u * 1400; py = by + L * math.sin(ang) + u * 1400 * math.sin(ang)
            glow_line(img, [(bx + L * math.cos(ang), by + L * math.sin(ang)), (px, py)], (150, 200, 255), 4, 10, max(0, 1 - u / 1.5))
            d = ImageDraw.Draw(img); d.ellipse([px - 12, py - 12, px + 12, py + 12], fill=(255, 255, 255, 255))
        for k in range(8):   # sparks between rails
            if int(t * 12 + k) % 3 == 0:
                q = (k + 0.5) / 8; x = bx + L * q * math.cos(ang); y = by + L * q * math.sin(ang); d.line([(x, y - 14), (x + 10, y + 14)], fill=(160, 210, 255, 255), width=3)
        label(img, (110, 140), "RAILGUN · MAGNETS, NOT GUNPOWDER", t - 0.3, left, CY, 38)
    else:
        d.rounded_rectangle([bx, by - 40, bx + 260, by + 40], 20, fill=(170, 176, 184, 255)); d.ellipse([bx + 220, by - 50, bx + 320, by + 50], fill=(40, 60, 90, 255))
        on = t > 0.6
        tx, ty = 1600, 300 + 30 * math.sin(t)
        for j in range(4): d.line([(tx - 40, ty), (tx + 40, ty)], fill=(220, 220, 220, 255), width=8)
        d.ellipse([tx - 30, ty - 30, tx + 30, ty + 30], outline=(220, 220, 220, 255), width=6)
        if on:
            glow_line(img, [(bx + 300, by), (tx, ty)], (255, 90, 80), 5, 16, 0.6 + 0.4 * math.sin(t * 40) ** 2)
            if t > 1.6: d = ImageDraw.Draw(img); r = 40 + 20 * math.sin(t * 30); d.ellipse([tx - r, ty - r, tx + r, ty + r], fill=(255, 180, 120, 200))
        label(img, (110, 140), "LASER · DIRECTED ENERGY WEAPON", t - 0.3, left, (255, 120, 110), 38)
    return img

def s_eu(t, dur, seed=28, euro="€1 BILLION", year="2027"):
    left = dur - t; img = bg(t, (20, 26, 44), seed); d = ImageDraw.Draw(img)
    for k in range(12):
        a = k / 12 * 2 * math.pi - math.pi / 2 + t * 0.2; r = 330; x, y = W / 2 + r * math.cos(a), H / 2 + r * math.sin(a)
        u = eob((t - k * 0.05) / 0.3); s = 26 * u
        pts = [(x + s * math.cos(-math.pi / 2 + j * math.pi * 0.8), y + s * math.sin(-math.pi / 2 + j * math.pi * 0.8)) for j in range(5)]
        d.polygon(pts, fill=(255, 214, 70, 255))
    mt(img, (W / 2, H / 2 - 20), euro, A, 140, WHITE, t - 0.3, "slam", 0.3, left)
    mt(img, (W / 2, H / 2 + 100), f"DEFENCE RESEARCH · {year}", O, 50, CY, t - 0.6, "type", 0.6, left)
    return img

def s_words(t, dur, lines=(), seed=29, tint=(24, 30, 44), sizes=None, cols=None):
    """kinetic type: lines slam one by one"""
    left = dur - t; img = bg(t, tint, seed); n = len(lines)
    for k, s in enumerate(lines):
        y = H / 2 + (k - (n - 1) / 2) * 170; sz = (sizes or [130] * n)[k]; c = (cols or [WHITE] * n)[k]
        mt(img, (W / 2, y), s, A, sz, c, t - 0.15 - k * max(0.35, (dur * 0.6) / max(1, n)), "slam", 0.28, left)
    return img

def s_recap(t, dur, seed=30, items=()):
    """end recap: story cards fly past"""
    left = dur - t; img = bg(t, (24, 30, 44), seed); n = len(items)
    for k, s in enumerate(items):
        u = t - 0.2 - k * (dur * 0.7 / max(1, n))
        if u <= 0: continue
        p = eob(u / 0.35); x = 180 + (k % 2) * 820; y = 220 + (k // 2) * 230
        d = ImageDraw.Draw(img); d.rounded_rectangle([x + 200 * (1 - p), y, x + 760 + 200 * (1 - p), y + 180], 18, fill=(40, 46, 58, 255), outline=rgba(AMB), width=3)
        txt(img, (x + 380 + 200 * (1 - p), y + 90), s, font(A, 58), WHITE, min(1, u / 0.2))
    return img

SHOTS = {k: v for k, v in globals().items() if k.startswith("s_") or k in ("header", "mapshot")}
