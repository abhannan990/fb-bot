"""Zimmerit thumb v6: the moment BEFORE the blast. Soldier sprints at camera, magnetic mine stuck on the T-34 (zoom circle), red countdown 0:07."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter
import numpy as np
src = open(os.path.join(os.path.dirname(__file__), '..', 'wd', 'thumb2.py')).read().split('os.makedirs(OUT')[0]
g = {'__name__': 't2'}; av = sys.argv; sys.argv = ['x', '/tmp']; exec(src, g); sys.argv = av
label, shadow_paste, scribble_arrow = g['label'], g['shadow_paste'], g['scribble_arrow']; ANTON, MARK, YEL, RED = g['ANTON'], g['MARK'], g['YEL'], g['RED']
W, H = 1280, 720; OUT = sys.argv[1]
full = Image.open('/tmp/zm/tk3/t_0.95.png').convert('RGB')
CX, CY, CW = 380, 210, 1400; s = W / CW
im = full.crop((CX, CY, CX + CW, CY + int(CW * 9 / 16))).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.3)).enhance(1.35)
a = np.asarray(im, np.float32) / 255; L = a.mean(-1, keepdims=True); a = a + (1 - L) * np.array([-.06, .0, .08]) + L * np.array([.09, .03, -.05])
yy, xx = np.mgrid[0:H, 0:W]; mx, my = (1200 - CX) * s, (480 - CY) * s
a = a * (.55 + .6 * np.exp(-(((xx - 520) / 650) ** 2 + ((yy - 420) / 420) ** 2))[..., None]) + np.exp(-(((xx - mx) / 70) ** 2 + ((yy - my) / 70) ** 2))[..., None] * np.array([.9, .25, .05])
c = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')
# zoom circle on the mine
R = 150; z = full.crop((1200 - 85, 480 - 85, 1200 + 85, 480 + 85)).resize((2 * R, 2 * R), Image.LANCZOS)
z = ImageEnhance.Contrast(ImageEnhance.Brightness(z).enhance(1.5)).enhance(1.3).convert('RGBA')
m = Image.new('L', (2 * R, 2 * R), 0); ImageDraw.Draw(m).ellipse([0, 0, 2 * R - 1, 2 * R - 1], fill=255); z.putalpha(m)
ring = Image.new('RGBA', (2 * R + 24, 2 * R + 24)); d = ImageDraw.Draw(ring); d.ellipse([0, 0, 2 * R + 23, 2 * R + 23], fill=(230, 30, 30)); ring.alpha_composite(z, (12, 12))
zx, zy = 900, 40; dd = ImageDraw.Draw(c); dd.line([(mx, my), (zx + R + 12, zy + R + 12)], fill=(230, 30, 30), width=8); dd.ellipse([mx - 30, my - 30, mx + 30, my + 30], outline=(230, 30, 30), width=7)
shadow_paste(c, ring, zx, zy, 12, (8, 10), 200)
shadow_paste(c, label('MAGNET MINE', 40, 'white', box=(20, 20, 20, 235), padx=12, pady=4), zx + 40, zy + 2 * R + 30, 6, (4, 5))
# countdown + words
clock = label('0:07', 120, (255, 40, 40), box=(15, 15, 15, 240), padx=26, pady=4); shadow_paste(c, clock, 40, 40, 10, (8, 10))
shadow_paste(c, label('TO RUN', 120, 'black', box=YEL, tilt=-3, padx=24, pady=2), 40, 220, 10, (8, 10))
os.makedirs(OUT, exist_ok=True); c.convert('RGB').save(f'{OUT}/thumb-8-countdown.jpg', quality=92); print('ok', mx, my)
