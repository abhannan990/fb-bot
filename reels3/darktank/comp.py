"""Rain, lamp glow, lens feel and text over the rendered frames.  python3 comp.py FRAMES_DIR OUT.mp4 [f,f,f stills to OUT dir]"""
import sys, os, json, glob, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); D, OUT = sys.argv[1:3]; W, HH = 1080, 1920; FPS = 24
INFO = {}
for p in glob.glob(f'{D}/**/*info*.json', recursive=True): INFO.update(json.load(open(p)))
TL = json.load(open(f'{H}/timeline.json')); WORDS = json.load(open(f'{H}/words.json')); FNT = f'{H}/font.ttf'
_f = {}
def font(s): return _f.setdefault(s, ImageFont.truetype(FNT, s))
rng = np.random.default_rng(4); RAIN = [(rng.uniform(-200, W + 200), rng.uniform(0, 1), l, rng.uniform(.7, 1.3)) for l in range(3) for _ in range((150, 80, 22)[l])]
def rain(t, sh):
    """three layers of streaks: far and thin to near and soft"""
    out = Image.new('L', (W, HH), 0); slant = .10
    for l, (ln, wd, a, v) in enumerate(((70, 1, 95, 2.0), (150, 2, 105, 2.9), (380, 5, 70, 4.3))):
        im = Image.new('L', (W // 2, HH // 2), 0) if l == 2 else Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im); k = .5 if l == 2 else 1
        for x, ph, L, q in RAIN:
            if L != l: continue
            y = ((ph + t * v * q) % 1.25 - .15) * HH; n = math.floor(ph + t * v * q); xx = (x + n * 397.3) % (W + 400) - 200 - slant * y; d.line([(xx * k, y * k), ((xx - slant * ln * q) * k, (y + ln * q) * k)], fill=int(a * (.6 + .4 * math.sin(x))), width=max(1, int(wd * k)))
        if l == 2: im = im.filter(ImageFilter.GaussianBlur(2.2)).resize((W, HH))
        out = Image.fromarray(np.maximum(np.asarray(out), np.asarray(im)))
    return np.asarray(out, np.float32) / 255
yy, xx = np.mgrid[0:HH // 4, 0:W // 4].astype(np.float32); VIG = np.clip(1.06 - .55 * (((xx / (W / 4) - .5) * 1.1) ** 2 + ((yy / (HH / 4) - .5) * .95) ** 2) * 2, .35, 1); VIG = np.asarray(Image.fromarray(VIG).resize((W, HH), Image.BILINEAR))[..., None]
def spot(a, x, y, s, col, g):
    r = int(s * 3.6) + 2; x0, x1, y0, y1 = max(0, int(x) - r), min(W, int(x) + r), max(0, int(y) - r), min(HH, int(y) + r)
    if x0 >= x1 or y0 >= y1: return
    gy, gx = np.mgrid[y0:y1, x0:x1]; k = np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (2 * s * s))[..., None] * g; a[y0:y1, x0:x1] = 1 - (1 - a[y0:y1, x0:x1]) * (1 - np.clip(k * np.array(col, np.float32), 0, 1))
GRN = (.45, 1., .30); ss = lambda x: max(0, min(1, x)) ** 2 * (3 - 2 * max(0, min(1, x)))
def pop(t, at): u = (t - at) / .16; return 0 if u < 0 else 1 + .22 * (1 - ss(u))
def text(im, s, x, y, size, fill, anchor='la', k=1., stroke=None):
    if k <= 0: return
    f = font(int(size * k)); d = ImageDraw.Draw(im); b = d.textbbox((x, y), s, font=f, anchor=anchor); sh = Image.new('L', (int(b[2] - b[0] + 80), int(b[3] - b[1] + 80)), 0); ImageDraw.Draw(sh).text((x - b[0] + 40, y - b[1] + 40), s, font=f, fill=255, anchor=anchor); sh = sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(235, int(v * 1.5))); im.paste((3, 6, 12), (int(b[0] - 40), int(b[1] - 34)), sh); d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=stroke or max(2, int(size * .05)), stroke_fill=(4, 8, 14))
WHITE, LIME, RED = (255, 255, 255), (150, 255, 90), (255, 84, 62)
def lens(im, cx, cy, r, n, col, t, at):
    """a big round picture of what the driver sees: one, two or four lights"""
    k = pop(t, at)
    if not k: return
    r = int(r * k); a = np.zeros((2 * r, 2 * r, 3), np.float32) + np.array((.012, .022, .034), np.float32); g = {1: [0], 2: [-.27, .27], 4: [-.52, -.24, .24, .52]}[n]; gy, gx = np.mgrid[-r:r, -r:r] / r
    for x in g: q = {1: .115, 2: .085, 4: .05}[n]; e = np.exp(-((gx - x) ** 2 + gy ** 2) / (2 * q * q)); h = np.exp(-((gx - x) ** 2 + gy ** 2) / (2 * (q * 2.6) ** 2)) * .35; a += (e[..., None] * np.array((1.5, 2.2, 1.2)) + h[..., None] * np.array(GRN)).astype(np.float32)
    m = Image.new('L', (2 * r, 2 * r), 0); ImageDraw.Draw(m).ellipse((2, 2, 2 * r - 3, 2 * r - 3), fill=255); im.paste(Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)), (cx - r, cy - r), m); ImageDraw.Draw(im).ellipse((cx - r, cy - r, cx + r, cy + r), outline=col, width=9)
def w_(i, k): return next((a for a, b, x in WORDS[i] if x.lower().strip('.,!?') == k), WORDS[i][0][0]) - TL[i][0]
CAPS = []
for i, L in enumerate(WORDS):
    cur = []
    for j, (a, b, x) in enumerate(L):
        cur.append((a, b, x))
        if x[-1] in '.,!?' or len(cur) == 3 or j == len(L) - 1: CAPS.append([cur[0][0], cur[-1][1], cur, i]); cur = []
for a, b in zip(CAPS, CAPS[1:]): a[1] = min(b[0], a[1] + .30)
def load(name): return np.asarray(Image.open(name).convert('RGB').resize((W, HH), Image.LANCZOS), np.float32) / 255
_g = np.clip(1 - np.arange(HH, dtype=np.float32) / (HH * .43), 0, 1)[:, None, None] ** .8; DUSK = 1 - _g * (1 - np.array((.30, .46, .86), np.float32))  # night sky above, fire glow only at the horizon
def grade(a, s):
    if s in (4, 5, 6, 7, 8): a = a * DUSK
    if s == 2: a = np.where(a > .38, .38 + (a - .38) * .42, a) * np.array((1.04, .97, .82), np.float32)
    return np.clip(a, 0, 1) ** (.66 if s > 3 else .73) * 1.05  # night, but readable on a phone in daylight
def glow(a, inf, tank=1, k=1.):
    for x, y, z in inf['win'][tank]:
        if z > 0 and -.3 < x < 1.3: s = max(5.6, 26 / z * 1.2); spot(a, x * W, (1 - y) * HH, s, (.80, 1, .62), .92 * k if z > 6 else .25); spot(a, x * W, (1 - y) * HH, max(26, 300 / z), GRN, .17 * k)
def finish(a, t, inf):
    fl = inf['flash']; r = rain(t, inf['s'])[..., None]; a = 1 - (1 - a) * (1 - r * (.50 + .45 * fl) * np.array((.80, .92, 1.0), np.float32)); a = a * VIG; return a + (rng.standard_normal((HH // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1) * .012).astype(np.float32)
def frame(f):
    t = f / FPS; i = next((i for i, (a, b) in enumerate(TL) if t < b), len(TL) - 1); s, u = i, t - TL[i][0]; inf = INFO.get(f'{f:04d}') or dict(s=s, t=u, flash=.06); a = grade(load(f'{D}/f_{f:04d}.jpg'), s) if s != 7 else None
    if s == 7:
        n = sum(u >= w_(7, k) - .12 for k in ('two', 'four')); a = np.zeros((HH, W, 3), np.float32) + .02
        for q in range(3):  # panels 540, 540 and 840 high, so the last words stay clear of the Shorts title; each picture creeps in
            pf = PANEL[q]; b = grade(load(pf[0]), 7); glow(b, pf[1]); PH = (532, 532, 840)[q]; cx, cy = pf[1]['win'][1][1][0] * W, (1 - pf[1]['win'][1][1][1]) * HH; z = 1 + .035 * max(0, u - (0, w_(7, 'two'), w_(7, 'four'))[q] + .12)
            y0 = max(0., min(HH - PH, cy - 280.)); X0, Y0 = cx - cx / z, cy - (cy - y0) / z
            a[q * 540:q * 540 + PH] = np.asarray(Image.fromarray((np.clip(b, 0, 1) * 255).astype(np.uint8)).transform((W, PH), Image.AFFINE, (1 / z, 0, X0, 0, 1 / z, Y0), Image.BICUBIC), np.float32) / 255 * (1 if q <= n else .30)
    else: glow(a, inf) if s in (4, 5, 6, 8) else (glow(a, inf, 1) if s in (1, 3) else None)
    if s == 2 and inf.get('head'):
        x, y = inf['head'][0] * W, (1 - inf['head'][1]) * HH; fl = .92 + .08 * math.sin(t * 31)
        for q, g in ((22, 1.), (70, .75), (210, .34), (520, .13)): spot(a, x, y, q, (1, .86, .62), g * fl)
    im = Image.fromarray((np.clip(finish(a, t, inf), 0, 1) * 255).astype(np.uint8)); L = 64
    if s == 0: text(im, 'NO HEADLIGHTS.', L, 150, 96, WHITE, k=1); text(im, 'HOW DO THEY SEE?', L, 262, 84, LIME, k=1)
    if s == 1: text(im, 'DO NOT HIT IT', L, 150, 100, WHITE, k=pop(u, w_(1, 'hit') - .1))
    if s == 2: text(im, 'ONE LAMP =', L, 150, 100, WHITE, k=pop(u, w_(2, 'lamp') - .15)); text(im, 'THE ENEMY SEES YOU', L, 268, 74, RED, k=pop(u, w_(2, 'enemy') - .15))
    if s == 3: text(im, 'FOUR TINY WINDOWS', L, 150, 72, LIME, k=pop(u, w_(3, 'four') - .15))
    if s == 4: lens(im, 800, 360, 190, 1, WHITE, u, .1); text(im, 'ONE LIGHT', L, 210, 88, WHITE, k=pop(u, w_(4, 'one') - .15)); text(im, 'TOO FAR', L, 318, 116, RED, k=pop(u, w_(4, 'too') - .15))
    if s == 5: lens(im, 800, 360, 190, 2, LIME, u, w_(5, 'two') - .15); text(im, 'TWO LIGHTS', L, 210, 82, WHITE, k=pop(u, w_(5, 'two') - .15)); text(im, 'PERFECT', L, 318, 112, LIME, k=pop(u, w_(5, 'perfect') - .15))
    if s == 6: lens(im, 800, 360, 190, 4, RED, u, w_(6, 'four') - .15 if any(x[2].lower().startswith('four') for x in WORDS[6]) else .8); text(im, 'FOUR LIGHTS', L, 210, 78, WHITE, k=pop(u, w_(6, 'four') - .15)); text(im, 'BRAKE!', L, 312, 124, RED, k=pop(u, w_(6, 'brake') - .1))
    if s == 7:
        for q, (big, sm, c) in enumerate((('1', 'TOO FAR', WHITE), ('2', 'JUST RIGHT', LIME), ('4', 'TOO CLOSE', RED))):
            if q <= n: y = q * 540; text(im, big, L, y + 60, 230, c, k=pop(u, [w_(7, k) - .12 for k in ('one', 'two', 'four')][q])); text(im, sm, L, y + 320, 82, c, k=pop(u, [w_(7, k) - .12 for k in ('one', 'two', 'four')][q] + .15))
    if s == 8: text(im, "DON'T LOOK.", L, 150, 100, WHITE, k=pop(u, .1)); text(im, 'COUNT.', L, 268, 140, LIME, k=pop(u, w_(8, 'count') - .15))
    c = next((c for c in CAPS if c[0] - .03 <= t < c[1]), None)
    if c and s != 7:
        ws = [x for _, _, x in c[2]]; f_ = font(60); d = ImageDraw.Draw(im); tot = d.textlength(' '.join(ws), font=f_); x = (W - tot) / 2
        for (a0, b0, q) in c[2]: text(im, q, x, 1290, 60, WHITE if t >= a0 - .03 else (150, 160, 172)); x += d.textlength(q + ' ', font=f_)
    return im
if __name__ == '__main__':
    fs = sorted(k for k in INFO if k.isdigit()); PANEL = {}
    for k in fs:
        if INFO[k]['s'] == 7: PANEL.setdefault(min(2, int(INFO[k]['t'])), (f'{D}/f_{k}.jpg', INFO[k]))
    if len(sys.argv) > 3:
        os.makedirs(OUT, exist_ok=True)
        for f in map(int, sys.argv[3].split(',')): frame(f).save(f'{OUT}/{f:04d}.jpg', quality=92)
    else:
        from multiprocessing import Pool; import multiprocessing as mp
        N = round(TL[-1][1] * FPS); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium', '-pix_fmt', 'yuv420p', OUT], stdin=subprocess.PIPE)
        with mp.get_context('fork').Pool(4) as pool:
            for im in pool.imap(frame, range(N), chunksize=4): p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait()
