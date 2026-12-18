"""2D motion-graphic shots for WTW ep1 (PIL). Each f(t, dur) -> RGBA 1920x1080."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageChops
from gfx import *
_K = {}
def cached(k, fn):
    if k not in _K: _K[k] = fn()
    return _K[k]

def terrain(seed=3, w=2400, h=1400):
    """snowy fields seen from above: patchwork fields, tree lines, tracks (drawn once, panned)"""
    rng = np.random.default_rng(seed)
    n = rng.normal(0, 1, (h // 40, w // 40)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n + 3) * 40).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 255
    a = np.stack([200 + 30 * n, 208 + 28 * n, 214 + 26 * n], -1)
    im = Image.fromarray(a.clip(0, 255).astype(np.uint8)).convert("RGBA"); d = ImageDraw.Draw(im)
    for k in range(26):   # tree lines (dark, dotted)
        x0, y0 = rng.uniform(-200, w), rng.uniform(-200, h); ang = rng.choice([0.1, 1.6, 0.05, 1.5]) + rng.normal(0, 0.08); L = rng.uniform(500, 1400)
        for s in np.arange(0, L, 9):
            x = x0 + s * math.cos(ang); y = y0 + s * math.sin(ang); r = rng.uniform(5, 13)
            d.ellipse([x - r, y - r, x + r, y + r], fill=(48 + int(rng.uniform(0, 20)), 56, 52, 255))
    for k in range(6):   # tracks
        pts = [(rng.uniform(0, w), rng.uniform(0, h))]
        for j in range(8): pts.append((pts[-1][0] + rng.uniform(-60, 260), pts[-1][1] + rng.uniform(-200, 200)))
        d.line(pts, fill=(170, 172, 170, 255), width=5, joint="curve")
    for k in range(40):   # craters
        x, y, r = rng.uniform(0, w), rng.uniform(0, h), rng.uniform(6, 22)
        d.ellipse([x - r, y - r, x + r, y + r], fill=(120, 116, 108, 255)); d.ellipse([x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5], fill=(80, 76, 70, 255))
    return im.filter(ImageFilter.GaussianBlur(1.2))

PLATE = "/tmp/wtw/r/b_plate/f0001.png"
def plate(): return cached("plate", lambda: Image.open(PLATE).convert("RGBA"))
def pan(src, t, dur, x0, y0, x1, y1, z0=1.0, z1=1.08):
    u = ez(t / dur); z = lerp(z0, z1, u); cx = lerp(x0, x1, u); cy = lerp(y0, y1, u)
    w, h = W / z, H / z
    return src.crop((int(cx - w / 2), int(cy - h / 2), int(cx + w / 2), int(cy + h / 2))).resize((W, H), Image.BILINEAR)

def drone_icon(d, x, y, s=1.0, col=(255, 255, 255, 255), rot=0.0, t=0.0):
    for k in range(4):
        a = rot + math.pi / 4 + k * math.pi / 2; ax, ay = x + 26 * s * math.cos(a), y + 26 * s * math.sin(a)
        d.line([(x, y), (ax, ay)], fill=col, width=max(2, int(5 * s)))
        r = 13 * s; d.ellipse([ax - r, ay - r, ax + r, ay + r], outline=col, width=max(1, int(3 * s)))
        sp = t * 40 + k; d.line([(ax - r * math.cos(sp), ay - r * math.sin(sp)), (ax + r * math.cos(sp), ay + r * math.sin(sp))], fill=col, width=2)
    d.rectangle([x - 9 * s, y - 9 * s, x + 9 * s, y + 9 * s], fill=col)

# ---------- S02 "Help." handwritten on paper, stroke by stroke
def g_help(t, dur):
    P = cached("paper", lambda: paper_tex(2300, 1400, 4))
    img = pan(P, t, dur, 1150 + 20 * math.sin(t * 2.1), 700 + 14 * math.sin(t * 1.7), 1150, 700, 1.0, 1.07).convert("RGBA")
    # marker word, revealed left->right with a ragged edge
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    f = font("PermanentMarker-Regular.ttf", 420); d.text((W / 2 + 10, H / 2 + 30), "HELP", font=f, fill=(22, 24, 30, 255), anchor="mm")
    bb = d.textbbox((W / 2 + 10, H / 2 + 30), "HELP", font=f, anchor="mm")
    u = eo(t / (dur * 0.75)); xr = bb[0] + (bb[2] - bb[0] + 40) * u
    m = Image.new("L", (W, H), 0); dm = ImageDraw.Draw(m)
    pts = [(xr + 18 * math.sin(y * 0.05 + t * 9), y) for y in range(0, H, 20)]
    dm.polygon([(0, 0)] + pts + [(0, H)], fill=255)
    lay.putalpha(ImageChops.multiply(lay.getchannel("A"), m)); img.alpha_composite(lay)
    # marker tip
    if u < 1:
        dt = ImageDraw.Draw(img); ty = H / 2 + 30 + 120 * math.sin(t * 13)
        dt.polygon([(xr, ty), (xr + 60, ty - 260), (xr + 110, ty - 240), (xr + 40, ty + 10)], fill=(30, 30, 36, 255))
    return img

# ---------- S05 the front line becomes a kill zone
def g_front(t, dur):
    T = plate()
    img = pan(T, t, dur, 1200, 700, 1180, 690, 1.0, 1.12).convert("RGBA")
    dim = Image.new("RGBA", (W, H), (10, 14, 20, 90)); img.alpha_composite(dim)
    xs = np.linspace(-50, W + 50, 60); ys = H / 2 + 60 * np.sin(xs / 300) + 25 * np.sin(xs / 90)
    u1 = eo(t / 0.9); n = int(len(xs) * u1)
    d = ImageDraw.Draw(img)
    if n > 1: d.line(list(zip(xs[:n], ys[:n])), fill=(255, 255, 255, 255), width=6, joint="curve")
    mt(img, (W / 2, 180), "THE FRONT LINE", "Anton-Regular.ttf", 90, WHITE, t - 0.2, "drop", 0.35, 1.7 - t)
    u2 = eob((t - 1.4) / 0.7, 1.2)
    if u2 > 0:
        bw = 360 * u2
        lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
        top = list(zip(xs, ys - bw)); bot = list(zip(xs[::-1], ys[::-1] + bw))
        dl.polygon(top + bot, fill=(*RED, 95))
        for k in range(-40, 80):   # hatch
            x = k * 40 + (t * 30) % 40; dl.line([(x, 0), (x - 400, H)], fill=(255, 80, 70, 40), width=6)
        msk = Image.new("L", (W, H), 0); ImageDraw.Draw(msk).polygon(top + bot, fill=255)
        lay.putalpha(ImageChops.multiply(lay.getchannel("A"), msk)); img.alpha_composite(lay)
        d = ImageDraw.Draw(img); d.line(top, fill=(*RED, 255), width=4); d.line(bot, fill=(*RED, 255), width=4)
        for k in range(5):   # drones over the band
            ph = t * 0.35 + k * 0.21; x = (ph % 1.2) * W * 1.1 - 100; y = H / 2 + 60 * math.sin(x / 300) + (k - 2) * 120 * u2
            drone_icon(d, x, y, 0.8, (255, 235, 230, 255), t * 0.3 + k, t)
        mt(img, (W / 2, 170), "KILL ZONE", "Anton-Regular.ttf", 150, (255, 90, 80), t - 1.6, "slam", 0.3, dur - t)
    return img

# ---------- S07 title card
def g_title(t, dur):
    img = Image.new("RGBA", (W, H), (*INK, 255)); d = ImageDraw.Draw(img)
    for k in range(0, H, 6): d.line([(0, k), (W, k)], fill=(255, 255, 255, 6), width=1)   # scanlines
    hud(img, t, "ir", 210, rec=True, label="WTW-01")
    g = 0 if t > 0.35 else (1 if int(t * 30) % 2 == 0 else 0)
    mt(img, (W / 2 + 14 * g, 430), "THE WAR THIS WEEK", "Anton-Regular.ttf", 170, WHITE, t - 0.05, "slam", 0.28, dur - t)
    mt(img, (W / 2, 590), "ANIMATED", "BlackOpsOne-Regular.ttf", 110, RED, t - 0.45, "slide_r", 0.35, dur - t)
    mt(img, (W / 2, 720), "EPISODE 1  ·  SURRENDER TO A DRONE", "Oswald.ttf", 48, AMB, t - 0.9, "type", 0.7, dur - t)
    return img

# ---------- S10 eyes in the sky: radar scope with many drone blips
def g_watch(t, dur):
    img = Image.new("RGBA", (W, H), (6, 16, 12, 255)); d = ImageDraw.Draw(img)
    cx, cy, R = W / 2, H / 2 + 30, 470
    for r in range(1, 5): d.ellipse([cx - R * r / 4, cy - R * r / 4, cx + R * r / 4, cy + R * r / 4], outline=(40, 120, 80, 255), width=2)
    d.line([(cx - R, cy), (cx + R, cy)], fill=(40, 120, 80, 255), width=2); d.line([(cx, cy - R), (cx, cy + R)], fill=(40, 120, 80, 255), width=2)
    a = t * 2.2
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay)
    for k in range(30):
        aa = a - k * 0.03; dl.pieslice([cx - R, cy - R, cx + R, cy + R], math.degrees(aa) - 2, math.degrees(aa), fill=(80, 255, 150, int(90 * (1 - k / 30))))
    img.alpha_composite(lay)
    rng = np.random.default_rng(5); nb = int(4 + 22 * eo(t / (dur * 0.8)))
    for k in range(nb):
        r = rng.uniform(0.15, 0.95) * R; th = rng.uniform(0, 2 * math.pi) + t * rng.uniform(-0.05, 0.05)
        x, y = cx + r * math.cos(th), cy + r * math.sin(th)
        since = (a - th) % (2 * math.pi); br = max(0.25, 1 - since / 4)
        drone_icon(d, x, y, 0.45, (120, 255, 170, int(255 * br)), th, t)
    mt(img, (W / 2, 70), "EVERY METRE, WATCHED", "Anton-Regular.ttf", 84, (150, 255, 190), t - 0.1, "drop", 0.35, dur - t)
    tag(img, (80, H - 140), f"DRONES OVERHEAD: {nb}", t - 0.5, dur - t, (120, 255, 170), 34)
    return img

def soldier2d(d, x, y, s=1.0, col=(20, 22, 26, 255), pose="walk", ph=0.0):
    """simple 2D silhouette person (side view)"""
    hr = 13 * s; d.ellipse([x - hr, y - 92 * s - hr, x + hr, y - 92 * s + hr], fill=col)
    d.line([(x, y - 78 * s), (x, y - 38 * s)], fill=col, width=int(16 * s))
    sw = math.sin(ph) * 14 * s
    d.line([(x, y - 40 * s), (x + sw, y)], fill=col, width=int(10 * s)); d.line([(x, y - 40 * s), (x - sw, y)], fill=col, width=int(10 * s))
    if pose == "up":
        d.line([(x, y - 74 * s), (x - 14 * s, y - 122 * s)], fill=col, width=int(8 * s)); d.line([(x, y - 74 * s), (x + 14 * s, y - 122 * s)], fill=col, width=int(8 * s))
    else:
        d.line([(x, y - 74 * s), (x - sw * 0.8, y - 42 * s)], fill=col, width=int(8 * s)); d.line([(x, y - 74 * s), (x + sw * 0.8 + 6 * s, y - 44 * s)], fill=col, width=int(8 * s))

# ---------- S12 small groups sent forward into holes (side cross-section)
def g_groups(t, dur):
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255)); d = ImageDraw.Draw(img)
    for y in range(0, 640, 4): d.line([(0, y), (W, y)], fill=(int(70 + y * 0.08), int(84 + y * 0.08), int(100 + y * 0.07), 255), width=4)   # winter sky
    gy = 640; d.rectangle([0, gy, W, H], fill=(70, 58, 48, 255)); d.rectangle([0, gy, W, gy + 18], fill=(*SNOW, 255))
    for k in range(0, H - gy, 30): d.line([(0, gy + 18 + k), (W, gy + 18 + k)], fill=(62, 52, 44, 255), width=2)
    zx0, zx1 = 560, 1620
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).rectangle([zx0, 0, zx1, gy], fill=(*RED, 50)); img.alpha_composite(lay)
    d = ImageDraw.Draw(img); d.line([(zx0, 0), (zx0, gy)], fill=(*RED, 255), width=3); d.line([(zx1, 0), (zx1, gy)], fill=(*RED, 255), width=3)
    txt(img, ((zx0 + zx1) / 2, 90), "KILL ZONE", font("Anton-Regular.ttf", 70), (255, 110, 100), 1)
    holes = [(820, 3), (1180, 2), (1460, 3)]
    for hx, n in holes:
        d.rectangle([hx - 70, gy, hx + 70, gy + 120], fill=(26, 22, 20, 255)); d.rectangle([hx - 80, gy - 12, hx + 80, gy + 6], fill=(90, 80, 60, 255))
    for gi, (hx, n) in enumerate(holes):   # group gi walks from the right edge (their side) into hole
        st = 0.3 + gi * 0.7; u = cl((t - st) / 2.2)
        for m in range(n):
            x0 = W + 60 + m * 46; x = lerp(x0, hx + (m - 1) * 34, ez(u)); y = gy if u < 0.92 else gy + 100 * ez((u - 0.92) / 0.08)
            if u > 0: soldier2d(d, x, y, 0.85, (18, 20, 22, 255), "walk", t * 9 + m)
    for hx, n in holes: d.rectangle([hx - 70, gy + 120, hx + 70, gy + 140], fill=(70, 58, 48, 255))
    for k in range(3):
        ph = (t * 0.25 + k / 3) % 1; drone_icon(d, ph * W, 200 + 60 * k, 0.7, (235, 235, 240, 255), 0, t)
    mt(img, (W / 2, 900), "SENT FORWARD. INTO THE HOLES.", "Anton-Regular.ttf", 64, WHITE, t - 1.0, "rise", 0.4, dur - t)
    return img

# ---------- S15 days pass: warmth / food / water drain, frost creeps
def g_days(t, dur):
    img = Image.new("RGBA", (W, H), (12, 16, 24, 255)); d = ImageDraw.Draw(img)
    # day/night: sun and moon arcs
    cyc = (t / 1.2) % 1; ang = math.pi * cyc; cx, cy, R = W / 2, 760, 560
    sky = (int(lerp(18, 70, math.sin(ang))), int(lerp(22, 86, math.sin(ang))), int(lerp(34, 110, math.sin(ang))))
    img.paste(Image.new("RGBA", (W, 760), (*sky, 255)), (0, 0)); d = ImageDraw.Draw(img)
    sx, sy = cx - R * math.cos(ang), cy - R * 0.9 * math.sin(ang)
    isday = int(t / 1.2) % 2 == 0
    d.ellipse([sx - 50, sy - 50, sx + 50, sy + 50], fill=(255, 220, 140, 255) if isday else (220, 225, 240, 255))
    d.rectangle([0, 760, W, H], fill=(*SNOW, 255))
    d.rectangle([cx - 160, 760, cx + 160, 900], fill=(30, 26, 22, 255))
    for k in range(3):
        hx = cx - 90 + k * 90; sh_ = 3 * math.sin(t * 30 + k)   # shivering heads + shoulders
        d.ellipse([hx - 24 + sh_, 790, hx + 24 + sh_, 838], fill=(12, 12, 14, 255)); d.pieslice([hx - 52 + sh_, 830, hx + 52 + sh_, 930], 180, 360, fill=(12, 12, 14, 255))
    d.rectangle([cx - 170, 750, cx + 170, 770], fill=(*SNOW, 255))
    bars = (("WARMTH", (255, 150, 80)), ("FOOD", (255, 210, 90)), ("WATER", (110, 190, 255)))
    for i, (nm, col) in enumerate(bars):
        v = cl(1 - (t / dur) * (0.75 + 0.1 * i)); x0, y0 = 110, 120 + i * 90
        d.rectangle([x0 + 230, y0, x0 + 730, y0 + 46], outline=(230, 230, 230, 255), width=3)
        d.rectangle([x0 + 236, y0 + 6, x0 + 236 + int(488 * v), y0 + 40], fill=(*col, 255) if v > 0.25 or int(t * 4) % 2 else (*RED, 255))
        txt(img, (x0, y0 + 23), nm, font("Oswald.ttf", 40), WHITE, 1, "lm", 2, False)
    # frost from the corners
    fr = ez(t / dur); lay = Image.new("L", (W, H), 0); dl = ImageDraw.Draw(lay); rng = np.random.default_rng(2)
    for k in range(260):
        corner = rng.integers(0, 4); bx = 0 if corner % 2 == 0 else W; by = 0 if corner < 2 else H
        r = rng.uniform(40, 520) * fr; a = rng.uniform(0, math.pi / 2)
        x = bx + (1 if bx == 0 else -1) * r * math.cos(a); y = by + (1 if by == 0 else -1) * r * math.sin(a)
        dl.line([(bx, by), (x, y)], fill=int(rng.uniform(60, 160)), width=int(rng.uniform(1, 4)))
    lay = lay.filter(ImageFilter.GaussianBlur(2)); fro = Image.new("RGBA", (W, H), (220, 235, 255, 255)); fro.putalpha(lay); img.alpha_composite(fro)
    mt(img, (W - 380, 170), "THE COLD", "Anton-Regular.ttf", 90, (180, 220, 255), t - 0.4, "slam", 0.28, dur - t)
    mt(img, (W - 380, 290), "THE HUNGER", "Anton-Regular.ttf", 90, AMB, t - dur * 0.55, "slam", 0.28, dur - t)
    return img

# ---------- S16 the drone crew's dugout (back view, no faces)
def g_op(t, dur, feed=None):
    img = Image.new("RGBA", (W, H), (8, 9, 12, 255)); d = ImageDraw.Draw(img)
    for k in range(0, W, 60): d.rectangle([k, 0, k + 56, 210], fill=(36 + (k // 60) % 3 * 4, 28, 20, 255))   # log ceiling
    z = 1 + 0.05 * ez(t / dur); ox = -30 * ez(t / dur)
    mons = [(520, 300, 560, 340), (1120, 280, 600, 370), (1760, 330, 300, 280)]
    for i, (x, y, w, h) in enumerate(mons):
        x = (x - W / 2) * z + W / 2 + ox; y = (y - H / 2) * z + H / 2; w *= z; h *= z
        glow = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(glow).rectangle([x - w / 2 - 60, y - h / 2 - 60, x + w / 2 + 60, y + h / 2 + 60], fill=(110, 150, 140, 90))
        img.alpha_composite(glow.filter(ImageFilter.GaussianBlur(60)))
        d = ImageDraw.Draw(img); d.rectangle([x - w / 2 - 10, y - h / 2 - 10, x + w / 2 + 10, y + h / 2 + 10], fill=(20, 20, 22, 255))
        if feed is not None and i == 1:
            fe = feed.resize((int(w), int(h))); img.paste(fe, (int(x - w / 2), int(y - h / 2)))
        else:
            sc = Image.new("RGBA", (int(w), int(h)), (40, 60, 58, 255)); ds = ImageDraw.Draw(sc)
            for k in range(12): ds.line([(0, (k * 37 + t * 40 * (i + 1)) % h), (w, (k * 37 + t * 40 * (i + 1)) % h)], fill=(90, 140, 120, 255), width=2)
            drone_icon(ds, w / 2 + 60 * math.sin(t + i), h / 2, 0.6, (200, 255, 220, 255), t, t); img.paste(sc, (int(x - w / 2), int(y - h / 2)))
    d = ImageDraw.Draw(img)
    # operator silhouette from behind with headset + goggles strap, hands on controller
    bx = W / 2 - 80 + ox; by = H + 40
    d.ellipse([bx - 120, by - 560, bx + 120, by - 300], fill=(4, 4, 6, 255))   # head
    d.arc([bx - 140, by - 590, bx + 140, by - 320], 200, 340, fill=(30, 30, 34, 255), width=22)   # headset band
    d.ellipse([bx - 160, by - 470, bx - 110, by - 390], fill=(24, 24, 28, 255)); d.ellipse([bx + 110, by - 470, bx + 160, by - 390], fill=(24, 24, 28, 255))
    d.polygon([(bx - 420, by), (bx - 300, by - 330), (bx + 300, by - 330), (bx + 420, by)], fill=(6, 6, 8, 255))
    rim = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(rim).arc([bx - 122, by - 562, bx + 122, by - 298], 190, 350, fill=(140, 200, 180, 200), width=4)
    img.alpha_composite(rim.filter(ImageFilter.GaussianBlur(2)))
    mt(img, (90, 120), "DECEMBER 2026  ·  SUMY SECTOR", "Oswald.ttf", 46, AMB, t - 0.2, "type", 0.8, dur - t, anchor="lm")
    mt(img, (90, 190), "UKRAINIAN DRONE CREW", "Anton-Regular.ttf", 60, WHITE, t - 1.0, "slide_l", 0.4, dur - t, anchor="lm")
    return img

# ---------- S23 seconds to decide
def g_count(t, dur):
    img = Image.new("RGBA", (W, H), (10, 6, 8, 255)); d = ImageDraw.Draw(img)
    pulse = 0.5 + 0.5 * math.sin(t * 7.5)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([W / 2 - 520, H / 2 - 520, W / 2 + 520, H / 2 + 520], fill=(160, 20, 20, int(70 + 50 * pulse)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(120))); d = ImageDraw.Draw(img)
    cx, cy, R = W / 2, H / 2, 300; frac = 1 - cl(t / dur)
    d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(60, 50, 50, 255), width=26)
    d.arc([cx - R, cy - R, cx + R, cy + R], -90, -90 + 360 * frac, fill=(*RED, 255), width=26)
    sec = max(0, int(math.ceil(frac * 10)))
    txt(img, (cx, cy - 10), f"{sec:02d}", font("Anton-Regular.ttf", 240), WHITE, 1)
    txt(img, (cx, cy + 170), "SECONDS", font("Oswald.ttf", 42), (220, 200, 200), 1)
    mt(img, (330, H / 2), "REAL?", "Anton-Regular.ttf", 130, WHITE, t - 0.3, "slide_l", 0.35, dur - t)
    mt(img, (W - 330, H / 2), "TRAP?", "Anton-Regular.ttf", 130, (255, 90, 80), t - 0.8, "slide_r", 0.35, dur - t)
    return img

# ---------- S30 the walk: route drawn across the kill zone, drone leads, 4 dots follow
def g_route(t, dur, done=False):
    T = plate().transpose(Image.FLIP_LEFT_RIGHT)
    img = pan(T, t, dur, 1150, 700, 1250, 690, 1.05, 1.12).convert("RGBA")
    img.alpha_composite(Image.new("RGBA", (W, H), (10, 14, 20, 70)))
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); dl = ImageDraw.Draw(lay); dl.rectangle([420, 0, 1500, H], fill=(*RED, 60)); img.alpha_composite(lay)
    d = ImageDraw.Draw(img); d.line([(420, 0), (420, H)], fill=(*RED, 255), width=4); d.line([(1500, 0), (1500, H)], fill=(*RED, 255), width=4)
    txt(img, (960, 80), "KILL ZONE", font("Anton-Regular.ttf", 64), (255, 120, 110), 0.9)
    txt(img, (1710, 150), "RUSSIAN\nPOSITIONS", font("Oswald.ttf", 38), (255, 190, 180), 1)
    txt(img, (210, 150), "UKRAINIAN\nLINES", font("Oswald.ttf", 38), (190, 220, 255), 1)
    path = [(1330, 610), (1210, 560), (1100, 640), (980, 600), (860, 690), (760, 630), (640, 700), (520, 660), (300, 690)]
    seg = [math.dist(path[i], path[i + 1]) for i in range(len(path) - 1)]; L = sum(seg)
    def at(s):
        for i, l in enumerate(seg):
            if s <= l: u = s / l; return (lerp(path[i][0], path[i + 1][0], u), lerp(path[i][1], path[i + 1][1], u))
            s -= l
        return path[-1]
    u = 1.0 if done else eo(t / (dur * 0.92)); s = L * u
    pts = [path[0]]; acc = 0
    for i, l in enumerate(seg):
        if acc + l < s: pts.append(path[i + 1]); acc += l
        else: pts.append(at(s)); break
    d.rectangle([1300, 590, 1360, 630], fill=(30, 26, 22, 255))
    for k in range(0, len(pts) - 1):
        a, b = pts[k], pts[k + 1]; n = int(math.dist(a, b) / 22)
        for j in range(n):
            if j % 2 == 0: d.line([(lerp(a[0], b[0], j / max(n, 1)), lerp(a[1], b[1], j / max(n, 1))), (lerp(a[0], b[0], (j + 1) / max(n, 1)), lerp(a[1], b[1], (j + 1) / max(n, 1)))], fill=(120, 255, 160, 255), width=7)
    hx, hy = at(s); drone_icon(d, hx, hy - 30, 0.85, (255, 255, 255, 255), t * 0.2, t)
    for m in range(4):
        px_, py_ = at(max(0, s - 70 - m * 42)); d.ellipse([px_ - 11, py_ - 11, px_ + 11, py_ + 11], fill=(255, 245, 230, 255), outline=(20, 20, 20, 255), width=3)
    if done:
        a_ = eob((t - 0.2) / 0.4); r = 90 * a_
        d.ellipse([300 - r, 690 - r, 300 + r, 690 + r], fill=(40, 170, 90, 255))
        if a_ > 0.5: d.line([(300 - 40, 690), (300 - 8, 725), (300 + 48, 655)], fill=(255, 255, 255, 255), width=16)
        mt(img, (W / 2, 900), "ALL FOUR MADE IT", "Anton-Regular.ttf", 96, WHITE, t - 0.5, "slam", 0.3, dur - t)
    else:
        mt(img, (W / 2, 950), "STEP BY STEP", "Anton-Regular.ttf", 80, WHITE, t - 0.6, "rise", 0.4, dur - t)
    return img
def g_arrive(t, dur): return g_route(t, dur, True)

# ---------- S37 every captured soldier = a chance to bring someone home
def g_home(t, dur):
    img = Image.new("RGBA", (W, H), (14, 18, 26, 255)); d = ImageDraw.Draw(img)
    n = 7
    for k in range(n):
        x = 260 + k * 233; on = cl((t - 0.3 - k * 0.22) / 0.3)
        pc = (210, 214, 222, 255); d.ellipse([x - 34, 330, x + 34, 398], fill=pc); d.pieslice([x - 80, 410, x + 80, 570], 180, 360, fill=pc)
        y0, y1 = 500, 700
        if on > 0: d.line([(x, y0), (x, lerp(y0, y1, eo(on)))], fill=(*AMB, 255), width=5)
        hy = 800; c = (255, 210, 120, 255) if on >= 1 else (70, 74, 84, 255)
        d.polygon([(x - 60, hy), (x, hy - 60), (x + 60, hy)], fill=c); d.rectangle([x - 46, hy, x + 46, hy + 70], fill=c)
        d.rectangle([x - 12, hy + 26, x + 12, hy + 70], fill=(14, 18, 26, 255))
        if on >= 1:
            g = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(g).ellipse([x - 90, hy - 80, x + 90, hy + 100], fill=(255, 200, 100, 60)); img.alpha_composite(g.filter(ImageFilter.GaussianBlur(30))); d = ImageDraw.Draw(img)
    mt(img, (W / 2, 150), "ONE CAPTURED SOLDIER", "Anton-Regular.ttf", 80, WHITE, t - 0.1, "drop", 0.35, dur - t)
    mt(img, (W / 2, 250), "= ONE MORE WAY TO BRING SOMEONE HOME", "Oswald.ttf", 52, AMB, t - 0.7, "rise", 0.4, dur - t)
    return img

# ---------- S40 end card
def g_end(t, dur):
    img = Image.new("RGBA", (W, H), (*INK, 255)); d = ImageDraw.Draw(img)
    for k in range(0, H, 6): d.line([(0, k), (W, k)], fill=(255, 255, 255, 5), width=1)
    mt(img, (W / 2, 360), "THE WAR THIS WEEK", "Anton-Regular.ttf", 150, WHITE, t - 0.05, "slam", 0.28, dur - t + 9)
    mt(img, (W / 2, 500), "ANIMATED", "BlackOpsOne-Regular.ttf", 96, RED, t - 0.4, "slide_r", 0.35, dur - t + 9)
    mt(img, (W / 2, 660), "New episode every week. One real moment, rebuilt.", "Oswald.ttf", 44, AMB, t - 1.0, "type", 1.0, dur - t + 9)
    f = font("Oswald.ttf", 26)
    for i, s in enumerate(["Sources: UNITED24 Media (14 Dec 2026), Just Security (16 Dec 2026)", "Account: Ukraine's 14th Army Corps. The Russian side has not commented.", "Animated reconstruction. Not real footage."]):
        txt(img, (W / 2, 860 + i * 40), s, f, (190, 190, 185), cl((t - 1.6 - i * 0.2) / 0.4), stroke=1, shadow=False)
    return img

# ---------- S17b "Find positions. Strike them." drone HUD over the real sector, target boxes pop on positions
def g_strike(t, dur):
    T = plate(); img = pan(T, t, dur, 1300, 640, 1180, 700, 1.6, 1.9)
    img = thermal(img).convert("RGBA") if False else img.convert("RGBA")
    hud(img, t, "day", 140, zoom=4.0 + t * 0.3)
    d = ImageDraw.Draw(img); boxes = [(560, 420, "POSITION"), (1240, 610, "POSITION"), (1500, 360, "POSITION")]
    for i, (x, y, lab) in enumerate(boxes):
        u = t - 0.4 - i * 0.55
        if u > 0:
            p = eob(u / 0.3); s_ = 1.8 - 0.8 * p; w2 = 70 * s_
            col = (255, 70, 60, 255) if t > dur * 0.62 else (*HUDC, 255)
            for sx in (-1, 1):
                for sy in (-1, 1):
                    X, Y = x + sx * w2, y + sy * w2; d.line([(X, Y - sy * 24), (X, Y), (X - sx * 24, Y)], fill=col, width=4)
            d.text((x, y - w2 - 24), "STRIKE" if t > dur * 0.62 else lab, font=font("Oswald.ttf", 28), fill=col, anchor="mm")
    mt(img, (W / 2, 950), "FIND THEM. STRIKE THEM.", "Anton-Regular.ttf", 76, WHITE, t - 0.2, "rise", 0.4, dur - t)
    return img

# ---------- S21 one word, written by hand: digital "enhance" from blocks to sharp
def g_enhance(t, dur):
    P = cached("paper2", lambda: paper_tex(1600, 1000, 9)); im = P.copy().convert("RGBA"); d = ImageDraw.Draw(im)
    d.text((800, 520), "HELP", font=font("PermanentMarker-Regular.ttf", 360), fill=(22, 24, 30, 255), anchor="mm")
    im = im.rotate(-4, resample=Image.BICUBIC, fillcolor=(40, 44, 40, 255))
    u = ez(t / (dur * 0.7)); blk = int(lerp(64, 1, u))
    if blk > 1: im = im.resize((1600 // blk, 1000 // blk), Image.BILINEAR).resize((1600, 1000), Image.NEAREST)
    z = 1 + 0.12 * ez(t / dur); bg = Image.new("RGBA", (W, H), (30, 34, 30, 255))
    sm = im.resize((int(1600 * z), int(1000 * z))); bg.alpha_composite(sm, (int(W / 2 - sm.width / 2), int(H / 2 - sm.height / 2)))
    img = grain(bg, t, 14, 0.4).convert("RGBA"); hud(img, t, "day", 38, zoom=lerp(4, 16, u))
    if blk > 1: mt(img, (W / 2, 900), "ENHANCING...", "Oswald.ttf", 44, HUDC, t, "type", 0.5, dur * 0.7 - t)
    return img

# ---------- S22 "Help." silence: the word alone in red, heartbeat pulse
def g_helpred(t, dur):
    img = Image.new("RGBA", (W, H), (6, 4, 5, 255)); pulse = math.exp(-((t % 0.9) / 0.12) ** 2) + 0.6 * math.exp(-(((t % 0.9) - 0.22) / 0.1) ** 2)
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).ellipse([W / 2 - 600, H / 2 - 360, W / 2 + 600, H / 2 + 360], fill=(170, 20, 20, int(40 + 80 * pulse)))
    img.alpha_composite(lay.filter(ImageFilter.GaussianBlur(140)))
    sc = 1 + 0.04 * pulse + 0.03 * t
    txt(img, (W / 2, H / 2), "HELP", font("PermanentMarker-Regular.ttf", int(300 * sc)), (240, 60, 50), cl(t / 0.25))
    hud(img, t, "ir", 31, rec=True)
    return img

# ---------- S24 "Or is it a trap?": HUD over the tree line, question marks on shapes in the trees
def g_trap(t, dur):
    T = plate(); img = pan(T, t, dur, 1200, 260, 1240, 250, 2.2, 2.6)
    img = thermal(img).convert("RGBA"); hud(img, t, "ir", 160, zoom=9.0)
    d = ImageDraw.Draw(img)
    for i, (x, y) in enumerate(((620, 520), (1080, 470), (1420, 560))):
        u = t - 0.5 - i * 0.45
        if u > 0:
            p = eob(u / 0.3); r = 60 * (1.6 - 0.6 * p); a = 255 if int(t * 5 + i) % 2 else 170
            d.rectangle([x - r, y - r, x + r, y + r], outline=(255, 70, 60, a), width=4); d.text((x, y), "?", font=font("Anton-Regular.ttf", 80), fill=(255, 70, 60, a), anchor="mm")
    mt(img, (W / 2, 930), "OR A TRAP?", "Anton-Regular.ttf", 110, (255, 90, 80), t - 0.2, "slam", 0.3, dur - t)
    return img
