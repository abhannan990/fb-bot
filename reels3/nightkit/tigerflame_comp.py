"""Short 3, the Tiger that shot flames: exhaust flames, snowfall, text.  python3 tigerflame_comp.py FRAMES_DIR OUT [f1,f2..]"""
from ckit import *
import tigerflame as B
S = Story('tigerflame'); w = S.w
def side_flame(a, x, y, m, sx, t, g, seed):
    """flame pressed out sideways under the plate"""
    p = patch(a, x - 1.1 * m, y - .5 * m, x + 1.1 * m, y + .25 * m, 2)
    if not p: return
    X, Y, add, _ = p; u = (X - x) / m * sx; v = (y - Y) / m - .16 * np.clip(u, 0, 2) ** 1.6; n = nz(u * .55 - t * 1.6 + seed, v * .8 + seed); add(heat(np.clip((1.05 - np.abs(v) / (.05 + .10 * np.clip(u, 0, 1)) * .8 - u * 2.0) * (u > -.05) * (.35 + 1.3 * n), 0, 1.2) * g))
def frame(f):
    np.random.seed(f); t, i, u = S.where(f); a = crisp(load(f'{S.D}/f_{f:04d}.jpg'), (.06, .06, .05, .17, .07, .06, .06, .06, .15)[i]); st = S.INFO[f'{f:04d}']; fl, sd = st['fl'], st['side']; q = []
    for n, k in enumerate('ab'):
        X, Y, Z = st['pts'][k]; X2, Y2, _ = st['pts'][k + '1']; q.append((X * W, (1 - Y) * HH, abs(Y2 - Y) * HH, n))
    if fl > .2 and i != 1:
        for x, y, m, n in q:
            puff = .72 + .28 * math.sin(t * 8.3 + n * 2.1) * math.sin(t * 3.1 + n) + (.22 if (t * 1.7 + n * .45) % 1 < .22 else 0); far = i == 3
            if far: m *= 1.35
            glow(a, x, y - m * .3, m * (.85 if not far else 1.0), (1, .48, .14), (.42 if i in (0, 3, 4) else .24) * fl * puff)
            if sd < .5: flame(a, x, y + m * .04, m * (.30 if i == 0 else .235), m * (1.45 if i == 0 else 1.05) * puff, t * 1.25, min(1, fl * 1.05) * (1 - sd), n * 2.3 + i, .22 if i in (0, 2, 3) else .10)
            if sd > .05:
                for sx in (-1, 1): side_flame(a, x + sx * m * .10, y - m * .02, m, sx, t, sd * fl, n * 1.7 + sx)
    for x, y, m, n in q if fl <= .3 else []:   # warm breath from the exhaust
        if i != 1: [smoke(a, x + m * .1 * k, y - m * (.25 + .35 * k), m * (.28 + .16 * k), t, .20, (.55, .60, .68), n + k * .7 + t * .06) for k in range(3)]
    a = finish(a, snow(t, 1.), (.92, .96, 1.), .75); a = np.clip(a, 0, 1) ** .80; im = to8(a)
    if i == 0: text(im, 'THIS TIGER TANK', W / 2, 240, 98, WHITE, 'mm', pop(u, -.3) if u < .3 else 1); text(im, 'IS NOT ON FIRE', W / 2, 352, 106, AMBER, 'mm', pop(u, -.2) if u < .3 else 1)
    elif i == 1: text(im, 'WINTER 1942', W / 2, 250, 116, WHITE, 'mm', pop(u, .1)); text(im, 'NEAR LENINGRAD', W / 2, 362, 76, AMBER, 'mm', pop(u, w(1, 'leningrad') - .1))
    elif i == 2: text(im, 'EXHAUST FLAMES', W / 2, 250, 94, AMBER, 'mm', pop(u, w(2, 'flames')))
    elif i == 3:
        text(im, 'FLAMES = TIGER', W / 2, 250, 108, RED, 'mm', pop(u, w(3, 'tiger'))); k = pop(u, w(3, 'flames'))
        if k: x = (q[0][0] + q[1][0]) / 2; y = q[0][1] - 20; r = 175 * k; ImageDraw.Draw(im).ellipse((x - r, y - r, x + r, y + r), outline=RED, width=11)
    elif i == 4: text(im, '57 TONS', W / 2, 240, 150, WHITE, 'mm', pop(u, .05)); text(im, "CAN'T HIDE", W / 2, 375, 100, RED, 'mm', pop(u, w(4, "can't")))
    elif i == 5: text(im, 'LONG PIPES', W / 2, 200, 120, WHITE, 'mm', pop(u, w(5, 'long')))
    elif i == 6: text(im, 'JANUARY 1943', W / 2, 230, 92, WHITE, 'mm', pop(u, w(6, 'january'))); text(im, 'STEEL COVERS', W / 2, 340, 108, LIME, 'mm', pop(u, w(6, 'steel')))
    elif i == 7: text(im, 'FLAMES GO SIDEWAYS', W / 2, 240, 78, AMBER, 'mm', pop(u, w(7, 'pushes')))
    elif i == 8: text(im, 'HIDDEN AGAIN', W / 2, 250, 120, LIME, 'mm', pop(u, w(8, 'hide')))
    S.caption(im, t); return im
if __name__ == '__main__': S.run(frame)
