"""10 design concepts for the live screen, drawn as still pictures from one real moment
(SA v BAN 3rd ODI, 38.3 overs: Mondol has just taken Qeshile and Jansen off back-to-back balls)."""
import math, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFilter, ImageOps, ImageEnhance, ImageChops
from live.screen import A, IB, IK, IM
from bot import players as PL
from live import espn, state

W, H = 1920, 1080
OUT = sys.argv[1] if len(sys.argv) > 1 else "previews/templates"
os.makedirs(OUT, exist_ok=True)
m = espn.Match("24484", "1525666"); info = m.load_info(); items = m.load_all()
st = state.MatchState(info)
for x in items[:545]:
    st.add(x)
v = st.view()
WORM = v["worm"]
BAT, BOWL = "South Africa", "Bangladesh"
STRIKER = {"name": "Tristan Stubbs", "runs": 27, "balls": 31, "fours": 1, "sixes": 1}
NEW = {"name": "Tiaan van Vuuren", "runs": 0, "balls": 0}
BOWLER = v["bowler"]
SA_G, SA_Y = (0, 122, 77), (255, 184, 28)
BD_G, BD_R = (0, 106, 78), (220, 30, 50)
GOLD, WHITE, INK = (255, 196, 60), (255, 255, 255), (8, 10, 20)
THIS_OVER = ["0", "W", "W"]
LINE = "WICKET! Jansen caught first ball. Mondol is on a hat-trick!"


def photo(name, team, w, h, gray=False):
    img, real = PL.photo_or_card(name, team, fetch=False)
    img = ImageOps.fit(img.convert("RGB"), (w, h), centering=(0.5, 0.3))
    return ImageOps.grayscale(img).convert("RGB") if gray else img


def flag(team, w, h):
    f = PL.flag(team)
    return ImageOps.fit(f.convert("RGB"), (w, h)) if f is not None else Image.new("RGB", (w, h), (90, 90, 90))


def circ(im, ring=None, rw=6):
    s = im.width
    m_ = Image.new("L", (s, s), 0); ImageDraw.Draw(m_).ellipse((0, 0, s - 1, s - 1), fill=255)
    out = Image.new("RGBA", (s, s), (0, 0, 0, 0)); out.paste(im, (0, 0), m_)
    if ring:
        ImageDraw.Draw(out).ellipse((2, 2, s - 3, s - 3), outline=ring, width=rw)
    return out


def fade(w, h, side="right", n=260):
    m_ = Image.new("L", (w, h), 255); d = ImageDraw.Draw(m_)
    for i in range(n):
        a = int(255 * i / n)
        if side == "right": d.line((w - 1 - i, 0, w - 1 - i, h), fill=a)
        elif side == "left": d.line((i, 0, i, h), fill=a)
        elif side == "bottom": d.line((0, h - 1 - i, w, h - 1 - i), fill=a)
    return m_


def crowd(dark=0.45, blur=8):
    im = Image.open("assets/venues/night-crowd.jpg").convert("RGB")
    im = ImageOps.fit(im, (W, H)).filter(ImageFilter.GaussianBlur(blur))
    return ImageEnhance.Brightness(im).enhance(dark)


def T(d, xy, s, f, fill=WHITE, anchor="la", **k):
    d.text(xy, s, font=f, fill=fill, anchor=anchor, **k)


def balls_row(d, x, y, r, gap, cols=None, empty=(70, 75, 95), outline=False):
    for i in range(6):
        b = THIS_OVER[i] if i < len(THIS_OVER) else None
        cx = x + i * gap
        col = {"W": (225, 40, 50), "4": (0, 140, 255), "6": (240, 140, 0)}.get(b, (60, 70, 100)) if b else None
        if cols and b: col = cols.get(b, cols.get("*", col))
        if b:
            d.ellipse((cx - r, y - r, cx + r, y + r), fill=col)
            T(d, (cx, y), b, A(int(r * 1.2)), anchor="mm")
        else:
            d.ellipse((cx - r, y - r, cx + r, y + r), outline=empty, width=3)


# ---------------- 1. Neon arcade ----------------
def neon():
    img = Image.new("RGB", (W, H), (10, 4, 24)); d = ImageDraw.Draw(img)
    for i in range(24):                                     # retro grid floor
        y = 620 + i * i * 1.4
        d.line((0, y, W, y), fill=(120, 30, 160), width=2)
    for i in range(-20, 21):
        d.line((W / 2 + i * 30, 620, W / 2 + i * 260, H), fill=(120, 30, 160), width=2)
    d.ellipse((W / 2 - 300, 120, W / 2 + 300, 720), fill=(255, 60, 140))
    for k in range(8):
        d.rectangle((W / 2 - 320, 430 + k * 34, W / 2 + 320, 430 + k * 34 + 6 + k * 2), fill=(10, 4, 24))
    glow = Image.new("RGB", (W, H), 0); g = ImageDraw.Draw(glow)
    T(g, (W / 2, 300), "185/6", A(260), (0, 255, 240), "mm")
    T(g, (W / 2, 520), "HAT-TRICK BALL", A(110), (255, 230, 0), "mm")
    img = ImageChops.add(img, glow.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(img)
    T(d, (W / 2, 300), "185/6", A(260), (220, 255, 255), "mm")
    T(d, (W / 2, 520), "HAT-TRICK BALL", A(110), (255, 250, 200), "mm")
    T(d, (W / 2, 140), "SOUTH AFRICA  vs  BANGLADESH  ·  38.3 OV", IK(34), (255, 120, 220), "mm")
    for i, (nm, tm, x, lab) in enumerate([("Tristan Stubbs", BAT, 150, "STUBBS 27 (31)"), ("Ripon Mondol", BOWL, W - 470, "MONDOL 3-26")]):
        p = circ(photo(nm, tm, 320, 320), (0, 255, 240) if i == 0 else (255, 60, 140), 10)
        img.paste(p, (x, 640), p)
        T(d, (x + 160, 1000), lab, A(46), (0, 255, 240) if i == 0 else (255, 120, 200), "mm")
    T(d, (W / 2, 760), "NEED 87 OFF 69", A(80), WHITE, "mm")
    balls_row(d, W / 2 - 225, 880, 34, 90, {"W": (255, 40, 120), "*": (90, 40, 140)})
    T(d, (60, 50), "LIVE · AH CRICKET", A(44), (255, 60, 140))
    return img


# ---------------- 2. Newspaper / match-day poster ----------------
def newspaper():
    img = Image.new("RGB", (W, H), (238, 230, 210)); d = ImageDraw.Draw(img)
    r = random.Random(3)
    for _ in range(9000):
        x, y = r.randint(0, W), r.randint(0, H); c = r.randint(205, 235); d.point((x, y), (c, c - 8, c - 25))
    T(d, (W / 2, 70), "THE CRICKET TIMES  ·  LIVE EDITION", IB(30), (60, 50, 40), "mm")
    d.line((60, 105, W - 60, 105), fill=(40, 30, 20), width=4); d.line((60, 115, W - 60, 115), fill=(40, 30, 20), width=1)
    T(d, (60, 140), "MONDOL STRIKES TWICE!", A(150), (20, 15, 10))
    T(d, (64, 320), "Qeshile falls for 90, Jansen gone first ball — Bangladesh smell victory at Newlands", IM(40), (60, 50, 40))
    p = photo("Ripon Mondol", BOWL, 760, 560, gray=True); p = ImageEnhance.Contrast(p).enhance(1.3)
    img.paste(p, (60, 400)); d.rectangle((60, 400, 820, 960), outline=(20, 15, 10), width=4)
    T(d, (60, 975), "Ripon Mondol: 3 for 26 in 7.3 overs", IM(28), (60, 50, 40))
    x0 = 880
    T(d, (x0, 410), "SCORE", IK(30), (150, 30, 30))
    T(d, (x0, 450), "SA 185/6", A(170), (20, 15, 10))
    T(d, (x0, 650), "38.3 overs  ·  target 272", IB(40), (60, 50, 40))
    d.line((x0, 720, W - 60, 720), fill=(40, 30, 20), width=2)
    cols = [("NEED", "87 off 69"), ("REQ. RATE", "7.57"), ("WIN CHANCE", "BAN 84%")]
    for i, (k, s) in enumerate(cols):
        x = x0 + i * 340
        T(d, (x, 750), k, IK(26), (150, 30, 30)); T(d, (x, 790), s, A(64), (20, 15, 10))
    d.line((x0, 900, W - 60, 900), fill=(40, 30, 20), width=2)
    T(d, (x0, 925), "THIS OVER:  0   W   W   ·   NEXT BALL: HAT-TRICK", IB(36), (20, 15, 10))
    d.rectangle((W - 330, 30, W - 60, 92), fill=(190, 20, 30)); T(d, (W - 195, 61), "LIVE", A(44), WHITE, "mm")
    return img


# ---------------- 3. Wagon wheel / tactical board ----------------
def tactical():
    img = Image.new("RGB", (W, H), (12, 40, 28)); d = ImageDraw.Draw(img)
    for i in range(0, W, 60):
        d.rectangle((i, 0, i + 30, H), fill=(14, 46, 32))
    cx, cy, R = 700, 560, 440
    d.ellipse((cx - R, cy - R, cx + R, cy + R), fill=(26, 110, 60), outline=WHITE, width=5)
    d.ellipse((cx - 220, cy - 220, cx + 220, cy + 220), outline=(255, 255, 255), width=2)
    d.rectangle((cx - 18, cy - 70, cx + 18, cy + 70), fill=(220, 200, 150))
    r = random.Random(9)
    shots = [(r.uniform(0, 360), r.uniform(120, 440), r.choice(["1", "1", "2", "4", "4", "6", "0"])) for _ in range(40)]
    for ang, dist, rr in shots:
        a = math.radians(ang); x, y = cx + dist * math.cos(a), cy + dist * math.sin(a)
        col = {"4": (0, 170, 255), "6": (255, 170, 0)}.get(rr, (240, 240, 240))
        d.line((cx, cy - 50, x, y), fill=col, width=4 if rr in "46" else 2)
    T(d, (cx, 60), "STUBBS · WHERE HIS RUNS WENT", IK(34), WHITE, "mm")
    d.rounded_rectangle((1220, 60, W - 60, 1020), 30, fill=(6, 20, 14))
    T(d, (1260, 100), "LIVE · AH CRICKET", IK(30), (255, 80, 80))
    T(d, (1260, 160), "SA", A(90), SA_Y); T(d, (1400, 160), "185/6", A(130), WHITE)
    T(d, (1260, 320), "38.3 OVERS · NEED 87 OFF 69", IB(32), (180, 220, 200))
    p = circ(photo("Tristan Stubbs", BAT, 200, 200), SA_Y); img.paste(p, (1260, 400), p)
    T(d, (1490, 430), "STUBBS", A(70)); T(d, (1490, 520), "27 (31) · 1×4 1×6", IB(34), SA_Y)
    p = circ(photo("Ripon Mondol", BOWL, 200, 200), BD_R); img.paste(p, (1260, 650), p)
    T(d, (1490, 680), "MONDOL", A(70)); T(d, (1490, 770), "3-26 (7.3)", IB(34), (255, 120, 120))
    balls_row(d, 1300, 950, 32, 82)
    for k, (lab, col) in enumerate([("FOUR", (0, 170, 255)), ("SIX", (255, 170, 0)), ("OTHER", (240, 240, 240))]):
        d.line((90 + k * 220, 1030, 140 + k * 220, 1030), fill=col, width=6); T(d, (150 + k * 220, 1030), lab, IB(26), anchor="lm")
    return img


# ---------------- 4. Fight card (batter vs bowler) ----------------
def fightcard():
    img = Image.new("RGB", (W, H), INK); d = ImageDraw.Draw(img)
    d.polygon([(0, 0), (1060, 0), (860, H), (0, H)], fill=SA_G)
    d.polygon([(1060, 0), (W, 0), (W, H), (860, H)], fill=BD_R)
    for i, (nm, tm, x, side) in enumerate([("Tristan Stubbs", BAT, -40, "right"), ("Ripon Mondol", BOWL, W - 860, "left")]):
        p = photo(nm, tm, 900, 1080); p = ImageEnhance.Contrast(p).enhance(1.2)
        img.paste(p, (x, 0), fade(900, 1080, side, 300))
    d = ImageDraw.Draw(img)
    T(d, (W / 2, 520), "VS", A(300), GOLD, "mm", stroke_width=10, stroke_fill=INK)
    T(d, (W / 2, 80), "THE DUEL", A(90), WHITE, "mm", stroke_width=5, stroke_fill=INK)
    for x, nm, l in ((300, "STUBBS", "27 (31)"), (W - 300, "MONDOL", "3-26")):
        T(d, (x, 820), nm, A(130), WHITE, "mm", stroke_width=6, stroke_fill=INK)
        T(d, (x, 930), l, A(80), GOLD, "mm", stroke_width=5, stroke_fill=INK)
    d.rounded_rectangle((W / 2 - 330, 960, W / 2 + 330, 1050), 20, fill=INK)
    T(d, (W / 2, 1005), "SA 185/6 · NEED 87 OFF 69", A(48), WHITE, "mm")
    d.rounded_rectangle((40, 40, 230, 110), 16, fill=(220, 20, 30)); T(d, (135, 75), "LIVE", A(46), anchor="mm")
    T(d, (W / 2, 690), "HAT-TRICK BALL NEXT", IK(40), WHITE, "mm", stroke_width=4, stroke_fill=INK)
    return img


# ---------------- 5. Minimal white ----------------
def minimal():
    img = Image.new("RGB", (W, H), (246, 246, 244)); d = ImageDraw.Draw(img)
    T(d, (120, 110), "South Africa", IB(46), (20, 20, 20)); T(d, (120, 170), "chasing 272 · 3rd ODI · Newlands", IM(34), (130, 130, 130))
    T(d, (100, 230), "185", A(420), (15, 15, 15)); T(d, (720, 400), "/6", A(200), (190, 30, 40))
    T(d, (120, 760), "38.3 overs", IB(48), (120, 120, 120))
    d.line((1150, 120, 1150, 960), fill=(220, 220, 220), width=3)
    rows = [("Need", "87 runs"), ("Balls left", "69"), ("Required rate", "7.57"), ("Win chance", "SA 16%")]
    for i, (k, s) in enumerate(rows):
        T(d, (1220, 130 + i * 150), k, IM(34), (140, 140, 140)); T(d, (1220, 170 + i * 150), s, IB(64), (20, 20, 20))
    d.rounded_rectangle((1220, 760, 1820, 780), 10, fill=(225, 225, 225)); d.rounded_rectangle((1220, 760, 1316, 780), 10, fill=SA_G)
    T(d, (120, 880), "Mondol  3-26", IB(44), (190, 30, 40)); T(d, (560, 880), "Stubbs  27 (31)", IB(44), (20, 20, 20))
    balls_row(d, 1250, 900, 30, 80, {"W": (190, 30, 40), "*": (40, 40, 40)}, empty=(200, 200, 200))
    d.ellipse((120, 990, 140, 1010), fill=(220, 30, 40)); T(d, (155, 1000), "LIVE  ·  AH CRICKET", IB(30), (60, 60, 60), "lm")
    return img


# ---------------- 6. Cinematic full-bleed ----------------
def cinematic():
    p = photo("Ripon Mondol", BOWL, W, H); p = ImageEnhance.Brightness(p.filter(ImageFilter.GaussianBlur(1))).enhance(0.75)
    img = p.copy(); d = ImageDraw.Draw(img)
    grad = Image.linear_gradient("L").resize((W, 520)); img.paste(INK, (0, H - 520), grad)
    d.rectangle((0, 0, W, 90), fill=(0, 0, 0)); d.rectangle((0, H - 90, W, H), fill=(0, 0, 0))
    T(d, (100, 620), "RIPON MONDOL", A(150), WHITE)
    T(d, (104, 800), "TWO IN TWO. ON A HAT-TRICK.", IB(56), GOLD)
    T(d, (W / 2, H - 45), "“" + LINE + "”", IM(34), (230, 230, 230), "mm")
    d.rounded_rectangle((W - 620, 640, W - 100, 880), 24, fill=(0, 0, 0, 160))
    T(d, (W - 580, 690), "SA 185/6", A(90)); T(d, (W - 580, 820), "38.3 OV  ·  NEED 87 OFF 69", IB(30), (200, 200, 200))
    T(d, (100, 45), "LIVE", A(40), (255, 60, 60), "lm"); T(d, (W - 100, 45), "AH CRICKET", A(40), WHITE, "rm")
    return img


# ---------------- 7. Retro stadium scoreboard ----------------
def retro():
    img = Image.new("RGB", (W, H), (30, 34, 30)); d = ImageDraw.Draw(img)
    d.rectangle((60, 60, W - 60, H - 60), fill=(8, 10, 8), outline=(120, 110, 70), width=12)
    def dots(x, y, text, size, col=(255, 200, 40)):
        lay = Image.new("L", (W, H), 0); ImageDraw.Draw(lay).text((x, y), text, font=A(size), fill=255)
        grid = Image.new("L", (W, H), 0); gd = ImageDraw.Draw(grid)
        st_ = max(6, size // 18)
        for yy in range(y - 10, y + int(size * 1.3), st_):
            for xx in range(x - 10, min(W, x + int(len(text) * size * 0.7)), st_):
                gd.ellipse((xx, yy, xx + st_ - 2, yy + st_ - 2), fill=255)
        mask = ImageChops.multiply(lay, grid)
        img.paste(col, (0, 0), mask)
    dots(120, 110, "SOUTH AFRICA", 90, (240, 240, 240)); dots(1300, 110, "BAN 271/9", 90, (240, 240, 240))
    dots(120, 260, "185", 300); dots(620, 260, "6", 300, (255, 80, 60)); dots(900, 330, "OVERS 38.3", 110, (120, 255, 120))
    dots(120, 650, "STUBBS   27", 80); dots(120, 760, "VUUREN    0", 80)
    dots(1000, 650, "MONDOL 3-26", 80, (255, 120, 100)); dots(1000, 760, "NEED 87 / 69", 80, (120, 255, 120))
    dots(120, 890, "LAST OVER  0 W W  ·  HAT-TRICK BALL", 70, (255, 200, 40))
    d.rectangle((W - 330, 80, W - 90, 90), fill=(255, 40, 40))
    return img


# ---------------- 8. Momentum wave ----------------
def momentum():
    img = Image.new("RGB", (W, H), (6, 10, 30)); d = ImageDraw.Draw(img)
    x0, x1, y0, y1 = 100, W - 100, 200, 860
    top = 300
    for n, col in ((1, BD_R), (2, (150, 230, 60))):
        pts = [(x0 + (x1 - x0) * (i + 1) / 50, y1 - (y1 - y0) * r / top) for i, r in enumerate(WORM.get(n, []))]
        if len(pts) > 1:
            poly = [(x0, y1)] + pts + [(pts[-1][0], y1)]
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0)); ImageDraw.Draw(lay).polygon(poly, fill=col + (70,))
            img.paste(lay, (0, 0), lay); d = ImageDraw.Draw(img)
            d.line(pts, fill=col, width=7)
            ex, ey = pts[-1]; d.ellipse((ex - 14, ey - 14, ex + 14, ey + 14), fill=WHITE)
    for k in range(0, 51, 10):
        x = x0 + (x1 - x0) * k / 50; T(d, (x, y1 + 30), str(k), IB(26), (140, 150, 190), "mm")
    for (wk, runs, who, sc) in v["fow"]:
        cum = WORM[2]; i = next((j for j, c in enumerate(cum) if c >= runs), len(cum) - 1)
        x, y = x0 + (x1 - x0) * (i + 1) / 50, y1 - (y1 - y0) * runs / top
        d.ellipse((x - 12, y - 12, x + 12, y + 12), fill=(255, 40, 60)); T(d, (x, y - 40), who.split()[-1].upper(), IK(22), (255, 150, 150), "mm")
    T(d, (100, 60), "THE CHASE", A(90)); T(d, (520, 105), "SA 185/6 (38.3) chasing BAN 271/9", IB(40), (190, 200, 230), "lm")
    d.rounded_rectangle((W - 560, 40, W - 100, 170), 24, fill=(220, 40, 60)); T(d, (W - 330, 105), "NEED 87 OFF 69", A(64), anchor="mm")
    T(d, (100, 950), "SA", A(60), (150, 230, 60)); T(d, (190, 950), "16%", A(60))
    d.rounded_rectangle((330, 965, W - 330, 1005), 20, fill=BD_R); d.rounded_rectangle((330, 965, 330 + int((W - 660) * 0.16), 1005), 20, fill=(150, 230, 60))
    T(d, (W - 300, 950), "84%", A(60)); T(d, (W - 160, 950), "BAN", A(60), BD_R)
    return img


# ---------------- 9. Truck-art festival (desi) ----------------
def truckart():
    img = Image.new("RGB", (W, H), (250, 210, 40)); d = ImageDraw.Draw(img)
    cols = [(230, 30, 90), (20, 160, 90), (30, 90, 220), (250, 120, 0), (140, 30, 170)]
    for i in range(0, W, 60):                                # zig-zag borders
        c = cols[(i // 60) % 5]
        d.polygon([(i, 0), (i + 30, 50), (i + 60, 0)], fill=c); d.polygon([(i, H), (i + 30, H - 50), (i + 60, H)], fill=c)
    for j in range(0, H, 60):
        c = cols[(j // 60) % 5]
        d.polygon([(0, j), (50, j + 30), (0, j + 60)], fill=c); d.polygon([(W, j), (W - 50, j + 30), (W, j + 60)], fill=c)
    d.rounded_rectangle((90, 80, W - 90, H - 80), 60, fill=(30, 20, 60), outline=(250, 210, 40), width=10)
    for k in range(14):                                       # little flowers
        x, y = 140 + k * 125, 130
        for a in range(6):
            aa = math.radians(a * 60); d.ellipse((x + 18 * math.cos(aa) - 10, y + 18 * math.sin(aa) - 10, x + 18 * math.cos(aa) + 10, y + 18 * math.sin(aa) + 10), fill=cols[(k + a) % 5])
        d.ellipse((x - 8, y - 8, x + 8, y + 8), fill=(250, 210, 40))
    p = circ(photo("Ripon Mondol", BOWL, 420, 420), (250, 210, 40), 14); img.paste(p, (160, 260), p)
    T(d, (380, 720), "MONDOL 3-26", A(70), (250, 210, 40), "mm")
    T(d, (1200, 260), "SA  185/6", A(170), WHITE, "mm", stroke_width=6, stroke_fill=(230, 30, 90))
    T(d, (1200, 420), "38.3 OVERS  ·  NEED 87 OFF 69", IK(46), (120, 255, 180), "mm")
    d.rounded_rectangle((780, 520, 1620, 660), 70, fill=(230, 30, 90)); T(d, (1200, 590), "HAT-TRICK BALL!", A(90), anchor="mm")
    balls_row(d, 990, 760, 36, 90, {"W": (230, 30, 90), "*": (30, 90, 220)}, empty=(250, 210, 40))
    T(d, (1200, 880), "LIVE  ·  AH CRICKET", A(56), (250, 210, 40), "mm")
    return img


# ---------------- 10. Esports HUD ----------------
def esports():
    img = crowd(0.3, 14); d = ImageDraw.Draw(img)
    def panel(box, col=(10, 14, 30), edge=(0, 230, 255)):
        x0, y0, x1, y1 = box
        d.polygon([(x0 + 30, y0), (x1, y0), (x1, y1 - 30), (x1 - 30, y1), (x0, y1), (x0, y0 + 30)], fill=col)
        d.line([(x0 + 30, y0), (x1, y0), (x1, y1 - 30)], fill=edge, width=4)
    # tug of war at the top
    panel((60, 40, W - 60, 190))
    flag_sa, flag_bd = flag(BAT, 130, 86), flag(BOWL, 130, 86)
    img.paste(flag_sa, (100, 72)); img.paste(flag_bd, (W - 230, 72))
    T(d, (260, 115), "SA", A(80), (150, 230, 60), "lm"); T(d, (W - 260, 115), "BAN", A(80), BD_R, "rm")
    x0, x1 = 420, W - 420
    d.rectangle((x0, 95, x1, 135), fill=BD_R); d.rectangle((x0, 95, x0 + int((x1 - x0) * 0.16), 135), fill=(150, 230, 60))
    T(d, (W / 2, 70), "WIN PREDICTOR  16% — 84%", IK(26), (0, 230, 255), "mm"); T(d, (W / 2, 165), "185/6 · 38.3 OV · NEED 87 OFF 69", IB(30), anchor="mm")
    # player cards like game characters
    for i, (nm, tm, lab, stats, col) in enumerate([("Tristan Stubbs", BAT, "BATTER", [("RUNS", 27, 100), ("SR", 87, 200), ("BALLS", 31, 120)], (150, 230, 60)),
                                                    ("Ripon Mondol", BOWL, "BOWLER", [("WKTS", 3, 5), ("ECON", 3.5, 10), ("DOTS", 26, 45)], BD_R)]):
        bx = 60 if i == 0 else W - 660
        panel((bx, 240, bx + 600, 1000), edge=col)
        p = photo(nm, tm, 560, 420); img.paste(p, (bx + 20, 270), fade(560, 420, "bottom", 160))
        d = ImageDraw.Draw(img)
        T(d, (bx + 40, 690), lab, IK(26), col); T(d, (bx + 40, 720), nm.split()[-1].upper(), A(80))
        for k, (s, val, mx) in enumerate(stats):
            y = 840 + k * 50
            T(d, (bx + 40, y), s, IK(24), (180, 190, 220), "lm")
            d.rectangle((bx + 150, y - 12, bx + 500, y + 12), fill=(40, 46, 70)); d.rectangle((bx + 150, y - 12, bx + 150 + int(350 * min(1, val / mx)), y + 12), fill=col)
            T(d, (bx + 520, y), str(val), IK(26), anchor="lm")
    panel((720, 260, 1200, 760), edge=(255, 60, 90))
    T(d, (960, 330), "KILL FEED", IK(28), (255, 60, 90), "mm")
    feed = [("MONDOL", "QESHILE 90"), ("MONDOL", "JANSEN 0"), ("MIRAZ", "FORTUIN 40"), ("TASKIN", "BREVIS 2")]
    for k, (a, b) in enumerate(feed):
        y = 400 + k * 85
        T(d, (760, y), a, A(40), BD_R, "lm"); T(d, (960, y), "X", A(40), WHITE, "mm"); T(d, (1170, y), b, A(40), (150, 230, 60), "rm")
    panel((720, 800, 1200, 1000), edge=GOLD)
    T(d, (960, 845), "THIS OVER", IK(26), GOLD, "mm"); balls_row(d, 790, 930, 30, 68)
    return img


ALL = [("01-neon-arcade", neon), ("02-newspaper", newspaper), ("03-wagon-wheel", tactical), ("04-fight-card", fightcard),
       ("05-minimal-white", minimal), ("06-cinematic", cinematic), ("07-retro-scoreboard", retro),
       ("08-momentum-wave", momentum), ("09-truck-art", truckart), ("10-esports-hud", esports)]
thumbs = []
for name, fn in ALL:
    try:
        im = fn()
        im.save(f"{OUT}/{name}.jpg", quality=90)
        thumbs.append((name, im.resize((640, 360))))
        print("ok", name)
    except Exception as e:
        import traceback; traceback.print_exc()
sheet = Image.new("RGB", (640 * 2 + 30, 400 * 5 + 10), (12, 12, 18)); sd = ImageDraw.Draw(sheet)
for i, (name, t) in enumerate(thumbs):
    x, y = 10 + (i % 2) * 650, 10 + (i // 2) * 400
    sheet.paste(t, (x, y)); sd.text((x, y + 366), name.replace("-", " ").upper(), font=IK(22), fill=(255, 220, 80))
sheet.save(f"{OUT}/all-10.jpg", quality=88)
