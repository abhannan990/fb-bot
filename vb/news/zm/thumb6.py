"""Zimmerit thumb v7: big exploding T-34 (video's 3D, close camera) + big rigged soldier sprinting at camera (same render, cut out), "7 SECONDS TO RUN"."""
import sys, os
from PIL import Image, ImageEnhance, ImageFilter, ImageChops
import numpy as np
src = open(os.path.join(os.path.dirname(__file__), '..', 'wd', 'thumb2.py')).read().split('os.makedirs(OUT')[0]
g = {'__name__': 't2'}; av = sys.argv; sys.argv = ['x', '/tmp']; exec(src, g); sys.argv = av
label, shadow_paste = g['label'], g['shadow_paste']; YEL, RED = g['YEL'], g['RED']; W, H = 1280, 720; OUT = sys.argv[1]
def grade(im, warm=1.0):
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.3)
    a = np.asarray(im, np.float32) / 255; L = a.mean(-1, keepdims=True); a = a + (1 - L) * np.array([-.07, .0, .09]) + L * np.array([.10, .03, -.06]) * warm
    return a
bg = Image.open('/tmp/zm/tk4/t_1.10.png').convert('RGB').resize((W, H), Image.LANCZOS)
a = grade(bg); yy, xx = np.mgrid[0:H, 0:W]; a = a * (.6 + .55 * np.exp(-(((xx - 700) / 700) ** 2 + ((yy - 300) / 450) ** 2))[..., None])
c = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')
s = Image.open('/tmp/zm/sold_cut.png').convert('RGBA'); s = s.crop(s.getbbox()); h = 900; s = s.resize((int(s.width * h / s.height), h), Image.LANCZOS)
al = s.split()[3]; rgb = Image.fromarray((np.clip(grade(s.convert('RGB'), 1.3), 0, 1) * 255).astype('uint8'))
edge = ImageChops.subtract(al, al.filter(ImageFilter.MinFilter(5))).filter(ImageFilter.GaussianBlur(3))           # warm rim light from the blast
rim = Image.new('RGB', s.size, (255, 150, 60)); rgb = Image.composite(rim, rgb, edge.point(lambda v: min(255, int(v * 0.45))))
s = rgb.convert('RGBA'); s.putalpha(al)
c.alpha_composite(s, (30, 70))
shadow_paste(c, label('7 SECONDS', 125, 'white', box=RED, tilt=-3, padx=22, pady=2), 640, 440, 10, (8, 10))
shadow_paste(c, label('TO RUN', 110, 'black', box=YEL, tilt=-3, padx=22, pady=2), 800, 590, 10, (8, 10))
os.makedirs(OUT, exist_ok=True); c.convert('RGB').save(f'{OUT}/thumb-9-run-big.jpg', quality=92); print('ok')
