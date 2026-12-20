"""War Daddy thumbnails from real photos only: Lafayette G. Pool 1949 (Signal Corps, public domain, Commons) +
M4 Sherman 'CRW 8244' by Sean O'Flaherty (CC BY-SA 3.0, Commons). Graded, mirrored, smoke/fire light added; face NOT altered.
python3 wd/thumb.py OUTDIR"""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageChops, ImageOps
import numpy as np, sys, os
W, H = 1280, 720; F = '/home/user/wtw/reels3/tiger/fonts/Anton-Regular.ttf'; S = '/tmp/wd/th/'; OUT = sys.argv[1]
rng = np.random.default_rng(4)
def bg():
    t = Image.open(S + 'sherman.jpg').convert('RGB').crop((180, 0, 1000, 461)).resize((W, H), Image.LANCZOS)
    a = np.asarray(t, np.float32) / 255; L = a @ np.array([.3, .59, .11])
    g = np.stack([L * 1.05, L * .9, L * .78], -1) * .62          # warm, dark, desaturated
    yy, xx = np.mgrid[0:H, 0:W]
    fire = np.exp(-(((xx - 350) / 560) ** 2 + ((yy - 800) / 330) ** 2))[..., None] * np.array([1.0, .40, .06]) * .8
    sky = 0
    blob = np.maximum(np.exp(-(((xx - 760) / 120) ** 2 + ((yy - 175) / 70) ** 2)), np.exp(-(((xx - 80) / 170) ** 2 + ((yy - 335) / 110) ** 2)))[..., None]   # smoke hides the museum tank's painted name
    g = g * (1 - .97 * blob) + .03 * blob; g = g * (.55 + .45 * np.clip(yy / 330, 0, 1))[..., None]
    a = np.clip(g + fire + sky, 0, 1)
    n = Image.fromarray((rng.random((H // 8, W // 8)) * 255).astype('uint8')).resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(18))
    sm = np.asarray(n, np.float32)[..., None] / 255
    a = a * (1 - sm * .45 * (yy[..., None] < 380)) + sm * .10
    vig = 1 - .55 * np.clip(((xx - W / 2) / (W * .62)) ** 2 + ((yy - H / 2) / (H * .7)) ** 2, 0, 1)
    return Image.fromarray((np.clip(a * vig[..., None], 0, 1) * 255).astype('uint8'))
def face(h=640):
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
    ring(c, 715, 300, 85); arrow(c, 500, 110, 625, 235)
    words(c, lines, 50, 410)
    c.convert('RGB').save(f'{OUT}/{name}.jpg', quality=92)
print('ok')
