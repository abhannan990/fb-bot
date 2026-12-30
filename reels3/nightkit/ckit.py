"""Shared picture work after the render: rain or snow, fire, smoke, glow, text, captions. Used by <story>_comp.py"""
import sys, os, json, glob, math, subprocess, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
H = os.path.dirname(os.path.abspath(__file__)); W, HH, FPS = 1080, 1920, 24; FNT = f'{H}/font.ttf'; _f = {}
ss = lambda x: max(0., min(1., x)) ** 2 * (3 - 2 * max(0., min(1., x))); clamp = lambda x, a=0., b=1.: max(a, min(b, x))
WHITE, LIME, RED, AMBER = (255, 255, 255), (150, 255, 90), (255, 84, 62), (255, 196, 64)
def font(s): return _f.setdefault(s, ImageFont.truetype(FNT, s))
def pop(t, at): u = (t - at) / .16; return 0 if u < 0 else 1 + .14 * (1 - ss(u))
def text(im, s, x, y, size, fill, anchor='la', k=1.):
    if k <= 0: return
    f = font(int(size * k)); d = ImageDraw.Draw(im); b = d.textbbox((x, y), s, font=f, anchor=anchor); sh = Image.new('L', (int(b[2] - b[0] + 80), int(b[3] - b[1] + 80)), 0); ImageDraw.Draw(sh).text((x - b[0] + 40, y - b[1] + 40), s, font=f, fill=255, anchor=anchor); sh = sh.filter(ImageFilter.GaussianBlur(9)).point(lambda v: min(235, int(v * 1.5))); im.paste((3, 6, 12), (int(b[0] - 40), int(b[1] - 34)), sh); d.text((x, y), s, font=f, fill=fill, anchor=anchor, stroke_width=max(2, int(size * .05)), stroke_fill=(4, 8, 14))
# one smooth noise picture that tiles, read at any place and size
def _noise(n=512, seed=3):
    r = np.random.default_rng(seed); a = np.zeros((n, n), np.float32); f = np.fft.fft2(r.standard_normal((n, n))); k = np.hypot(*np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n))); k[0, 0] = 1; a = np.real(np.fft.ifft2(f * k ** -1.75 * (k > 2.5 / n))); a -= a.mean(); return (a / a.std() * .22 + .5).astype(np.float32)
NZ = _noise()
def nz(x, y):
    n = NZ.shape[0]; x, y = x * n, y * n; i, j = np.floor(x).astype(int), np.floor(y).astype(int); u, v = x - i, y - j; i0, j0, i1, j1 = i % n, j % n, (i + 1) % n, (j + 1) % n; return (NZ[j0, i0] * (1 - u) + NZ[j0, i1] * u) * (1 - v) + (NZ[j1, i0] * (1 - u) + NZ[j1, i1] * u) * v
def heat(h):
    """0..1 -> black, red, orange, yellow, white"""
    h = np.clip(h, 0, 1.3)[..., None]; return np.concatenate([np.clip(h * 2.6, 0, 1.6), np.clip(h * 1.9 - .38, 0, 1.3), np.clip(h * 1.7 - .85, 0, 1)], -1)
def patch(a, x0, y0, x1, y1, q=2):
    """a window of the picture at 1/q size: returns grids and a function that blends the result back"""
    x0, y0, x1, y1 = max(0, int(x0)), max(0, int(y0)), min(W, int(x1)), min(HH, int(y1))
    if x1 - x0 < 8 or y1 - y0 < 8: return None
    w, h = (x1 - x0) // q, (y1 - y0) // q; X, Y = np.meshgrid(x0 + (np.arange(w) + .5) * q, y0 + (np.arange(h) + .5) * q)
    def up(b): return np.stack([np.asarray(Image.fromarray(b[..., c].astype(np.float32)).resize((x1 - x0, y1 - y0), Image.BILINEAR)) for c in range(b.shape[2])], -1)
    def add(rgb): a[y0:y1, x0:x1] = 1 - (1 - np.clip(a[y0:y1, x0:x1], 0, 1)) * (1 - np.clip(up(rgb), 0, 1))
    def over(rgb, al): al = up(al[..., None]); a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - al) + up(rgb) * al
    return X.astype(np.float32), Y.astype(np.float32), add, over
def glow(a, x, y, s, col, g):
    p = patch(a, x - 3.4 * s, y - 3.4 * s, x + 3.4 * s, y + 3.4 * s, 4 if s > 40 else 1)
    if p: X, Y, add, _ = p; add((np.exp(-((X - x) ** 2 + (Y - y) ** 2) / (2 * s * s)) * g)[..., None] * np.array(col, np.float32))
def flame(a, x, y, w, h, t, g=1., seed=0., lean=0.):
    """a flame standing on (x, y)"""
    p = patch(a, x - w * 1.3 - abs(lean) * h, y - h * 1.25, x + w * 1.3 + abs(lean) * h, y + h * .12)
    if not p: return
    X, Y, add, _ = p; v = (y - Y) / h; n1 = nz((X - x) / w * .10 + seed, v * .16 * h / w * .5 + t * .55 + seed * 3); n2 = nz((X - x) / w * .23 + seed * 5, v * .30 * h / w * .5 + t * 1.05); u = (X - x - lean * h * np.clip(v, 0, 2) ** 1.5) / w + (n1 - .5) * 1.7 * np.clip(v, 0, 1.4)
    r = np.sqrt(np.clip(1 - np.clip(v, 0, 1.3) / 1.12, 0, 1)) * np.clip((v + .10) * 6, 0, 1); f = np.clip(1.25 * r - np.abs(u) * 1.75, 0, 1) * (.35 + 1.25 * n2) - np.clip(v - .35, 0, 1) * .45 * (1 - n2) * 1.6; add(heat(np.clip(f * 1.25, 0, 1.2) * g))
def blast(a, x, y, r, t, seed=0., g=1.):
    """a fire ball of radius r, t = seconds since it began"""
    p = patch(a, x - 2.1 * r, y - 2.1 * r, x + 2.1 * r, y + 2.1 * r, 3)
    if not p: return
    X, Y, add, _ = p; dx, dy = (X - x) / r, (Y - y) / r; d = np.hypot(dx, dy); an = np.arctan2(dy, dx); n = nz(dx * .16 / (1 + d) + seed, dy * .16 / (1 + d) + seed - t * .3) * .6 + nz(np.cos(an) * .22 + seed + d * .05, np.sin(an) * .22 + seed * 2 - t * .6) * .75; add(heat(np.clip((1.55 * n + .55 - d * 1.05) * g, 0, 1.3)))
def fireball(a, x, y, r, t, seed=0., g=1.):
    """a rolling ball of fire, no rays"""
    p = patch(a, x - 1.8 * r, y - 1.8 * r, x + 1.8 * r, y + 1.8 * r, 3)
    if not p or g <= .02: return
    X, Y, add, over = p; dx, dy = (X - x) / r, (Y - y) / r; w1 = nz(dx * .09 + seed, dy * .09 + t * .10) - .5; w2 = nz(dx * .09 + seed + .4, dy * .09 - t * .08) - .5; d = np.hypot(dx + w1 * 1.0, dy + w2 * 1.0); n = nz(dx * .20 + w1 * .5 + seed * 2, dy * .20 + w2 * .5 + t * .22); m = np.clip((1.02 - d) * 2.6, 0, 1) * np.clip((.62 - dy) * 4, 0, 1); h = np.clip((.30 + 1.25 * n - d * .38) * m * g, 0, 1.2); over(np.array((.10, .08, .07), np.float32) * (.6 + n[..., None]), m * .8 * min(1, g * 1.4)); add(heat(h))
def smoke(a, x, y, r, t, al, col=(.42, .45, .48), seed=0., rise=0., sq=1.):
    y = y - rise * t; p = patch(a, x - 1.7 * r, y - 1.7 * r * sq, x + 1.7 * r, y + 1.7 * r * sq, 4)
    if not p or al <= 0: return
    X, Y, _, over = p; dx, dy = (X - x) / r, (Y - y) / r / sq; d = np.hypot(dx, dy); w = nz(dx * .13 + seed, dy * .13 - t * .02) - .5; n = nz(dx * .22 + seed + w * .3, dy * .22 + seed - t * .05 + w * .3); m = np.clip((n * 1.5 + .28 - d * .85) * 1.9, 0, 1); sh = np.clip(.62 + .75 * (n - .5) - dy * .16, .25, 1.2); over(sh[..., None] * np.array(col, np.float32), m * al)
rng = np.random.default_rng(4); DROPS = [(rng.uniform(-200, W + 200), rng.uniform(0, 1), l, rng.uniform(.7, 1.3)) for l in range(3) for _ in range((150, 80, 22)[l])]
def rain(t, k=1.):
    out = Image.new('L', (W, HH), 0)
    for l, (ln, wd, a, v) in enumerate(((70, 1, 95, 2.0), (150, 2, 105, 2.9), (380, 5, 70, 4.3))):
        im = Image.new('L', (W // 2, HH // 2), 0) if l == 2 else Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im); z = .5 if l == 2 else 1
        for x, ph, L, q in DROPS:
            if L != l: continue
            y = ((ph + t * v * q) % 1.25 - .15) * HH; n = math.floor(ph + t * v * q); xx = (x + n * 397.3) % (W + 400) - 200 - .1 * y; d.line([(xx * z, y * z), ((xx - .1 * ln * q) * z, (y + ln * q) * z)], fill=int(a * k * (.6 + .4 * math.sin(x))), width=max(1, int(wd * z)))
        if l == 2: im = im.filter(ImageFilter.GaussianBlur(2.2)).resize((W, HH))
        out = Image.fromarray(np.maximum(np.asarray(out), np.asarray(im)))
    return np.asarray(out, np.float32)[..., None] / 255
FLAKES = [(rng.uniform(0, W), rng.uniform(0, 1), rng.uniform(.4, 1.5), rng.uniform(0, 7), l) for l in range(3) for _ in range((260, 90, 16)[l])]
def snow(t, k=1.):
    out = np.zeros((HH, W), np.float32)
    for l, (r, a, v) in enumerate(((2.0, 150, .10), (4.0, 175, .17), (13, 90, .34))):
        im = Image.new('L', (W // 2, HH // 2), 0); d = ImageDraw.Draw(im)
        for x, ph, q, w, L in FLAKES:
            if L == l: y = ((ph + t * v * (.7 + .5 * q)) % 1.1 - .05) * HH; xx = (x + 26 * math.sin(t * 1.1 * q + w) - t * 60 * v * 6) % (W + 60) - 30; s = r * (.6 + .5 * q) / 2; d.ellipse((xx / 2 - s, y / 2 - s, xx / 2 + s, y / 2 + s), fill=int(a * k))
        out = np.maximum(out, np.asarray(im.filter(ImageFilter.GaussianBlur((.5, .9, 3.5)[l])).resize((W, HH), Image.BILINEAR), np.float32))
    return out[..., None] / 255
yy, xx = np.mgrid[0:HH // 4, 0:W // 4].astype(np.float32); VIG = np.clip(1.06 - .50 * (((xx / (W / 4) - .5) * 1.1) ** 2 + ((yy / (HH / 4) - .5) * .95) ** 2) * 2, .4, 1); VIG = np.asarray(Image.fromarray(VIG).resize((W, HH), Image.BILINEAR))[..., None]
def finish(a, weather, col=(.86, .93, 1.), g=.6): a = 1 - (1 - np.clip(a, 0, 1)) * (1 - weather * g * np.array(col, np.float32)); return a * VIG + (np.random.standard_normal((HH // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1) * .010).astype(np.float32)
def blur(a, r):
    q = 1 if r < 4 else 4; im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)); im = im.resize((W // q, HH // q), Image.BILINEAR) if q > 1 else im; im = im.filter(ImageFilter.GaussianBlur(r / q)); return np.asarray(im.resize((W, HH), Image.BICUBIC) if q > 1 else im, np.float32) / 255
def crisp(a, haze=.10, local=.30, fine=1.2):
    """take out the milky mist, bring out shapes and fine detail"""
    a = np.clip((a - haze) / (1 - haze * 1.35), 0, 1.2); g = a.mean(2, keepdims=True); d = g - blur(a, 46).mean(2, keepdims=True); f = g - blur(a, .75).mean(2, keepdims=True); return a + d * local + np.clip(f, -.06, .06) * fine
def load(p): return np.asarray(Image.open(p).convert('RGB').resize((W, HH), Image.LANCZOS), np.float32) / 255
def to8(a): return Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))
class Story:
    def __init__(s, name):
        s.name = name; s.TL = json.load(open(f'{H}/{name}/timeline.json')); s.WORDS = json.load(open(f'{H}/{name}/words.json')); s.D, s.OUT = sys.argv[1:3]; s.INFO = {}; s.CAPS = []
        for p in glob.glob(f'{s.D}/f_info*.json'): s.INFO.update(json.load(open(p)))
        for i, L in enumerate(s.WORDS):
            cur = []
            for j, (a, b, x) in enumerate(L):
                cur.append((a, b, x))
                if x[-1] in '.,!?' or len(cur) == 3 or j == len(L) - 1: s.CAPS.append([cur[0][0], cur[-1][1], cur, i]); cur = []
        for a, b in zip(s.CAPS, s.CAPS[1:]): a[1] = min(b[0], a[1] + .30)
    def w(s, i, k, n=0): r = [a for a, b, x in s.WORDS[i] if x.lower().strip('.,!?') == k]; return (r[min(n, len(r) - 1)] if r else s.WORDS[i][0][0]) - s.TL[i][0]
    def where(s, f): t = f / FPS; i = next((i for i, (a, b) in enumerate(s.TL) if t < b), len(s.TL) - 1); return t, i, t - s.TL[i][0]
    def caption(s, im, t, y=1290):
        c = next((c for c in s.CAPS if c[0] - .03 <= t < c[1]), None)
        if c:
            f_ = font(60); d = ImageDraw.Draw(im); x = (W - d.textlength(' '.join(q for _, _, q in c[2]), font=f_)) / 2
            for a0, _, q in c[2]: text(im, q, x, y, 60, WHITE if t >= a0 - .03 else (150, 160, 172)); x += d.textlength(q + ' ', font=f_)
    def run(s, frame):
        if len(sys.argv) > 3:
            os.makedirs(s.OUT, exist_ok=True)
            for f in map(int, sys.argv[3].split(',')): frame(f).save(f'{s.OUT}/{f:04d}.jpg', quality=92)
            return
        import multiprocessing as mp
        N = round(s.TL[-1][1] * FPS); p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{HH}', '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-crf', '15', '-preset', 'veryfast', '-pix_fmt', 'yuv420p', s.OUT], stdin=subprocess.PIPE)
        with mp.get_context('fork').Pool(4) as pool:
            for im in pool.imap(frame, range(N), chunksize=4): p.stdin.write(im.tobytes())
        p.stdin.close(); p.wait()
