"""Zimmerit (ep2) thumbnails, Gen Z 'dentist' look: real photos only, no AI images.
Background: "Zimmerit Tiger II" at The Tank Museum, Bovington (Hohum, CC BY 3.0), colour graded + spotlight on the ridges.
Sticker: US soldier with a bazooka, 1944 (US Army, PD), cut out (mask only).
python3 zm/thumb.py OUTDIR  (needs /tmp/zm/ph/tiger2b.jpg, /tmp/zm/baz_cut.png, /tmp/wd/th/f/*.ttf)"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'wd'))
from PIL import Image, ImageEnhance, ImageFilter
import numpy as np
import importlib.util
spec = importlib.util.spec_from_file_location('t2', os.path.join(os.path.dirname(__file__), '..', 'wd', 'thumb2.py'))
src = open(spec.origin).read().split('os.makedirs(OUT')[0]
g = {'__name__': 't2'}; sys_argv = sys.argv; sys.argv = ['x', '/tmp']; exec(src, g); sys.argv = sys_argv
label, shadow_paste, emoji, scribble_arrow, circle = g['label'], g['shadow_paste'], g['emoji'], g['scribble_arrow'], g['circle']
ANTON, MARK, YEL, RED, TEAL = g['ANTON'], g['MARK'], g['YEL'], g['RED'], g['TEAL']
W, H = 1280, 720; OUT = sys.argv[1]

def bg(spot=(420, 400)):
    t = Image.open('/tmp/zm/ph/tiger2b.jpg').convert('RGB').crop((0, 260, 1000, 822)).resize((W, H), Image.LANCZOS)
    t = ImageEnhance.Contrast(ImageEnhance.Color(t).enhance(1.5)).enhance(1.2)
    a = np.asarray(t, np.float32) / 255; L = a.mean(-1, keepdims=True)
    a = a + (1 - L) * np.array([-.05, .03, .09]) + L * np.array([.03, 0, -.03])   # teal shadows, warm highlights
    yy, xx = np.mgrid[0:H, 0:W]
    d = np.exp(-(((xx - spot[0]) / 520) ** 2 + ((yy - spot[1]) / 380) ** 2))[..., None]
    a = a * (.35 + .85 * d)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')

def sticker(h=620, tilt=4):
    c = Image.open('/tmp/zm/baz_cut.png').convert('RGBA'); c = c.resize((int(c.width * h / c.height), h), Image.LANCZOS)
    gg = np.asarray(c.convert('L'), np.float32) / 255; al = (np.asarray(c.split()[3]) > 128).astype(np.float32)
    gg = np.clip((gg - .5) * 1.25 + .52, 0, 1)
    tone = np.stack([gg * 1.05 + .02, gg * .96, gg * .86], -1)
    face = Image.fromarray((np.dstack([np.clip(tone, 0, 1), al]) * 255).astype('uint8'), 'RGBA')
    pad = 30; big = Image.new('RGBA', (face.width + 2 * pad, face.height + 2 * pad)); big.paste(face, (pad, pad), face)
    m = big.split()[3].filter(ImageFilter.MaxFilter(17))
    out = Image.new('RGBA', big.size); out.paste((255, 255, 255, 255), (0, 0), m); out.alpha_composite(big)
    return out.rotate(tilt, Image.BICUBIC, expand=True)

def a_ridges():
    c = bg(); circle(c, 420, 470, 170, 110, YEL)
    shadow_paste(c, sticker(560), 870, 150)
    shadow_paste(c, label('WHY THE', 70, 'white', stroke=5, padx=6, pady=4), 60, 26, 6, (4, 5))
    shadow_paste(c, label('RIDGES?', 140, 'black', box=YEL, tilt=-3, padx=22, pady=8), 40, 104)
    e = emoji('\U0001F9F2', 110); shadow_paste(c, e.rotate(-12, Image.BICUBIC, expand=True), 480, 70, 6, (4, 5))
    scribble_arrow(c, [(640, 390), (760, 300), (900, 320)], 'white')
    shadow_paste(c, label('his weapon: no magnet', 44, 'white', font=MARK, padx=4, pady=4, tilt=-4), 440, 400, 5, (3, 4))
    return c

def b_paste():
    c = bg(); circle(c, 420, 470, 170, 110, RED)
    shadow_paste(c, sticker(560), 870, 150)
    shadow_paste(c, label('200 KG OF PASTE', 74, 'white', stroke=5, padx=6, pady=4), 50, 26, 6, (4, 5))
    shadow_paste(c, label('FOR NOTHING?', 120, 'black', box=YEL, tilt=-3, padx=22, pady=8), 36, 112)
    scribble_arrow(c, [(620, 330), (700, 420), (560, 460)], YEL)
    shadow_paste(c, label('anti-magnet armour', 44, YEL, font=MARK, padx=4, pady=4, tilt=-4), 470, 270, 5, (3, 4))
    return c

os.makedirs(OUT, exist_ok=True)
for n, fn in [('thumb-a-ridges', a_ridges), ('thumb-b-paste', b_paste)]:
    fn().convert('RGB').save(f'{OUT}/{n}.jpg', quality=92)
print('ok')
