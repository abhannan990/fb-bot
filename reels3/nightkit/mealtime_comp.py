"""Tiger crews and the meal-time angle: shells, sparks, food, clock, text.  python3 mealtime_comp.py FRAMES_DIR OUT [f1,f2..]"""
from ckit import *
import mealtime as B
S = Story('mealtime'); w = S.w; TL = S.TL; NOSKY = np.zeros((HH, W, 1), np.float32); WARMC = (1, .95, .86)
yy3, xx3 = np.mgrid[0:HH, 0:W].astype(np.float32)
def tracer(a, p, q, m):
    """a shell in the air: bright head, long thin tail"""
    if p[2] < .1 or q[2] < .1: return
    im = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im); x0, y0, x1, y1 = p[0] * W, (1 - p[1]) * HH, q[0] * W, (1 - q[1]) * HH; d.line([(x0, y0), (x1, y1)], fill=255, width=max(5, int(m * .07))); d.ellipse((x0 - m * .06 - 3, y0 - m * .06 - 3, x0 + m * .06 + 3, y0 + m * .06 + 3), fill=255)
    for r, g, c in ((14, 1.3, (1, .45, .12)), (2, 1.2, (1, .92, .7))): k = np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32)[..., None] / 255; a[:] = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(k * g, 0, 1) * np.array(c, np.float32))
def sparks(a, x, y, m, t, n=46, seed=1, lift=1.):
    """steel sparks that fly off the armour and fall"""
    if t < 0 or t > 1.1: return
    im = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im); R_ = np.random.default_rng(seed)
    for q in range(n):
        an, sp, li = -math.pi * R_.uniform(-.1, 1.1), m * R_.uniform(1.2, 6.5), R_.uniform(.25, 1.0); vx, vy = math.cos(an) * sp, math.sin(an) * sp * lift; pos = lambda v: (x + vx * v, y + vy * v + 4.9 * m * v * v)
        if t < li: d.line([pos(max(0, t - .035)), pos(t)], fill=int(255 * (1 - t / li)), width=max(3, int(m * .022)))
    k = np.asarray(im.filter(ImageFilter.GaussianBlur(1.3)), np.float32)[..., None] / 255; g = np.asarray(im.filter(ImageFilter.GaussianBlur(11)), np.float32)[..., None] / 255; a[:] = 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(k * np.array((1, .86, .55)) + g * np.array((1, .45, .12)) * 1.4, 0, 1))
def impact(a, x, y, m, t, seed=1, big=1.):
    if t < 0 or t > 3: return
    for k in range(3): smoke(a, x + m * .3 * (k - 1), y - m * (.15 + .5 * t), m * (.35 + .7 * (1 - math.exp(-t * 3))) * big, t, .55 * math.exp(-t * 1.5) * min(1, t * 12 + .2), (.50, .46, .42), seed + k)
    if t < .30: e = 1 - ss(t / .30); glow(a, x, y, m * 1.0 * big, (1, .60, .25), .75 * e); blast(a, x, y, m * (.30 + .8 * t) * big, t, seed, e); glow(a, x, y, m * .35 * big, (1, .96, .85), e)
    sparks(a, x, y, m, t, seed=seed)
@__import__('functools').lru_cache(64)
def food(kind, r):
    """a plate seen from above, drawn: breakfast or lunch"""
    q = 3; n = int(r * 3.4) * q; im = Image.new('RGBA', (n, n), (0, 0, 0, 0)); d = ImageDraw.Draw(im); c = n / 2; R = r * q; E_ = lambda x, y, a, b, f: d.ellipse((c + x * R - a * R, c + y * R - b * R, c + x * R + a * R, c + y * R + b * R), fill=f)
    E_(.05, .07, 1.05, 1.05, (0, 0, 0, 110)); E_(0, 0, 1, 1, (236, 232, 222, 255)); E_(0, 0, .90, .90, (206, 200, 188, 255)); E_(0, 0, .74, .74, (246, 243, 235, 255))
    if kind == 'lunch':
        for k, (x, y) in enumerate(((-.30, -.28), (-.02, -.40), (-.42, .02))): E_(x + .02, y + .03, .22, .18, (150, 110, 40, 255)); E_(x, y, .21, .17, (232, 190, 92, 255)); E_(x - .05, y - .05, .08, .05, (250, 222, 150, 255))
        for w_, f in ((.27, (92, 40, 22, 255)), (.20, (164, 78, 42, 255)), (.06, (214, 138, 92, 255))): o = -.05 if w_ < .1 else 0; d.line([(c - .30 * R, c + (.40 + o) * R), (c + .10 * R, c + (.26 + o) * R), (c + .42 * R, c + (-.06 + o) * R)], fill=f, width=int(w_ * R), joint='curve'); [E_(x, y + o, w_ / 2, w_ / 2, f) for x, y in ((-.30, .40), (.42, -.06), (.10, .26))]
    else:
        d.rounded_rectangle((c - .55 * R, c - .42 * R, c + .22 * R, c + .40 * R), .2 * R, fill=(122, 74, 34, 255)); d.rounded_rectangle((c - .49 * R, c - .36 * R, c + .16 * R, c + .34 * R), .16 * R, fill=(214, 160, 92, 255)); E_(.30, .16, .36, .32, (252, 250, 244, 255)); E_(.30, .15, .16, .15, (250, 178, 40, 255)); E_(.26, .10, .05, .04, (255, 226, 150, 255))
    s = (84, 92, 104, 255); x = c - 1.32 * R; d.rounded_rectangle((x - .035 * R, c - .15 * R, x + .035 * R, c + .85 * R), .03 * R, fill=s); d.rounded_rectangle((x - .15 * R, c - .32 * R, x + .15 * R, c - .10 * R), .07 * R, fill=s); [d.rounded_rectangle((x + k * R - .028 * R, c - .78 * R, x + k * R + .028 * R, c - .2 * R), .02 * R, fill=s) for k in (-.12, -.04, .04, .12)]
    x = c + 1.30 * R; d.rounded_rectangle((x - .04 * R, c + .05 * R, x + .05 * R, c + .85 * R), .03 * R, fill=(60, 44, 34, 255)); d.polygon([(x - .05 * R, c + .08 * R), (x - .05 * R, c - .78 * R), (x + .06 * R, c - .60 * R), (x + .10 * R, c + .08 * R)], fill=s)
    return im.resize((n // q, n // q), Image.LANCZOS)
def dish(im, kind, x, y, r, k):
    if k <= 0: return
    p = food(kind, int(r * k)); im.paste(p, (int(x - p.width / 2), int(y - p.height / 2)), p)
def plates(im, u):
    """the same plate, straight and turned: how much steel the shell has to dig through"""
    k = ss((u - .1) / .25)
    if k <= 0: return
    q = 2; X0, Y0, X1, Y1 = 90, 150, 990, 560; p = Image.new('RGBA', ((X1 - X0) * q, (Y1 - Y0) * q), (0, 0, 0, 0)); d = ImageDraw.Draw(p); d.rounded_rectangle((0, 0, p.width - 1, p.height - 1), 30 * q, fill=(10, 14, 20, 205)); cx, cy = 450 * q, 205 * q
    an = -math.pi / 4 * ss((u - .15) / 1.5); th = 92 * q; L = 168 * q; dx, dy = math.sin(an), math.cos(an); nx, ny = dy, -dx; c = [(cx + dx * L * a + nx * th / 2 * b, cy + dy * L * a + ny * th / 2 * b) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))]; d.polygon(c, fill=(118, 126, 136, 255)); d.line(c + c[:1], fill=(214, 222, 232, 255), width=4 * q, joint='curve')
    half = th / 2 / math.cos(an); go = ss((u - w(3, 'dig') + .45) / .7); xa, xb = cx - half, cx + half; fly_ = ss((u - .8) / max(.5, w(3, 'dig') - 1.25)); hd = 30 * q + (xa - 30 * q) * fly_ + (xb - xa) * go; d.line([(30 * q, cy), (min(hd, xa), cy)], fill=(255, 196, 64, 255), width=8 * q)
    if hd > xa: d.line([(xa, cy), (hd, cy)], fill=(255, 70, 50, 255), width=20 * q)
    d.polygon([(hd + 26 * q, cy), (hd - 8 * q, cy - 20 * q), (hd - 8 * q, cy + 20 * q)], fill=(255, 226, 150, 255)); p = p.resize((p.width // q, p.height // q), Image.LANCZOS); p.putalpha(p.getchannel('A').point(lambda v: int(v * k))); im.paste(p, (X0, Y0), p)
def frame(f):
    np.random.seed(f); t, i, u = S.where(f); a = crisp(load(f'{S.D}/f_{f:04d}.jpg'), .015, .22, 1.3); st = S.INFO[f'{f:04d}']; P = lambda k: (st['pts'][k][0] * W, (1 - st['pts'][k][1]) * HH, st['pts'][k][2]); ago = st['ago']
    fov = {0: 42, 2: 46, 4: 38, 7: 42, 8: 40}.get(i, 40)
    if 'hit' in st['pts'] and i != 3:
        x, y, z = P('hit'); m = 960 / math.tan(math.radians(fov / 2)) / z
        if 's0' in st['pts']: tracer(a, st['pts']['s0'], st['pts']['s1'], m)
        if i == 7 and ago >= 0:
            fireball(a, x, y - m * .2, m * (.6 + 1.5 * (1 - math.exp(-ago * 5))), ago, 3, math.exp(-ago * 1.6) * 1.3); [smoke(a, x + 50 * (q - 1), y - m * (.5 + 1.2 * ago), m * (.8 + .8 * ago), ago, .7 * min(1, ago * 4), (.14, .13, .12), q) for q in range(3)]
        impact(a, x, y, m, ago, 2 + i, 1.5 if i == 7 else 1.)
    if i == 8:
        for q, h in enumerate(B.MORE):
            v = u - h; hx, hy = x + m * (.42, -.30)[q], y + m * (.30, -.05)[q]; impact(a, hx, hy, m, v, 11 + q)
            if 0 <= v < .5: dx, dy = m * (-26, -19)[q], -m * (11, 20)[q]; tracer(a, ((hx + dx * v) / W, 1 - (hy + dy * v) / HH, 9), ((hx + dx * max(0, v - .03)) / W, 1 - (hy + dy * max(0, v - .03)) / HH, 9), m)
    if i == 8 and 0 <= st['back'] < 3:
        x, y, z = P('muz'); m = 960 / math.tan(math.radians(20)) / z; v = st['back']
        for k in range(4): smoke(a, x + m * .5 * math.sin(k * 2.3), y - m * .2 * k, m * (.5 + 1.1 * (1 - math.exp(-v * 2.2))), v, .6 * math.exp(-v * 1.5), (.62, .58, .54), k * 1.7)
        if v < .32: e = 1 - ss((v - .07) / .25); glow(a, x, y, m * 1.1, (1, .6, .25), .7 * e); blast(a, x, y, m * (.50 + 1.5 * v), v, 5, e); glow(a, x, y, m * .5, (1, .95, .8), e)
    if i in (0, 7, 8): mk = (np.clip((xx3 - .66 * W) / (.12 * W), 0, 1) * np.clip((yy3 - .50 * HH) / (.05 * HH), 0, 1) * np.clip((.93 * HH - yy3) / (.05 * HH), 0, 1))[..., None]; a = a * (1 - mk) + blur(a, 3.5) * .80 * mk   # the far wheels go softer and darker, so nothing fights the player's buttons
    if i == 7: k = ss((u - .9) / .5) * .30 * (1 if ago < 0 else 0); x, y, z = P('hit'); glow(a, x, y, 260, (1, .12, .05), k * (1 + .4 * math.sin(u * 14)))
    a = finish(a, NOSKY, g=0); g_ = a.mean(2, keepdims=True); a = np.clip(g_ + (a - g_) * 1.22, 0, 1) ** .86; im = to8(a); T = lambda s, y, z_, c, at: text(im, s, W / 2, y, z_, c, 'mm', at)
    if i == 0: T('HE TURNS AWAY', 250, 112, WHITE, 1); T('FROM THE ENEMY GUN', 365, 82, AMBER, 1)
    elif i == 1: dish(im, 'lunch', W / 2, 330, 150, pop(u, w(1, 'thinking'))); T('LUNCH?', 560, 110, AMBER, pop(u, w(1, 'lunch')))
    elif i == 2: T('STRAIGHT ON', 250, 100, WHITE, pop(u, .15)); T('10 CM OF STEEL', 365, 92, RED, pop(u, w(2, 'ten')))
    elif i == 3: plates(im, u); T('MORE STEEL TO DIG', 640, 78, LIME, pop(u, w(3, 'dig')))
    elif i == 4:
        T('THE MANUAL SAID', 190, 62, WHITE, pop(u, .1)); k = ss((u - w(4, 'work')) / .5); T(f'{10 + 8 * k:.0f} CM', 310, 150, AMBER if k < 1 else LIME, pop(u, w(4, 'ten')))
    elif i == 5: T('HOW TO TEACH HIM?', 240, 88, WHITE, pop(u, .15)); dish(im, 'lunch', W / 2, 440, 118, pop(u, w(5, 'food')))
    elif i == 6:
        cx, cy, _ = P('c')
        for h in (0, 3, 6, 9): x, y, z = P(f'n{h}'); q = .70 if h else 1; text(im, str(h or 12), cx + (x - cx) * q, cy + (y - cy) * q, 74, WHITE if h else RED, 'mm', 1)
        x, y, z = P('en'); text(im, 'ENEMY', W / 2, y - 50, 92, RED, 'mm', pop(u, .1)); d = ImageDraw.Draw(im)
        for kind, key, lab, sx in (('breakfast', 'br', '10:30', 1), ('lunch', 'lu', '1:30', 1)):
            x, y, z = P(key); kk = pop(u, w(6, kind)); x = min(max(x, 190), W - 190); dish(im, kind, x, y - 50, 84, kk); text(im, lab, x, y + 70, 64, AMBER, 'mm', kk)
    elif i == 7: T('TOO FAR!', 240, 130, RED, pop(u, w(7, 'far'))); T('THIN SIDE', 365, 84, WHITE, pop(u, w(7, 'thin')))
    elif i == 8: dish(im, 'lunch', W / 2, 300, 140, pop(u, w(8, 'lunch'))); T('LUNCH TIME', 520, 110, AMBER, pop(u, w(8, 'lunch')))
    S.caption(im, t); return im
S.run(frame)
