"""War Daddy thumbnails v2 (Gen Z look): real photos only, no AI images.
Background: "Cobra Coutances" (US Army Signal Corps, July 1944, PD) graded teal/orange with a colour-pop spotlight on the Sherman.
Face: Lafayette G. Pool 1949 portrait (Signal Corps, PD), cut out (rembg, mask only, face pixels not changed) as a white-outlined sticker.
python3 wd/thumb2.py OUTDIR   (needs /tmp/wd/th/cobra.jpg, pool.jpg, pool_cut.png, f/*.ttf)"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
import numpy as np, sys, os, math
W, H = 1280, 720; S = '/tmp/wd/th/'; OUT = sys.argv[1]
ANTON, MARK, EMO = S + 'f/Anton-Regular.ttf', S + 'f/PermanentMarker-Regular.ttf', '/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf'
YEL, RED, TEAL = (255, 226, 0), (240, 36, 36), (0, 225, 255)

def bg(spot=(300, 360)):
    t = Image.open(S + 'cobra.jpg').convert('L').crop((0, 140, 1280, 860)).resize((W, H), Image.LANCZOS)
    t = ImageEnhance.Contrast(t).enhance(1.4)
    L = np.asarray(t, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W]
    sh, hi = np.array([.0, .13, .22]), np.array([1.0, .70, .38])          # teal shadows, orange highlights
    a = sh + (hi - sh) * L[..., None] ** 1.35
    d = np.exp(-(((xx - spot[0]) / 380) ** 2 + ((yy - spot[1]) / 300) ** 2))[..., None]
    a = a * (.32 + .95 * d)                                                  # spotlight on the tank, rest falls dark
    right = np.clip((xx - 640) / 400, 0, 1)[..., None]
    a = a * (1 - .35 * right) + right * np.array([.0, .04, .08]) * .6
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8')).convert('RGBA')

def sticker(h=600, tilt=-4):
    c = Image.open(S + 'pool_cut.png').convert('RGBA'); c = c.resize((int(c.width * h / c.height), h), Image.LANCZOS)
    g = np.asarray(c.convert('L'), np.float32) / 255; al = np.asarray(c.split()[3], np.float32) / 255
    g = np.clip((g - .5) * 1.2 + .5, 0, 1)
    tone = np.stack([g * 1.06 + .02, g * .95, g * .86], -1)                 # warm photo tone (whole photo, no retouch)
    al = np.where(al > .5, 1., 0.).astype(np.float32)
    al[int(h * .93):] *= 0                                                     # crop bottom so it sits on the frame edge
    face = Image.fromarray((np.dstack([np.clip(tone, 0, 1), al]) * 255).astype('uint8'), 'RGBA')
    pad = 30; big = Image.new('RGBA', (face.width + 2 * pad, face.height + 2 * pad)); big.paste(face, (pad, pad), face)
    m = big.split()[3].filter(ImageFilter.MaxFilter(17))                       # white sticker border
    out = Image.new('RGBA', big.size); out.paste((255, 255, 255, 255), (0, 0), m); out.alpha_composite(big)
    return out.rotate(tilt, Image.BICUBIC, expand=True)

def shadow_paste(c, im, x, y, blur=12, off=(10, 12), op=180):
    s = Image.new('RGBA', c.size); a = im.split()[3].point(lambda v: v * op // 255)
    s.paste((0, 0, 0, 255), (x + off[0], y + off[1]), a); c.alpha_composite(s.filter(ImageFilter.GaussianBlur(blur))); c.alpha_composite(im, (x, y))

def label(txt, size, fg, box=None, stroke=0, font=ANTON, padx=20, pady=12, tilt=0):
    f = ImageFont.truetype(font, size); d = ImageDraw.Draw(Image.new('RGB', (1, 1))); bb = d.textbbox((0, 0), txt, font=f, stroke_width=stroke)
    w, h = bb[2] - bb[0] + 2 * padx, bb[3] - bb[1] + 2 * pady; im = Image.new('RGBA', (w, h))
    dd = ImageDraw.Draw(im)
    if box: dd.rounded_rectangle([0, 0, w - 1, h - 1], 10, fill=box)
    dd.text((padx - bb[0], pady - bb[1]), txt, font=f, fill=fg, stroke_width=stroke, stroke_fill='black')
    return im.rotate(tilt, Image.BICUBIC, expand=True) if tilt else im

def emoji(ch, size):
    f = ImageFont.truetype(EMO, 109); im = Image.new('RGBA', (140, 140)); ImageDraw.Draw(im).text((8, 8), ch, font=f, embedded_color=True)
    return im.crop(im.getbbox()).resize((size, size), Image.LANCZOS)

def scribble_arrow(c, pts, col=YEL, w=9):
    d = ImageDraw.Draw(c); n = 40; P = []
    for i in range(n + 1):                                                     # quadratic bezier
        t = i / n; (x0, y0), (x1, y1), (x2, y2) = pts
        P.append(((1 - t) ** 2 * x0 + 2 * (1 - t) * t * x1 + t * t * x2, (1 - t) ** 2 * y0 + 2 * (1 - t) * t * y1 + t * t * y2))
    d.line(P, fill=col, width=w, joint='curve')
    (ax, ay), (bx, by) = P[-4], P[-1]; v = np.array([bx - ax, by - ay]); v /= np.linalg.norm(v); n_ = np.array([-v[1], v[0]])
    for s in (1, -1): q = np.array([bx, by]) - v * 34 + n_ * 22 * s; d.line([(bx, by), tuple(q)], fill=col, width=w)

def circle(c, cx, cy, rx, ry, col=RED, w=8):
    d = ImageDraw.Draw(c)
    for k in range(w): d.arc([cx - rx - k, cy - ry - k, cx + rx + k, cy + ry + k], 200, 200 + 345, fill=col)

def a_dentist():
    c = bg(); circle(c, 285, 330, 120, 92)
    shadow_paste(c, sticker(), 860, 150)
    l1 = label('HIS LOADER WENT TO', 62, 'white', stroke=5, padx=6, pady=4); shadow_paste(c, l1, 470, 30, 6, (4, 5))
    l2 = label('THE DENTIST', 128, 'black', box=YEL, tilt=-3, padx=22, pady=10); shadow_paste(c, l2, 440, 108)
    e = emoji('\U0001F9B7', 104); shadow_paste(c, e.rotate(12, Image.BICUBIC, expand=True), 1020, 70, 6, (4, 5))
    scribble_arrow(c, [(560, 430), (470, 470), (395, 360)])
    shadow_paste(c, label('the new guy\'s seat', 46, YEL, font=MARK, padx=4, pady=4, tilt=-4), 470, 440, 5, (3, 4))
    return c

def b_quote():
    c = bg(); circle(c, 285, 330, 120, 92, YEL)
    shadow_paste(c, sticker(), 860, 150)
    f = ImageFont.truetype(ANTON, 96); q1, q2 = '"BACK HER UP,', 'BABY!"'
    bub = Image.new('RGBA', (600, 300)); d = ImageDraw.Draw(bub); d.rounded_rectangle([0, 0, 590, 250], 40, fill='white')
    d.polygon([(470, 240), (560, 240), (580, 300)], fill='white')
    d.text((34, 14), q1, font=f, fill='black'); d.text((34, 126), q2, font=f, fill=RED)
    shadow_paste(c, bub.rotate(-3, Image.BICUBIC, expand=True), 330, 40)
    stamp = label('19 SEPT 1944', 44, 'white', box=(20, 20, 20, 230), padx=14, pady=8, tilt=4); shadow_paste(c, stamp, 60, 600, 6, (4, 5))
    shadow_paste(c, label('...then the first shell hit', 40, YEL, font=MARK, padx=4, pady=4, tilt=-3), 300, 560, 5, (3, 4))
    return c

def c_hangback():
    c = bg(); circle(c, 285, 330, 120, 92)
    shadow_paste(c, sticker(), 860, 150)
    shadow_paste(c, label('ORDERED TO', 70, 'white', stroke=5, padx=6, pady=4), 520, 30, 6, (4, 5))
    shadow_paste(c, label('HANG BACK', 132, 'black', box=YEL, tilt=-3, padx=22, pady=10), 470, 112)
    shadow_paste(c, label('then THIS happened', 46, TEAL, font=MARK, padx=4, pady=4, tilt=-4), 480, 330, 5, (3, 4))
    scribble_arrow(c, [(560, 420), (470, 470), (395, 360)], TEAL)
    return c

os.makedirs(OUT, exist_ok=True)
for n, fn in [('thumb-v2-a-dentist', a_dentist), ('thumb-v2-b-quote', b_quote), ('thumb-v2-c-hang-back', c_hangback)]:
    fn().convert('RGB').save(f'{OUT}/{n}.jpg', quality=92)
print('ok')
