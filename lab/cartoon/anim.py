import cairo, math, json, os, sys, numpy as np, soundfile as sf
W, H, FPS, DUR = 1920, 1080, 24, 20.0
OUT = sys.argv[1] if len(sys.argv) > 1 else '/tmp/ac/fr'; os.makedirs(OUT, exist_ok=True)
ONLY = [float(x) for x in sys.argv[2].split(',')] if len(sys.argv) > 2 else None
LINES = json.load(open('/tmp/ac/lines.json'))
LT = [1.0, 2.7, 5.1, 10.7, 13.4, 16.6]   # line start times
def env_of(i):
    a, sr = sf.read(f'/tmp/ac/v{i}.wav'); a = np.abs(a); n = int(sr / FPS)
    return np.array([a[k*n:(k+1)*n].mean() if k*n < len(a) else 0 for k in range(int(len(a)/n)+1)])
ENV = [env_of(i) for i in range(len(LINES))]
def mouth(who, t):
    for i, (w, txt, d) in enumerate(LINES):
        if w == who and LT[i] <= t < LT[i] + d:
            k = int((t - LT[i]) * FPS); e = ENV[i]; m = e[min(k, len(e)-1)] / (e.max() + 1e-6)
            return min(1, m * 1.6)
    return 0
def ease(x): x = max(0, min(1, x)); return x*x*(3-2*x)
def rng01(t, a, b): return ease((t-a)/(b-a))
def lerp(a, b, k): return a + (b-a)*k
INK = (0.09, 0.08, 0.10)
def outline(c, w=5): c.set_source_rgb(*INK); c.set_line_width(w); c.stroke_preserve()
def fillc(c, col): c.set_source_rgb(*col); c.fill_preserve()
def blob(c, col, w=5): fillc(c, col); outline(c, w); c.new_path()
def rrect(c, x, y, w, h, r):
    c.new_sub_path(); c.arc(x+w-r, y+r, r, -math.pi/2, 0); c.arc(x+w-r, y+h-r, r, 0, math.pi/2); c.arc(x+r, y+h-r, r, math.pi/2, math.pi); c.arc(x+r, y+r, r, math.pi, 1.5*math.pi); c.close_path()
def ell(c, x, y, rx, ry):
    c.save(); c.translate(x, y); c.scale(rx, ry); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()

OLIVE = (0.36, 0.40, 0.24); OLIVE_D = (0.27, 0.30, 0.17); HELM = (0.30, 0.34, 0.20)
SKIN = {'SGT': (0.78, 0.56, 0.42), 'PVT': (0.96, 0.78, 0.64)}
def helmet(c, x, y, s, coin=False, net=True, t=0):
    c.save(); c.translate(x, y); c.scale(s, s)
    c.move_to(-118, 10); c.curve_to(-118, -120, 118, -120, 118, 10); c.line_to(132, 22); c.curve_to(60, 34, -60, 34, -132, 22); c.close_path(); blob(c, HELM, 6)
    if net:
        c.set_source_rgba(0.15, 0.17, 0.09, 0.8); c.set_line_width(3)
        for k in range(-5, 6):
            c.move_to(k*22, -86 + abs(k)*3); c.line_to(k*26 + 10, 18); c.stroke()
        for r in (-60, -30, 0): c.move_to(-112, r+12); c.curve_to(-60, r-18, 60, r-18, 112, r+12); c.stroke()
    if coin:   # the kid's coin caught in the helmet net
        c.save(); c.translate(38, -52); c.rotate(0.3); ell(c, 0, 0, 20, 20); blob(c, (0.95, 0.74, 0.22), 4)
        ell(c, 0, 0, 12, 12); c.set_source_rgb(0.80, 0.58, 0.12); c.set_line_width(3); c.stroke(); c.restore()
    c.restore()
def soldier(c, who, x, y, s=1.0, duck=0.0, lean=0.0, armR=0.3, armL=-0.2, look=(0, 0), blink=0, brow=0, mouthO=0, wide=0, helm=True, coinOnHelm=False, flip=1, hurt=0):
    c.save(); c.translate(x, y + duck*300*s); c.scale(s*flip, s); c.rotate(lean)
    sk = SKIN[who]
    # body
    c.move_to(-85, 0); c.curve_to(-95, -160, 95, -160, 85, 0); c.line_to(95, 120); c.line_to(-95, 120); c.close_path(); blob(c, OLIVE)
    c.set_source_rgb(*OLIVE_D); c.set_line_width(5); c.move_to(0, -140); c.line_to(0, 110); c.stroke()
    c.move_to(-70, -120); c.line_to(55, 110); c.set_line_width(14); c.set_source_rgb(0.42, 0.33, 0.20); c.stroke()  # strap
    # arms (shoulder at +-70,-110)
    for side, ang in ((1, armR), (-1, armL)):
        sx, sy = side*72, -112; ex = sx + side*math.sin(ang+0.4)*95; ey = sy + math.cos(ang+0.4)*95
        hx = ex + side*math.sin(ang)*90; hy = ey + math.cos(ang)*90
        c.move_to(sx, sy); c.line_to(ex, ey); c.line_to(hx, hy); c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
        c.set_source_rgb(*INK); c.set_line_width(48); c.stroke_preserve(); c.set_source_rgb(*OLIVE); c.set_line_width(38); c.stroke()
        ell(c, hx, hy, 24, 24); blob(c, sk, 5)
    # neck + head
    rrect(c, -30, -190, 60, 50, 12); blob(c, sk)
    hy = -280; c.save(); c.translate(0, hy); c.rotate(look[0]*0.08)
    ell(c, 0, 0, 92, 100); blob(c, sk, 6)
    ell(c, -90, 10, 16, 24); blob(c, sk, 5)
    if who == 'SGT':   # stubble + moustache
        c.set_source_rgba(0.2, 0.16, 0.14, 0.35); c.move_to(-80, 20); c.curve_to(-70, 110, 70, 110, 80, 20); c.curve_to(40, 60, -40, 60, -80, 20); c.fill()
        c.move_to(-38, 30); c.curve_to(-20, 16, 20, 16, 38, 30); c.curve_to(20, 38, -20, 38, -38, 30); blob(c, (0.18, 0.13, 0.11), 3)
    # eyes
    ey = -8; er = 17 + wide*5
    for ex in (-34, 34):
        ell(c, ex, ey, er, er*(1-blink*0.92)); blob(c, (1, 1, 1), 4)
        if blink < 0.6: ell(c, ex + look[0]*7, ey + look[1]*6, 7, 7*(1-blink)); c.set_source_rgb(*INK); c.fill()
    for ex in (-34, 34):   # brows
        side = 1 if ex > 0 else -1
        c.move_to(ex - 20, -40 - brow*8 + side*brow*0); c.line_to(ex + 20, -40 - brow*8 - side*(brow*10 if who == 'SGT' else -brow*6)); c.set_source_rgb(*INK); c.set_line_width(8); c.stroke()
    # nose
    c.move_to(0, 4); c.curve_to(8, 22, 10, 28, -4, 30); c.set_line_width(4); c.stroke()
    # mouth
    my = 52 if who == 'PVT' else 50
    if mouthO > 0.08:
        ell(c, 0, my, 22, 6 + 22*mouthO); blob(c, (0.45, 0.1, 0.12), 4)
    else:
        c.move_to(-20, my); c.curve_to(-6, my + (6 if wide < .5 else -2), 6, my + (6 if wide < .5 else -2), 20, my); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    if hurt: c.set_source_rgba(0.15, 0.13, 0.12, 0.4); ell(c, 40, 50, 30, 14); c.fill()
    if helm: helmet(c, 0, -52, 0.88, coin=coinOnHelm)
    c.restore(); c.restore()

STARS = [(np.random.default_rng(2).uniform(0, 2400), np.random.default_rng(i).uniform(0, 520), np.random.default_rng(i+99).uniform(1, 3)) for i in range(140)]
def sky(c, t, glow):
    g = cairo.LinearGradient(0, 0, 0, H); g.add_color_stop_rgb(0, 0.05, 0.06, 0.16); g.add_color_stop_rgb(1, 0.20, 0.16, 0.26 + 0*glow); c.set_source(g); c.paint()
    for i, (x, y, r) in enumerate(STARS):
        c.set_source_rgba(1, 1, 0.9, 0.5 + 0.4*math.sin(t*3 + i)); ell(c, (x*0.8 + i*17) % W, y, r, r); c.fill()
def world(c, t, flash, flare):
    # distant hills + fires
    c.move_to(-200, 620);
    for k in range(13): c.curve_to(-200 + k*200 + 60, 560 - (k % 3)*30, -200 + k*200 + 140, 560 - ((k+1) % 3)*30, -200 + (k+1)*200, 600)
    c.line_to(2400, 1200); c.line_to(-200, 1200); c.close_path(); c.set_source_rgb(0.10, 0.09, 0.14); c.fill()
    for fx in (300, 1500, 2050):
        r = 60 + 15*math.sin(t*9 + fx); gr = cairo.RadialGradient(fx, 600, 5, fx, 600, r*3); gr.add_color_stop_rgba(0, 1, .6, .2, .55); gr.add_color_stop_rgba(1, 1, .4, .1, 0); c.set_source(gr); ell(c, fx, 600, r*3, r*2); c.fill()
    # flare (green-white, drifting down)
    if flare > 0:
        fx, fy = 1350, 120 + flare*60; gr = cairo.RadialGradient(fx, fy, 2, fx, fy, 700); gr.add_color_stop_rgba(0, 1, 1, .85, .45); gr.add_color_stop_rgba(1, 1, 1, .8, 0); c.set_source(gr); c.paint()
        ell(c, fx, fy, 10, 10); c.set_source_rgb(1, 1, .9); c.fill()
    # barbed wire posts
    c.set_source_rgb(*INK); c.set_line_width(4)
    for px in range(-100, 2400, 260):
        c.move_to(px, 690); c.line_to(px + 10, 600); c.stroke()
    for k in range(3):
        c.move_to(-100, 615 + k*25)
        for px in range(-100, 2400, 40): c.line_to(px, 615 + k*25 + 8*math.sin(px*0.07 + k))
        c.stroke()
def trench_front(c):
    # sandbag wall in front of the soldiers (they stand behind it)
    for row in range(3):
        for k in range(-1, 16):
            x = k*170 + (row % 2)*85 - 60; y = 820 + row*62
            rrect(c, x, y, 165, 70, 30); blob(c, (0.62, 0.53, 0.38) if (k + row) % 2 else (0.56, 0.48, 0.34), 5)
            c.set_source_rgba(0, 0, 0, .18); c.move_to(x + 30, y + 20); c.line_to(x + 50, y + 50); c.set_line_width(3); c.stroke()
    c.rectangle(-200, 1000, 2600, 400); c.set_source_rgb(0.30, 0.24, 0.18); c.fill()
def back_wall(c):
    c.move_to(-200, 690); c.line_to(2400, 690); c.line_to(2400, 1200); c.line_to(-200, 1200); c.close_path(); c.set_source_rgb(0.34, 0.27, 0.20); c.fill()
    c.set_source_rgba(0, 0, 0, .25); c.set_line_width(14)
    for x in range(-200, 2400, 120): c.move_to(x, 700); c.line_to(x, 1100); c.stroke()

DIRT = [(np.random.default_rng(i).uniform(0, W), np.random.default_rng(i+7).uniform(-400, 0), np.random.default_rng(i+3).uniform(4, 13)) for i in range(160)]
def dirt_rain(c, t, t0):
    if t < t0 or t > t0 + 3: return
    for (x, y, r) in DIRT:
        yy = y + (t - t0)*900 + 0.5*600*(t - t0)**2
        if 0 < yy < H: ell(c, x, yy, r, r*0.8); c.set_source_rgb(0.25, 0.19, 0.14); c.fill()
def blast(c, x, y, k):   # k 0..1 explosion growth
    if k <= 0 or k >= 1: return
    r = 120 + 900*ease(k); a = 1 - k
    gr = cairo.RadialGradient(x, y, 10, x, y, r); gr.add_color_stop_rgba(0, 1, 1, .8, a); gr.add_color_stop_rgba(.35, 1, .6, .15, a*.9); gr.add_color_stop_rgba(1, .3, .1, .05, 0)
    c.set_source(gr); c.paint()
    for i in range(14):
        ang = i/14*2*math.pi + 0.3; d = r*0.6
        c.move_to(x, y); c.line_to(x + math.cos(ang)*d, y - abs(math.sin(ang))*d); c.set_source_rgba(1, .8, .4, a*.8); c.set_line_width(10*a + 1); c.stroke()

def cam(c, z, cx, cy, sh, t):
    sx = sh*(math.sin(t*41) + .6*math.sin(t*23)); sy = sh*(math.cos(t*37) + .5*math.sin(t*17))
    c.translate(W/2 + sx, H/2 + sy); c.scale(z, z); c.translate(-cx, -cy)
def blinkv(t, seed): p = (t + seed) % 3.3; return 1 if p < 0.09 else 0
def caption(c, txt):
    c.select_font_face('Anton'); c.set_font_size(58); ext = c.text_extents(txt); x = (W - ext.width)/2; y = H - 70
    c.move_to(x, y); c.text_path(txt); c.set_source_rgb(0, 0, 0); c.set_line_width(10); c.stroke_preserve(); c.set_source_rgb(1, 0.95, 0.6); c.fill()

def frame(t):
    sf_ = cairo.ImageSurface(cairo.FORMAT_RGB24, W, H); c = cairo.Context(sf_)
    flash = 0; sh = 2
    if 0.2 < t < 0.8: sh = 18*(1 - (t-0.2)/0.6)
    if 7.15 < t < 8.6: sh = 34*(1 - (t-7.15)/1.45)
    if t < 13.0 or t >= 16.5:
        sky(c, t, 0); c.save()
        # shots: (start, z0, z1, cx0, cy0, cx1, cy1)
        S = [(0, 1.0, 1.08, 960, 560, 960, 540), (2.5, 1.8, 1.95, 1200, 400, 1180, 390), (5.0, 1.25, 1.1, 1000, 520, 980, 560),
             (8.0, 1.05, 1.2, 960, 580, 960, 540), (10.5, 1.8, 2.0, 1060, 380, 1080, 390), (16.5, 1.6, 1.75, 1010, 400, 1010, 420)]
        cur = [s for s in S if s[0] <= t][-1]; nxt = [s for s in S if s[0] > t]; te = nxt[0][0] if nxt else 20; k = ease((t - cur[0])/(te - cur[0]))
        cam(c, lerp(cur[1], cur[2], k), lerp(cur[3], cur[5], k), lerp(cur[4], cur[6], k), sh, t)
        world(c, t, flash, 1 if 0 < t < 7 else 0)
        blast(c, 1700, 560, (t - 0.15)/0.9)       # opening blast behind
        back_wall(c)
        # --- actors ---
        coin_on = 1.55 < t < 17.95
        # PVT (right) / SGT (left)
        duckP = 0.35*rng01(t, 0.15, 0.45) * (1 - rng01(t, 0.9, 1.6)) + 0.9*rng01(t, 6.2, 6.6)*(1 - rng01(t, 8.6, 9.6))
        duckS = 0.25*rng01(t, 0.15, 0.4)*(1 - rng01(t, 0.8, 1.4)) + 0.8*rng01(t, 6.1, 6.5)*(1 - rng01(t, 8.4, 9.4))
        pvt_arms = (0.3, -0.2)
        if 2.5 < t < 5.0: w = math.sin(t*9); pvt_arms = (1.9 + 0.3*w, -1.9 + 0.3*w)        # patting pockets / panic
        if 6.0 < t < 8.5: pvt_arms = (2.6, -2.6)                                             # arms over head
        sgt_armR = 0.3
        if 1.0 < t < 2.4: sgt_armR = 2.2 + 0.2*math.sin(t*6)                                 # pointing down
        if 5.6 < t < 8.6: sgt_armR = 1.9                                                     # grabbing the kid
        if 13 < t: sgt_armR = 2.4
        lookP = (-1, 0.2) if t > 10.4 else ((0.2, -1) if t < 1.5 else (-0.6, 0.3))
        wideP = 1 if (0.2 < t < 1.6) or (5.0 < t < 9) or t > 10.4 else 0.3
        hurtS = t > 8.0
        soldier(c, 'SGT', 760, 760, 1.2, duck=duckS, lean=-0.05 + 0.1*rng01(t, 5.6, 6.2)*(1 - rng01(t, 8.6, 9.5)), armR=sgt_armR, armL=-0.3,
                look=(1, 0.1), blink=blinkv(t, 0.7), brow=1 if t < 9 else 0.2, mouthO=mouth('SGT', t), wide=0.2 if t < 13 else 0.6, coinOnHelm=coin_on, hurt=hurtS)
        soldier(c, 'PVT', 1260, 780, 1.12, duck=duckP, lean=0.05*math.sin(t*2), armR=pvt_arms[0], armL=pvt_arms[1], look=lookP,
                blink=blinkv(t, 2.1), brow=-1 if 2.5 < t < 9 else 0, mouthO=mouth('PVT', t), wide=wideP, flip=-1)
        # the coin flies from the kid's pocket to the sergeant's helmet (0.35 - 1.55 s)
        if 0.35 < t < 1.55:
            k2 = (t - 0.35)/1.2; x = lerp(1230, 760 + 38*1.2*.88, k2); y = lerp(760, 760 - 1.2*(280 + 52 + 52*.88), k2) - 340*math.sin(k2*math.pi)
            c.save(); c.translate(x, y); c.scale(max(0.15, abs(math.cos(t*22))), 1); ell(c, 0, 0, 20, 20); blob(c, (0.98, 0.78, 0.25), 4)
            c.restore()
            gr = cairo.RadialGradient(x, y, 2, x, y, 60); gr.add_color_stop_rgba(0, 1, .9, .5, .6); gr.add_color_stop_rgba(1, 1, .9, .5, 0); c.set_source(gr); ell(c, x, y, 60, 60); c.fill()
        # kid catches the flipped coin at the end
        if t > 18.0:
            k3 = min(1, (t - 18.0)/0.7); x = lerp(800, 1180, k3); y = lerp(420, 560, k3) - 260*math.sin(k3*math.pi)
            ell(c, x, y, 18*max(.2, abs(math.cos(t*20))), 18); blob(c, (0.98, 0.78, 0.25), 4)
        trench_front(c)
        blast(c, 980, 700, (t - 7.15)/1.1)     # the close shell
        c.restore()
        dirt_rain(c, t, 7.4)
        if 7.15 < t < 7.4: c.set_source_rgba(1, 1, 0.9, 1 - (t - 7.15)/0.25); c.paint()
        if 8.0 < t < 10.5:   # smoke haze after the blast
            c.set_source_rgba(0.5, 0.45, 0.4, 0.35*(1 - (t - 8)/2.5)); c.paint()
    else:
        # helmet close-up 13.0-16.5: the coin in the net with a jagged hot fragment stuck in it
        c.set_source_rgb(0.12, 0.10, 0.12); c.paint()
        gr = cairo.RadialGradient(960, 520, 50, 960, 520, 900); gr.add_color_stop_rgba(0, .45, .35, .25, .7); gr.add_color_stop_rgba(1, 0, 0, 0, 0); c.set_source(gr); c.paint()
        z = lerp(3.2, 6.5, ease((t - 13)/3.5)); c.save(); cam(c, z, lerp(10, 40, ease((t-13)/3.5)), lerp(-40, -60, ease((t-13)/3.5)), 1.5, t)
        helmet(c, 0, 0, 1.0, coin=False)
        c.save(); c.translate(38, -52); c.rotate(0.3)
        ell(c, 0, 0, 22, 22); blob(c, (0.95, 0.74, 0.22), 3)
        c.set_source_rgb(0.75, 0.55, 0.1); c.set_line_width(2); ell(c, 0, 0, 14, 14); c.stroke()
        # dent + shrapnel
        c.move_to(-6, -30); c.line_to(4, -12); c.line_to(-2, -6); c.line_to(10, 2); c.line_to(16, -26); c.line_to(6, -40); c.close_path(); blob(c, (0.35, 0.33, 0.32), 3)
        glow = max(0, 1 - (t - 13)/3); gr = cairo.RadialGradient(4, -18, 1, 4, -18, 30); gr.add_color_stop_rgba(0, 1, .5, .1, .9*glow); gr.add_color_stop_rgba(1, 1, .3, 0, 0); c.set_source(gr); ell(c, 4, -18, 30, 30); c.fill()
        c.restore(); c.restore()
        # smoke wisps
        for i in range(6):
            yy = 520 - ((t - 13)*120 + i*80) % 500; c.set_source_rgba(.8, .8, .8, .12); ell(c, 1060 + 40*math.sin(t*2 + i), yy, 50 + i*6, 40); c.fill()
    # captions
    for i, (w, txt, d) in enumerate(LINES):
        if LT[i] <= t < LT[i] + d + 0.3: caption(c, txt)
    if t >= 19.0:
        k = min(1, (t - 19)/0.2); c.set_source_rgba(0, 0, 0, k*0.85); c.paint()
        c.select_font_face('Anton'); c.set_font_size(170); txt = 'LUCKY COIN'; e = c.text_extents(txt)
        c.move_to((W - e.width)/2, H/2 + e.height/2); c.text_path(txt); c.set_source_rgba(0, 0, 0, k); c.set_line_width(16); c.stroke_preserve(); c.set_source_rgba(1, .8, .25, k); c.fill()
    # cinematic bars + vignette
    gr = cairo.RadialGradient(W/2, H/2, H*0.45, W/2, H/2, H*1.05); gr.add_color_stop_rgba(0, 0, 0, 0, 0); gr.add_color_stop_rgba(1, 0, 0, 0, .55); c.set_source(gr); c.paint()
    return sf_

ts = ONLY if ONLY else [i/FPS for i in range(int(DUR*FPS))]
for i, t in enumerate(ts):
    frame(t).write_to_png(f'{OUT}/{(i if not ONLY else int(t*100)):05d}.png')
