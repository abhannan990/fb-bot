# Composite the 2-min 16:9 movie "CRICKET": ink lines over the 3D render, sketch-to-life opening, title cards, subtitles, sound.
# usage: python3 -I comp_movie.py MV_DIR OUT_DIR [t1,t2,... for test frames]
# MV_DIR has f_look/ (1920x1080), f_normal/ (1280x720), mt.json, vo_full.wav
import sys, os, json
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont
from multiprocessing import Pool

MV, OUT = sys.argv[1], sys.argv[2]; os.makedirs(OUT + '/fr', exist_ok=True)
MT = json.load(open(os.path.join(MV, 'mt.json'))); FPS = 24; DUR = MT['dur']; NF = int(DUR * FPS)
LOOK, NORM = os.environ.get('LOOKD', 'f_look'), os.environ.get('NORMD', 'f_normal')
W, H = 1920, 1080
BOLD = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; SANS = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf'
ys, xs = np.mgrid[0:H, 0:W].astype(np.float32)
VIG = np.clip(1.32 - np.hypot((xs - W / 2) / (W * 0.62), (ys - H / 2) / (H * 0.62)), 0.55, 1)[..., None]
SH = {s[2]: (s[0], s[1]) for s in MT['shots']}
def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def shot_at(t):
    for a, b, n in MT['shots']:
        if a <= t < b: return n, t - a
    return MT['shots'][-1][2], t - MT['shots'][-1][0]
PAPER = None
def paper():
    rng = np.random.default_rng(3); n = rng.normal(0, 1, (H // 2, W // 2)).astype(np.float32); n = cv2.resize(cv2.GaussianBlur(n, (0, 0), 1.2), (W, H))
    return (np.array((228, 236, 244), np.float32)[None, None] + n[..., None] * 6).clip(0, 255)   # cool blue-white paper (BGR)

def lines(L, N):
    N = cv2.resize(N, (W, H), interpolation=cv2.INTER_LINEAR)
    M = (N.astype(int).sum(2) > 12).astype(np.uint8)
    e = cv2.Canny(cv2.GaussianBlur(N, (5, 5), 0), 40, 110) | cv2.Canny(M * 255, 50, 150)
    g = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY)
    e |= cv2.Canny(cv2.GaussianBlur(g, (7, 7), 0), 95, 210) & (M * 255)
    e = cv2.dilate(e, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2, 2)))
    return cv2.GaussianBlur(e.astype(np.float32) / 255, (3, 3), 0), M
def cel(L, N):
    e, M = lines(L, N); f = L.astype(np.float32)
    # gentle cel banding: quantise luminance a little, keep colour
    lab = cv2.cvtColor(L, cv2.COLOR_BGR2LAB).astype(np.float32); l = lab[..., 0]
    q = np.round(l / 22) * 22; lab[..., 0] = l * 0.55 + q * 0.45
    f = cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2BGR).astype(np.float32)
    f = 255 * (np.clip(f, 0, 255) / 255) ** 0.82 * 1.04
    return f * (1 - 0.85 * e[..., None]) + np.array((14, 12, 10)) * 0.85 * e[..., None], e, M
def ink(e, M, L):
    global PAPER
    if PAPER is None: PAPER = paper()
    g = cv2.cvtColor(L, cv2.COLOR_BGR2GRAY).astype(np.float32) / 255
    hatch = (((xs + ys) % 9) < 1.6) & (g < 0.30) & (M > 0); hatch2 = (((xs - ys) % 9) < 1.6) & (g < 0.16) & (M > 0)
    k = np.clip(e * 1.2 + hatch * 0.4 + hatch2 * 0.4, 0, 1)[..., None]; return PAPER * (1 - k) + np.array((150, 70, 25), np.float32) * k
def wipe(A, B, k, t):
    x0 = -0.15 * W + k * 1.3 * W + np.sin(ys / 110 + t * 6) * 55
    mix = ((1 - np.clip((xs - x0) / 22, -1, 1)) / 2)[..., None]; out = A * (1 - mix) + B * mix
    glow = np.exp(-((xs - x0) / 10) ** 2)[..., None] * np.array((140, 235, 255)) + np.exp(-((xs - x0) / 45) ** 2)[..., None] * np.array((60, 140, 200))
    return out + glow * (0.03 < k < 0.999)

NM = {'CPT': 'CAPTAIN', 'PVT': 'PRIVATE', 'MAN': 'STRANGER'}
def fit(d, txt, font_path, size, maxw):
    while True:
        f = ImageFont.truetype(font_path, size)
        if d.textlength(txt, font=f) <= maxw or size < 20: return f
        size -= 2
def text_layer(img, t):
    im = Image.fromarray(cv2.cvtColor(np.clip(img, 0, 255).astype(np.uint8), cv2.COLOR_BGR2RGB)); d = ImageDraw.Draw(im, 'RGBA')
    # subtitles (film style): bottom, white, soft outline
    for who, s, e, txt, idx in MT['lines']:
        if s - 0.05 <= t < e + 0.25:
            f = fit(d, txt, SANS, 46, W * 0.8); tw = d.textlength(txt, font=f)
            d.text(((W - tw) / 2, H * 0.865), txt, font=f, fill=(255, 255, 255), stroke_width=4, stroke_fill=(0, 0, 0))
    # place card over the plane: the cold open jumps back in time
    p0 = SH['planeA'][0]; a = ease((t - p0 - 0.2) / 0.4) * (1 - ease((t - p0 - 3.6) / 0.6))
    if a > 0:
        f1 = ImageFont.truetype(SERIF, 44); f2 = ImageFont.truetype(SANS, 30)
        d.text((110, H * 0.68), '40 MINUTES EARLIER', font=f1, fill=(255, 255, 255, int(255 * a)))
        d.text((112, H * 0.68 + 60), 'OVER NORMANDY  ·  JUNE 6, 1944', font=f2, fill=(255, 214, 120, int(255 * a)))
    # title + closing fact over the crane
    c0 = SH['crane'][0]
    a = ease((t - c0 - 0.6) / 0.6) * (1 - ease((t - c0 - 3.4) / 0.5))
    if a > 0:
        f = ImageFont.truetype(SERIF, 150); txt = 'TWO CLICKS'; tw = d.textlength(txt, font=f)
        d.text(((W - tw) / 2, H * 0.36), txt, font=f, fill=(255, 255, 255, int(255 * a)), stroke_width=2, stroke_fill=(0, 0, 0, int(160 * a)))
    a = ease((t - c0 - 4.0) / 0.6)
    if a > 0:
        d.rectangle([0, 0, W, H], fill=(0, 0, 0, int(150 * a)))
        f = ImageFont.truetype(SANS, 42); y = H * 0.36
        for ln in ['A story. The crickets were real:', 'on D-Day night, US paratroopers found each other in the dark', 'with a 10-cent toy clicker. One click asked. Two clicks answered.']:
            tw = d.textlength(ln, font=f); d.text(((W - tw) / 2, y), ln, font=f, fill=(255, 255, 255, int(255 * a))); y += 66
    return cv2.cvtColor(np.array(im), cv2.COLOR_RGB2BGR)

def render(i):
    t = i / FPS; fn = f't_{t:.2f}.png'
    if not os.path.exists(os.path.join(MV, LOOK, fn)):
        from decimal import Decimal, ROUND_HALF_UP; fn = f't_{Decimal(repr(t)).quantize(Decimal("0.01"), ROUND_HALF_UP)}.png'   # JS toFixed rounding
    L = cv2.imread(os.path.join(MV, LOOK, fn)); N = cv2.imread(os.path.join(MV, NORM, fn))
    if L is None or N is None: return i, False
    if L.shape[1] != W: L = cv2.resize(L, (W, H), interpolation=cv2.INTER_CUBIC)
    out, e, M = cel(L, N); name, st = shot_at(t)
    pass
    if name == 'crane':
        k = ease((st - 7.0) / 2.4)                                                               # life goes back to a sketch at the end
        pass   # (sketch wipe at the end hid the fact card: dropped)
    out = out * VIG
    rng = np.random.default_rng(i); out = out + rng.normal(0, 3.2, (H // 2, W // 2, 1)).repeat(2, 0).repeat(2, 1)
    if st < 1 / FPS * 1.5 and t > 0.2: out = out * 0.85                                         # tiny dip on cuts
    fi = ease(t / 0.8); fo = 1 - ease((t - (DUR - 0.7)) / 0.7); out = out * min(fi, fo)
    cv2.imwrite(f'{OUT}/fr/{i:05d}.png', text_layer(out, t)); return i, True

if __name__ == '__main__':
    if len(sys.argv) > 3:
        ids = [int(round(float(x) * FPS)) for x in sys.argv[3].split(',')]
    else: ids = [i for i in range(int(os.environ.get('START', 0)), NF) if not (os.environ.get('MISSING') and os.path.exists(f'{OUT}/fr/{i:05d}.png'))]
    with Pool(int(os.environ.get('PROCS', 4))) as p:
        miss = [i for i, ok in p.imap(render, ids, chunksize=4) if not ok]
    print('missing', len(miss), miss[:10])
