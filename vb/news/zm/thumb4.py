"""Zimmerit thumb v5: soldier sprinting at camera, T-34 exploding behind (video's own 3D: rigged WW2 soldier), "7 SECONDS TO RUN"."""
import sys, os
from PIL import Image, ImageEnhance
import numpy as np
src = open(os.path.join(os.path.dirname(__file__), '..', 'wd', 'thumb2.py')).read().split('os.makedirs(OUT')[0]
g = {'__name__': 't2'}; av = sys.argv; sys.argv = ['x', '/tmp']; exec(src, g); sys.argv = av
label, shadow_paste = g['label'], g['shadow_paste']; YEL, RED = g['YEL'], g['RED']; W, H = 1280, 720; OUT = sys.argv[1]
im = Image.open(sys.argv[2] if len(sys.argv) > 2 else '/tmp/zm/tk2/t_11.40.png').convert('RGB').crop((60, 0, 1920, 1046)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.35)).enhance(1.3)
a = np.asarray(im, np.float32) / 255; L = a.mean(-1, keepdims=True)
a = a + (1 - L) * np.array([-.07, .0, .09]) + L * np.array([.10, .03, -.06])
yy, xx = np.mgrid[0:H, 0:W]; a = a * (.55 + .6 * np.exp(-(((xx - 450) / 700) ** 2 + ((yy - 380) / 450) ** 2))[..., None])
c = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')
shadow_paste(c, label('7 SECONDS', 130, 'white', box=RED, tilt=-3, padx=24, pady=2), 640, 400, 10, (8, 10))
shadow_paste(c, label('TO RUN', 110, 'black', box=YEL, tilt=-3, padx=24, pady=2), 800, 560, 10, (8, 10))
os.makedirs(OUT, exist_ok=True); c.convert('RGB').save(f'{OUT}/thumb-7-run.jpg', quality=92); print('ok')
