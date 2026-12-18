"""Villers-Bocage thumbnails: hand-coloured Bundesarchiv photo (Bild 146-1989-099-15, CC BY-SA 3.0 DE) on a diagonal panel over our own map."""
import sys; sys.path.insert(0, '.')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageEnhance, ImageOps
from maprender import font, arrow
W, H = 1280, 720
src = Image.open('/home/user/fb-bot/research/tiger/out/01.jpg').convert('L').crop((40, 150, 800, 616))
L = np.asarray(ImageOps.autocontrast(src, cutoff=1), np.float32) / 255; h, w = L.shape
def soft(fn, blur=6):
    m = Image.new('L', (w, h), 0); fn(ImageDraw.Draw(m)); return np.asarray(m.filter(ImageFilter.GaussianBlur(blur)), np.float32)[..., None] / 255
col = np.ones((h, w, 3)) * np.array([0.92, 0.84, 0.70])
for poly, c in (([(300, 150), (520, 140), (520, 466), (260, 466), (280, 300)], (0.80, 0.78, 0.60)), ([(40, 150), (150, 120), (250, 330), (240, 466), (30, 466)], (0.50, 0.55, 0.62))):
    m = soft(lambda d: d.polygon(poly, fill=255), 8); col = col * (1 - m) + np.array(c) * m
for e, c in (((92, 80, 172, 178), (1.22, 0.78, 0.58)), ((332, 90, 422, 188), (1.22, 0.78, 0.58)), ((250, 330, 305, 385), (1.2, 0.8, 0.62)), ((85, 60, 165, 102), (0.8, 0.6, 0.42)), ((345, 63, 425, 98), (0.6, 0.48, 0.38))):
    m = soft(lambda d: d.ellipse(e, fill=255), 5); col = col * (1 - m) + np.array(c) * m
photo = Image.fromarray((np.clip(L[..., None] ** 1.05 * col * 1.08, 0, 1) * 255).astype(np.uint8)); photo = ImageEnhance.Contrast(ImageEnhance.Color(photo).enhance(1.3)).enhance(1.15)
def big(im, txt, xy, size, c, anchor="lm", stroke=10):
    d = ImageDraw.Draw(im); F = font("Anton-Regular.ttf", size)
    d.text((xy[0] + 6, xy[1] + 8), txt, font=F, fill=(0, 0, 0), anchor=anchor, stroke_width=stroke, stroke_fill=(0, 0, 0)); d.text(xy, txt, font=F, fill=c, anchor=anchor, stroke_width=stroke, stroke_fill=(10, 10, 10))
mp = ImageEnhance.Color(Image.open('/tmp/map/fr/f_00302.png').convert('RGB').resize((W, H))).enhance(1.3)
def compose(crop, out, t1, t2, c2, sub, arr):
    im = mp.copy().convert('RGBA'); ph = photo.crop(crop); r = H / ph.height
    ph = ph.resize((int(ph.width * r), H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2))
    a = np.asarray(ph, np.float32) / 255 + np.random.default_rng(2).normal(0, 0.02, (H, ph.width, 1)); ph = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
    x0 = W - ph.width; m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon([(x0 + 90, 0), (W, 0), (W, H), (x0 - 40, H)], fill=255)
    lay = Image.new('RGBA', (W, H)); lay.paste(ph, (x0, 0)); im.paste(lay, (0, 0), m)
    d = ImageDraw.Draw(im); d.line([(x0 + 90, 0), (x0 - 40, H)], fill=(20, 20, 20), width=14); d.line([(x0 + 90, 0), (x0 - 40, H)], fill=(230, 40, 30), width=6)
    arrow(im, arr, 1.0, (235, 40, 30), 26)
    big(im, t1, (40, 120), 120, (255, 255, 255)); big(im, t2, (40, 255), 140, c2); big(im, sub, (44, 380), 52, (255, 255, 255), stroke=7)
    im.convert('RGB').save(out, quality=93)
O = '/mnt/project-files/movie/villers-bocage/full/thumbs'
compose((0, 20, 520, 466), f'{O}/thumb-F-hitler.jpg', "HITLER'S", "TIGER ACE", (255, 214, 40), "13 JUNE 1944", [(150, 560), (330, 600), (480, 540)])
compose((30, 40, 230, 330), f'{O}/thumb-G-wittmann.jpg', "1 TIGER", "20 TANKS", (255, 60, 40), "IN 15 MINUTES?", [(330, 560), (520, 600), (720, 470)])
s = Image.new('RGB', (1280, 360))
for k, f in enumerate(['thumb-F-hitler', 'thumb-G-wittmann']): s.paste(Image.open(f'{O}/{f}.jpg').resize((640, 360)), (k * 640, 0))
s.save('/tmp/refmg/thumbs3.jpg')
