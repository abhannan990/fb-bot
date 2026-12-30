"""Short 2, the gunner who blinks: flash, smoke, fire, gun sight, eyelids, text.  python3 blinkgun_comp.py FRAMES_DIR OUT [f1,f2..]"""
from ckit import *
import blinkgun as B
S = Story('blinkgun'); w = S.w; TL = S.TL
def gunshot(a, x, y, m, ago, seed=1., g=1., sm=.8):
    """m = pixels in one metre at the muzzle"""
    if ago < 0 or ago > 6: return
    for k in range(4): smoke(a, x + m * (.5 * math.sin(k * 2.3) * (1 + ago * .5)), y - m * (.15 * k * (.4 + ago * .5)), m * (.55 + 1.15 * (1 - math.exp(-ago * 2.2)) + .25 * k), ago, .62 * math.exp(-ago * 1.5) * min(1, ago * 9 + .2) * sm, (.60, .60, .62), seed + k * 1.7)
    if ago < .34:
        e = 1 - ss((ago - .07) / .26); glow(a, x, y, m * 2.1, (1, .55, .22), .8 * e); blast(a, x, y, m * (1.0 + 2.2 * ago), ago, seed, e * g)
        for sx in (-1, 1): flame_side(a, x, y, m, sx, ago, e)
        glow(a, x, y, m * .55, (1, .95, .8), e)
def flame_side(a, x, y, m, sx, t, e):
    """the muzzle brake throws fire to both sides"""
    p = patch(a, x - 2.4 * m, y - .9 * m, x + 2.4 * m, y + .9 * m, 3)
    if not p: return
    X, Y, add, _ = p; u = (X - x) / m * sx; v = (Y - y) / m; n = nz(u * .16 - t * 1.4 + 3 * sx, v * .3 + sx); add(heat(np.clip((1.25 - np.abs(v) / (.16 + .26 * np.clip(u, 0, 3)) - u * .42) * (u > 0) * (.45 + 1.1 * n) * e, 0, 1.2)))
def rt(t): im = Image.new('L', (W, HH), 0); return im, ImageDraw.Draw(im)
yy2, xx2 = np.mgrid[0:HH, 0:W].astype(np.float32); CX, CY, RR = W / 2, 860, 790; RD = np.hypot(xx2 - CX, yy2 - CY)
def sight(a, k=1.):
    """what the gunner sees: a round glass with aiming marks"""
    m = np.clip((RR - RD) / 5, 0, 1)[..., None]; edge = np.exp(-((RD - RR + 14) / 16) ** 2)[..., None] * .20; a = (a * 1.28 + .03) * m * np.clip(1.10 - .42 * (RD[..., None] / RR) ** 4, 0, 1) + (1 - m) * np.array((.055, .062, .075)) + edge * np.array((.5, .7, .9)) * m
    im, d = rt(0); d.line([(CX, CY + 26), (CX, CY + 330)], fill=255, width=4); d.line([(CX - 26, CY + 26), (CX, CY), (CX + 26, CY + 26)], fill=255, width=6)
    for i in range(1, 6): d.line([(CX - 34 + i * 3, CY + 60 * i), (CX + 34 - i * 3, CY + 60 * i)], fill=255, width=4)
    for i in range(1, 5):
        for s_ in (-1, 1): d.line([(CX + s_ * (50 + 70 * i), CY + 26), (CX + s_ * (50 + 70 * i), CY + (6 if i % 2 else -8))], fill=255, width=4)
    r = np.asarray(im, np.float32)[..., None] / 255 * .85; return a * (1 - r) + r * np.array((.02, .03, .02))
def lids(a, k):
    """eyelids: k = 0 open, 1 shut"""
    if k <= 0: return a
    c = (xx2 / W - .5) * 2; top = -140 + (HH * .54 + 140) * k - 150 * (1 - k * .6) * (1 - c ** 2) * (k < 1); bot = HH + 140 - (HH * .46 + 140) * k + 120 * (1 - k * .6) * (1 - c ** 2) * (k < 1); d = np.minimum(yy2 - top, bot - yy2); m = np.clip(d / 46 + .5, 0, 1)[..., None]; skin = np.array((.060, .022, .016)) * (1 + .5 * np.clip(1 - np.abs(d) / 300, 0, 1)[..., None]); return a * m + skin * (1 - m)
def frame(f):
    np.random.seed(f); t, i, u = S.where(f); a = crisp(load(f'{S.D}/f_{f:04d}.jpg'), .05); st = S.INFO[f'{f:04d}']; P = lambda k: (st['pts'][k][0] * W, (1 - st['pts'][k][1]) * HH, st['pts'][k][2]); shots = B.SHOTS.get(i, ()); ago = min([u - h for h in shots if u >= h] or [99.]); wet = 1.
    if i in (0, 8):
        x, y, z = P('muz'); gunshot(a, x, y, 960 / math.tan(math.radians(20.5)) / z, ago, 1 + i + (u > 1))
    elif i in (1, 4, 6):
        x, y, z = P('tg'); wet = .35; m = 960 / math.tan(math.radians(5.75)) / z
        if i == 4: k = .95 * (1 - ss((u - .15) / 3.6)) + .10; [smoke(a, CX + 460 * math.sin(q * 2.4 + u * .12), CY + 520 * math.cos(q * 1.9) - u * 14, 760, u + q, k * .85, (.60, .61, .63), q * 1.37) for q in range(6)]
        if i == 6 and ago < 9:
            v = ago - .42   # the shell lands
            if v > 0: glow(a, x, y, m * 2.2, (1, .5, .2), .9 * math.exp(-v * 2.2)); fireball(a, x, y - m * .5, m * (.9 + 1.5 * (1 - math.exp(-v * 4))), v, 5, math.exp(-v * .9) * 1.2); [smoke(a, x + 60 * q, y - m * (.8 + .9 * q * v), m * (1.2 + .8 * v), v, .7 * min(1, v * 2), (.16, .15, .15), 2 + q) for q in range(3)]; flame(a, x, y + m * .1, m * 1.1, m * 2.3, u, min(1, v * 2), 1.)
        a = sight(a)
        if i == 1 and ago < 9:   # the flash fills the glass, then only a burnt spot is left
            e = math.exp(-max(0, ago - .10) * 1.15); a = a * (1 - e) + e * np.array((1, .96, .86)); a = a * (1 - .8 * np.exp(-(RD / 300) ** 2) * min(1, ago * 1.2))[..., None] + (np.exp(-(RD / 300) ** 2) * .30 * min(1, ago))[..., None] * np.array((.45, .15, .55))
        if i == 4: a = a * (1 - .55 * np.exp(-(RD / 330) ** 2) * (1 - ss(u / 3.5)))[..., None] + (np.exp(-(RD / 330) ** 2) * .26 * (1 - ss(u / 3.5)))[..., None] * np.array((.45, .15, .55))
        if i == 6: h = shots[0]; k = ss((u - h + .16) / .14) * (1 - ss((u - h - .20) / .16)); a = a + (np.array((1, .35, .15)) * .5 * math.exp(-abs(u - h) * 9)) * (k > .2); a = lids(a, k)
    elif i == 3:
        x, y, z = P('muz'); m = 960 / math.tan(math.radians(25)) / z; gunshot(a, x, y, m, ago, 3.); hot = st['hot']
        for q in range(4):
            fx, fy, fz = P(f'f{q}'); k = ss(hot * 2.4 - q * .30)
            if k > 0: glow(a, fx, fy, m * 1.1, (1, .45, .12), .28 * k); flame(a, fx, fy + m * .35, m * .62 * (.5 + .5 * k), m * (1.55 - .12 * q) * k * (1 + .08 * math.sin(u * 9 + q)), u, k, q * 1.3, .1); smoke(a, fx + 30, fy - m * 1.9, m * 1.1, u, .35 * k, (.20, .19, .19), q * .9)
    elif i == 7:
        v = u - B.HIT; x, y, z = P('hit'); m = 960 / math.tan(math.radians(22)) / z
        if v > 0:
            for q in range(5): smoke(a, x + m * .55 * math.sin(q * 2.1) * (1 + v), y - m * (.5 + q * .55 * (1 - math.exp(-v * 2.5))), m * (.5 + .4 * (1 - math.exp(-v * 3))), v, .85 * min(1, v * 12) * math.exp(-v * .35), (.17, .15, .13), q * 1.1)
            if v < .8: glow(a, x, y - m * .4, m * 2.2, (1, .55, .2), .9 * math.exp(-v * 5)); fireball(a, x, y - m * .8, m * (.45 + 1.15 * (1 - math.exp(-v * 6))), v, 4, math.exp(-v * 2.2) * 1.3)
            im = Image.new('L', (W, HH), 0); d = ImageDraw.Draw(im)   # mud and stones
            for q in range(44):
                R_ = lambda k: (q * k) % 1; an = -math.pi * (.10 + .80 * R_(.618)); sp = m * (.5 + 5.6 * R_(.377)); vx, vy = math.cos(an) * sp, math.sin(an) * sp; pos = lambda v_: (x + vx * v_, y + vy * v_ + 4.9 * m * v_ * v_); r = m * (.006 + .022 * R_(.271) ** 2)
                if pos(v)[1] < y + m * .3: (x0, y0), (x1, y1) = pos(max(0, v - .03)), pos(v); d.line([(x0, y0), (x1, y1)], fill=235, width=max(2, int(r * 2)))
            q_ = np.asarray(im.filter(ImageFilter.GaussianBlur(1.6)), np.float32)[..., None] / 255; a = a * (1 - q_) + q_ * np.array((.06, .05, .045))
    a = finish(a, rain(t, .75), g=.42 * wet); a = np.clip(a, 0, 1) ** (.68 if i in (2, 5) else .80); im = to8(a)
    if i == 0: text(im, 'HE SHUTS HIS EYES', W / 2, 250, 92, WHITE, 'mm', pop(u, -.3) if u < .3 else 1); text(im, 'EVERY TIME HE FIRES', W / 2, 360, 82, AMBER, 'mm', pop(u, -.2) if u < .3 else 1)
    elif i == 1: text(im, 'BLINDED', W / 2, 250, 130, RED, 'mm', pop(u, w(1, 'blind')))
    elif i == 2: text(im, 'SHERMAN FIREFLY', W / 2, 230, 92, WHITE, 'mm', pop(u, w(2, 'sherman'))); text(im, 'CAN KNOCK OUT A TIGER', W / 2, 335, 68, LIME, 'mm', pop(u, w(2, 'knock')))
    elif i == 3: text(im, 'IT SET HEDGES ON FIRE', W / 2, 250, 78, AMBER, 'mm', pop(u, w(3, 'set')))
    elif i == 4:
        text(im, 'US ARMY TEST', W / 2, 160, 62, WHITE, 'mm', pop(u, .1)); c = min(3.4, max(0, u - .2) * 3.4 / max(.5, w(4, 'seconds') + .2)); text(im, f'{c:.1f} s', W / 2, 262, 130, RED if c < 3.4 else AMBER, 'mm')
        if c >= 3.4: text(im, 'TO SEE AGAIN', W / 2, 372, 70, WHITE, 'mm', pop(u, w(4, 'see')))
    elif i == 6: text(im, 'BLINK!', W / 2, 220, 150, AMBER, 'mm', pop(u, w(6, 'blink')))
    elif i == 7: text(im, 'NOW MOVE!', W / 2, 250, 130, WHITE, 'mm', pop(u, w(7, 'move')))
    elif i == 8: text(im, 'EYES SHUT.', W / 2, 250, 120, WHITE, 'mm', pop(u, w(8, 'eyes'))); text(im, 'FIRE!', W / 2, 385, 130, RED, 'mm', pop(u, w(8, 'shut')))
    S.caption(im, t); return im
S.run(frame)
