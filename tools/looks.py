"""Three new live-screen looks as stills (design choice before animating). Sample: SW chasing DC's 160/8."""
import math
import os
import random

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from bot.util import ASSETS, font

W, H = 1920, 1080
OUT = os.environ.get("LOOKS_OUT", "/tmp/looks")
WHITE, INK = (255, 255, 255), (8, 12, 26)
GOLD, GREEN, RED = (255, 196, 0), (0, 170, 90), (225, 30, 45)
SW_C, SW_D = (255, 205, 0), (82, 36, 140)          # Sharjah Warriorz yellow / purple
DC_C, DC_D = (215, 25, 50), (16, 36, 92)           # Dubai Capitals red / navy
M = dict(bat="SHARJAH WARRIORZ", ba="SW", bowl="DUBAI CAPITALS", bo="DC", runs=96, wk=2, ov="11.3", target=161,
         other="160/8", need=65, left=51, crr=8.35, rrr=7.65, win=58, part="38 (24)",
         b1=("SIKANDAR RAZA", 42, 28, 3, 2), b2=("TOM BANTON", 18, 15, 2, 0), bw=("ZUHAIB ZUBAIR", "2-19", "2.3"),
         over=["1", "4", "0", "W", "1"], last=["1", "1", "nb", "2", "0", "6"], last_tot=11,
         line="Raza goes down the ground, that's a big hit, the Warriorz are right on track here",
         label="23RD MATCH", league="ILT20")
F = lambda w, s: font(w, s)


def fit(d, text, w, size, maxw):
    while size > 12 and d.textlength(text, font=F(w, size)) > maxw:
        size -= 2
    return F(w, size)


def logo(file, size):
    im = Image.open(os.path.join(ASSETS, "logos", file)).convert("RGBA")
    im.thumbnail((size, size), Image.LANCZOS)
    return im


def crest(code, c1, c2, size):
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    s = size
    d.polygon([(s * .1, s * .08), (s * .9, s * .08), (s * .9, s * .55), (s * .5, s * .95), (s * .1, s * .55)], fill=c2,
              outline=c1, width=max(3, s // 22))
    d.text((s / 2, s * .45), code, font=fit(d, code, "anton", int(s * .42), s * .65), fill=WHITE, anchor="mm")
    return im


def cut(slug, h):
    im = Image.open(f"data/cutouts/{slug}.png").convert("RGBA")
    box = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
    x0, y0, x1, y1 = box
    im = im.crop((x0, y0, x1, min(y1, y0 + int((x1 - x0) * 1.2))))
    im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
    fade = int(h * .25)
    a = im.getchannel("A")
    g = Image.linear_gradient("L").resize((im.width, fade)).transpose(Image.FLIP_TOP_BOTTOM)
    from PIL import ImageChops
    a.paste(ImageChops.multiply(a.crop((0, h - fade, im.width, h)), g), (0, h - fade))
    im.putalpha(a)
    return im


def glow_of(im, col, r=30, k=.8):
    g = Image.new("RGBA", (im.width + 4 * r, im.height + 4 * r), col + (0,))
    a = Image.new("L", g.size, 0)
    a.paste(im.getchannel("A"), (2 * r, 2 * r))
    g.putalpha(a.filter(ImageFilter.GaussianBlur(r)).point(lambda v: int(v * k)))
    return g


def stadium(dark=.45, blur=6):
    bg = Image.open(os.path.join(ASSETS, "venues", "night-crowd.jpg")).convert("RGB")
    bg = ImageOps.fit(bg, (W, H)).filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(bg).enhance(dark).convert("RGBA")


def glass(img, box, r=22, fill=(10, 16, 34, 205), blur=18):
    x0, y0, x1, y1 = [int(v) for v in box]
    reg = img.crop((x0, y0, x1, y1)).filter(ImageFilter.GaussianBlur(blur))
    img.paste(reg, (x0, y0))
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(lay).rounded_rectangle(box, r, fill=fill, outline=(255, 255, 255, 50), width=2)
    img.alpha_composite(lay)


def ball(d, x, y, r, b, ring=False):
    col = {"4": (0, 140, 255), "6": (240, 120, 0), "W": RED}.get(b, (40, 50, 80) if b in ("0", "") else (70, 80, 115))
    if b in ("nb", "wd"):
        col = (120, 60, 170)
    d.ellipse((x - r, y - r, x + r, y + r), fill=col, outline=WHITE if ring else None, width=3)
    d.text((x, y), b if b != "0" else "•", font=F("anton" if len(b) == 1 else "bold", int(r * (1.1 if len(b) == 1 else .7))),
           fill=WHITE, anchor="mm")


def lay(img):
    return ImageDraw.Draw(img)


# =============== LOOK 1: PRESTIGE (clean broadcast, white and deep blue) ===============
def look1():
    img = stadium(.5)
    tint = Image.new("RGBA", (W, H), (6, 18, 60, 120))
    img.alpha_composite(tint)
    # light beam behind the batter
    beam = Image.new("L", (W, H), 0)
    ImageDraw.Draw(beam).polygon([(120, 0), (520, 0), (760, H), (-140, H)], fill=110)
    img.paste(SW_C + (255,), (0, 0), beam.filter(ImageFilter.GaussianBlur(60)))
    raza = cut("sikandar-raza", 620)
    g = glow_of(raza, SW_C, 36, .7)
    img.alpha_composite(g, (60 - 72, 100 - 72))
    img.alpha_composite(raza, (60, 100))
    d = lay(img)
    # top: brand + LIVE (left), league + match (right)
    d.rectangle((40, 36, 150, 84), fill=RED)
    d.ellipse((54, 52, 70, 68), fill=WHITE)
    d.text((80, 60), "LIVE", font=F("anton", 34), fill=WHITE, anchor="lm")
    d.rectangle((150, 36, 420, 84), fill=WHITE)
    d.text((166, 60), "AH CRICKET", font=F("black", 30), fill=INK, anchor="lm")
    d.rectangle((150, 80, 420, 84), fill=GREEN)
    lg = logo("international-league-t20.png", 64)
    d.rounded_rectangle((W - 360, 28, W - 40, 92), 10, fill=WHITE)
    img.alpha_composite(lg, (W - 352, 60 - lg.height // 2))
    d.text((W - 60, 60), M["label"], font=F("anton", 34), fill=INK, anchor="rm")
    # player name plate
    d.polygon([(40, 690), (700, 690), (670, 760), (40, 760)], fill=WHITE)
    d.text((64, 726), "SIKANDAR", font=F("bold", 30), fill=(90, 90, 110), anchor="lm")
    d.text((240, 724), "RAZA", font=F("anton", 62), fill=INK, anchor="lm")
    d.polygon([(40, 760), (640, 760), (620, 806), (40, 806)], fill=SW_D)
    d.text((64, 783), "42* (28)   ·   4s 3   ·   6s 2   ·   SR 150", font=F("bold", 26), fill=WHITE, anchor="lm")
    # centre: last ball + commentary
    glass(img, (740, 600, 1210, 806), fill=(255, 255, 255, 238), blur=0)
    d = lay(img)
    d.rectangle((740, 600, 900, 806), fill=(0, 140, 255))
    d.text((820, 680), "4", font=F("anton", 120), fill=WHITE, anchor="mm")
    d.text((820, 770), "LAST BALL", font=F("bold", 18), fill=WHITE, anchor="mm")
    words, lines, cur = M["line"].split(), [], ""
    for w_ in words:
        if d.textlength(cur + " " + w_, font=F("bold", 26)) > 280:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    for i, ln in enumerate(lines[:5]):
        d.text((920, 630 + i * 34), ln, font=F("bold", 26), fill=INK, anchor="lm")
    # right: match centre
    glass(img, (1240, 130, 1880, 560))
    d = lay(img)
    d.text((1270, 170), "MATCH CENTRE", font=F("anton", 34), fill=GOLD, anchor="lm")
    d.line((1270, 200, 1850, 200), fill=(255, 255, 255, 60), width=2)
    d.text((1270, 245), "WIN PREDICTOR", font=F("bold", 22), fill=(190, 200, 225), anchor="lm")
    x0, x1, y = 1270, 1850, 270
    p = M["win"] / 100
    d.rounded_rectangle((x0, y, x1, y + 44), 22, fill=DC_C)
    d.rounded_rectangle((x0, y, x0 + int((x1 - x0) * p), y + 44), 22, fill=SW_C)
    d.text((x0 + 18, y + 22), f"SW {M['win']}%", font=F("anton", 28), fill=INK, anchor="lm")
    d.text((x1 - 18, y + 22), f"{100 - M['win']}% DC", font=F("anton", 28), fill=WHITE, anchor="rm")
    rows = [("REQUIRED RATE", M["rrr"], (255, 120, 120)), ("CURRENT RATE", M["crr"], (120, 230, 160))]
    for i, (k, val, col) in enumerate(rows):
        yy = 360 + i * 60
        d.text((1270, yy), k, font=F("bold", 22), fill=(190, 200, 225), anchor="lm")
        d.rounded_rectangle((1500, yy - 12, 1500 + int(300 * val / 12), yy + 12), 12, fill=col)
        d.text((1850, yy), f"{val:.2f}", font=F("anton", 34), fill=WHITE, anchor="rm")
    d.text((1270, 500), "PARTNERSHIP", font=F("bold", 22), fill=(190, 200, 225), anchor="lm")
    d.text((1850, 500), M["part"], font=F("anton", 40), fill=WHITE, anchor="rm")
    # poll
    glass(img, (1240, 580, 1880, 790), fill=(255, 255, 255, 235), blur=0)
    d = lay(img)
    d.text((1270, 620), "CHASE HO JAYEGA?", font=F("anton", 40), fill=INK, anchor="lm")
    d.text((1850, 620), "TYPE YES / NO IN CHAT", font=F("bold", 20), fill=RED, anchor="rm")
    for i, (o, pc, col) in enumerate((("YES", 64, GREEN), ("NO", 36, RED))):
        yy = 680 + i * 52
        d.rounded_rectangle((1270, yy, 1850, yy + 40), 20, fill=(225, 230, 240))
        d.rounded_rectangle((1270, yy, 1270 + int(580 * pc / 100), yy + 40), 20, fill=col)
        d.text((1290, yy + 20), o, font=F("anton", 28), fill=WHITE, anchor="lm")
        d.text((1835, yy + 20), f"{pc}%", font=F("anton", 28), fill=INK, anchor="rm")
    # bottom bug: two tiers
    y0 = 850
    d.rectangle((40, y0, W - 40, y0 + 110), fill=WHITE)
    d.rectangle((40, y0, 250, y0 + 110), fill=SW_D)
    img.alpha_composite(logo("sharjah-warriorz.png", 92), (60, y0 + 9))
    d = lay(img)
    d.text((165, y0 + 55), "SW", font=F("anton", 56), fill=SW_C, anchor="lm")
    d.text((280, y0 + 55), f"{M['runs']}-{M['wk']}", font=F("anton", 84), fill=INK, anchor="lm")
    d.text((520, y0 + 38), M["ov"], font=F("anton", 40), fill=INK, anchor="lm")
    d.text((520, y0 + 80), "OVERS", font=F("bold", 18), fill=(110, 110, 130), anchor="lm")
    d.line((640, y0 + 18, 640, y0 + 92), fill=(210, 210, 220), width=3)
    for i, (nm, r, b, *_rest) in enumerate((M["b1"], M["b2"])):
        x = 670 + i * 330
        d.text((x, y0 + 36), nm.split()[-1] + (" *" if i == 0 else ""), font=F("bold", 28), fill=INK, anchor="lm")
        d.text((x, y0 + 80), str(r), font=F("anton", 48), fill=SW_D if i == 0 else INK, anchor="lm")
        d.text((x + 70, y0 + 84), f"({b})", font=F("bold", 24), fill=(110, 110, 130), anchor="lm")
    d.line((1320, y0 + 18, 1320, y0 + 92), fill=(210, 210, 220), width=3)
    d.text((1350, y0 + 36), "ZUBAIR", font=F("bold", 28), fill=INK, anchor="lm")
    d.text((1350, y0 + 80), f"{M['bw'][1]}  ({M['bw'][2]})", font=F("anton", 40), fill=DC_C, anchor="lm")
    for i, b in enumerate(M["over"] + [""]):
        x = 1610 + i * 44
        if b:
            ball(d, x, y0 + 55, 19, b)
        else:
            d.ellipse((x - 19, y0 + 36, x + 19, y0 + 74), outline=(150, 150, 170), width=3)
    d.rectangle((40, y0 + 110, W - 40, y0 + 160), fill=DC_D)
    d.rectangle((40, y0 + 110, 380, y0 + 160), fill=DC_C)
    d.text((60, y0 + 135), "TARGET 161", font=F("anton", 32), fill=WHITE, anchor="lm")
    d.text((410, y0 + 135), f"SW NEED {M['need']} RUNS FROM {M['left']} BALLS", font=F("anton", 32), fill=GOLD, anchor="lm")
    d.text((W - 60, y0 + 135), f"CRR {M['crr']}   ·   RRR {M['rrr']}   ·   DC 160/8 (20)", font=F("bold", 24),
           fill=WHITE, anchor="rm")
    d.rectangle((0, H - 40, W, H), fill=INK)
    d.text((40, H - 20), "LIKE THE STREAM IF YOU'RE BACKING SW   •   RAZA: 50 UP NEXT?   •   LAST WICKET: WALTER 45 (31)",
           font=F("bold", 22), fill=(200, 210, 235), anchor="lm")
    return img


# =============== LOOK 2: ARENA (big, bold, symmetric) ===============
def look2():
    img = Image.new("RGBA", (W, H), INK + (255,))
    # two team halves, angled, with light streaks
    left = Image.new("RGBA", (W, H), SW_D + (255,))
    right = Image.new("RGBA", (W, H), DC_D + (255,))
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(W * .52, 0), (W, 0), (W, H), (W * .48, H)], fill=255)
    img = Image.composite(right, left, m)
    st = stadium(.7, 3)
    img = Image.blend(img, st, .35)
    d = lay(img)
    rnd = random.Random(3)
    for _ in range(14):                                  # speed streaks
        y = rnd.randint(0, H)
        x = rnd.randint(-200, W)
        d.line((x, y, x + rnd.randint(200, 500), y - 120), fill=(255, 255, 255, 30), width=rnd.randint(2, 6))
    vg = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vg).ellipse((-300, -300, W + 300, H + 250), fill=255)
    img = Image.composite(img, Image.new("RGBA", (W, H), (0, 0, 0, 255)), vg.filter(ImageFilter.GaussianBlur(180)))
    # batter left, bowler side right (big, facing in)
    raza = cut("sikandar-raza", 780)
    img.alpha_composite(glow_of(raza, SW_C, 40, .8), (-60 - 80, H - 780 - 80 - 120))
    img.alpha_composite(raza, (-60, H - 780 - 120))
    bil = cut("sam-billings", 700)
    img.alpha_composite(glow_of(bil, DC_C, 40, .8), (W - bil.width + 60 - 80, H - 700 - 80 - 120))
    img.alpha_composite(bil, (W - bil.width + 60, H - 700 - 120))
    d = lay(img)
    # centre scoreboard
    cx = W // 2
    d.rounded_rectangle((cx - 430, 40, cx + 430, 120), 40, fill=(0, 0, 0, 200))
    img.alpha_composite(logo("international-league-t20.png", 60), (cx - 410, 50))
    d = lay(img)
    d.text((cx + 20, 80), "SW  v  DC   ·   23RD MATCH", font=F("anton", 40), fill=WHITE, anchor="mm")
    d.ellipse((cx + 360, 66, cx + 388, 94), fill=RED)
    d.text((cx + 400, 80), "LIVE", font=F("anton", 30), fill=WHITE, anchor="lm")
    img.alpha_composite(logo("sharjah-warriorz.png", 170), (cx - 470, 170))
    img.alpha_composite(crest("DC", DC_C, DC_D, 170), (cx + 300, 170))
    d = lay(img)
    d.text((cx, 250), f"{M['runs']}/{M['wk']}", font=F("anton", 210), fill=WHITE, anchor="mm", stroke_width=6,
           stroke_fill=INK)
    d.text((cx, 385), f"{M['ov']} OVERS   ·   TARGET 161", font=F("anton", 44), fill=GOLD, anchor="mm")
    d.polygon([(cx - 520, 430), (cx + 540, 430), (cx + 520, 500), (cx - 540, 500)], fill=GOLD)
    d.text((cx, 465), f"SW NEED {M['need']} FROM {M['left']} BALLS", font=F("anton", 52), fill=INK, anchor="mm")
    # this over: big balls
    d.text((cx, 550), "THIS OVER", font=F("bold", 24), fill=(220, 225, 240), anchor="mm")
    for i, b in enumerate(M["over"] + [""]):
        x = cx - 225 + i * 90
        if b:
            ball(d, x, 615, 36, b, ring=(i == len(M["over"]) - 1))
        else:
            d.ellipse((x - 36, 579, x + 36, 651), outline=WHITE, width=4)
    # player plates
    for side, (nm, big, small, col) in enumerate((("RAZA", "42*", "28 BALLS · 3x4 2x6", SW_C),
                                                  ("ZUBAIR", "2-19", "2.3 OVERS · ECON 7.6", DC_C))):
        x0 = 40 if side == 0 else W - 520
        d.rectangle((x0, 860, x0 + 480, 960), fill=(0, 0, 0, 220))
        d.rectangle((x0, 860, x0 + 12, 960), fill=col)
        d.text((x0 + 32, 905), nm, font=F("anton", 64), fill=WHITE, anchor="lm")
        d.text((x0 + 460, 900), big, font=F("anton", 72), fill=col, anchor="rm")
        d.text((x0 + 32, 945), small, font=F("bold", 20), fill=(200, 205, 225), anchor="lm")
    # commentary lower third
    d.rounded_rectangle((cx - 380, 700, cx + 380, 850), 20, fill=(255, 255, 255, 240))
    d.text((cx - 350, 735), "COMMENTARY", font=F("bold", 20), fill=RED, anchor="lm")
    words, lines, cur = M["line"].split(), [], ""
    for w_ in words:
        if d.textlength(cur + " " + w_, font=F("bold", 30)) > 690:
            lines.append(cur)
            cur = w_
        else:
            cur = (cur + " " + w_).strip()
    lines.append(cur)
    for i, ln in enumerate(lines[:2]):
        d.text((cx - 350, 775 + i * 38), ln, font=F("bold", 30), fill=INK, anchor="lm")
    # poll pill
    d.rounded_rectangle((cx - 380, 880, cx + 380, 960), 40, fill=(0, 0, 0, 220), outline=GOLD, width=3)
    d.text((cx - 350, 920), "CHASE HO JAYEGA?", font=F("anton", 34), fill=GOLD, anchor="lm")
    d.rounded_rectangle((cx + 20, 900, cx + 340, 940), 20, fill=RED)
    d.rounded_rectangle((cx + 20, 900, cx + 20 + int(320 * .64), 940), 20, fill=GREEN)
    d.text((cx + 34, 920), "YES 64%", font=F("anton", 24), fill=WHITE, anchor="lm")
    d.text((cx + 326, 920), "NO 36%", font=F("anton", 24), fill=WHITE, anchor="rm")
    d.rectangle((0, H - 80, W, H - 40), fill=GOLD)
    d.text((40, H - 60), "AH CRICKET", font=F("black", 26), fill=INK, anchor="lm")
    d.text((240, H - 60), "TYPE YES OR NO IN CHAT   •   DC 160/8 (20)   •   LAST WICKET: WALTER 45 (31)   •   CRR 8.35  RRR 7.65",
           font=F("bold", 24), fill=INK, anchor="lm")
    d.rectangle((0, H - 40, W, H), fill=INK)
    return img


# =============== LOOK 3: DATA WALL (dark analytics, AH green and gold) ===============
def look3():
    img = Image.new("RGBA", (W, H), (7, 12, 20, 255))
    d = lay(img)
    for x in range(0, W, 48):
        d.line((x, 0, x, H), fill=(18, 30, 40))
    for y in range(0, H, 48):
        d.line((0, y, W, y), fill=(18, 30, 40))
    st = stadium(.35, 12)
    img = Image.blend(img, st, .25)
    d = lay(img)
    # top strip
    d.rectangle((0, 0, W, 96), fill=(4, 8, 14))
    d.rectangle((0, 92, W, 96), fill=GREEN)
    d.rectangle((0, 0, 230, 92), fill=GREEN)
    d.text((115, 46), "AH CRICKET", font=F("black", 30), fill=WHITE, anchor="mm")
    d.ellipse((260, 36, 280, 56), fill=RED)
    d.text((292, 46), "LIVE", font=F("anton", 34), fill=WHITE, anchor="lm")
    img.alpha_composite(logo("sharjah-warriorz.png", 72), (420, 10))
    d = lay(img)
    d.text((510, 46), f"SW  {M['runs']}/{M['wk']}", font=F("anton", 56), fill=SW_C, anchor="lm")
    d.text((780, 52), f"({M['ov']})", font=F("anton", 32), fill=WHITE, anchor="lm")
    d.text((910, 46), "v", font=F("anton", 40), fill=(120, 130, 150), anchor="mm")
    img.alpha_composite(crest("DC", DC_C, DC_D, 72), (950, 10))
    d = lay(img)
    d.text((1035, 46), "DC  160/8", font=F("anton", 56), fill=(240, 120, 130), anchor="lm")
    d.text((1300, 52), "(20)", font=F("anton", 32), fill=WHITE, anchor="lm")
    img.alpha_composite(logo("international-league-t20.png", 70), (W - 330, 12))
    d = lay(img)
    d.text((W - 40, 46), M["label"], font=F("anton", 34), fill=GOLD, anchor="rm")
    # left rail: 3 player cards
    cards = [("sikandar-raza", "RAZA *", "42", "(28)", "4s 3 · 6s 2 · SR 150", SW_C, SW_D),
             (None, "BANTON", "18", "(15)", "4s 2 · 6s 0 · SR 120", SW_C, SW_D),
             ("sam-billings", "ZUBAIR", "2-19", "(2.3)", "ECON 7.60 · DOTS 7", DC_C, DC_D)]
    for i, (slug, nm, big, small, sub, c1, c2) in enumerate(cards):
        y = 130 + i * 250
        d.rounded_rectangle((30, y, 560, y + 230), 18, fill=(12, 20, 32, 235), outline=c1 if i == 0 else (40, 55, 70), width=3)
        d.rounded_rectangle((30, y, 230, y + 230), 18, fill=c2)
        if slug:
            ph = cut(slug, 220)
            if ph.width > 196:
                ph = ph.crop(((ph.width - 196) // 2, 0, (ph.width + 196) // 2, ph.height))
            img.alpha_composite(ph, (32 + (196 - ph.width) // 2, y + 8))
        else:
            img.alpha_composite(logo("sharjah-warriorz.png", 140), (60, y + 45))
        d = lay(img)
        d.text((255, y + 50), nm, font=F("anton", 46), fill=WHITE, anchor="lm")
        d.text((255, y + 130), big, font=F("anton", 90), fill=c1, anchor="lm")
        d.text((265 + d.textlength(big, font=F("anton", 90)), y + 145), small, font=F("anton", 36), fill=(170, 180, 200), anchor="lm")
        d.text((255, y + 200), sub, font=F("bold", 22), fill=(170, 180, 200), anchor="lm")
    # centre: race chart (runs per over, both innings, cumulative)
    x0, y0, x1, y1 = 600, 130, 1450, 720
    d.rounded_rectangle((x0, y0, x1, y1), 18, fill=(10, 18, 30, 235), outline=(40, 55, 70), width=2)
    d.text((x0 + 30, y0 + 40), "RACE TO 161", font=F("anton", 44), fill=WHITE, anchor="lm")
    d.text((x1 - 30, y0 + 40), "SW (yellow) v DC at the same stage (red)", font=F("bold", 20), fill=(160, 170, 190), anchor="rm")
    cx0, cy0, cx1, cy1 = x0 + 70, y0 + 90, x1 - 30, y1 - 60
    for k in range(0, 181, 40):
        yy = cy1 - (cy1 - cy0) * k / 180
        d.line((cx0, yy, cx1, yy), fill=(30, 45, 60))
        d.text((cx0 - 12, yy), str(k), font=F("bold", 18), fill=(120, 130, 150), anchor="rm")
    dc = [8, 15, 26, 33, 41, 52, 58, 66, 71, 80, 88, 97, 103, 112, 120, 128, 138, 145, 152, 160]
    sw = [10, 17, 25, 36, 44, 50, 57, 64, 75, 84, 92, 96]
    pts = lambda arr: [(cx0 + (cx1 - cx0) * (i + 1) / 20, cy1 - (cy1 - cy0) * v / 180) for i, v in enumerate(arr)]
    for i, v in enumerate([10, 7, 8, 11, 8, 6, 7, 7, 11, 9, 8, 4]):   # SW runs per over bars
        bx = cx0 + (cx1 - cx0) * (i + .5) / 20
        d.rectangle((bx - 12, cy1 - (cy1 - cy0) * v / 60, bx + 12, cy1), fill=(80, 70, 20))
    d.line(pts(dc), fill=(235, 70, 90), width=5)
    d.line(pts(sw), fill=SW_C, width=8)
    px, py = pts(sw)[-1]
    d.ellipse((px - 12, py - 12, px + 12, py + 12), fill=SW_C, outline=WHITE, width=3)
    d.text((px + 20, py - 30), "96/2", font=F("anton", 36), fill=SW_C, anchor="lm")
    qx, qy = pts(dc)[11]
    d.text((qx + 20, qy + 26), "DC 97/4", font=F("anton", 28), fill=(235, 90, 110), anchor="lm")
    d.text((cx0, cy1 + 30), "OVERS  1 → 20", font=F("bold", 18), fill=(120, 130, 150), anchor="lm")
    # chase equation under the chart
    d.rounded_rectangle((x0, 740, x1, 840), 18, fill=GOLD)
    d.text(((x0 + x1) / 2, 790), f"SW NEED {M['need']} FROM {M['left']}  ·  RRR {M['rrr']}", font=F("anton", 50), fill=INK,
           anchor="mm")
    # right rail: win ring, overs, poll
    rx0 = 1490
    d.rounded_rectangle((rx0, 130, W - 30, 450), 18, fill=(10, 18, 30, 235), outline=(40, 55, 70), width=2)
    d.text((rx0 + 30, 170), "WIN CHANCE", font=F("anton", 34), fill=WHITE, anchor="lm")
    cxr, cyr, r = rx0 + 140, 320, 95
    d.ellipse((cxr - r, cyr - r, cxr + r, cyr + r), outline=DC_C, width=26)
    d.arc((cxr - r, cyr - r, cxr + r, cyr + r), -90, -90 + 360 * M["win"] / 100, fill=SW_C, width=26)
    d.text((cxr, cyr - 10), f"{M['win']}%", font=F("anton", 54), fill=WHITE, anchor="mm")
    d.text((cxr, cyr + 42), "SW", font=F("anton", 28), fill=SW_C, anchor="mm")
    d.text((W - 60, 280), "PARTNERSHIP", font=F("bold", 20), fill=(160, 170, 190), anchor="rm")
    d.text((W - 60, 320), M["part"], font=F("anton", 44), fill=WHITE, anchor="rm")
    d.text((W - 60, 375), "CRR", font=F("bold", 20), fill=(160, 170, 190), anchor="rm")
    d.text((W - 60, 410), str(M["crr"]), font=F("anton", 44), fill=GREEN, anchor="rm")
    d.rounded_rectangle((rx0, 470, W - 30, 640), 18, fill=(10, 18, 30, 235), outline=(40, 55, 70), width=2)
    d.text((rx0 + 30, 505), "LAST OVER  = 11", font=F("bold", 22), fill=(160, 170, 190), anchor="lm")
    for i, b in enumerate(M["last"]):
        ball(d, rx0 + 50 + i * 60, 550, 22, b)
    d.text((rx0 + 30, 600), "THIS OVER", font=F("bold", 22), fill=(160, 170, 190), anchor="lm")
    for i, b in enumerate(M["over"]):
        ball(d, rx0 + 200 + i * 44, 600, 18, b)
    d.rounded_rectangle((rx0, 660, W - 30, 840), 18, fill=WHITE)
    d.text((rx0 + 30, 700), "CHASE HO JAYEGA?", font=F("anton", 38), fill=INK, anchor="lm")
    for i, (o, pc, col) in enumerate((("YES", 64, GREEN), ("NO", 36, RED))):
        yy = 740 + i * 46
        d.rounded_rectangle((rx0 + 30, yy, W - 60, yy + 36), 18, fill=(225, 230, 240))
        d.rounded_rectangle((rx0 + 30, yy, rx0 + 30 + int((W - 90 - rx0) * pc / 100), yy + 36), 18, fill=col)
        d.text((rx0 + 46, yy + 18), f"{o} {pc}%", font=F("anton", 24), fill=WHITE, anchor="lm")
    # bottom: commentary
    d.rectangle((0, 870, W, 1000), fill=(4, 8, 14))
    d.rectangle((0, 870, 200, 1000), fill=GREEN)
    d.text((100, 935), M["ov"], font=F("anton", 54), fill=WHITE, anchor="mm")
    d.text((240, 935), M["line"], font=fit(d, M["line"], "bold", 36, W - 280), fill=WHITE, anchor="lm")
    d.rectangle((0, 1000, W, H), fill=(10, 18, 30))
    d.text((40, 1040), "TYPE YES OR NO IN CHAT   •   LAST WICKET: WALTER 45 (31)   •   RAZA NEEDS 8 FOR FIFTY",
           font=F("bold", 24), fill=(180, 190, 210), anchor="lm")
    return img


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for i, fn in enumerate((look1, look2, look3), 1):
        fn().convert("RGB").save(f"{OUT}/look-{i}.jpg", quality=90)
        print("ok", i)
