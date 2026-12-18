"""Motion graphics for the Villers-Bocage minute (Yarnhub/Kingsmap style): 3D-tracked tags with leader lines,
kinetic words, hit pops, a tank counter, a target ring. Camera paths mirror vb/minute.py and vb/t10.py so tags stick to the objects.
overlay(img, seg_name, local_t, global_t, words) -> img"""
import math, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); FD = f"{R}/reels3/tiger/fonts"
_F = {}
def ft(n, s):
    k = (n, s)
    if k not in _F: _F[k] = ImageFont.truetype(f"{FD}/{n}", s)
    return _F[k]
W, H = 1920, 1080
def sm(x): x = max(0.0, min(1.0, x)); return x * x * (3 - 2 * x)
def ez(x): x = max(0.0, min(1.0, x)); return 1 - (1 - x) ** 3
H_, TX, TY = 40.0, 176.0, 6.0
def hz0(x, y): return H_ * sm((x - 100) / 130) + 1.6 * math.sin(x * 0.07 + 1.3) * math.sin(y * 0.09) * sm((x - 105) / 40)
def hz(x, y): w = sm((math.hypot(x - TX, y - TY) - 6) / 6); return hz0(x, y) * w + hz0(TX, TY) * (1 - w)
def tiger_x(t): return 46.0 - 2.6 * t + 0.9 * (1 - math.exp(-t))
def V(*a): return list(a)
def sub(a, b): return [a[i] - b[i] for i in range(3)]
def dot(a, b): return sum(a[i] * b[i] for i in range(3))
def cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def nrm(a): l = math.sqrt(dot(a, a)); return [x / l for x in a]
def cam(seg, t):
    if seg == "street": return V(-7 + 0.55 * t, 1.6 - 0.05 * t, 1.65), V(12 + 0.4 * t, -1.0, 1.4), 40
    if seg == "crew": u = t / 2.4; return V(-2.6 + 0.35 * u, 3.0 - 0.3 * u, 1.55 + 0.02 * math.sin(t * 2)), V(1.0, 0.6, 1.5), 65 + 6 * u
    if seg == "cafe": u = t / 5.3; return V(-1.6 + 0.9 * u, -3.0, 1.5), V(9.2 + 0.4 * u, -3.75, 1.75), 35
    if seg == "pan":
        u = sm((t - 0.7) / 3.4); a = V(20, 0.0, 1.6); b = V(TX, TY, hz(TX, TY) + 6); return V(-2.0, 0.6, 1.7 + 0.4 * u), [a[i] + (b[i] - a[i]) * u for i in range(3)], 35 + 20 * u
    if seg == "hill":
        z = hz(176, 6); u = t / 3.2; cx, cy = 176 + 10 - 2.0 * u, 6 + 2.0 - 0.3 * u; cz = max(z + 4.4 - 0.4 * u, hz(cx, cy) + 2.4); return V(cx, cy, cz), V(136, 3, cz - 15.5), 35
    if seg == "hill2": z = hz(176, 6); u = t / 3.2; return V(176 - 8.5 + 1.0 * u, 6 - 3.6 + 0.4 * u, z + 0.9), V(176, 6, z + 2.4), 40
    if seg == "fire": return V(24.8, 3.3, 0.95), V(31.5, 0.7, 2.0), 32
    if seg == "hit": return V(9.0 + 0.25 * t, 2.2, 1.3), V(20, -2.4, 1.8), 40
    if seg == "bounce": x = 37.0 - 1.6 * t; return V(x - 6.8, 3.25, 1.0), V(x - 2.2, 0.9, 1.6), 30
    if seg == "tail":
        tt = 124 / 24 + t; x = tiger_x(tt)
        if tt < 163 / 24: u = tt - 3.58; return V(x - 8.2 + 0.25 * u, 3.3, 1.25 + 0.05 * u), V(x + 0.2, 0.9, 2.3), 42
        u = tt - 6.79; return V(10.6 + 0.18 * u, -3.75, 1.1), V(26.0 - 0.6 * u, 1.6, 1.9), 38
    return None
def proj(seg, t, p):
    c, tg, lens = cam(seg, t); f = nrm(sub(tg, c)); r = nrm(cross(f, [0, 0, 1])); u = cross(r, f); d = sub(p, c); z = dot(d, f)
    if z <= 0.1: return None
    k = lens / 36.0 * W; return (W / 2 + dot(d, r) / z * k, H / 2 - dot(d, u) / z * k)
# ---------- drawing ----------
def tag(d, ov, p, a, title, subt, side=1, dy=-150, col=(255, 210, 70)):
    """dot on the object, leader line up and out, then a label that types on. a = 0..1 progress"""
    if p is None or a <= 0: return
    x, y = p; al = int(255 * min(1, a * 3))
    rr = 7 + 3 * math.sin(a * 20) * (a < 0.3)
    d.ellipse([x - rr, y - rr, x + rr, y + rr], outline=(255, 255, 255, al), width=3); d.ellipse([x - 3, y - 3, x + 3, y + 3], fill=(255, 255, 255, al))
    l1 = ez((a - 0.08) / 0.25); ex, ey = x + side * 90 * l1, y + dy * l1
    d.line([(x, y), (ex, ey)], fill=(255, 255, 255, al), width=3)
    l2 = ez((a - 0.3) / 0.2); fx = ex + side * 260 * l2; d.line([(ex, ey), (fx, ey)], fill=(255, 255, 255, al), width=3)
    if l2 > 0.6:
        k = int(len(title) * min(1, (a - 0.4) / 0.25)); tw = d.textlength(title, font=ft("Anton-Regular.ttf", 50))
        tx = ex + 10 if side > 0 else fx + 10 - 0
        if side < 0: tx = fx
        d.rectangle([tx - 6, ey - 70, tx + max(tw, d.textlength(subt, font=ft("Oswald.ttf", 28))) + 14, ey - 6], fill=(10, 10, 10, int(150 * min(1, (a - 0.4) * 4))))
        d.text((tx + 4, ey - 72), title[:k], font=ft("Anton-Regular.ttf", 50), fill=(255, 255, 255, 255))
        if a > 0.6: d.text((tx + 4, ey + 2), subt[:int(len(subt) * min(1, (a - 0.6) / 0.2))], font=ft("Oswald.ttf", 28), fill=(*col, 255))
def kinetic(ov, text, a, y=0.5, size=150, col=(255, 255, 255), stroke=(0, 0, 0)):
    """word slams in (scale 1.6 -> 1), holds, fades"""
    if a <= 0 or a >= 1: return
    s = 1 + 0.6 * (1 - ez(a / 0.12)); al = min(1, a / 0.06) * min(1, (1 - a) / 0.15)
    f = ft("Anton-Regular.ttf", int(size * s)); d = ImageDraw.Draw(ov); w = d.textlength(text, font=f)
    d.text(((W - w) / 2, H * y - size * s * 0.6), text, font=f, fill=(*col, int(255 * al)), stroke_width=int(6 * s), stroke_fill=(*stroke, int(220 * al)))
def ring(d, p, a, r0=70, label=None, col=(230, 50, 40)):
    if p is None or a <= 0: return
    x, y = p; r = r0 * (1.6 - 0.6 * ez(a / 0.3)) + 6 * math.sin(a * 12); al = int(255 * min(1, a * 4))
    d.ellipse([x - r, y - r, x + r, y + r], outline=(*col, al), width=6)
    for k in range(4):
        ang = k * math.pi / 2; d.line([(x + math.cos(ang) * (r + 8), y + math.sin(ang) * (r + 8)), (x + math.cos(ang) * (r + 34), y + math.sin(ang) * (r + 34))], fill=(*col, al), width=6)
    if label: f = ft("Anton-Regular.ttf", 54); w = d.textlength(label, font=f); d.text((x - w / 2, y - r - 96), label, font=f, fill=(255, 255, 255, al), stroke_width=4, stroke_fill=(0, 0, 0, al))
def counter(d, n, a, label="BRITISH TANKS DESTROYED"):
    if a <= 0: return
    al = int(255 * min(1, a)); x0, y0 = W - 520, 60
    d.rectangle([x0, y0, W - 60, y0 + 150], fill=(12, 12, 12, int(170 * min(1, a)))); d.rectangle([x0, y0, x0 + 10, y0 + 150], fill=(220, 40, 35, al))
    d.text((x0 + 30, y0 + 12), label, font=ft("Oswald.ttf", 30), fill=(230, 220, 200, al))
    d.text((x0 + 30, y0 + 46), str(n), font=ft("Anton-Regular.ttf", 90), fill=(255, 70, 55, al))
def stamp(d, text, sub_, a):
    if a <= 0 or a >= 1: return
    al = int(255 * min(1, a / 0.1) * min(1, (1 - a) / 0.15)); x, y = 80, 70; k = int(len(text) * min(1, a / 0.25))
    d.text((x, y), text[:k], font=ft("Anton-Regular.ttf", 70), fill=(255, 255, 255, al), stroke_width=3, stroke_fill=(0, 0, 0, al))
    d.text((x + 4, y + 88), sub_, font=ft("Oswald.ttf", 32), fill=(255, 210, 70, int(al * min(1, max(0, a - 0.2) / 0.1))))
# ---------- the edit ----------
def overlay(im, seg, t, T, words, seg_len):
    ov = Image.new("RGBA", im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
    def wa(key, dur=1.2):   # progress of a kinetic word cued on a narration word time
        w = words.get(key); return -1 if w is None else (T - w) / dur
    if seg == "street":
        stamp(d, "08:30 AM", "VILLERS-BOCAGE, NORMANDY", (t + 0.3) / (seg_len + 0.6))
        tag(d, ov, proj(seg, t, [4.0, -1.0, 2.35]), (t - 0.5) / 1.6, "CROMWELL", "BRITISH TANK  -  27 TONS  -  75 MM GUN", side=1, dy=-170)
    if seg == "crew": kinetic(ov, "ENGINES OFF.", wa("engines", 1.6), y=0.2, size=120)
    if seg == "cafe":
        tag(d, ov, proj(seg, t, [8.7, -3.3, 1.75]), (t - 0.4) / 1.8, "THE DESERT RATS", "7TH ARMOURED DIVISION  -  VETERANS OF AFRICA", side=-1, dy=-200)
    if seg == "pan":
        p = proj(seg, t, [160.0, -14.0, hz(160, -14) + 2]); ring(d, p, (t - 3.3) / 1.2, 60, "THE HILL")
        kinetic(ov, "NOBODY WATCHING", wa("nobody", 1.8), y=0.82, size=110, col=(255, 230, 140))
    if seg == "hill":
        tag(d, ov, proj(seg, t, [175.0, 6.0, hz(176, 6) + 2.0]), (t - 0.6) / 1.8, "TIGER I", "56 TONS  -  100 MM FRONT ARMOUR  -  88 MM GUN", side=-1, dy=-120, col=(255, 120, 100))
    if seg == "fire":
        kinetic(ov, "BOOM", (t - 0.75) / 0.8, y=0.45, size=230, col=(255, 235, 200), stroke=(120, 20, 0))
    if seg == "hit":
        counter(d, 1 if t > 0.35 else 0, (t - 0.35) / 0.3)
        ring(d, proj(seg, t, [20.0, -2.5, 1.6]), (t - 0.3) / 1.0, 120, None)
    if seg == "bounce":
        counter(d, 3 + int(min(3, max(0, t - 0.3) * 1.1)), 1)
        for th, dy_, dz in ((0.55, -0.5, 1.25), (1.75, 0.4, 2.15), (2.95, 0.9, 1.0)):
            x = 37.0 - 1.6 * th - 3.12; p = proj(seg, t, [x, 1.0 + dy_, dz]); a = (t - th) / 0.9
            if p and 0 < a < 1:
                f = ft("Anton-Regular.ttf", 64); al = int(255 * min(1, a * 8) * min(1, (1 - a) * 4)); s = "BOUNCED!"
                d.text((p[0] - 140, p[1] - 150 - 40 * a), s, font=f, fill=(255, 240, 120, al), stroke_width=4, stroke_fill=(0, 0, 0, al))
    if seg == "tail":
        n = 6 + int(min(8, max(0, t - 0.3) * 3.2)); counter(d, n, 1)
        kinetic(ov, "ONE TANK.", wa("one tank", 1.4), y=0.3, size=150)
    if seg == "end": pass
    return Image.alpha_composite(im.convert("RGBA"), ov).convert("RGB")
