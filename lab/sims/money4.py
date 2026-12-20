"""Lab sample 3: stick-figure 4-lane race. "4 friends get $1,000. Who's richest in 30 years?"
Saver (jar), Spender (shopping), Gambler (slot machine), Investor (money tree, 8%/yr average).
python lab/sims/money4.py OUT.mp4 [stills t1,t2,...]"""
import sys, math, subprocess, os, wave
import numpy as np
import cairo
from scipy.ndimage import gaussian_filter

W, H, FPS = 1080, 1920, 30
T_INTRO, YR, T_YEARS = 2.2, 0.6, 30
T_END = T_INTRO + YR * T_YEARS             # 20.2
DUR = T_END + 3.6
LANE_Y0, LANE_H = 318, 306
COL = dict(saver=(0.3, 0.7, 1.0), spender=(1.0, 0.35, 0.65), gambler=(1.0, 0.82, 0.15), investor=(0.3, 1.0, 0.45))
ORDER = ['saver', 'spender', 'gambler', 'investor']
NAMES = dict(saver='SAVER', spender='SPENDER', gambler='GAMBLER', investor='INVESTOR')


def ease(x): x = min(1, max(0, x)); return x * x * (3 - 2 * x)


def year(t): return max(0.0, min(T_YEARS, (t - T_INTRO) / YR))


# ---------- money paths ----------
GAMBLE = [(0, 1000), (0.7, 1800), (1.5, 3100), (2.4, 5200), (3.4, 2100), (4.3, 400), (5.2, 0)]   # (year, value) step changes


def gambler_val(t):
    y = year(t); v = 1000
    for yy, vv in GAMBLE:
        if y >= yy: v = vv
    return v


def values(t):
    y = year(t)
    sp = 1000 * (1 - ease((t - T_INTRO) / 0.9))
    return dict(saver=1000, spender=max(0, sp), gambler=gambler_val(t), investor=1000 * 1.08 ** y)


# ---------- stick figure ----------
def limb(c, x, y, a1, l1, a2, l2):
    x1, y1 = x + l1 * math.sin(a1), y + l1 * math.cos(a1)
    x2, y2 = x1 + l2 * math.sin(a1 + a2), y1 + l2 * math.cos(a1 + a2)
    c.move_to(x, y); c.line_to(x1, y1); c.line_to(x2, y2); c.stroke()
    return x2, y2


def figure(c, x, ground, col, pose, s=1.0):
    """pose: dict lean, hipy (crouch offset), la1 la2 ra1 ra2 (arms), ll1 ll2 rl1 rl2 (legs), head_tilt. angles rad, 0 = straight down"""
    p = dict(lean=0, crouch=0, la1=0.25, la2=0.15, ra1=-0.25, ra2=-0.15, ll1=0.12, ll2=0, rl1=-0.12, rl2=0, head=0, lie=0)
    p.update(pose)
    c.save(); c.translate(x, ground)
    if p['lie']: c.rotate(p['lie'])
    c.scale(s, s)
    c.set_source_rgb(*col); c.set_line_width(9); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    hip = (0, -92 + p['crouch'])
    limb(c, *hip, p['ll1'], 48, p['ll2'], 46)
    limb(c, *hip, p['rl1'], 48, p['rl2'], 46)
    sh = (hip[0] + 70 * math.sin(p['lean']), hip[1] - 70 * math.cos(p['lean']))
    c.move_to(*hip); c.line_to(*sh); c.stroke()
    limb(c, *sh, p['la1'], 38, p['la2'], 36)
    hand = limb(c, *sh, p['ra1'], 38, p['ra2'], 36)
    hx, hy = sh[0] + 30 * math.sin(p['lean'] + p['head']), sh[1] - 30 * math.cos(p['lean'] + p['head'])
    c.arc(hx, hy, 22, 0, 2 * math.pi); c.stroke()
    c.restore()
    return hand


def walkcyc(ph, amp=0.45):
    s = math.sin(ph)
    return dict(ll1=amp * s, rl1=-amp * s, ll2=max(0, -s) * 0.6 * 0 + 0.3 * max(0, s), rl2=0.3 * max(0, -s), la1=-amp * s * 0.8, ra1=amp * s * 0.8, la2=-0.3, ra2=-0.3)


# ---------- props ----------
def text(c, s, x, y, size, col=(1, 1, 1), anchor='c', stroke=8, font='Archivo Black', alpha=1.0):
    c.select_font_face(font); c.set_font_size(size); te = c.text_extents(s)
    xx = x - te.width / 2 - te.x_bearing if anchor == 'c' else (x - te.x_bearing if anchor == 'l' else x - te.width - te.x_bearing)
    c.move_to(xx, y); c.text_path(s)
    if stroke: c.set_source_rgba(0, 0, 0, alpha); c.set_line_width(stroke); c.stroke_preserve()
    c.set_source_rgba(*col, alpha); c.fill()


def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x + w - r, y + r, r, -math.pi / 2, 0); c.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    c.arc(x + r, y + h - r, r, math.pi / 2, math.pi); c.arc(x + r, y + r, r, math.pi, 1.5 * math.pi); c.close_path()


def coin(c, x, y, r=14, a=1.0):
    c.set_source_rgba(1, 0.8, 0.15, a); c.arc(x, y, r, 0, 2 * math.pi); c.fill()
    c.set_source_rgba(0.75, 0.5, 0.05, a); c.set_line_width(3); c.arc(x, y, r * 0.65, 0, 2 * math.pi); c.stroke()


def money(v): return ('-' if v < 0 else '') + '$' + f'{abs(int(round(v))):,}'


# ---------- lanes ----------
def lane_saver(c, t, gy, col):
    y = year(t); ph = t * 2.2
    # jar
    jx = 330
    c.set_source_rgba(0.75, 0.9, 1.0, 0.18); rrect(c, jx - 55, gy - 150, 110, 150, 18); c.fill()
    c.set_source_rgba(0.75, 0.9, 1.0, 0.7); c.set_line_width(5); rrect(c, jx - 55, gy - 150, 110, 150, 18); c.stroke()
    c.set_source_rgba(0.3, 0.85, 0.4, 0.95);
    for k in range(6): rrect(c, jx - 38, gy - 18 - k * 14, 76, 11, 3); c.fill()
    # little dust on the jar as the years pass
    if y > 5:
        c.set_source_rgba(0.6, 0.6, 0.6, min(0.5, (y - 5) / 40))
        for k in range(12): c.arc(jx - 45 + (k * 37) % 90, gy - 145 + (k * 13) % 30, 3, 0, 2 * math.pi); c.fill()
    # stands guarding it, arms crossed-ish, slow nod
    pose = dict(la1=1.9, la2=-2.2, ra1=-1.9, ra2=2.2, head=0.08 * math.sin(ph))
    if t < T_INTRO + 0.6: pose = dict(ra1=-2.0 + 0.5 * math.sin(t * 6), ra2=-0.2)
    figure(c, 190, gy, col, pose)


ITEMS = [(T_INTRO + 0.05, 'SHOES', 290), (T_INTRO + 0.35, 'PHONE', 400), (T_INTRO + 0.65, 'BURGER', 510)]


def lane_spender(c, t, gy, col):
    shop = t < T_INTRO + 1.1
    if shop:
        ph = t * 9
        pose = dict(ra1=-2.6 + 0.4 * math.sin(ph), ra2=-0.3, la1=2.4 - 0.4 * math.sin(ph), la2=0.3, crouch=8 * abs(math.sin(ph)))
        figure(c, 170, gy - 14 * abs(math.sin(ph)), col, pose)
    else:
        # sits on the ground, head down
        a = ease((t - T_INTRO - 1.1) / 0.5)
        pose = dict(crouch=46 * a, ll1=-1.3 * a, ll2=2.2 * a, rl1=-1.1 * a, rl2=2.0 * a, lean=0.5 * a, head=0.5 * a, la1=-0.6 * a, la2=-1.2 * a, ra1=-0.4 * a, ra2=-1.3 * a)
        figure(c, 170, gy, col, pose)
        # rain cloud
        if a > 0.5:
            cx, cy = 175, gy - 215
            c.set_source_rgba(0.6, 0.62, 0.7, 0.9 * a)
            for dx, r in ((-38, 26), (-8, 36), (28, 28), (52, 20)): c.arc(cx + dx, cy, r, 0, 2 * math.pi); c.fill()
            c.set_source_rgba(0.5, 0.7, 1.0, 0.8 * a); c.set_line_width(4)
            for k in range(7):
                ry = (t * 260 + k * 47) % 110
                rx = cx - 60 + k * 20
                c.move_to(rx, cy + 20 + ry); c.line_to(rx - 4, cy + 34 + ry); c.stroke()
    # bought items pop above and then sit in a pile
    for t0, name, x in ITEMS:
        if t >= t0:
            a = ease((t - t0) / 0.25); yy = gy - 40
            c.save(); c.translate(x, yy); c.scale(a, a)
            c.set_source_rgba(*col, 0.25); rrect(c, -50, -32, 100, 60, 12); c.fill()
            c.set_source_rgb(*col); c.set_line_width(4); rrect(c, -50, -32, 100, 60, 12); c.stroke()
            c.restore()
            text(c, name, x, yy + 8, 22 * a + 0.1, stroke=0)


def lane_gambler(c, t, gy, col):
    y = year(t); mx = 340
    # slot machine
    c.set_source_rgba(0.85, 0.1, 0.2, 0.9); rrect(c, mx - 80, gy - 200, 160, 200, 16); c.fill()
    c.set_source_rgba(1, 0.85, 0.2, 1); c.set_line_width(5); rrect(c, mx - 80, gy - 200, 160, 200, 16); c.stroke()
    c.set_source_rgb(0.08, 0.08, 0.12); rrect(c, mx - 62, gy - 170, 124, 60, 8); c.fill()
    spin_on = y < 5.3
    pull_ph = ((t - T_INTRO) / (YR * 0.85)) if t > T_INTRO else -1
    syms = ['7', '$', '*', 'X', '7']
    for k in range(3):
        s = syms[int((t * 14 + k * 3) % 5)] if (spin_on and t > T_INTRO and (pull_ph % 1) < 0.6) else (syms[(int(max(0, pull_ph)) + k) % 5] if y < 5.3 else 'X')
        text(c, s, mx - 40 + k * 40, gy - 126, 36, col=(1, 1, 1) if s != 'X' else (1, 0.3, 0.3), stroke=0)
    # lever
    lever_a = 0.0
    if spin_on and t > T_INTRO:
        f = pull_ph % 1; lever_a = math.sin(min(1, f / 0.3) * math.pi) * 0.9
    lx, ly = mx + 80, gy - 150
    ex, ey = lx + 40 * math.cos(-0.9 + lever_a * 1.8 - 0.9 + 0.9), ly - 70 * math.cos(lever_a)
    c.set_source_rgb(0.8, 0.8, 0.85); c.set_line_width(7); c.move_to(lx, ly); c.line_to(lx + 30, ey); c.stroke()
    c.set_source_rgb(1, 0.2, 0.25); c.arc(lx + 30, ey, 13, 0, 2 * math.pi); c.fill()
    v = gambler_val(t)
    if y < 2.4:
        pose = dict(ra1=-2.6 + lever_a * 1.2, ra2=-0.4, la1=0.4, lean=-0.1)
        figure(c, 190, gy, col, pose)
    elif y < 3.4:      # peak: jumping, arms up
        j = abs(math.sin(t * 10))
        figure(c, 190, gy - 30 * j, col, dict(la1=2.8, la2=0.2, ra1=-2.8, ra2=-0.2, ll1=0.4 * j, rl1=-0.4 * j, ll2=0.5 * j, rl2=0.5 * j))
    elif y < 5.3:      # panicking, pulling fast
        figure(c, 190, gy, col, dict(ra1=-2.6 + lever_a * 1.2, ra2=-0.4, la1=2.6, la2=0.9 + 0.3 * math.sin(t * 20), lean=-0.25, head=0.3 * math.sin(t * 15)))
    else:              # collapsed, lying face down
        a = ease((y - 5.3) / 0.8)
        figure(c, 190 + 40 * a, gy - 6, col, dict(lie=-1.45 * a, la1=0.9 * a, ra1=-0.9 * a))
        if a > 0.9:
            c.save(); c.translate(430, gy - 205); c.rotate(-0.12)
            c.set_source_rgba(0.12, 0.02, 0.04, 0.92); rrect(c, -95, -38, 190, 70, 10); c.fill()
            c.set_source_rgba(1, 0.2, 0.25, 0.95); c.set_line_width(7); rrect(c, -95, -38, 190, 70, 10); c.stroke()
            text(c, 'BROKE', 0, 20, 52, col=(1, 0.25, 0.3), stroke=0)
            c.restore()


def lane_investor(c, t, gy, col):
    y = year(t)
    v = 1000 * 1.08 ** y
    # tree: trunk height + crown grow with log(value)
    g = math.log(v / 1000) / math.log(10.06)          # 0..1
    tx = 420; th = 30 + 110 * g
    c.set_source_rgb(0.45, 0.28, 0.12); c.set_line_width(10 + 12 * g); c.move_to(tx, gy); c.line_to(tx, gy - th); c.stroke()
    if t > T_INTRO:
        cr = 16 + 60 * g
        c.set_source_rgba(0.2, 0.75, 0.3, 0.95); c.arc(tx, gy - th - cr * 0.5, cr, 0, 2 * math.pi); c.fill()
        n = int(2 + 30 * g * g)
        rng = np.random.default_rng(7)
        for k in range(n):
            a = rng.uniform(0, 2 * math.pi); rr = rng.uniform(0, cr * 0.85)
            coin(c, tx + rr * math.cos(a), gy - th - cr * 0.5 + rr * math.sin(a), 9 + 5 * g)
    if t < T_INTRO + 0.7:          # kneels and plants
        a = ease((t - T_INTRO + 0.3) / 0.5)
        figure(c, 300, gy, col, dict(crouch=40 * a, ll1=-1.2 * a, ll2=2.1 * a, rl1=0.3 * a, lean=0.4 * a, ra1=-0.6 - 0.6 * a, ra2=-0.3, la1=0.3))
    elif y < T_YEARS:              # sleeps in a hammock-like lean, Zzz
        figure(c, 290, gy - 14, col, dict(lie=-1.35, la1=2.6, la2=-2.0, ra1=-2.6, ra2=2.0, ll1=0.2, rl1=-0.1))
        for k in range(3):
            f = ((t * 0.9) + k / 3) % 1
            text(c, 'z', 250 + 30 * f + k * 6, gy - 70 - 90 * f, 26 + 14 * f, col=(0.8, 1, 0.85), stroke=0, alpha=1 - f)
    else:                          # wakes up and celebrates
        j = abs(math.sin(t * 9))
        figure(c, 200, gy - 14 * j, col, dict(la1=2.8, la2=0.2, ra1=-2.8, ra2=-0.2, ll1=0.4 * j, rl1=-0.4 * j))


LANES = dict(saver=lane_saver, spender=lane_spender, gambler=lane_gambler, investor=lane_investor)


def frame(t):
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H); c = cairo.Context(surf)
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.04, 0.04, 0.08); g.add_color_stop_rgb(1, 0.02, 0.02, 0.04)
    c.set_source(g); c.paint()
    vals = values(t); lead = max(vals, key=vals.get)
    for i, k in enumerate(ORDER):
        y0 = LANE_Y0 + i * LANE_H; col = COL[k]
        appear = 1.0
        if appear <= 0: continue
        c.save(); c.translate(0, (1 - appear) * 60)
        c.set_source_rgba(*col, 0.07); rrect(c, 28, y0 + 10, W - 56, LANE_H - 24, 26); c.fill()
        c.set_source_rgba(*col, 0.85); c.set_line_width(4); rrect(c, 28, y0 + 10, W - 56, LANE_H - 24, 26); c.stroke()
        gy = y0 + LANE_H - 46
        c.set_source_rgba(*col, 0.35); c.set_line_width(3); c.move_to(60, gy); c.line_to(560, gy); c.stroke()
        c.save(); c.rectangle(30, y0 + 12, W - 60, LANE_H - 28); c.clip()
        LANES[k](c, t, gy, col)
        c.restore()
        # name + money
        text(c, NAMES[k], 740, y0 + 78, 38, col=col, stroke=6)
        v = vals[k]
        bump = 0
        if k == 'gambler':
            for yy, _ in GAMBLE[1:]:
                tt = T_INTRO + yy * YR
                if 0 <= t - tt < 0.25: bump = 1 - (t - tt) / 0.25
        text(c, money(v), 740, y0 + 170, 70 + 14 * bump, col=(1, 1, 1) if v > 0 else (1, 0.35, 0.35), stroke=9)
        if k == 'saver' and year(t) > 3:
            real = 1000 / 1.03 ** year(t)
            text(c, f'real value {money(real)}', 740, y0 + 222, 28, col=(1, 0.55, 0.5), stroke=5, font='Archivo Black')
        if k == 'investor' and t > T_INTRO:
            text(c, '8% a year, average', 740, y0 + 222, 26, col=(0.7, 1, 0.75), stroke=5)
        if t > T_INTRO and k == lead and vals[k] > 1000:
            # crown on the leader's lane
            cx, cy = 590, y0 + 62
            c.set_source_rgb(1, 0.82, 0.1)
            c.move_to(cx - 34, cy + 18); c.line_to(cx - 34, cy - 14); c.line_to(cx - 17, cy + 2); c.line_to(cx, cy - 22); c.line_to(cx + 17, cy + 2); c.line_to(cx + 34, cy - 14); c.line_to(cx + 34, cy + 18); c.close_path(); c.fill()
        c.restore()
    # glow
    arr = np.ndarray((H, W, 4), np.uint8, surf.get_data()).copy()
    small = arr[::2, ::2, :3].astype(np.float32)
    bl = gaussian_filter(small, (10, 10, 0)) * 0.9
    bl = np.repeat(np.repeat(bl, 2, 0), 2, 1)
    arr[..., :3] = np.clip(arr[..., :3] + bl, 0, 255).astype(np.uint8)
    s2 = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); c = cairo.Context(s2)
    # header
    if t < T_INTRO:
        a = 1.0
        text(c, '4 FRIENDS GET $1,000', W / 2, 140, 70, alpha=a, stroke=10)
        text(c, "WHO'S RICHEST IN 30 YEARS?", W / 2, 240, 52, col=(1, 0.85, 0.2), alpha=a, stroke=9)
    elif t < T_END + 0.4:
        yy = int(year(t))
        text(c, f'YEAR {yy}', W / 2, 170, 100, stroke=12)
        # progress bar
        c.set_source_rgba(1, 1, 1, 0.15); rrect(c, 140, 222, W - 280, 20, 10); c.fill()
        c.set_source_rgb(1, 0.85, 0.2); rrect(c, 140, 222, max(20, (W - 280) * year(t) / T_YEARS), 22, 11); c.fill()
    else:
        a = ease((t - T_END - 0.4) / 0.3)
        text(c, 'WHICH ONE ARE YOU?', W / 2, 200, 78, col=(1, 0.85, 0.2), alpha=a, stroke=11)
    if t > T_END:   # confetti over the investor lane
        rng = np.random.default_rng(3); y0 = LANE_Y0 + 3 * LANE_H
        for k in range(160):
            x = rng.uniform(40, W - 40); v0 = rng.uniform(300, 700); a0 = rng.uniform(0, 1)
            tt = t - T_END
            yy = y0 + 40 - v0 * tt + 500 * tt * tt + rng.uniform(-30, 30)
            if yy < y0 + LANE_H:
                hue = [(1, 0.85, 0.2), (0.3, 1, 0.45), (1, 1, 1), (0.3, 0.7, 1)][k % 4]
                c.set_source_rgba(*hue, 1); c.save(); c.translate(x, yy); c.rotate(tt * 8 + a0 * 6); c.rectangle(-7, -4, 14, 8); c.fill(); c.restore()
    return arr


# ---------- audio ----------
SR = 44100


def audio(out):
    n = int((DUR + 0.5) * SR); L = np.zeros(n)
    tt = np.arange(n) / SR

    def add(t0, y, amp=1.0):
        i = int(t0 * SR); seg = L[i:i + len(y)]; seg += amp * y[:len(seg)]

    def tone(f, d, dec=8, harm=0.3):
        x = np.arange(int(d * SR)) / SR
        return (np.sin(2 * np.pi * f * x) + harm * np.sin(4 * np.pi * f * x)) * np.exp(-x * dec) * np.minimum(1, x / 0.003)

    rng = np.random.default_rng(1)
    def noise(d, dec): x = np.arange(int(d * SR)) / SR; return rng.normal(0, 1, len(x)) * np.exp(-x * dec)
    # beat 112 bpm from intro; minor bass, switches to major when the investor takes the crown
    bpm = 112; beat = 60 / bpm
    swap_t = None
    for k in range(2000):
        t = T_INTRO + k / 30
        if t > T_END: break
        v = values(t)
        if year(t) > 3 and max(v, key=v.get) == 'investor': swap_t = t; break
    b = 0
    t = 0.0
    while t < DUR - 0.2:
        major = swap_t and t >= swap_t
        add(t, np.sin(2 * np.pi * 55 * np.arange(int(0.25 * SR)) / SR * (1 + 0 * t)) * np.exp(-np.arange(int(0.25 * SR)) / SR * 14), 0.55)   # kick
        add(t + beat / 2, noise(0.06, 60), 0.06)  # hat
        if b % 2 == 1: add(t, noise(0.18, 22), 0.12)  # snare-ish
        root = [110, 110, 98, 82.4][(b // 4) % 4] if not major else [110, 138.6, 164.8, 146.8][(b // 4) % 4]
        add(t, tone(root, beat * 0.9, 5, 0.6), 0.22)
        if t > T_END: pass
        t += beat; b += 1
    # sfx
    for t0, _, _ in ITEMS: add(t0, tone(1568, 0.25, 18), 0.18); add(t0, tone(2093, 0.3, 14), 0.18)   # cash register ding
    for yy, vv in GAMBLE[1:]:
        t0 = T_INTRO + yy * YR
        if vv > 1000 and vv >= 1800 and yy < 3:
            for k, f in enumerate((784, 988, 1175)): add(t0 + k * 0.06, tone(f, 0.3, 10), 0.18)
        elif vv > 4000:
            for k, f in enumerate((784, 988, 1175, 1568)): add(t0 + k * 0.07, tone(f, 0.4, 7), 0.22)
        else:
            for k, f in enumerate((392, 370, 349, 330)): add(t0 + k * 0.12, tone(f, 0.35, 6, 0.8), 0.2)    # sad slide
    if swap_t: add(swap_t, tone(1046, 0.6, 5) + tone(1318, 0.6, 5) + tone(1568, 0.6, 5), 0.16)
    for k, f in enumerate((523, 659, 784, 1046)): add(T_END + k * 0.09, tone(f, 0.8, 3), 0.22)
    add(T_END, noise(0.6, 6), 0.1)
    L *= np.minimum(1, (DUR + 0.5 - tt) / 0.6).clip(0)
    L = np.tanh(L * 1.2) * 0.8
    with wave.open(out, 'w') as wf:
        wf.setnchannels(1); wf.setsampwidth(2); wf.setframerate(SR); wf.writeframes((L * 32767).astype(np.int16).tobytes())
    return swap_t


def main():
    out = sys.argv[1]
    if len(sys.argv) > 2 and sys.argv[2] == 'stills':
        os.makedirs(out, exist_ok=True)
        for t in map(float, sys.argv[3].split(',')):
            arr = frame(t); s = cairo.ImageSurface.create_for_data(memoryview(arr), cairo.FORMAT_ARGB32, W, H); s.write_to_png(f'{out}/t_{t:05.2f}.png')
        return
    tmp = out + '.v.mp4'
    if os.environ.get('AUDIO_ONLY'): ff = None
    else: ff = subprocess.Popen(['ffmpeg', '-y', '-v', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                           '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', tmp], stdin=subprocess.PIPE)
    if ff:
        for i in range(int(DUR * FPS)):
            ff.stdin.write(frame(i / FPS).tobytes())
        ff.stdin.close(); ff.wait()
    sw = audio(out + '.wav')
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', tmp, '-i', out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out], check=True)
    print('done', out, DUR, 'swap', sw)


if __name__ == '__main__':
    main()
