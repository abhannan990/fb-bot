"""Zimmerit thumb v4: danger moment from the video's own 3D frame (soldier slaps a magnetic mine on a T-34), cinematic grade + "7 SECONDS" countdown."""
import sys, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np
src = open(os.path.join(os.path.dirname(__file__), '..', 'wd', 'thumb2.py')).read().split('os.makedirs(OUT')[0]
g = {'__name__': 't2'}; av = sys.argv; sys.argv = ['x', '/tmp']; exec(src, g); sys.argv = av
label, shadow_paste, scribble_arrow, circle = g['label'], g['shadow_paste'], g['scribble_arrow'], g['circle']
ANTON, MARK, YEL, RED = g['ANTON'], g['MARK'], g['YEL'], g['RED']; W, H = 1280, 720; OUT = sys.argv[1]
im = Image.open('/tmp/zm/tk/t_18.40.png').convert('RGB')          # 1920x1080
im = im.crop((380, 60, 1620, 757)).resize((W, H), Image.LANCZOS)
im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.25)).enhance(1.35)
a = np.asarray(im, np.float32) / 255; L = a.mean(-1, keepdims=True)
a = a + (1 - L) * np.array([-.06, .0, .08]) + L * np.array([.07, .02, -.05])       # teal/orange
yy, xx = np.mgrid[0:H, 0:W]
glow = np.exp(-(((xx - 720) / 260) ** 2 + ((yy - 290) / 220) ** 2))[..., None]       # warm danger light on the mine/hands
a = a * (.45 + .75 * np.exp(-(((xx - 470) / 620) ** 2 + ((yy - 380) / 420) ** 2))[..., None]) + glow * np.array([.35, .12, .0])
c = Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')
circle(c, 722, 265, 80, 95, RED, 9)
shadow_paste(c, label('7 SECONDS', 140, 'white', box=RED, tilt=-3, padx=24, pady=2), 20, 20, 10, (8, 10))
shadow_paste(c, label('TO RUN', 120, 'black', box=YEL, tilt=-3, padx=24, pady=2), 40, 210, 10, (8, 10))
shadow_paste(c, label('magnetic mine', 50, 'white', font=MARK, padx=4, pady=4, tilt=-4), 860, 470, 5, (3, 4))
scribble_arrow(c, [(920, 470), (880, 400), (800, 330)], 'white', 11)
os.makedirs(OUT, exist_ok=True); c.convert('RGB').save(f'{OUT}/thumb-6-seven-seconds.jpg', quality=92); print('ok')
