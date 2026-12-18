"""Thumbnails with cut-out people (rembg, background removed) from Bundesarchiv Bild 146-1989-099-15 (CC BY-SA 3.0 DE), hand-coloured, over our own battle frames."""
import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
from maprender import font, arrow
W, H = 1280, 720; OX, OY = 40, 150
cut = Image.open('/tmp/tn3/cut.png'); A = np.asarray(cut, np.float32)[..., 3] / 255
A = np.clip((A - 0.45) / 0.2, 0, 1); A[200:330, 60:125] = 0 * A[200:330, 60:125] * (np.arange(60, 125)[None, :] > 118)   # rosette behind Wittmann's head
Lg = np.asarray(ImageOps.autocontrast(Image.open('/home/user/fb-bot/research/tiger/out/01.jpg').convert('L'), cutoff=1), np.float32) / 255; h, w = Lg.shape
def soft(fn, blur=6):
    m = Image.new('L', (w, h), 0); fn(ImageDraw.Draw(m)); return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)), np.float32)[..., None] / 255
def off(pts): return [(x + OX, y + OY) for x, y in pts]
def offe(e): return (e[0] + OX, e[1] + OY, e[2] + OX, e[3] + OY)
col = np.ones((h, w, 3)) * np.array([0.92, 0.84, 0.70])
for poly, c in (([(300, 150), (520, 140), (520, 466), (260, 466), (280, 300)], (0.80, 0.78, 0.60)), ([(40, 150), (150, 120), (250, 330), (240, 466), (30, 466)], (0.50, 0.55, 0.62))):
    m = soft(lambda d: d.polygon(off(poly), fill=255), 8); col = col * (1 - m) + np.array(c) * m
for e, c in (((92, 80, 172, 178), (1.22, 0.78, 0.58)), ((332, 90, 422, 188), (1.22, 0.78, 0.58)), ((250, 330, 305, 385), (1.2, 0.8, 0.62)), ((85, 60, 165, 102), (0.8, 0.6, 0.42)), ((345, 63, 425, 98), (0.6, 0.48, 0.38))):
    m = soft(lambda d: d.ellipse(offe(e), fill=255), 5); col = col * (1 - m) + np.array(c) * m
rgb = np.clip(Lg[..., None] ** 1.05 * col * 1.1, 0, 1)
P = Image.fromarray((rgb * 255).astype(np.uint8)); P = ImageEnhance.Contrast(ImageEnhance.Color(P).enhance(1.35)).enhance(1.15).convert('RGBA')
P.putalpha(Image.fromarray((A * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.2)))
def grade(im, dark=0.7):
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.4)).enhance(1.2); a = np.asarray(im, np.float32) / 255
    yy, xx = np.mgrid[0:im.height, 0:im.width]; v = 1 - 0.55 * (((xx - im.width / 2) / im.width) ** 2 + ((yy - im.height / 2) / im.height) ** 2) * 2.4
    a = a * v[..., None] * np.array([1.1, 0.96, 0.82]) * dark; return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert('RGBA')
def big(im, txt, xy, size, c, anchor="lm", stroke=10):
    d = ImageDraw.Draw(im); F = font("Anton-Regular.ttf", size)
    d.text((xy[0] + 6, xy[1] + 8), txt, font=F, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0)); d.text(xy, txt, font=F, fill=c, anchor=anchor, stroke_width=stroke, stroke_fill=(10, 10, 10))
def person(box, height):
    p = P.crop(box); r = height / p.height; p = p.resize((int(p.width * r), height), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 110, 2))
    glow = Image.new('RGBA', p.size, (255, 150, 60, 0)); glow.putalpha(p.getchannel('A').filter(ImageFilter.MaxFilter(15)).filter(ImageFilter.GaussianBlur(14)).point(lambda q: int(q * 0.8)))
    return p, glow
O = '/mnt/project-files/movie/villers-bocage/full/thumbs'
# H: Hitler + Wittmann handshake, burning Tiger street behind
bg = grade(Image.open('/tmp/fc/sh/m_fire/f0019.jpg').convert('RGB').resize((W, H)))
p, g = person((100, 200, 580, 616), 630); x, y = W - p.width + 10, H - 630
bg.alpha_composite(g, (x, y)); bg.alpha_composite(p, (x, y))
big(bg, "HITLER'S", (40, 130), 130, (255, 255, 255)); big(bg, "TIGER ACE", (40, 275), 140, (255, 214, 40)); big(bg, "1 TANK vs AN ARMY", (44, 400), 56, (255, 70, 50), stroke=7)
arrow(bg, [(250, 500), (420, 560), (x + 70, y + 150)], 1.0, (235, 40, 30), 22)
bg.convert('RGB').save(f'{O}/thumb-H-hitler-cutout.jpg', quality=93)
# I: Wittmann alone, big, the burning column behind
bg = grade(Image.open('/tmp/fc/sh/a_wrecks/f0110.jpg').convert('RGB').resize((W, H)), 0.8)
p, g = person((70, 200, 300, 616), 660); x, y = W - p.width - 30, H - 660
bg.alpha_composite(g, (x, y)); bg.alpha_composite(p, (x, y))
big(bg, "1 TIGER", (40, 140), 150, (255, 255, 255)); big(bg, "20 TANKS", (40, 300), 150, (255, 60, 40)); big(bg, "IN 15 MINUTES?", (44, 430), 64, (255, 214, 40), stroke=8)
arrow(bg, [(380, 560), (560, 600), (x + 40, y + 200)], 1.0, (235, 40, 30), 22)
bg.convert('RGB').save(f'{O}/thumb-I-wittmann-cutout.jpg', quality=93)
s = Image.new('RGB', (1280, 360))
for k, f in enumerate(['thumb-H-hitler-cutout', 'thumb-I-wittmann-cutout']): s.paste(Image.open(f'{O}/{f}.jpg').resize((640, 360)), (k * 640, 0))
s.save('/tmp/refmg/thumbs4.jpg')
