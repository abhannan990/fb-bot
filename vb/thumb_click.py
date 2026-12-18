"""Clickbait thumbnails J/K/L: hand-coloured cut-out of Wittmann (Wikimedia 'Wittmann Michael (2-368).jpg', public domain)
+ Hitler inset (Bundesarchiv Bild 146-1989-099-15, CC BY-SA 3.0 DE) over our own rendered battle frames."""
import sys; sys.path.insert(0, '.')
import numpy as np, cv2, glob
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
from maprender import font, arrow
W, H = 1280, 720; S = 1920 / 581          # preview -> full-res scale
src = Image.open('/home/user/fb-bot/research/tiger/out/02.jpg').convert('L'); w, h = src.size
g = np.asarray(src)
# paint out the cap insignia (skull + eagle) so the thumbnail carries no SS badge
m = np.zeros_like(g)
for x0, y0, x1, y1 in ((244, 96, 312, 165), (185, 20, 315, 80)):
    X0, Y0, X1, Y1 = int(x0 * S), int(y0 * S), int(x1 * S), int(y1 * S); reg = g[Y0:Y1, X0:X1]
    m[Y0:Y1, X0:X1] = (reg > np.percentile(reg, 35) + 25) * 255
m = cv2.dilate(m, np.ones((15, 15), np.uint8))
g = cv2.inpaint(g, m, 9, cv2.INPAINT_TELEA)
nz = np.random.default_rng(2).normal(0, 7, g.shape); g = np.where(m > 0, np.clip(g + nz, 0, 255), g).astype(np.uint8)
L = np.asarray(ImageOps.autocontrast(Image.fromarray(g), cutoff=0.5), np.float32) / 255
def soft(fn, blur=30):
    mm = Image.new('L', (w, h), 0); fn(ImageDraw.Draw(mm)); return np.asarray(mm.filter(ImageFilter.GaussianBlur(blur)), np.float32)[..., None] / 255
sc = lambda pts: [(x * S, y * S) for x, y in pts]
col = np.ones((h, w, 3)) * np.array([0.62, 0.55, 0.45])                       # fur collar / jacket: brown-grey
for poly, c in (([(70, 160), (200, 20), (330, 15), (460, 120), (455, 210), (150, 270), (75, 255)], (0.62, 0.64, 0.58)),   # field-grey cap
                ([(118, 245), (190, 215), (420, 205), (462, 280), (440, 380), (380, 460), (370, 520), (220, 530), (190, 455), (120, 360)], (1.12, 0.84, 0.69))):  # face + neck skin
    mm = soft(lambda d: d.polygon(sc(poly), fill=255)); col = col * (1 - mm) + np.array(c) * mm
for e, c, b in (((255, 395, 335, 425), (1.15, 0.74, 0.66), 12), ((140, 170, 440, 230), (0.30, 0.30, 0.28), 20)):   # lips, cap band
    mm = soft(lambda d: d.ellipse([v * S for v in e], fill=255), b); col = col * (1 - mm) + np.array(c) * mm
rgb = np.clip(L[..., None] ** 0.95 * col * 1.08, 0, 1)
P = ImageEnhance.Contrast(ImageEnhance.Color(Image.fromarray((rgb * 255).astype(np.uint8))).enhance(1.25)).enhance(1.2)
P = P.filter(ImageFilter.UnsharpMask(4, 90, 2)).convert('RGBA')
A = np.asarray(Image.open('/tmp/tn4/w.png'), np.float32)[..., 3] / 255; A = np.clip((A - 0.4) / 0.2, 0, 1)
P.putalpha(Image.fromarray((A * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)))
def grade(im, dark=0.75, warm=(1.12, 0.95, 0.8)):
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.5)).enhance(1.25); a = np.asarray(im, np.float32) / 255
    yy, xx = np.mgrid[0:im.height, 0:im.width]; v = 1 - 1.1 * (((xx - im.width / 2) / im.width) ** 2 + ((yy - im.height / 2) / im.height) ** 2) * 1.6
    a = a * v[..., None] * np.array(warm) * dark; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def big(im, txt, xy, size, c, anchor="lm", stroke=10, box=None):
    d = ImageDraw.Draw(im); F = font("Anton-Regular.ttf", size)
    if box:
        b = d.textbbox(xy, txt, font=F, anchor=anchor); d.rectangle((b[0] - 18, b[1] - 12, b[2] + 18, b[3] + 14), fill=box); stroke = 0
    else: d.text((xy[0] + 6, xy[1] + 8), txt, font=F, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0))
    d.text(xy, txt, font=F, fill=c, anchor=anchor, stroke_width=stroke, stroke_fill=(10, 10, 10))
def person(hgt, crop=None, glow=(255, 70, 30)):
    p = P.crop(crop) if crop else P; r = hgt / p.height; p = p.resize((int(p.width * r), hgt), Image.LANCZOS)
    gl = Image.new('RGBA', p.size, glow + (0,)); gl.putalpha(p.getchannel('A').filter(ImageFilter.MaxFilter(21)).filter(ImageFilter.GaussianBlur(22)).point(lambda q: int(q * 0.95)))
    return p, gl
def ring(im, box, c=(235, 30, 25), wd=12):
    d = ImageDraw.Draw(im); d.ellipse(box, outline=(0, 0, 0), width=wd + 6); d.ellipse(box, outline=c, width=wd)
def grain(im, k=10):
    a = np.asarray(im.convert('RGB'), np.float32) + np.random.default_rng(1).normal(0, k, (im.height, im.width, 1)); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
O = '/mnt/project-files/movie/villers-bocage/full/thumbs'
fr = sorted(glob.glob('/tmp/fc/sh/a_rampage/*'))
# J: huge face right, Tiger + burning column left, "1 TANK vs AN ARMY"
f = Image.open(fr[140]).convert('RGB').resize((1472, 828)); bg = Image.new('RGB', (W, H)); bg.paste(f.transpose(Image.FLIP_LEFT_RIGHT), (0, -60)); bg.paste(f, (-420, -60))
bg = grade(bg, 0.85)
p, gl = person(800, (0, 0, w, int(h * 0.80))); x, y = W - p.width + 60, -15
bg.alpha_composite(gl, (x, y)); bg.alpha_composite(p, (x, y))
big(bg, "1 TANK", (36, 110), 165, (255, 222, 30)); big(bg, "vs AN ARMY", (48, 270), 84, (255, 255, 255), box=(215, 25, 20))
ring(bg, (120, 430, 560, 700)); arrow(bg, [(420, 330), (470, 380), (420, 440)], 1.0, (235, 30, 25), 20)
grain(bg).save(f'{O}/thumb-J-face-1tank.jpg', quality=93)
# K: map with the red attack arrow + huge face + "HOW?!"
mp = sorted(glob.glob('/tmp/mz/attack/*'))[-1]
bg = grade(Image.open(mp).convert('RGB').resize((W, H)).resize((1600, 900)).crop((80, 170, W + 80, H + 170)), 0.95, (1.05, 1.0, 0.9))
p, gl = person(800, (0, 0, w, int(h * 0.80)), (255, 40, 20)); x, y = W - p.width + 60, -15
bg.alpha_composite(gl, (x, y)); bg.alpha_composite(p, (x, y))
big(bg, "HOW?!", (40, 130), 200, (255, 255, 255)); big(bg, "20 TANKS GONE", (50, 300), 74, (255, 255, 255), box=(215, 25, 20))
grain(bg).save(f'{O}/thumb-K-map-how.jpg', quality=93)
# L: Hitler inset (top-left) + Wittmann big + burning Tiger street
hg = ImageOps.autocontrast(Image.open('/home/user/fb-bot/research/tiger/out/00.jpg').convert('L').crop((340, 198, 500, 358)), cutoff=2)
hg = hg.resize((660, 660), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2)); hl = np.asarray(hg, np.float32)[..., None] / 255
hm = Image.new('L', (660, 660)); ImageDraw.Draw(hm).ellipse((150, 60, 520, 520), fill=255); hm = np.asarray(hm.filter(ImageFilter.GaussianBlur(25)), np.float32)[..., None] / 255
hcol = np.array([0.66, 0.66, 0.58]) * (1 - hm) + np.array([1.15, 0.83, 0.68]) * hm
hs = ImageEnhance.Color(Image.fromarray((np.clip(hl ** 1.35 * hcol * 1.12, 0, 1) * 255).astype(np.uint8))).enhance(1.4).resize((270, 270), Image.LANCZOS)
cm = Image.new('L', (270, 270)); ImageDraw.Draw(cm).ellipse((0, 0, 269, 269), fill=255)
bg = grade(Image.open('/tmp/fc/sh/m_fire/f0019.jpg').convert('RGB').resize((W, H)), 0.8)
p, gl = person(800, (0, 0, w, int(h * 0.80))); x, y = W - p.width + 60, -15
bg.alpha_composite(gl, (x, y)); bg.alpha_composite(p, (x, y))
big(bg, "HITLER'S", (40, 115), 120, (255, 255, 255)); big(bg, "SECRET WEAPON?", (44, 250), 96, (255, 222, 30))
big(bg, "ONE MAN. ONE TANK.", (52, 380), 56, (255, 255, 255), box=(215, 25, 20))
cx, cy = 360, 425; bg.paste(hs, (cx, cy), cm); ring(bg, (cx - 6, cy - 6, cx + 276, cy + 276), (235, 30, 25), 12)
big(bg, "HITLER", (cx + 135, cy + 258), 46, (255, 255, 255), anchor="mm", box=(215, 25, 20))
grain(bg).save(f'{O}/thumb-L-hitler-weapon.jpg', quality=93)
s = Image.new('RGB', (1280, 720))
for k, f in enumerate(['thumb-J-face-1tank', 'thumb-K-map-how', 'thumb-L-hitler-weapon']): s.paste(Image.open(f'{O}/{f}.jpg').resize((640, 360)), ((k % 2) * 640, (k // 2) * 360))
s.save('/tmp/tn4/sheet.jpg')
