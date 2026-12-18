"""Shared 2D look for "The War This Week, Animated": fonts, easing, moving text, drone HUD, grain.
Every 2D shot is a function f(t, dur) -> RGBA 1920x1080 image (t = seconds into the shot)."""
import math, os, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
W, H = 1920, 1080
R = os.path.dirname(os.path.abspath(__file__)); FD = f"{R}/../../reels3/tiger/fonts"
_F = {}
def font(n, s):
    k = (n, int(s))
    if k not in _F: _F[k] = ImageFont.truetype(f"{FD}/{n}", int(s))
    return _F[k]
def cl(x, a=0.0, b=1.0): return max(a, min(b, x))
def ez(x): x = cl(x); return x * x * (3 - 2 * x)
def eo(x): x = cl(x); return 1 - (1 - x) ** 3
def eob(x, k=1.7): x = cl(x); x -= 1; return 1 + x * x * ((k + 1) * x + k)
def lerp(a, b, t): return a + (b - a) * t
# palette
INK = (14, 17, 22); SLATE = (38, 46, 56); LAND = (58, 66, 74); UKR = (92, 104, 82); RED = (232, 52, 44); AMB = (255, 190, 60)
HUDC = (225, 255, 225); SNOW = (232, 238, 242); WHITE = (245, 245, 240)

def txt(img, xy, s, f, col=WHITE, alpha=1.0, anchor="mm", stroke=3, shadow=True):
    if alpha <= 0.01: return
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    if shadow: d.text((xy[0] + 3, xy[1] + 5), s, font=f, fill=(0, 0, 0, 150), anchor=anchor)
    d.text(xy, s, font=f, fill=(*col, 255), anchor=anchor, stroke_width=stroke, stroke_fill=(10, 10, 10, 230))
    if alpha < 1: lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.alpha_composite(lay)

def mt(img, xy, s, fname, size, col, u, kind="rise", dur=0.32, left=99.0, outd=0.22, anchor="mm", stroke=3):
    """moving text (MOTION_RULES): own entrance, overshoot + settle, leaves before the cut. u = s since entry, left = s to cut"""
    if u < 0 or left <= 0: return
    p = eob(u / dur, 2.2 if kind == "slam" else 1.7); a = min(1.0, u / (dur * 0.45)); q = 1 - min(1.0, left / outd)
    x, y = xy; sc = 1.0
    if kind == "slam": sc = 1.5 - 0.5 * p
    elif kind == "rise": y += 55 * (1 - p)
    elif kind == "drop": y -= 60 * (1 - p)
    elif kind == "slide_l": x -= 160 * (1 - p)
    elif kind == "slide_r": x += 160 * (1 - p)
    elif kind == "type":
        n = int(len(s) * cl(u / dur)); s = s[:n] + ("_" if n < len(s) and int(u * 8) % 2 == 0 else ""); a = 1
    y -= 22 * q * q; a *= 1 - q
    txt(img, (x, y), s, font(fname, max(8, int(size * sc))), col, a, anchor, stroke)

def tag(img, xy, s, u, left=99, col=AMB, size=34, kind="slide_l"):
    """label chip: dark box + coloured bar, slides in"""
    if u < 0 or left <= 0: return
    p = eob(u / 0.35); q = 1 - min(1.0, left / 0.22); a = min(1, u / 0.15) * (1 - q)
    f = font("Oswald.ttf", size); w = int(f.getlength(s)) + 44; h = size + 22
    x = xy[0] - (160 * (1 - p) if kind == "slide_l" else -160 * (1 - p)); y = xy[1] - 20 * q * q
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.rectangle([x, y, x + w, y + h], fill=(12, 14, 18, 215)); d.rectangle([x, y, x + 8, y + h], fill=(*col, 255))
    d.text((x + 24, y + h / 2), s, font=f, fill=(*WHITE, 255), anchor="lm")
    lay.putalpha(lay.getchannel("A").point(lambda v: int(v * a))); img.alpha_composite(lay)

def grain(img, t, amt=9, vig=0.55):
    a = np.asarray(img.convert("RGB"), np.float32)
    rng = np.random.default_rng(int(t * 1000) % 100000)
    n = rng.normal(0, amt, (H // 2, W // 2, 1)).astype(np.float32); n = np.repeat(np.repeat(n, 2, 0), 2, 1)
    a = a + n
    if vig:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32); r = ((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2
        a *= (1 - vig * 0.35 * np.clip(r - 0.25, 0, 2))[..., None]
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))

def account(img, u, left, s="ACCOUNT: UKRAINE'S 14TH ARMY CORPS"):
    """honesty line, bottom-left, small"""
    if u < 0 or left <= 0: return
    a = min(1, u / 0.4) * min(1, left / 0.3)
    txt(img, (60, H - 52), s, font("Oswald.ttf", 26), (215, 215, 205), 0.85 * a, "lm", 2, False)

def hud(img, t, mode="day", alt=120, bat=None, rec=True, coords=(51.17, 34.32), zoom=1.0, lock=None, label="UAV-119"):
    """drone camera HUD (our signature look): corner brackets, REC, battery, altitude, heading tape, GPS, crosshair."""
    d = ImageDraw.Draw(img); c = (*HUDC, 235) if mode == "day" else (255, 255, 255, 235); f = font("Oswald.ttf", 28); fs = font("Oswald.ttf", 22)
    m = 70; L = 70
    for sx, sy in ((m, m), (W - m, m), (m, H - m), (W - m, H - m)):
        dx = 1 if sx < W / 2 else -1; dy = 1 if sy < H / 2 else -1
        d.line([(sx, sy + dy * L), (sx, sy), (sx + dx * L, sy)], fill=c, width=4)
    cx, cy = W / 2, H / 2
    for a0, a1 in ((cx - 70, cx - 22), (cx + 22, cx + 70)): d.line([(a0, cy), (a1, cy)], fill=c, width=3)
    for b0, b1 in ((cy - 70, cy - 22), (cy + 22, cy + 70)): d.line([(cx, b0), (cx, b1)], fill=c, width=3)
    d.ellipse([cx - 4, cy - 4, cx + 4, cy + 4], outline=c, width=2)
    if rec and int(t * 2) % 2 == 0: d.ellipse([m + 30, m + 30, m + 52, m + 52], fill=(240, 40, 40, 255))
    if rec: d.text((m + 66, m + 41), "REC", font=f, fill=c, anchor="lm")
    tm = 13 * 3600 + 42 * 60 + 7 + t
    d.text((W / 2, m + 36), f"{label}   {mode.upper() if mode != 'day' else 'EO'}   {int(tm // 3600):02d}:{int(tm % 3600 // 60):02d}:{int(tm % 60):02d}", font=f, fill=c, anchor="mm")
    b = bat if bat is not None else 63 - t * 0.2
    d.rectangle([W - m - 150, m + 28, W - m - 40, m + 56], outline=c, width=3); d.rectangle([W - m - 40, m + 36, W - m - 34, m + 48], fill=c)
    d.rectangle([W - m - 146, m + 32, W - m - 146 + int(102 * b / 100), m + 52], fill=c); d.text((W - m - 160, m + 42), f"{int(b)}%", font=f, fill=c, anchor="rm")
    d.text((m + 30, H - m - 70), f"ALT {alt + 1.5 * math.sin(t * 1.3):05.1f} M", font=f, fill=c, anchor="lm")
    d.text((m + 30, H - m - 34), f"N {coords[0] + t * 0.00002:.5f}  E {coords[1] + t * 0.00001:.5f}", font=fs, fill=c, anchor="lm")
    d.text((W - m - 30, H - m - 70), f"ZOOM {zoom:.1f}x", font=f, fill=c, anchor="rm")
    bx = W - m - 30 - 4 * 14; d.text((bx - 10, H - m - 34), "SIG", font=fs, fill=c, anchor="rm")
    for q in range(4):
        hq = 8 + q * 5; x0 = bx + q * 14; y1 = H - m - 24
        (d.rectangle if q < 3 else d.rectangle)([x0, y1 - hq, x0 + 9, y1], fill=c if q < 3 else None, outline=c, width=2)
    hd = (212 + 6 * math.sin(t * 0.4)) % 360   # heading tape
    for k in range(-6, 7):
        deg = int(hd // 10 * 10 + k * 10); x = W / 2 + (deg - hd) * 9
        if abs(x - W / 2) > 300: continue
        d.line([(x, m + 64), (x, m + 78 if deg % 30 else m + 88)], fill=c, width=2)
        if deg % 30 == 0: d.text((x, m + 104), str(deg % 360), font=fs, fill=c, anchor="mm")
    if lock:   # (x, y, w, h, label, u)
        x, y, w, h, lab, u = lock; p = eob(u / 0.3); s = 1.8 - 0.8 * p; w2, h2 = w * s / 2, h * s / 2
        col = (255, 70, 60, 255) if "?" in lab or "HELP" in lab else c
        for sx in (-1, 1):
            for sy in (-1, 1):
                X, Y = x + sx * w2, y + sy * h2
                d.line([(X, Y - sy * 26), (X, Y), (X - sx * 26, Y)], fill=col, width=4)
        if u > 0.2: d.text((x, y - h2 - 26), lab, font=f, fill=col, anchor="mm")
    return img

def thermal(img):
    """grey white-hot look from a plain render: luminance, contrast, slight bloom"""
    a = np.asarray(img.convert("L"), np.float32) / 255
    a = np.clip((a - 0.08) / 0.85, 0, 1) ** 0.9
    im = Image.fromarray((a * 255).astype(np.uint8)).convert("RGB")
    return Image.blend(im, im.filter(ImageFilter.GaussianBlur(6)), 0.25)

def flash(img, a):
    if a <= 0: return img
    return Image.blend(img.convert("RGB"), Image.new("RGB", img.size, (255, 255, 255)), cl(a))

def paper_tex(w, h, seed=1):
    rng = np.random.default_rng(seed)
    base = np.array([238, 236, 228], np.float32)
    n = rng.normal(0, 1, (h // 8, w // 8)).astype(np.float32)
    n = np.asarray(Image.fromarray(((n + 3) * 40).clip(0, 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 120 - 1
    a = base[None, None] + n[..., None] * 7 + rng.normal(0, 3, (h, w, 1))
    # folds
    for k in range(2):
        x0 = int(w * (0.3 + 0.4 * k)); a[:, x0 - 2:x0 + 2] *= 0.93; a[:, x0 + 2:x0 + 30] *= 1.02
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
