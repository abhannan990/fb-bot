"""Zimmerit thumbnails v2: 3 different styles, real photos only (Bovington Tiger II zimmerit, Hohum CC BY 3.0; US bazooka soldier 1944, PD).
A macro: giant ridge texture + magnet + 2 words.  B versus: bazooka GI vs ridged Tiger.  C case file: light-table look of the video.
python3 zm/thumb2.py OUTDIR"""
import sys, os, math, random
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance, ImageOps
import numpy as np
src = open(os.path.join(os.path.dirname(__file__), '..', 'wd', 'thumb2.py')).read().split('os.makedirs(OUT')[0]
g = {'__name__': 't2'}; av = sys.argv; sys.argv = ['x', '/tmp']; exec(src, g); sys.argv = av
label, shadow_paste, emoji, scribble_arrow, circle = g['label'], g['shadow_paste'], g['emoji'], g['scribble_arrow'], g['circle']
ANTON, MARK, YEL, RED = g['ANTON'], g['MARK'], g['YEL'], g['RED']
W, H = 1280, 720; OUT = sys.argv[1]; PH = '/tmp/zm/ph/'

def grade(im, sat=1.2, con=1.3, tint=(-.03, .0, .05)):
    im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(sat)).enhance(con)
    a = np.asarray(im, np.float32) / 255; L = a.mean(-1, keepdims=True); a = a + (1 - L) * np.array(tint)
    return Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))

def vign(im, k=.55):
    yy, xx = np.mgrid[0:im.height, 0:im.width]; d = np.sqrt(((xx - im.width / 2) / (im.width / 1.6)) ** 2 + ((yy - im.height / 2) / (im.height / 1.3)) ** 2)
    a = np.asarray(im.convert('RGB'), np.float32) * np.clip(1 - k * d ** 2, 0.15, 1)[..., None]; return Image.fromarray(a.astype('uint8')).convert('RGBA')

def magnet(size, tilt=-25):
    im = Image.new('RGBA', (400, 400)); d = ImageDraw.Draw(im)
    d.arc([60, 40, 340, 320], 180, 360, fill=(220, 30, 30), width=90)
    d.rectangle([60, 180, 150, 330], fill=(220, 30, 30)); d.rectangle([250, 180, 340, 330], fill=(220, 30, 30))
    d.rectangle([60, 290, 150, 370], fill=(225, 225, 230)); d.rectangle([250, 290, 340, 370], fill=(225, 225, 230))
    im = im.rotate(tilt, Image.BICUBIC, expand=True); im = im.crop(im.getbbox()); im.thumbnail((size, size)); return im

def a_macro():
    t = Image.open(PH + 'tiger2a.jpg').convert('RGB').crop((40, 130, 1000, 670)).resize((W, H), Image.LANCZOS)
    c = vign(grade(t, 1.1, 1.45, (-.05, .01, .07)), .6)
    m = magnet(330, -20); shadow_paste(c, m, 820, 250, 14, (14, 18), 200)
    d = ImageDraw.Draw(c)
    for k in range(3): d.arc([770 - 22 * k, 205 - 22 * k, 1200 + 22 * k, 640 + 22 * k], 300, 340, fill=(255, 255, 255, 230), width=7)   # "bounce" lines
    shadow_paste(c, label('MAGNET-PROOF', 118, 'white', stroke=7, padx=6, pady=2), 40, 40, 8, (5, 6))
    shadow_paste(c, label('TANKS?!', 150, 'black', box=YEL, tilt=-3, padx=24, pady=6), 50, 175)
    shadow_paste(c, label('this paste stopped mines', 46, 'white', font=MARK, padx=4, pady=4, tilt=-3), 70, 560, 5, (3, 4))
    scribble_arrow(c, [(520, 590), (640, 560), (700, 470)], 'white'); return c

def b_versus():
    c = Image.new('RGBA', (W, H), (12, 12, 14, 255))
    t = Image.open(PH + 'tiger2b.jpg').convert('RGB').crop((80, 120, 980, 900)).resize((700, H), Image.LANCZOS)
    c.paste(vign(grade(t, 1.4, 1.3, (-.04, .0, .06)), .5), (W - 700, 0))
    b = Image.open(PH + 'bazooka.jpg').convert('L'); b = ImageOps.autocontrast(b, 1).convert('RGB').resize((600, 750), Image.LANCZOS).crop((0, 15, 600, 735))
    b = grade(b, 1, 1.2, (.06, .02, -.04)); c.paste(vign(b, .45), (0, 0))
    d = ImageDraw.Draw(c); d.polygon([(560, 0), (640, 0), (600, H), (520, H)], fill=(255, 226, 0))   # yellow slash divider
    shadow_paste(c, label('VS', 150, 'black', box=(255, 226, 0), padx=26, pady=4, tilt=-6), 490, 250)
    shadow_paste(c, label('THEY GUARDED AGAINST', 56, 'white', stroke=5, padx=6, pady=2), 650, 36, 6, (4, 5))
    shadow_paste(c, label('THE WRONG WEAPON', 78, 'white', box=RED, tilt=-2, padx=18, pady=6), 640, 118)
    shadow_paste(c, label('no magnets here', 44, YEL, font=MARK, padx=4, pady=4, tilt=-4), 40, 620, 5, (3, 4))
    circle(c, 1010, 470, 150, 105, YEL); return c

def c_casefile():
    c = Image.new('RGBA', (W, H), (36, 30, 26, 255)); rnd = random.Random(4)
    a = np.asarray(c, np.uint8).copy(); n = np.random.default_rng(3).integers(-14, 14, (H, W, 1)); a[..., :3] = np.clip(a[..., :3].astype(int) + n, 0, 255); c = Image.fromarray(a)   # dark desk grain
    def polaroid(img, w, h, tilt):
        p = Image.new('RGBA', (w + 30, h + 80), (245, 243, 236, 255)); p.paste(img.resize((w, h), Image.LANCZOS), (15, 15)); return p.rotate(tilt, Image.BICUBIC, expand=True)
    t = grade(Image.open(PH + 'tiger2a.jpg').convert('RGB').crop((100, 150, 900, 650)), 1.2, 1.35)
    shadow_paste(c, polaroid(t, 620, 388, -4), 40, 150, 14, (12, 16), 210)
    b = Image.open(PH + 'bazooka.jpg').convert('L').convert('RGB').crop((0, 0, 490, 560))
    shadow_paste(c, polaroid(b, 250, 286, 6), 960, 330, 12, (10, 14), 210)
    card = Image.new('RGBA', (360, 250), (250, 248, 240, 255)); dd = ImageDraw.Draw(card); fA = ImageFont.truetype(ANTON, 40); fM = ImageFont.truetype(MARK, 34)
    dd.rectangle([0, 0, 360, 12], fill=(255, 90, 31)); dd.text((22, 26), 'RECIPE 1943', font=fA, fill=(20, 20, 20))
    for i, s in enumerate(['glue', 'sawdust', 'ochre paint']): dd.text((30, 90 + i * 48), '+ ' + s, font=fM, fill=(30, 30, 90))
    shadow_paste(c, card.rotate(3, Image.BICUBIC, expand=True), 690, 380, 10, (8, 12), 200)
    d = ImageDraw.Draw(c); d.line([(350, 330), (860, 470), (1080, 420)], fill=(200, 20, 20), width=5)   # red string
    for p in [(350, 330), (860, 470), (1080, 420)]: d.ellipse([p[0] - 12, p[1] - 12, p[0] + 12, p[1] + 12], fill=(220, 30, 30))
    shadow_paste(c, label('WHY GERMANY GLUED', 78, 'white', stroke=6, padx=6, pady=2), 40, 20, 6, (4, 5))
    shadow_paste(c, label('SAWDUST ON TIGERS', 92, 'black', box=YEL, tilt=-2, padx=20, pady=4), 30, 98)
    return c

os.makedirs(OUT, exist_ok=True)
for n, fn in [('thumb-1-magnet-proof', a_macro), ('thumb-2-wrong-weapon', b_versus), ('thumb-3-case-file', c_casefile)]:
    fn().convert('RGB').save(f'{OUT}/{n}.jpg', quality=92)
print('ok')

# ---- v3 bold: one subject, 2 huge words ----
def bg_ridges(crop=(0, 230, 1060, 826), sat=1.5):
    t = Image.open(PH + 'tiger2b.jpg').convert('RGB').crop(crop).resize((W, H), Image.LANCZOS)
    return vign(grade(t, sat, 1.5, (-.06, .01, .09)), .7)

def streaks(c, x, y, n=5, L=180, col=(255, 255, 255, 220)):
    d = ImageDraw.Draw(c)
    for k in range(n): d.line([(x - L - k * 10, y + k * 34), (x - 20 - k * 4, y + k * 34)], fill=col, width=9 - k)

def v3_wontstick():
    c = bg_ridges(); m = magnet(470, 35)
    streaks(c, 760, 240); shadow_paste(c, m, 700, 150, 18, (18, 24), 220)
    shadow_paste(c, label("WON'T", 170, 'white', stroke=9, padx=6, pady=0), 40, 20, 8, (6, 8))
    shadow_paste(c, label('STICK!', 190, 'black', box=YEL, tilt=-4, padx=26, pady=0), 30, 250)
    return c

def v3_wrongweapon():
    c = bg_ridges((200, 300, 1000, 750))
    s = Image.open('/tmp/zm/baz_cut.png').convert('RGBA'); h = 800; s = s.resize((int(s.width * h / s.height), h), Image.LANCZOS)
    gg = np.asarray(s.convert('L'), np.float32) / 255; al = (np.asarray(s.split()[3]) > 128).astype(np.float32)
    gg = np.clip((gg - .5) * 1.35 + .5, 0, 1); tone = np.stack([gg * 1.08 + .03, gg * .97, gg * .86], -1)
    face = Image.fromarray((np.dstack([np.clip(tone, 0, 1), al]) * 255).astype('uint8'), 'RGBA')
    pad = 30; big = Image.new('RGBA', (face.width + 2 * pad, face.height + 2 * pad)); big.paste(face, (pad, pad), face)
    mm = big.split()[3].filter(ImageFilter.MaxFilter(19)); st = Image.new('RGBA', big.size); st.paste((255, 255, 255, 255), (0, 0), mm); st.alpha_composite(big)
    shadow_paste(c, st.rotate(4, Image.BICUBIC, expand=True), 760, 0, 16, (14, 18), 220)
    shadow_paste(c, label('WRONG', 175, 'white', stroke=9, padx=6, pady=0), 40, 40, 8, (6, 8))
    shadow_paste(c, label('WEAPON', 175, 'white', box=RED, tilt=-3, padx=24, pady=0), 30, 270)
    scribble_arrow(c, [(600, 520), (720, 440), (870, 470)], YEL, 12)
    return c

for n, fn in [('thumb-4-wont-stick', v3_wontstick), ('thumb-5-wrong-weapon-bold', v3_wrongweapon)]:
    fn().convert('RGB').save(f'{OUT}/{n}.jpg', quality=92)
