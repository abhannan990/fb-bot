"""15 s test: richer 2D art drawn entirely in code (pycairo). No AI.
python3 art2.py OUTDIR [t1,t2,...]"""
import cairo, math, os, sys, json, numpy as np
W, H, FPS, DUR = 1920, 1080, 24, 15.0
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
ONLY = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
R = np.random.default_rng(7)
def ease(x): x = max(0., min(1., x)); return x*x*(3-2*x)
def lerp(a, b, k): return a + (b-a)*k
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()
def radial(c, x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col, a in stops: g.add_color_stop_rgba(o, *col, a)
    return g
def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col, a in stops: g.add_color_stop_rgba(o, *col, a)
    return g
def path(c, pts, close=True):
    """smooth closed curve through points (Catmull-Rom -> bezier)"""
    n = len(pts); c.move_to(*pts[0])
    rng = range(n) if close else range(n-1)
    for i in rng:
        p0 = pts[(i-1) % n] if close or i > 0 else pts[0]; p1 = pts[i]; p2 = pts[(i+1) % n]; p3 = pts[(i+2) % n] if close or i+2 < n else pts[-1]
        c.curve_to(p1[0] + (p2[0]-p0[0])/6, p1[1] + (p2[1]-p0[1])/6, p2[0] - (p3[0]-p1[0])/6, p2[1] - (p3[1]-p1[1])/6, p2[0], p2[1])
    if close: c.close_path()
INK = rgb('#140f14')

# ---------------- painted background (static layers rendered once) ----------------
MOON = (1380, 230)
def paint_sky(c):
    c.set_source(lin(0, 0, 0, H, [(0, rgb('#070b1f'), 1), (.55, rgb('#1b2447'), 1), (1, rgb('#3a3550'), 1)])); c.paint()
    c.set_source(radial(c, *MOON, 30, 700, [(0, rgb('#a9b9e8'), .55), (.3, rgb('#5b6aa6'), .25), (1, rgb('#1b2447'), 0)])); c.paint()
    for i in range(260):
        x, y = R.uniform(0, W), R.uniform(0, 600); r = R.uniform(.5, 1.9); a = R.uniform(.25, .9) * (1 - y/650)
        c.set_source_rgba(1, 1, .95, a); ell(c, x, y, r, r); c.fill()
    # moon disc with craters
    ell(c, *MOON, 62, 62); c.set_source(radial(c, MOON[0]-15, MOON[1]-15, 5, 70, [(0, rgb('#fbf8ea'), 1), (1, rgb('#c9cbd6'), 1)])); c.fill()
    for dx, dy, r in ((-18, 10, 12), (20, -14, 8), (8, 24, 6), (-26, -22, 5)):
        c.set_source_rgba(.6, .62, .72, .35); ell(c, MOON[0]+dx, MOON[1]+dy, r, r); c.fill()
def cloud(c, x, y, s, a, lit=0.0):
    for k in range(14):
        dx = R.uniform(-160, 160)*s; dy = R.uniform(-30, 30)*s; rx = R.uniform(60, 140)*s; ry = rx*R.uniform(.35, .55)
        c.set_source(radial(c, x+dx, y+dy, 0, rx, [(0, (lerp(.22, .55, lit), lerp(.24, .58, lit), lerp(.36, .75, lit)), a), (1, rgb('#1b2447'), 0)]))
        ell(c, x+dx, y+dy, rx, ry); c.fill()
def hills(c, base, amp, col, seed, haze):
    rr = np.random.default_rng(seed); pts = []
    for x in range(-100, W+200, 80): pts.append((x, base - amp*(.5 + .5*math.sin(x*0.004 + seed)) - rr.uniform(0, amp*.3)))
    c.move_to(-100, H+10)
    for p in pts: c.line_to(*p)
    c.line_to(W+200, H+10); c.close_path(); c.set_source_rgb(*col); c.fill()
    c.set_source(lin(0, base - amp, 0, base + 60, [(0, rgb('#6f7aa8'), haze), (1, rgb('#6f7aa8'), 0)]))
    c.move_to(-100, H+10)
    for p in pts: c.line_to(*p)
    c.line_to(W+200, H+10); c.close_path(); c.fill()
    # tree line
    for x in range(-60, W+100, 34):
        if rr.random() < .55:
            h = rr.uniform(30, 80); yb = base - amp*(.5 + .5*math.sin(x*0.004 + seed)) + 6
            c.set_source_rgb(*[v*.85 for v in col])
            for q in range(7): ell(c, x + rr.uniform(-h*.3, h*.3), yb - h*rr.uniform(.3, .9), h*rr.uniform(.18, .3), h*rr.uniform(.15, .25)); c.fill()
            c.rectangle(x-2, yb - h*.3, 4, h*.3); c.fill()
def farmhouse(c, x, y, s, win):
    c.save(); c.translate(x, y); c.scale(s, s)
    # stone walls, broken roof
    wall = rgb('#4b4656'); shade = rgb('#2b2733')
    c.move_to(-200, 0); c.line_to(-200, -190); c.line_to(0, -300); c.line_to(120, -238); c.line_to(150, -260); c.line_to(170, -200); c.line_to(200, -190); c.line_to(200, 0); c.close_path()
    c.set_source(lin(-200, 0, 200, 0, [(0, wall, 1), (1, shade, 1)])); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # roof timbers (broken)
    c.set_source_rgb(*rgb('#1f1a1f')); c.set_line_width(9)
    for k in range(6): c.move_to(-180 + k*30, -200 - k*16); c.line_to(-150 + k*30, -150 - k*16); c.stroke()
    c.move_to(-210, -186); c.line_to(0, -306); c.line_to(110, -246); c.set_line_width(14); c.stroke()
    # stones texture
    rr = np.random.default_rng(3)
    for i in range(120):
        sx, sy = rr.uniform(-190, 190), rr.uniform(-180, -8); w = rr.uniform(16, 34)
        c.set_source_rgba(0, 0, 0, .18); c.rectangle(sx, sy, w, w*.55); c.set_line_width(2); c.stroke()
    # moonlit edge
    c.move_to(-200, -190); c.line_to(0, -300); c.set_source_rgba(.75, .82, 1, .55); c.set_line_width(5); c.stroke()
    # warm window
    for wx in (-120, 60):
        c.rectangle(wx, -150, 58, 70); c.set_source_rgb(*(rgb('#ffbf5e') if win else rgb('#191520'))); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        c.move_to(wx+29, -150); c.line_to(wx+29, -80); c.move_to(wx, -115); c.line_to(wx+58, -115); c.set_line_width(4); c.stroke()
    c.restore()
    if win:
        for wx in (-120, 60):
            c.set_source(radial(c, x + (wx+29)*s, y - 115*s, 5, 220*s, [(0, rgb('#ffb04a'), .45), (1, rgb('#ff8a2a'), 0)])); c.paint()
def fence(c, y0):
    for i, x in enumerate(range(-40, W+80, 150)):
        tilt = math.sin(i*1.7)*0.12; c.save(); c.translate(x, y0 + (i % 3)*6); c.rotate(tilt)
        c.rectangle(-9, -120, 18, 130); c.set_source(lin(-9, 0, 9, 0, [(0, rgb('#3a2c22'), 1), (1, rgb('#1d1612'), 1)])); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke(); c.restore()
    c.set_source_rgba(.6, .62, .7, .5); c.set_line_width(2)
    for k in range(3):
        c.move_to(-40, y0 - 90 + k*30)
        for x in range(-40, W+80, 50): c.line_to(x, y0 - 90 + k*30 + 6*math.sin(x*.05 + k))
        c.stroke()
def grass_layer(c, y0, y1, n, col_lo, col_hi, hmin, hmax, seed, sway=0.0, t=0.0):
    rr = np.random.default_rng(seed)
    for i in range(n):
        x = rr.uniform(-40, W+40); y = rr.uniform(y0, y1); h = rr.uniform(hmin, hmax); bend = rr.uniform(-.35, .35) + sway*math.sin(t*1.7 + x*.01)
        k = (y - y0)/(y1 - y0 + 1e-6); col = tuple(lerp(a, b, rr.uniform(0, 1)) for a, b in zip(col_lo, col_hi))
        c.move_to(x - 3, y); c.curve_to(x, y - h*.5, x + bend*h*.4, y - h*.8, x + bend*h, y - h); c.curve_to(x + bend*h*.4 + 2, y - h*.8, x + 3, y - h*.5, x + 3, y)
        c.set_source_rgba(*col, .95); c.fill()
def build_bg():
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W*1.4), int(H*1.4)); c = cairo.Context(s); c.translate(W*.2, H*.2)
    c.save(); c.translate(-W*.2, -H*.2); c.scale(1.4, 1.4); paint_sky(c); c.restore()
    for (x, y, sc, a, lit) in ((500, 180, 1.3, .55, .3), (1100, 120, 1.0, .5, .6), (1700, 300, 1.2, .5, .4), (200, 380, 1.1, .45, .2)): cloud(c, x, y, sc, a, lit)
    hills(c, 640, 90, rgb('#1d2140'), 1, .45); hills(c, 720, 60, rgb('#171a30'), 4, .3)
    farmhouse(c, 1320, 760, 1.0, True)
    hills(c, 800, 30, rgb('#12141f'), 9, .15)
    fence(c, 860)
    grass_layer(c, 790, 900, 2200, rgb('#1c2a24'), rgb('#37503f'), 20, 60, 11)
    c.set_source(lin(0, 760, 0, 900, [(0, rgb('#8a95c4'), 0), (.5, rgb('#8a95c4'), .22), (1, rgb('#8a95c4'), 0)])); c.rectangle(-W, 760, 3*W, 140); c.fill()
    return s
def build_field():   # POV: dark field with the farmhouse far away
    s = cairo.ImageSurface(cairo.FORMAT_ARGB32, int(W*1.4), int(H*1.4)); c = cairo.Context(s); c.translate(W*.2, H*.2)
    c.save(); c.translate(-W*.2, -H*.2); c.scale(1.4, 1.4); paint_sky(c); c.restore()
    cloud(c, 700, 200, 1.4, .5, .4); cloud(c, 1500, 160, 1.1, .45, .5)
    hills(c, 560, 50, rgb('#1d2140'), 2, .5); hills(c, 600, 30, rgb('#151830'), 5, .35)
    farmhouse(c, 420, 640, .35, False)
    grass_layer(c, 600, 1100, 5200, rgb('#121a17'), rgb('#2c4134'), 30, 140, 12)
    return s

# ---------------- character (drawn by code, shaded) ----------------
SKIN = rgb('#e2b08f'); SKIN_SH = rgb('#9c6a58'); SKIN_HI = rgb('#f6d3b6')
OLV = rgb('#55603a'); OLV_SH = rgb('#2f361f'); HELM = rgb('#4c5634')
def face(c, cx, cy, s, eye_x=0., eye_y=0., blink=0., wide=0., mouth=0., brow=0., breath=0., sweat=0.):
    c.save(); c.translate(cx, cy); c.scale(s, s)
    # neck + collar
    path(c, [(-52, 120), (-48, 210), (48, 210), (52, 120)]); c.set_source(lin(-50, 0, 50, 0, [(0, SKIN_SH, 1), (.6, SKIN, 1), (1, SKIN, 1)])); c.fill()
    path(c, [(-210, 280), (-150, 175), (-60, 150), (0, 205), (60, 150), (150, 175), (210, 280), (230, 420), (-230, 420)])
    c.set_source(lin(-230, 0, 230, 0, [(0, OLV_SH, 1), (.5, OLV, 1), (1, OLV_SH, 1)])); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    for sx in (-1, 1):   # collar points + folds
        path(c, [(sx*58, 150), (sx*130, 180), (sx*70, 250), (0, 210)]); c.set_source_rgb(*[v*.85 for v in OLV]); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        c.move_to(sx*150, 260); c.curve_to(sx*160, 320, sx*140, 360, sx*170, 410); c.set_source_rgba(0, 0, 0, .3); c.set_line_width(5); c.stroke()
    # head shape: jaw + cheekbones
    head = [(-95, -40), (-92, 30), (-80, 90), (-50, 135), (0, 152), (50, 135), (80, 90), (92, 30), (95, -40), (70, -110), (0, -130), (-70, -110)]
    path(c, head); c.set_source(lin(-100, 0, 100, 0, [(0, SKIN_SH, 1), (.32, SKIN, 1), (.8, SKIN, 1), (1, SKIN_HI, 1)])); c.fill_preserve()
    c.save(); c.clip_preserve()
    # cool moon rim light right, warm fill left-bottom, shadow under helmet
    c.set_source(radial(c, 140, -20, 10, 120, [(0, rgb('#c7d6ff'), .6), (1, rgb('#c7d6ff'), 0)])); c.paint()
    c.set_source(radial(c, -110, 120, 10, 160, [(0, rgb('#ff9a4a'), .35), (1, rgb('#ff9a4a'), 0)])); c.paint()
    c.set_source(lin(0, -130, 0, -20, [(0, (0, 0, 0), .55), (1, (0, 0, 0), 0)])); c.paint()
    # cheek shadow + jaw stubble
    c.set_source_rgba(*SKIN_SH, .35); path(c, [(-88, 20), (-60, 40), (-55, 95), (-80, 85)]); c.fill()
    c.set_source_rgba(.25, .2, .2, .16); path(c, [(-85, 60), (-40, 120), (0, 140), (40, 120), (85, 60), (60, 140), (0, 160), (-60, 140)]); c.fill()
    c.restore()
    c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    # hair at temples
    for sx in (-1, 1):
        path(c, [(sx*95, -40), (sx*98, -70), (sx*80, -60), (sx*88, -20)]); c.set_source_rgb(.2, .14, .1); c.fill()
    c.set_source_rgba(0, 0, 0, .35); path(c, [(-95, -52), (95, -52), (90, -30), (-90, -30)]); c.fill()
    # ears
    for sx in (-1, 1):
        path(c, [(sx*92, -10), (sx*112, -18), (sx*118, 20), (sx*104, 50), (sx*90, 44)]); c.set_source_rgb(*(SKIN_SH if sx < 0 else SKIN)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
    # eyes (almond, iris gradient, catch light, lids)
    for sx in (-1, 1):
        ex, ey = sx*40, -12
        eye = [(ex-28, ey+2), (ex-12, ey-14 - wide*6), (ex+14, ey-14 - wide*6), (ex+28, ey+1), (ex+10, ey+11 + wide*3), (ex-12, ey+11 + wide*3)]
        c.save(); path(c, eye); c.set_source_rgb(.95, .93, .9); c.fill_preserve(); c.clip()
        ix, iy = ex + eye_x*12, ey + eye_y*5
        ell(c, ix, iy, 12, 12); c.set_source(radial(c, ix, iy, 2, 12, [(0, rgb('#6a8db0'), 1), (.7, rgb('#2d4a66'), 1), (1, rgb('#101a26'), 1)])); c.fill()
        ell(c, ix, iy, 5.5 + wide*1.5, 5.5 + wide*1.5); c.set_source_rgb(.03, .03, .05); c.fill()
        ell(c, ix+4, iy-4, 2.8, 2.8); c.set_source_rgb(1, 1, 1); c.fill()
        c.set_source(lin(0, ey-16, 0, ey+2, [(0, (0, 0, 0), .4), (1, (0, 0, 0), 0)])); c.paint()
        if blink > 0: c.rectangle(ex-40, ey-30, 80, 44*blink); c.set_source_rgb(*SKIN); c.fill()
        c.restore()
        path(c, eye); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
        c.move_to(ex-30, ey-2); c.curve_to(ex-14, ey-20 - wide*6, ex+14, ey-20 - wide*6, ex+30, ey-1); c.set_line_width(5.5); c.stroke()   # upper lid line
        # eyebrows (thick, shaped)
        by = ey - 38 - wide*8 - brow*6; inner = sx*14; outer = sx*48
        path(c, [(inner, by + 6 - brow*8), (outer*0.7, by - 6), (outer, by + 2), (outer*0.7, by + 4), (inner, by + 14 - brow*8)])
        c.set_source_rgb(.18, .12, .1); c.fill()
    # nose (shaded)
    c.move_to(4, -8); c.curve_to(10, 30, 22, 48, 14, 60); c.curve_to(6, 66, -10, 66, -16, 58); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
    c.set_source_rgba(*SKIN_SH, .5); path(c, [(-4, 0), (-18, 50), (-16, 58), (2, 40)]); c.fill()
    # mouth
    my = 92
    if mouth > .06:
        path(c, [(-26, my), (-10, my - 5), (10, my - 5), (26, my), (10, my + 8 + 22*mouth), (-10, my + 8 + 22*mouth)]); c.set_source_rgb(*rgb('#4a1d22')); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3.5); c.stroke()
        c.rectangle(-14, my - 3, 28, 6); c.set_source_rgb(.92, .9, .85); c.fill()
    else:
        c.move_to(-28, my); c.curve_to(-10, my + 4 - wide*6, 10, my + 4 - wide*6, 28, my + 1); c.set_source_rgb(*INK); c.set_line_width(4.5); c.stroke()
    c.move_to(-14, my + 16); c.curve_to(-4, my + 20, 6, my + 20, 14, my + 16); c.set_source_rgba(*SKIN_SH, .7); c.set_line_width(3); c.stroke()
    if sweat > 0:
        ell(c, 70, -34 + sweat*50, 6, 9); c.set_source_rgba(.85, .92, 1, .85); c.fill_preserve(); c.set_source_rgba(0, 0, 0, .5); c.set_line_width(2); c.stroke()
    # M1 helmet with net + strap
    hel = [(-128, -52), (-122, -120), (-80, -178), (0, -196), (80, -178), (122, -120), (128, -52), (108, -44), (0, -56), (-108, -44)]
    path(c, hel); c.set_source(lin(-150, -200, 150, -40, [(0, rgb('#5d6a40'), 1), (.55, HELM, 1), (1, rgb('#262c18'), 1)])); c.fill_preserve()
    c.save(); c.clip_preserve()
    c.set_source(radial(c, 80, -170, 5, 140, [(0, rgb('#c9d6ff'), .45), (1, rgb('#c9d6ff'), 0)])); c.paint()
    c.set_source_rgba(.1, .12, .06, .28); c.set_line_width(2)
    for k in range(-9, 10): c.move_to(k*16, -200); c.line_to(k*19 + 8 + 4*math.sin(k), -40); c.stroke()
    for k in range(7): c.move_to(-140, -62 - k*20); c.curve_to(-60, -84 - k*20, 60, -84 - k*20, 140, -62 - k*20); c.stroke()
    c.set_source(lin(0, -70, 0, -44, [(0, (0, 0, 0), 0), (1, (0, 0, 0), .45)])); c.paint()
    c.restore(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    for sx in (-1, 1):   # strap hanging open
        c.move_to(sx*104, -46); c.curve_to(sx*104, 0, sx*100, 50, sx*90, 84); c.set_source_rgb(*rgb('#6b5a3a')); c.set_line_width(10); c.stroke()
    # breath fog
    if breath > 0:
        for k in range(5):
            c.set_source_rgba(.85, .88, .95, .09*breath*(1 - k/5)); ell(c, 30 + k*26, 120 - k*6, 26 + k*12, 16 + k*7); c.fill()
    c.restore()
def soldier_small(c, x, y, s, t):   # sitting against the wall, wide shot silhouette with rim light
    c.save(); c.translate(x, y); c.scale(s, s)
    path(c, [(-60, 0), (-70, -110), (-40, -190), (40, -190), (60, -110), (110, -40), (150, 0)]); c.set_source_rgb(*rgb('#1b1e14')); c.fill()
    ell(c, 0, -230, 46, 50); c.set_source_rgb(*rgb('#2a2320')); c.fill()
    path(c, [(-66, -232), (-56, -282), (0, -300), (56, -282), (66, -232), (0, -240)]); c.set_source_rgb(*rgb('#20261a')); c.fill()
    c.move_to(-66, -232); c.curve_to(-56, -282, 56, -282, 66, -232); c.set_source_rgba(.75, .82, 1, .7); c.set_line_width(4); c.stroke()
    c.move_to(60, -110); c.line_to(150, -260); c.set_source_rgb(*INK); c.set_line_width(10); c.stroke()   # rifle
    c.restore()

def stonewall(c, x, y):
    rr = np.random.default_rng(8)
    for row in range(5):
        for k in range(9):
            sx = x - 260 + k*70 + (row % 2)*35 + rr.uniform(-6, 6); sy = y - row*44 + rr.uniform(-4, 4); w = rr.uniform(60, 78)
            path(c, [(sx, sy), (sx + w*.5, sy - 4), (sx + w, sy), (sx + w - 2, sy - 40), (sx + 4, sy - 42)])
            sh = rr.uniform(.22, .36); c.set_source_rgb(sh*.9, sh*.88, sh*1.05); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
            c.move_to(sx + 4, sy - 42); c.line_to(sx + w - 2, sy - 40); c.set_source_rgba(.75, .82, 1, .35); c.set_line_width(3); c.stroke()
def grain(c, t):
    rr = np.random.default_rng(int(t*24))
    for _ in range(900):
        x, y = rr.uniform(0, W), rr.uniform(0, H); a = rr.uniform(.02, .07); c.set_source_rgba(1, 1, 1, a) if rr.random() < .5 else c.set_source_rgba(0, 0, 0, a*1.5)
        c.rectangle(x, y, 2, 2); c.fill()
def fog(c, t, y, alpha, speed, seed):
    rr = np.random.default_rng(seed)
    for i in range(10):
        x = (rr.uniform(0, W*1.6) + t*speed) % (W*1.6) - W*.3; rx = rr.uniform(200, 420)
        c.set_source(radial(c, x, y + rr.uniform(-40, 40), 0, rx, [(0, rgb('#aab4dd'), alpha), (1, rgb('#aab4dd'), 0)])); ell(c, x, y, rx, rx*.25); c.fill()

BG = build_bg(); FIELD = build_field()
LINES = json.load(open('/tmp/ac/n_lines.json')) if os.path.exists('/tmp/ac/n_lines.json') else []
def caption(c, txt):
    c.select_font_face('Anton'); c.set_font_size(50); e = c.text_extents(txt); x = (W - e.width)/2; y = H - 140
    c.move_to(x, y); c.text_path(txt); c.set_source_rgb(0, 0, 0); c.set_line_width(9); c.stroke_preserve(); c.set_source_rgb(.97, .95, .9); c.fill()
def blinkv(t): p = t % 3.1; return 1 - abs(p - .06)/.06 if p < .12 else 0
CLICK = 6.7
def frame(t):
    s = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(s)
    if t < 4.0:      # A: establishing, slow push in
        k = ease(t/4.0); z = lerp(1.0, 1.12, k); c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2 - W*.2 + lerp(0, 60, k), -H/2 - H*.2 + lerp(0, 30, k))
        c.set_source_surface(BG, 0, 0); c.paint(); c.restore()
        fog(c, t, 860, .16, 25, 1)
        c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2 + lerp(0, 60, k), -H/2 + lerp(0, 30, k))
        stonewall(c, 180, 990)
        soldier_small(c, 470, 960, 1.5, t)
        c.set_source(radial(c, 620, 820, 5, 200, [(0, rgb('#ffb04a'), .35), (1, rgb('#ffb04a'), 0)])); c.paint()   # cigarette/lantern glow
        c.restore()
        grass_layer(c, 1000, 1090, 500, rgb('#0b100e'), rgb('#1b2620'), 80, 200, 21, sway=.12, t=t)
    elif t < 8.0:    # B: medium close-up, breath fog, eyes snap at the click
        lt = t - 4.0; k = ease(lt/4); z = lerp(1.0, 1.06, k)
        c.save(); c.translate(W/2, H/2); c.scale(1.6, 1.6); c.translate(-W*.6 - 260, -H*.55 - 120); c.set_source_surface(BG, 0, 0); c.paint(); c.restore()
        c.set_source_rgba(0, 0, 0, .35); c.paint()
        snap = ease((t - CLICK)/0.18)
        face(c, 900 + 0*k, 560 + 6*math.sin(t*1.6), 1.55*z, eye_x=lerp(.1, 1.0, snap), eye_y=lerp(.3, -.1, snap), blink=blinkv(t) if t < CLICK else 0, wide=snap, brow=-.3*snap,
             breath=max(0, math.sin((t % 3.0)/3.0*math.pi*2)) * (1 - snap*.6))
        fog(c, t, 980, .14, 20, 3)
    elif t < 11.0:   # C: POV into the dark field, a shape rises
        lt = t - 8.0; k = ease(lt/3); z = lerp(1.0, 1.15, k)
        c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2 - W*.2, -H/2 - H*.2); c.set_source_surface(FIELD, 0, 0); c.paint(); c.restore()
        # a dark figure slowly rising from the grass, barely lit
        r = ease((lt - 0.8)/1.8); fx, fy = 1180, 760; c.save(); c.translate(fx, fy); c.scale(1.8, 1.8); c.translate(-fx, -fy)
        c.save(); c.translate(W/2, H/2); c.scale(z, z); c.translate(-W/2, -H/2)
        path(c, [(fx-34, fy + 40 - 120*r), (fx-38, fy - 60 - 120*r + 60), (fx, fy - 140*r - 30), (fx+38, fy - 60 - 120*r + 60), (fx+34, fy + 40 - 120*r)]); c.set_source_rgba(.02, .02, .03, .9*min(1, r*1.5)); c.fill()
        ell(c, fx, fy - 150*r - 52, 26, 22); c.fill()
        path(c, [(fx-44, fy-150*r-40), (fx-34, fy-150*r-70), (fx, fy-150*r-82), (fx+34, fy-150*r-70), (fx+44, fy-150*r-40), (fx, fy-150*r-50)]); c.fill()
        c.move_to(fx - 40, fy - 150*r - 52); c.curve_to(fx - 30, fy - 150*r - 90, fx + 30, fy - 150*r - 90, fx + 40, fy - 150*r - 52); c.set_source_rgba(.7, .78, 1, .6*r); c.set_line_width(3); c.stroke()
        c.restore(); c.restore()
        fog(c, t, 720, .22, 30, 4); fog(c, t, 860, .16, -22, 5)
        grass_layer(c, 960, 1090, 420, rgb('#080c0a'), rgb('#18221c'), 120, 260, 22, sway=.18, t=t)
    else:            # D: extreme close-up on the eyes, sweat, then black
        lt = t - 11.0; k = ease(lt/3); z = lerp(2.9, 3.4, k)
        c.set_source_rgb(*rgb('#0d0f1c')); c.paint()
        face(c, 960, 560 + 12*z, z, eye_x=.9, eye_y=-.05, blink=0, wide=1, brow=-.6, sweat=min(1, lt/2.4))
        c.set_source(radial(c, W/2, H/2, H*.3, H*.9, [(0, (0, 0, 0), 0), (1, (0, 0, 0), .7)])); c.paint()
        if t > 14.2: c.set_source_rgba(0, 0, 0, min(1, (t - 14.2)/0.25)); c.paint()
    # letterbox + grade + grain
    c.set_source(radial(c, W/2, H/2, H*.45, H*1.05, [(0, (0, 0, 0), 0), (1, (0, 0, 0), .5)])); c.paint()
    grain(c, t)
    bar = int(H*.1); c.set_source_rgb(0, 0, 0); c.rectangle(0, 0, W, bar); c.rectangle(0, H - bar, W, bar); c.fill()
    cur = [txt for (st, en, txt) in LINES if st <= t < en]
    if cur: caption(c, cur[-1])
    return s
ts = ONLY if ONLY else [i/FPS for i in range(int(DUR*FPS))]
for i, t in enumerate(ts): frame(t).write_to_png(f'{OUT}/{(int(round(t*100)) if ONLY else i):05d}.png')
