"""War Daddy thumbnails from real photos only: Lafayette G. Pool 1949 (Signal Corps, public domain, Commons) +
"Cobra Coutances" (US Army Signal Corps, July 1944, public domain, Commons). Graded, mirrored, smoke/fire light added; face NOT altered.
python3 wd/thumb.py OUTDIR"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops, ImageOps
import numpy as np, sys, os
W, H = 1280, 720; F = '/home/user/wtw/reels3/tiger/fonts/Anton-Regular.ttf'; S = '/tmp/wd/th/'; OUT = sys.argv[1]
rng = np.random.default_rng(4)
def bg():
    t = Image.open(S + 'cobra.jpg').convert('L').crop((0, 140, 1280, 860)).resize((W, H), Image.LANCZOS)
    t = ImageEnhance.Contrast(t).enhance(1.35)
    L = np.asarray(t, np.float32) / 255; yy, xx = np.mgrid[0:H, 0:W]
    a = np.stack([L * 1.02, L * .92, L * .82], -1) * .78                       # warm sepia, darker
    smoke = np.clip(1 - yy / 330, 0, 1)[..., None] * np.clip((xx - 420) / 300, 0, 1)[..., None]
    a = a * (1 - .75 * smoke) + smoke * np.array([.10, .05, .03])             # dark smoky sky behind the text
    fire = np.exp(-(((xx - 700) / 500) ** 2 + ((yy - 260) / 160) ** 2))[..., None] * np.array([.95, .38, .06]) * .55
    a = a + fire * (1 - L[..., None] * .5)
    vig = 1 - .5 * np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)
    return Image.fromarray((np.clip(a * vig[..., None], 0, 1) * 255).astype('uint8'))
def face(h=560):
    p = Image.open(S + 'pool.jpg').convert('L').crop((0, 0, 255, 350))
    p = p.resize((int(p.width * h / p.height), h), Image.LANCZOS).filter(ImageFilter.UnsharpMask(3, 120, 2))
    p = ImageEnhance.Contrast(p).enhance(1.25)
    a = np.asarray(p, np.float32) / 255; rgb = np.stack([a * 1.05, a * .93, a * .80], -1)
    m = np.ones(a.shape, np.float32); w = a.shape[1]
    m[:, :int(w * .28)] *= np.linspace(0, 1, int(w * .28))[None, :]; m[:120] *= np.linspace(0, 1, 120)[:, None]
    return Image.fromarray((np.clip(rgb, 0, 1) * 255).astype('uint8')), Image.fromarray((m * 255).astype('uint8'))
def words(c, lines, x, y, size=118):
    d = ImageDraw.Draw(c)
    for txt, boxed in lines:
        f = ImageFont.truetype(F, size); bb = d.textbbox((0, 0), txt, font=f); tw, th = bb[2] - bb[0], bb[3] - bb[1]
        if boxed:
            sh = Image.new('RGBA', c.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).rectangle([x - 18 + 8, y - 6 + 10, x + tw + 18 + 8, y + th + 22 + 10], fill=(0, 0, 0, 170)); c.alpha_composite(sh.filter(ImageFilter.GaussianBlur(6)))
            d.rectangle([x - 18, y - 6, x + tw + 18, y + th + 22], fill=(205, 22, 22)); d.text((x - bb[0], y - bb[1] + 8), txt, font=f, fill='white')
        else:
            d.text((x - bb[0], y - bb[1]), txt, font=f, fill='white', stroke_width=7, stroke_fill='black')
        y += th + 42
def ring(c, cx, cy, r):
    d = ImageDraw.Draw(c)
    for k in range(3): d.ellipse([cx - r - k, cy - r * .8 - k, cx + r + k, cy + r * .8 + k], outline=(235, 30, 30), width=9)
def arrow(c, x0, y0, x1, y1):
    d = ImageDraw.Draw(c); d.line([x0, y0, x1, y1], fill=(235, 30, 30), width=16)
    v = np.array([x1 - x0, y1 - y0], float); v /= np.linalg.norm(v); n = np.array([-v[1], v[0]])
    tip = np.array([x1, y1]); d.polygon([tuple(tip + v * 30), tuple(tip - v * 26 + n * 30), tuple(tip - v * 26 - n * 30)], fill=(235, 30, 30))
VAR = {
 'thumb-a-hang-back': [("ORDERED TO", False), ("HANG BACK", True)],
 'thumb-c-one-day': [("LOADER FOR", False), ("ONE DAY", True)],
}
os.makedirs(OUT, exist_ok=True)
for name, lines in VAR.items():
    c = bg().convert('RGBA'); p, m = face(); c.paste(p, (W - p.width + 10, H - p.height), m)
    ring(c, 300, 330, 120); arrow(c, 520, 250, 430, 300)
    words(c, lines, 480, 34, 112)
    c.convert('RGB').save(f'{OUT}/{name}.jpg', quality=92)
print('ok')
