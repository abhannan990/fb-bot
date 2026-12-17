"""THE BELL - 2D drawing kit (pure pycairo, no AI). People + sets."""
import cairo, math, numpy as np
W, H = 1920, 1080
def ease(x): x = max(0., min(1., x)); return x*x*(3-2*x)
def lerp(a, b, k): return a + (b-a)*k
def rgb(h): h = h.lstrip('#'); return tuple(int(h[i:i+2], 16)/255 for i in (0, 2, 4))
def mul(col, k): return tuple(min(1, v*k) for v in col)
INK = rgb('#17121a')
def ell(c, x, y, rx, ry, rot=0):
    c.save(); c.translate(x, y); c.rotate(rot); c.scale(max(rx, .01), max(ry, .01)); c.arc(0, 0, 1, 0, 2*math.pi); c.restore()
def radial(x, y, r0, r1, stops):
    g = cairo.RadialGradient(x, y, r0, x, y, r1)
    for o, col, a in stops: g.add_color_stop_rgba(o, *col, a)
    return g
def lin(x0, y0, x1, y1, stops):
    g = cairo.LinearGradient(x0, y0, x1, y1)
    for o, col, a in stops: g.add_color_stop_rgba(o, *col, a)
    return g
def path(c, pts, close=True):
    n = len(pts); c.move_to(*pts[0])
    for i in (range(n) if close else range(n-1)):
        p0 = pts[(i-1) % n] if (close or i > 0) else pts[0]; p1 = pts[i]; p2 = pts[(i+1) % n]; p3 = pts[(i+2) % n] if (close or i+2 < n) else pts[-1]
        c.curve_to(p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6, p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6, p2[0], p2[1])
    if close: c.close_path()
def inked(c, fill, w=4, src=None):
    if src is not None: c.set_source(src)
    else: c.set_source_rgb(*fill)
    c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(w); c.stroke()

# ======================= PEOPLE =======================
# spec keys: skin, hair, hair_col, outfit, col, age, beard, hat, female, child, eyes
CAST = {
 'james': dict(skin='#e4b392', hair='short', hair_col='#5a3a22', outfit='officer', col='#5d6642', hat='cap', eyes='#4d6f8c'),
 'clara': dict(skin='#f1c9ad', hair='bun', hair_col='#8a4b2a', outfit='wedding', col='#f6f2ea', female=1, eyes='#3f6b4f', veil=1),
 'tom':   dict(skin='#dca889', hair='side', hair_col='#9a9a9a', outfit='suit', col='#2e3340', age=.8, beard='moustache', eyes='#5b4a3a'),
 'martha':dict(skin='#e9bca0', hair='bun', hair_col='#b9b2aa', outfit='dress', col='#5b6e8f', female=1, age=.7, eyes='#5b4a3a', hat='flowerhat'),
 'lily':  dict(skin='#f3cdb3', hair='pigtails', hair_col='#c98a3f', outfit='childdress', col='#f2b3c2', female=1, child=1, eyes='#4d6f8c'),
 'sam':   dict(skin='#c8906c', hair='short', hair_col='#1e1612', outfit='officer', col='#5d6642', hat='cap', eyes='#3a2a1f'),
 'ruth':  dict(skin='#e2b392', hair='bun', hair_col='#8f8780', outfit='dress', col='#6d4a5c', female=1, age=.75, eyes='#4d6f8c'),
 'priest':dict(skin='#e8bfa3', hair='bald', hair_col='#d9d4cc', outfit='priest', col='#1d1b20', age=.9, eyes='#5b4a3a'),
 'walter':dict(skin='#d9a585', hair='side', hair_col='#e3dfd8', outfit='worker', col='#5a4636', age=1.0, beard='full', eyes='#5b4a3a', hat='flatcap'),
 'eddie': dict(skin='#f0c2a2', hair='short', hair_col='#b58646', outfit='private', col='#6a6b46', hat='helmet', eyes='#4d6f8c'),
 'colonel':dict(skin='#dba383', hair='short', hair_col='#c7c2bb', outfit='colonel', col='#4f5638', hat='peaked', age=.6, beard='moustache', eyes='#5b4a3a'),
}
def head(c, sp, ex):
    """head centred at 0,0 (face ~ 190 x 260 units). ex: dict expression"""
    skin = rgb(sp['skin']); sh = mul(skin, .72); hi = mul(skin, 1.08)
    fem = sp.get('female', 0); child = sp.get('child', 0); age = sp.get('age', 0)
    look = ex.get('look', (0, 0)); turn = ex.get('turn', 0)      # turn -1..1 (3/4 view shift of features)
    smile = ex.get('smile', 0); cry = ex.get('cry', 0); shock = ex.get('shock', 0); talk = ex.get('talk', 0); blink = ex.get('blink', 0); sad = ex.get('sad', 0); angry = ex.get('angry', 0)
    fx = turn*16
    hc = rgb(sp['hair_col'])
    # back hair (long styles) behind head
    if sp['hair'] in ('bun', 'pigtails') or fem:
        path(c, [(-100, -60), (-112, 40), (-96, 120), (96, 120), (112, 40), (100, -60), (0, -140)]); c.set_source_rgb(*mul(hc, .8)); c.fill()
    if sp['hair'] == 'pigtails':
        for sx in (-1, 1): ell(c, sx*118, 70, 30, 58, sx*-.3); inked(c, hc, 3)
    # neck
    nw = 36 if fem or child else 44
    path(c, [(-nw, 90), (-nw, 175), (nw, 175), (nw, 90)]); c.set_source(lin(-nw, 0, nw, 0, [(0, sh, 1), (1, skin, 1)])); c.fill()
    # face shape
    jw = 70 if fem else 82; chin = 132 if not child else 112
    pts = [(-92, -40), (-90, 30), (-jw, 92), (-40 + fx*.3, chin - 6), (fx*.4, chin + 4), (40 + fx*.3, chin - 6), (jw, 92), (90, 30), (92, -40), (68, -112), (0, -132), (-68, -112)]
    if child: pts = [(x*1.02, y*.92) for x, y in pts]
    path(c, pts); c.set_source(lin(-95, 0, 95, 0, [(0, sh, 1), (.3 - turn*.15, skin, 1), (.85, skin, 1), (1, hi, 1)])); c.fill_preserve()
    c.save(); c.clip_preserve()
    c.set_source(radial(-60 + fx, 40, 2, 60, [(0, (1, .55, .5), .22 + .15*fem + .1*child + .2*cry), (1, (1, .5, .5), 0)])); c.paint()
    c.set_source(radial(60 + fx, 40, 2, 60, [(0, (1, .55, .5), .22 + .15*fem + .1*child + .2*cry), (1, (1, .5, .5), 0)])); c.paint()
    if age > .3:
        c.set_source_rgba(*mul(sh, .9), .5*age); c.set_line_width(2.5)
        for k in range(3): c.move_to(-50, -70 + k*9); c.curve_to(-20, -76 + k*9, 20, -76 + k*9, 50, -70 + k*9); c.stroke()
        for sx in (-1, 1): c.move_to(sx*30 + fx, 60); c.curve_to(sx*46 + fx, 80, sx*50 + fx, 98, sx*44 + fx, 112); c.stroke()
    if sp.get('beard') == 'full':
        path(c, [(-90, 20), (-80, 110), (0, 170), (80, 110), (90, 20), (40, 96), (0, 104), (-40, 96)]); c.set_source_rgb(*hc); c.fill()
    c.restore(); c.set_source_rgb(*INK); c.set_line_width(4.5); c.stroke()
    # ears
    for sx in (-1, 1):
        path(c, [(sx*90, -12), (sx*108, -20), (sx*112, 16), (sx*100, 44), (sx*88, 40)]); inked(c, sh if sx < 0 else skin, 3.5)
    # eyes
    eh = 1.1 if (fem or child) else 1.0
    for sx in (-1, 1):
        exx, eyy = sx*38 + fx, -10
        op = (1 - blink) * (1 - .55*smile*(1 - shock)) * (1 + .35*shock)
        top, bot = (13 + 6*shock)*eh*op, (9 + 3*shock)*eh*max(op, .3)
        eye = [(exx-26, eyy+1), (exx-11, eyy-top), (exx+12, eyy-top), (exx+26, eyy), (exx+10, eyy+bot), (exx-11, eyy+bot)]
        if op > .08:
            c.save(); path(c, eye); c.set_source_rgb(.96, .94, .92); c.fill_preserve(); c.clip()
            ix, iy = exx + look[0]*10, eyy + look[1]*4
            ell(c, ix, iy, 11*eh, 11*eh); c.set_source(radial(ix, iy, 1, 11, [(0, mul(rgb(sp['eyes']), 1.5), 1), (.7, rgb(sp['eyes']), 1), (1, mul(rgb(sp['eyes']), .4), 1)])); c.fill()
            ell(c, ix, iy, 5, 5); c.set_source_rgb(.03, .03, .05); c.fill()
            ell(c, ix+3.5, iy-3.5, 2.6, 2.6); c.set_source_rgb(1, 1, 1); c.fill()
            c.restore(); path(c, eye); c.set_source_rgb(*INK); c.set_line_width(3); c.stroke()
            c.move_to(exx-28, eyy); c.curve_to(exx-12, eyy-top-4, exx+12, eyy-top-4, exx+28, eyy-1); c.set_line_width(5 if not fem else 6); c.stroke()
            if fem:
                for k in (-1, 0, 1): c.move_to(exx + sx*(18 + k*4), eyy - top + 2); c.line_to(exx + sx*(26 + k*4), eyy - top - 5); c.set_line_width(2); c.stroke()
        else:
            c.move_to(exx-26, eyy); c.curve_to(exx-10, eyy + 6*(1 if smile > .5 else -.2), exx+10, eyy + 6*(1 if smile > .5 else -.2), exx+26, eyy); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        # brows
        by = eyy - 36 - 8*shock + 4*angry; inner_dy = 8*sad + 6*cry - 10*angry
        bw = 8 if not fem else 5
        path(c, [(sx*12 + fx, by - inner_dy), (sx*30 + fx, by - 7 - 2*shock), (sx*50 + fx, by + 2), (sx*30 + fx, by - 1), (sx*12 + fx, by - inner_dy + bw)])
        c.set_source_rgb(*mul(hc, .7) if sp['hair'] != 'bald' else mul(hc, .5)); c.fill()
    # tears
    if cry > 0:
        for sx in (-1, 1):
            c.set_source_rgba(.8, .9, 1, .85*cry); ell(c, sx*40 + fx, 14 + 30*cry, 5, 9); c.fill()
            c.move_to(sx*40 + fx, 4); c.line_to(sx*40 + fx, 14 + 30*cry); c.set_line_width(3); c.stroke()
    # nose
    c.move_to(4 + fx*1.3, -6); c.curve_to(8 + fx*1.3, 24, 18 + fx*1.3, 40, 10 + fx*1.3, 50); c.curve_to(2 + fx, 56, -10 + fx, 56, -14 + fx, 48); c.set_source_rgb(*INK); c.set_line_width(3.2); c.stroke()
    c.set_source_rgba(*sh, .45); path(c, [(-2 + fx, -2), (-14 + fx, 40), (-12 + fx, 48), (2 + fx, 34)]); c.fill()
    if sp.get('beard') == 'moustache':
        path(c, [(-34 + fx, 74), (-10 + fx, 62), (fx, 66), (10 + fx, 62), (34 + fx, 74), (10 + fx, 72), (-10 + fx, 72)]); c.set_source_rgb(*mul(hc, .9)); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(2); c.stroke()
    # mouth
    my = 86 if not child else 80; mx = fx*.9
    lipc = rgb('#b45a5a') if fem else mul(skin, .62)
    o = max(talk, shock*.7, cry*.3)
    if o > .07:
        wd = 22 + 6*smile
        path(c, [(mx-wd, my), (mx-8, my-5), (mx+8, my-5), (mx+wd, my), (mx+9, my+6+22*o), (mx-9, my+6+22*o)]); inked(c, rgb('#4a1a20'), 3)
        if smile > .3: c.rectangle(mx-12, my-3, 24, 6); c.set_source_rgb(.95, .93, .9); c.fill()
    else:
        cu = 10*smile - 7*(sad + cry*.6)
        c.move_to(mx-26 - 4*smile, my - 4*smile); c.curve_to(mx-10, my + cu, mx+10, my + cu, mx+26 + 4*smile, my - 4*smile); c.set_source_rgb(*INK); c.set_line_width(4); c.stroke()
        if fem: c.move_to(mx-16, my + 4); c.curve_to(mx-6, my + 10 + cu*.4, mx+6, my + 10 + cu*.4, mx+16, my + 4); c.set_source_rgba(*lipc, .8); c.set_line_width(5); c.stroke()
    # hair front
    hs = sp['hair']
    if hs == 'short':
        path(c, [(-94, -30), (-98, -92), (-56, -138), (10, -150), (70, -134), (98, -92), (94, -30), (82, -70), (40, -106), (-20, -100), (-70, -80)]); inked(c, hc, 4)
    elif hs == 'side':
        path(c, [(-94, -24), (-96, -96), (-40, -140), (40, -142), (96, -100), (94, -24), (84, -80), (30, -108), (-40, -96), (-80, -70)]); inked(c, hc, 4)
        c.set_source_rgba(1, 1, 1, .15); c.move_to(-30, -130); c.curve_to(0, -120, 40, -118, 70, -110); c.set_line_width(4); c.stroke()
    elif hs == 'bald':
        for sx in (-1, 1): path(c, [(sx*96, -40), (sx*100, -70), (sx*80, -60), (sx*90, 0)]); c.set_source_rgb(*hc); c.fill()
        c.set_source_rgba(1, 1, 1, .25); ell(c, 20, -100, 30, 12, -.2); c.fill()
    elif hs in ('bun', 'pigtails'):
        path(c, [(-96, -10), (-100, -90), (-50, -140), (20, -148), (80, -130), (100, -86), (98, -10), (86, -64), (30, -108), (-10, -92), (-50, -100), (-84, -60)]); inked(c, hc, 4)
        c.set_source_rgba(1, 1, 1, .18); c.move_to(-40, -128); c.curve_to(0, -134, 40, -130, 70, -116); c.set_line_width(5); c.stroke()
        if hs == 'bun': ell(c, 0, -150, 44, 30); inked(c, hc, 4)
    # hats
    hat = sp.get('hat'); hon = ex.get('hat', True)
    if hat == 'cap' and hon:      # officer garrison/peaked cap (khaki)
        path(c, [(-100, -70), (-96, -130), (0, -160), (96, -130), (100, -70), (0, -84)]); inked(c, rgb('#6f6a48'), 4)
        path(c, [(-104, -70), (0, -84), (104, -70), (110, -56), (0, -66), (-110, -56)]); inked(c, rgb('#3a2c1e'), 3)
        ell(c, 0, -112, 14, 12); inked(c, rgb('#d8b45a'), 2)
    if hat == 'peaked' and hon:
        path(c, [(-120, -90), (-100, -150), (0, -168), (100, -150), (120, -90), (0, -100)]); inked(c, rgb('#5b5e3e'), 4)
        c.rectangle(-104, -96, 208, 22); inked(c, rgb('#7a2020'), 3)
        path(c, [(-90, -74), (0, -80), (90, -74), (70, -50), (-70, -50)]); inked(c, rgb('#241a12'), 3)
        ell(c, 0, -120, 16, 14); inked(c, rgb('#e2c25e'), 2)
    if hat == 'helmet' and hon:
        path(c, [(-124, -52), (-118, -122), (-78, -176), (0, -192), (78, -176), (118, -122), (124, -52), (104, -44), (0, -56), (-104, -44)]); inked(c, rgb('#4f5934'), 4)
        c.set_source_rgba(1, 1, 1, .12); ell(c, 40, -140, 50, 22, -.4); c.fill()
    if hat == 'flatcap' and hon:
        path(c, [(-100, -64), (-96, -120), (0, -146), (96, -120), (120, -78), (60, -66), (0, -70)]); inked(c, rgb('#5b4c3e'), 4)
    if hat == 'flowerhat' and hon:
        ell(c, 0, -120, 120, 28); inked(c, rgb('#3d4d6a'), 3); path(c, [(-70, -120), (-60, -170), (60, -170), (70, -120)]); inked(c, rgb('#3d4d6a'), 3)
        for k, col in enumerate(('#e7a1b0', '#f3e7a2', '#e7a1b0')): ell(c, -40 + k*22, -128, 12, 12); inked(c, rgb(col), 2)
    if sp.get('veil') and ex.get('veil', True):
        c.set_source_rgba(1, 1, 1, .9); ell(c, 0, -146, 70, 18); c.fill()
        for k, col in enumerate(('#ffffff', '#f6e6ee', '#ffffff', '#f6e6ee', '#ffffff')): ell(c, -48 + k*24, -150, 12, 12); inked(c, rgb(col), 2)
        path(c, [(-60, -146), (-150, 60), (-140, 260), (140, 260), (150, 60), (60, -146)]); c.set_source_rgba(1, 1, 1, .22); c.fill()

def limb(c, pts, col, w):
    c.set_line_cap(cairo.LINE_CAP_ROUND); c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.move_to(*pts[0]); [c.line_to(*p) for p in pts[1:]]
    c.set_source_rgb(*INK); c.set_line_width(w + 9); c.stroke_preserve(); c.set_source_rgb(*col); c.set_line_width(w); c.stroke()
def hand(c, x, y, skin, s=1.0):
    ell(c, x, y, 20*s, 22*s); inked(c, skin, 3.5)
def arm(c, sx, sh, ang1, ang2, col, skin, w=46, L=(150, 140)):
    """sx -1 left / +1 right shoulder at (sx*shx, sh). ang measured from straight down, positive = outward"""
    x0, y0 = sh
    ex = x0 + sx*math.sin(ang1)*L[0]; ey = y0 + math.cos(ang1)*L[0]
    hx = ex + sx*math.sin(ang1 + ang2)*L[1]; hy = ey + math.cos(ang1 + ang2)*L[1]
    limb(c, [(x0, y0), (ex, ey), (hx, hy)], col, w); hand(c, hx, hy, skin)
    return hx, hy
def person(c, who, x, y, s=1.0, pose=None, ex=None, flip=1, sit=0):
    """full body, feet at (x,y). height ~ 1000*s (adult). pose: armL, armR (a1,a2), walk (phase), lean, bow"""
    sp = CAST[who]; pose = pose or {}; ex = ex or {}
    child = sp.get('child', 0); fem = sp.get('female', 0)
    sc = s*(.66 if child else 1.0)
    skin = rgb(sp['skin']); col = rgb(sp['col']); dark = mul(col, .68)
    c.save(); c.translate(x, y); c.scale(sc*flip, sc)
    wk = pose.get('walk', None); lean = pose.get('lean', 0); bob = 0
    if wk is not None: bob = -abs(math.sin(wk))*14
    c.translate(0, bob); c.rotate(lean)
    out = sp['outfit']
    # legs / skirt
    if out in ('wedding', 'dress', 'childdress', 'priest'):
        hem = 0 if out != 'childdress' else -160
        if out == 'childdress':
            for sx in (-1, 1):
                lg = (math.sin(wk)*.35*sx) if wk is not None else 0
                limb(c, [(sx*30, -300), (sx*30 + math.sin(lg)*150, -10)], skin, 34); ell(c, sx*30 + math.sin(lg)*150 + sx*10, 0, 36, 18); inked(c, rgb('#2b2020'), 3)
        flare = 1.0 + (.15*math.sin(wk) if wk is not None else 0)
        path(c, [(-110, -520), (110, -520), (180*flare, hem - 20), (150, hem), (0, hem + 6), (-150, hem), (-180/flare, hem - 20)])
        c.set_source(lin(-180, 0, 180, 0, [(0, dark, 1), (.45, col, 1), (.7, mul(col, 1.08), 1), (1, dark, 1)])); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
        for k in (-1, 0, 1):   # folds
            c.move_to(k*50, -420); c.curve_to(k*60, -300, k*80, -160, k*100, hem - 10); c.set_source_rgba(0, 0, 0, .14); c.set_line_width(5); c.stroke()
        if out == 'wedding':
            c.set_source_rgba(1, 1, 1, .5); c.set_line_width(2)
            for k in range(6): c.move_to(-170 + k*8, -40 - k*14); c.curve_to(-60, -60 - k*14, 60, -60 - k*14, 170 - k*8, -40 - k*14); c.stroke()
    else:
        trouser = dark if out in ('officer', 'colonel', 'private') else mul(col, .9)
        if out == 'officer': trouser = rgb('#8a7a5a')   # pinks
        for sx in (-1, 1):
            if sit:
                limb(c, [(sx*42, -480), (sx*42 + 0, -330), (sx*60, -330 + 0)], trouser, 70)
                limb(c, [(sx*60, -330), (sx*60, -40)], trouser, 64); ell(c, sx*66, -10, 52, 24); inked(c, rgb('#2a1d15'), 3)
                continue
            lg = (math.sin(wk + (0 if sx > 0 else math.pi))*.38) if wk is not None else sx*.04
            kx = sx*42 + math.sin(lg)*240; ky = -480 + math.cos(lg)*240
            fx_ = kx + math.sin(lg - .15)*240; fy_ = ky + math.cos(lg - .15)*240
            limb(c, [(sx*42, -470), (kx, ky), (fx_, min(fy_, 0) - 6)], trouser, 66)
            boot = rgb('#2a1d15') if out != 'worker' else rgb('#3b2a1c')
            ell(c, fx_ + 14, min(fy_, 0) - 8, 50, 24); inked(c, boot, 3)
            if out in ('private',): c.rectangle(fx_ - 30, min(fy_, 0) - 70, 60, 50); inked(c, rgb('#5b4a32'), 3)
    # torso
    tw = 125 if not fem else 105
    if child: tw = 115
    tors = [(-tw, -900), (-tw - 10, -760), (-tw + 10, -520), (tw - 10, -520), (tw + 10, -760), (tw, -900), (60, -930), (-60, -930)]
    if out == 'priest': tors = [(-tw, -900), (-tw - 30, -600), (-tw - 50, -300), (tw + 50, -300), (tw + 30, -600), (tw, -900), (60, -930), (-60, -930)]
    path(c, tors); c.set_source(lin(-tw, 0, tw, 0, [(0, dark, 1), (.5, col, 1), (1, mul(col, .85), 1)])); c.fill_preserve(); c.set_source_rgb(*INK); c.set_line_width(5); c.stroke()
    if out in ('officer', 'colonel'):
        # lapels, tie, belt, pockets, ribbons
        for sx in (-1, 1): path(c, [(sx*14, -900), (sx*70, -920), (sx*84, -800), (sx*30, -720)]); inked(c, mul(col, .85), 3)
        path(c, [(-14, -905), (14, -905), (18, -760), (0, -730), (-18, -760)]); inked(c, rgb('#8a7a5a'), 3)
        c.rectangle(-tw + 6, -600, 2*tw - 12, 34); inked(c, mul(col, .8), 3)
        ell(c, 0, -583, 16, 14); inked(c, rgb('#c9a45a'), 2)
        for sx in (-1, 1): c.rectangle(sx*64 - 30, -780, 60, 50); inked(c, mul(col, .9), 3)
        for k, cc in enumerate(('#b43a3a', '#2f5fa8', '#d8b45a')): c.rectangle(-92 + k*18, -820, 16, 10); c.set_source_rgb(*rgb(cc)); c.fill()
        for k in range(3): ell(c, 0, -690 + k*50, 7, 7); inked(c, rgb('#c9a45a'), 2)
        for sx in (-1, 1): c.rectangle(sx*tw*.86 - 20, -915, 40, 12); inked(c, rgb('#d8b45a') if out == 'officer' else rgb('#e6e6e6'), 2)   # shoulder bars
    if out == 'private':
        c.rectangle(-tw + 6, -600, 2*tw - 12, 34); inked(c, rgb('#7a6a4a'), 3)
        for k in range(4): c.rectangle(-tw + 20 + k*55, -604, 36, 42); inked(c, rgb('#8a7a52'), 2)
        c.move_to(-tw + 10, -900); c.line_to(tw - 20, -560); c.set_source_rgb(*rgb('#7a6a4a')); c.set_line_width(14); c.stroke()
    if out == 'suit':
        path(c, [(-30, -930), (30, -930), (20, -760), (0, -740), (-20, -760)]); inked(c, (.95, .95, .95), 3)
        path(c, [(-10, -910), (10, -910), (14, -770), (0, -750), (-14, -770)]); inked(c, rgb('#7a2a2a'), 2)
        for sx in (-1, 1): path(c, [(sx*28, -930), (sx*90, -900), (sx*60, -760), (sx*20, -760)]); inked(c, mul(col, 1.15), 3)
        ell(c, -70, -850, 14, 14); inked(c, rgb('#f2f2f2'), 2)
    if out == 'priest':
        c.rectangle(-26, -930, 52, 18); inked(c, (.97, .97, .97), 2)
        path(c, [(-50, -910), (50, -910), (40, -330), (-40, -330)]); c.set_source_rgba(.85, .75, .35, .9); c.fill()
        c.move_to(0, -850); c.line_to(0, -760); c.move_to(-26, -820); c.line_to(26, -820); c.set_source_rgb(.4, .1, .1); c.set_line_width(8); c.stroke()
    if out == 'worker':
        path(c, [(-60, -930), (60, -930), (40, -870), (-40, -870)]); inked(c, rgb('#d9d2c2'), 3)
        for sx in (-1, 1): c.move_to(sx*60, -920); c.line_to(sx*50, -530); c.set_source_rgb(*rgb('#3a2c22')); c.set_line_width(10); c.stroke()
    if out == 'wedding':
        path(c, [(-tw, -880), (0, -830), (tw, -880), (tw - 4, -840), (0, -790), (-tw + 4, -840)]); c.set_source_rgba(1, 1, 1, .9); c.fill()
        c.set_source_rgba(.8, .75, .7, .6); c.set_line_width(2)
        for k in range(8): ell(c, -60 + k*17, -700 + (k % 2)*12, 5, 5); c.stroke()
    if out in ('dress', 'childdress'):
        path(c, [(-50, -930), (0, -870), (50, -930), (30, -940), (0, -900), (-30, -940)]); inked(c, (.96, .95, .92), 2)
    # arms
    a = pose.get('armL', (.18, .1)); b = pose.get('armR', (.18, .1))
    acol = col if out != 'wedding' else (.98, .97, .95)
    if out == 'officer' or out == 'colonel' or out == 'private' or out == 'suit': acol = mul(col, .95)
    hL = arm(c, -1, (-tw + 6, -880), a[0], a[1], acol, skin)
    hR = arm(c, 1, (tw - 6, -880), b[0], b[1], acol, skin)
    if pose.get('bouquet'):
        bx, by = hR if pose.get('bouquet') == 'R' else hL
        for k in range(9): ell(c, bx + 20*math.cos(k*.7)*(k % 3), by - 18 + 16*math.sin(k*.7)*(k % 3), 16, 16); inked(c, rgb(['#f4f0f0', '#f3c2cc', '#f7e6a8'][k % 3]), 2)
        for k in range(5): c.move_to(bx - 10 + k*5, by + 10); c.line_to(bx - 14 + k*7, by + 70); c.set_source_rgb(.25, .45, .2); c.set_line_width(4); c.stroke()
    if pose.get('crutch'):
        c.move_to(hR[0] + 10, hR[1] - 90); c.line_to(hR[0] + 30, 0); c.set_source_rgb(*rgb('#6b4a2c')); c.set_line_width(16); c.stroke()
        c.move_to(hR[0] - 30, hR[1] - 90); c.line_to(hR[0] + 50, hR[1] - 90); c.set_line_width(14); c.stroke()
    if pose.get('sling'):
        path(c, [(-tw + 10, -880), (60, -700), (-30, -640), (-tw + 10, -760)]); inked(c, (.94, .94, .92), 3)
    if pose.get('bandage'): ex = dict(ex); ex['bandage'] = 1
    # head
    c.save(); c.translate(0, -1080 + (0 if not child else 30)); c.rotate(pose.get('tilt', 0)); c.scale(.92, .92)
    head(c, sp, ex)
    if ex.get('bandage'):
        path(c, [(-96, -40), (-90, -80), (90, -80), (96, -40), (90, -20), (-90, -20)]); inked(c, (.95, .94, .9), 3)
        c.set_source_rgba(.7, .1, .1, .7); ell(c, 50, -50, 14, 10); c.fill()
    c.restore()
    c.restore()
    return hL, hR

# ======================= SETS =======================
def stained_glass(c, x, y, w, h, t):
    path(c, [(x, y + h), (x, y + w/2), (x + w/2, y), (x + w, y + w/2), (x + w, y + h)]); c.set_source_rgb(*INK); c.fill()
    cols = ['#c23a3a', '#2f5fa8', '#e2b23a', '#3a8a5a', '#8a3aa8', '#e8e0c8']
    rr = np.random.default_rng(int(x))
    for i in range(int(w/26)):
        for j in range(int(h/26)):
            px, py = x + 6 + i*26, y + w/2 + j*26
            if py < y + h - 8: c.rectangle(px, py, 22, 22); c.set_source_rgb(*mul(rgb(cols[rr.integers(6)]), .9 + .1*math.sin(t + i + j))); c.fill()
    for k in range(int(w/26)):
        c.move_to(x + 6 + k*26, y + w/2); c.line_to(x + w/2, y + 8); c.set_source_rgb(*rgb(cols[k % 6])); c.set_line_width(10); c.stroke()
def church_interior(c, t, light=1.0, autumn=False):
    wall = rgb('#d9c7a6') if not autumn else rgb('#c8b496')
    c.set_source(lin(0, 0, 0, H, [(0, mul(wall, .55*light + .3), 1), (1, mul(wall, .8*light + .15), 1)])); c.paint()
    # back wall arches + windows
    for wx in (330, 860, 1390):
        stained_glass(c, wx, 120, 200, 420, t)
        c.set_source(lin(wx + 100, 540, wx + 400, 1080, [(0, (1, .95, .75), .28*light), (1, (1, .95, .75), 0)]))
        c.move_to(wx, 540); c.line_to(wx + 200, 540); c.line_to(wx + 640, 1080); c.line_to(wx + 300, 1080); c.close_path(); c.fill()
    for px in (240, 770, 1300, 1830):
        c.rectangle(px - 30, 60, 60, 700); c.set_source(lin(px - 30, 0, px + 30, 0, [(0, mul(wall, .6), 1), (1, mul(wall, .95), 1)])); c.fill()
    # floor
    c.move_to(0, 700); c.line_to(W, 700); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.set_source(lin(0, 700, 0, H, [(0, rgb('#6e5a48'), 1), (1, rgb('#4a3a30'), 1)])); c.fill()
    # red aisle carpet
    c.move_to(860, 700); c.line_to(1060, 700); c.line_to(1260, H); c.line_to(660, H); c.close_path(); c.set_source_rgb(*rgb('#8a2a2a')); c.fill()
    # altar + candles + flowers
    c.rectangle(810, 560, 300, 150); inked(c, rgb('#efe6d4'), 4); c.rectangle(810, 560, 300, 30); inked(c, rgb('#c9a45a'), 3)
    for cx in (840, 1080):
        c.rectangle(cx - 8, 470, 16, 90); inked(c, rgb('#f6f0e2'), 3)
        fl = 1 + .15*math.sin(t*12 + cx); ell(c, cx, 458, 8*fl, 16*fl); c.set_source_rgb(1, .8, .3); c.fill()
        c.set_source(radial(cx, 458, 2, 120, [(0, (1, .8, .4), .35), (1, (1, .8, .4), 0)])); c.paint()
    if not autumn:
        for fx in (760, 1160):
            for k in range(12): ell(c, fx + 34*math.cos(k), 600 + 24*math.sin(k*1.3), 16, 16); inked(c, rgb(['#f4f0f0', '#f3c2cc', '#f7e6a8'][k % 3]), 2)
    else:
        rr = np.random.default_rng(4)
        for k in range(40): c.set_source_rgba(.8, .45, .15, .8); ell(c, rr.uniform(0, W), rr.uniform(720, H), 8, 4, rr.uniform(0, 3)); c.fill()
    # cross
    c.rectangle(950, 300, 20, 150); c.rectangle(915, 340, 90, 18); c.set_source_rgb(*rgb('#c9a45a')); c.fill()
def pews(c, y0, rows=3, autumn=False):
    for r in range(rows):
        y = y0 + r*90; sc = 1 + r*.25
        for side in (-1, 1):
            x0 = 960 + side*(160*sc); x1 = 960 + side*(900*sc)
            c.rectangle(min(x0, x1), y, abs(x1 - x0), 34*sc); inked(c, rgb('#5a3a22'), 3)
            c.rectangle(min(x0, x1), y + 34*sc, abs(x1 - x0), 60*sc); inked(c, rgb('#4a2e1a'), 3)
def church_exterior(c, t, bell_swing=0.0):
    c.set_source(lin(0, 0, 0, H, [(0, rgb('#7fb2e0'), 1), (1, rgb('#d9ecf7'), 1)])); c.paint()
    for k in range(4): ell(c, 200 + k*480, 160 + (k % 2)*60, 160, 50); c.set_source_rgba(1, 1, 1, .8); c.fill()
    c.move_to(0, 760); c.curve_to(500, 700, 1300, 720, W, 690); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.set_source_rgb(*rgb('#6f9a4a')); c.fill()
    # church body + tower
    c.rectangle(620, 430, 760, 380); inked(c, rgb('#cdbfa6'), 5)
    path(c, [(600, 440), (1000, 250), (1400, 440)], close=False); c.line_to(600, 440); c.close_path(); inked(c, rgb('#6b4a3a'), 5)
    c.rectangle(1240, 150, 170, 660); inked(c, rgb('#d6c8ae'), 5)
    path(c, [(1220, 160), (1325, -40), (1430, 160)], close=False); c.close_path(); inked(c, rgb('#6b4a3a'), 5)
    c.rectangle(1270, 190, 110, 130); c.set_source_rgb(*rgb('#2a2028')); c.fill()
    # bell swinging
    c.save(); c.translate(1325, 200); c.rotate(bell_swing)
    path(c, [(-34, 90), (-28, 20), (0, 0), (28, 20), (34, 90), (44, 104), (-44, 104)]); inked(c, rgb('#c99a3a'), 4)
    ell(c, 0, 108, 10, 10); inked(c, rgb('#8a6a2a'), 3); c.restore()
    # door + windows
    path(c, [(930, 810), (930, 640), (1000, 590), (1070, 640), (1070, 810)]); inked(c, rgb('#5a3a22'), 4)
    for wx in (700, 840, 1130):
        path(c, [(wx, 640), (wx, 520), (wx + 35, 490), (wx + 70, 520), (wx + 70, 640)]); inked(c, rgb('#5a7ab0'), 4)
    # path + trees
    c.move_to(960, 810); c.line_to(1040, 810); c.line_to(1180, H); c.line_to(820, H); c.close_path(); c.set_source_rgb(*rgb('#c8b48a')); c.fill()
    for tx in (300, 1700):
        c.rectangle(tx - 18, 520, 36, 260); inked(c, rgb('#5a3a22'), 3)
        for k in range(7): ell(c, tx + 80*math.cos(k), 470 + 60*math.sin(k), 110, 90); inked(c, rgb('#4f8a3a') if k % 2 else rgb('#5f9a44'), 3)
def station(c, t, steam=1.0, train_x=0.0):
    c.set_source(lin(0, 0, 0, H, [(0, rgb('#9aa6b4'), 1), (1, rgb('#d8d2c4'), 1)])); c.paint()
    # canopy roof
    c.move_to(0, 0); c.line_to(W, 0); c.line_to(W, 150); c.line_to(0, 210); c.close_path(); c.set_source_rgb(*rgb('#4a3a32')); c.fill()
    for px in range(80, W, 320):
        c.rectangle(px - 12, 150, 24, 650); inked(c, rgb('#2f4a3a'), 3)
        c.move_to(px, 200); c.curve_to(px + 60, 160, px + 160, 150, px + 220, 170); c.set_source_rgb(*rgb('#2f4a3a')); c.set_line_width(8); c.stroke()
    # train (moves with train_x)
    c.save(); c.translate(train_x, 0)
    for k in range(4):
        x0 = 60 + k*560
        if k == 3:   # locomotive at the right
            c.rectangle(x0, 380, 480, 330); inked(c, rgb('#1d1d22'), 5); c.rectangle(x0 + 320, 300, 160, 410); inked(c, rgb('#26262c'), 5)
            c.rectangle(x0 + 60, 250, 70, 130); inked(c, rgb('#1d1d22'), 4); ell(c, x0 + 480, 560, 30, 130); inked(c, rgb('#2a2a30'), 4)
            for wx in (x0 + 80, x0 + 220, x0 + 360): ell(c, wx, 720, 70, 70); inked(c, rgb('#8a1d1d'), 5); ell(c, wx, 720, 18, 18); inked(c, rgb('#ccc'), 3)
        else:
            c.rectangle(x0, 360, 520, 350); inked(c, rgb('#5a2a2a'), 5)
            c.rectangle(x0, 360, 520, 40); inked(c, rgb('#3a1a1a'), 3)
            for wx in range(4): c.rectangle(x0 + 30 + wx*125, 430, 90, 110); inked(c, rgb('#e8c98a'), 3)
            for wx in (x0 + 70, x0 + 450): ell(c, wx, 730, 42, 42); inked(c, rgb('#2a2a2a'), 4)
    c.restore()
    # platform
    c.move_to(0, 760); c.line_to(W, 760); c.line_to(W, H); c.line_to(0, H); c.close_path(); c.set_source(lin(0, 760, 0, H, [(0, rgb('#9a8f80'), 1), (1, rgb('#6e6458'), 1)])); c.fill()
    c.rectangle(0, 756, W, 18); c.set_source_rgb(*rgb('#e2d48a')); c.fill()
    # steam
    rr = np.random.default_rng(5)
    for k in range(26):
        px = (rr.uniform(0, W) + t*rr.uniform(10, 40)) % (W + 400) - 200; py = rr.uniform(200, 760) - (t*20 % 80); r = rr.uniform(90, 220)
        c.set_source(radial(px, py, 0, r, [(0, (1, 1, 1), .5*steam), (1, (1, 1, 1), 0)])); ell(c, px, py, r, r*.7); c.fill()
def battlefield(c, t, flashes=()):
    c.set_source(lin(0, 0, 0, H, [(0, rgb('#0a0b14'), 1), (1, rgb('#2a1c22'), 1)])); c.paint()
    for (ft, fx, fy, fr) in flashes:
        k = (t - ft)
        if 0 <= k < 1.2:
            a = (1 - k/1.2); c.set_source(radial(fx, fy, 5, fr*(1 + k), [(0, (1, .85, .5), .9*a), (.3, (1, .5, .15), .6*a), (1, (.3, .1, .05), 0)])); c.paint()
    c.move_to(0, 720)
    for x in range(0, W + 80, 80): c.line_to(x, 700 + 30*math.sin(x*.01) + 20*math.sin(x*.037))
    c.line_to(W, H); c.line_to(0, H); c.close_path(); c.set_source_rgb(*rgb('#120e10')); c.fill()
    # broken trees + wire silhouettes
    for tx in (260, 900, 1500):
        c.move_to(tx, 720); c.line_to(tx + 10, 470); c.line_to(tx - 30, 420); c.move_to(tx + 6, 560); c.line_to(tx + 60, 500)
        c.set_source_rgb(*rgb('#0c0a0c')); c.set_line_width(16); c.stroke()
def silhouette_soldier(c, x, y, s, run, t, carry=False):
    c.save(); c.translate(x, y); c.scale(s, s)
    ph = t*9 if run else 0
    for sx in (-1, 1):
        lg = math.sin(ph + (0 if sx > 0 else math.pi))*.5 if run else 0
        c.move_to(0, -480); c.line_to(math.sin(lg)*240, -480 + 240); c.line_to(math.sin(lg)*240 + math.sin(lg - .3)*240, 0)
        c.set_source_rgb(.03, .03, .04); c.set_line_width(60); c.set_line_cap(cairo.LINE_CAP_ROUND); c.stroke()
    path(c, [(-100, -900), (-110, -500), (110, -500), (100, -900), (0, -940)]); c.set_source_rgb(.03, .03, .04); c.fill()
    ell(c, 0, -1010, 80, 90); c.fill()
    path(c, [(-120, -1000), (-110, -1090), (0, -1130), (110, -1090), (120, -1000), (0, -1020)]); c.fill()
    c.move_to(80, -850); c.line_to(260, -980); c.set_line_width(26); c.stroke()
    if carry: path(c, [(-260, -980), (-60, -1080), (140, -960), (120, -900), (-60, -1000), (-240, -920)]); c.fill()
    c.restore()
