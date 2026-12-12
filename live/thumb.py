"""YouTube thumbnail for a live match (1920x1080): two star players, BIG team codes, LIVE badge and the live score.

    make(info, score_line, players, out_path)
info: the match info from espn.Match.load_info()
score_line: e.g. "BAN 245/6 (45 ov)" or "" before the start
players: [(name, team[, tag]), ...], one star per side (left = first team); tag e.g. "102 RUNS" or "3 WKTS"
"""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from bot import players as PL
from bot.util import ASSETS, font

W, H = 1920, 1080
RED = (230, 30, 45)
YELLOW = (255, 210, 0)
WHITE = (255, 255, 255)
TEAM_RGB = {"south africa": (0, 122, 77), "bangladesh": (0, 106, 78), "pakistan": (1, 102, 51),
            "india": (0, 87, 184), "australia": (255, 205, 0), "england": (0, 36, 125),
            "new zealand": (20, 20, 20), "sri lanka": (0, 45, 114), "afghanistan": (0, 56, 168),
            "west indies": (122, 0, 25), "ireland": (0, 150, 70), "zimbabwe": (200, 30, 30)}
SECOND = {"bangladesh": (220, 30, 50), "south africa": (255, 184, 28), "pakistan": (255, 255, 255),
          "india": (255, 140, 0), "australia": (0, 100, 60), "england": (200, 16, 46)}


def _rgb(team):
    name = (team.get("name") or "").lower()
    if name in TEAM_RGB:
        return TEAM_RGB[name]
    c = (team.get("color") or "").lstrip("#")
    if len(c) == 6:
        return tuple(int(c[i:i + 2], 16) for i in (0, 2, 4))
    return (30, 60, 120)


def _text(d, xy, text, f, fill=WHITE, stroke=0, stroke_fill=(0, 0, 0), anchor="la"):
    d.text(xy, text, font=f, fill=fill, stroke_width=stroke, stroke_fill=stroke_fill, anchor=anchor)


def _fit(d, text, weight, size, max_w):
    while size > 20 and d.textlength(text, font=font(weight, size)) > max_w:
        size -= 4
    return font(weight, size)


def _cutout(name, team, h, fetch=True):
    """The player cut out of his photo's background, scaled to height h (head and shoulders), or None."""
    try:
        from bot import cutout
        path, _ = PL.get(name, team, fetch=fetch)
        if not path:
            return None
        im = cutout.get(name, path, make_now=True)
        if im is None:
            return None
        box = im.getchannel("A").point(lambda v: 255 if v > 40 else 0).getbbox()
        if not box or (box[3] - box[1]) < 200:
            return None
        x0, y0, x1, y1 = box
        y1 = min(y1, y0 + int((x1 - x0) * 1.15))   # head and upper body only (drops desk / TV captions below)
        im = im.crop((x0, y0, x1, y1))
        im = ImageEnhance.Contrast(ImageEnhance.Color(im).enhance(1.15)).enhance(1.08)
        im = im.resize((int(im.width * h / im.height), h), Image.LANCZOS)
        fade = int(h * 0.22)                       # melt the bottom away (hides captions and crop edges)
        g = Image.linear_gradient("L").resize((im.width, fade)).transpose(Image.FLIP_TOP_BOTTOM)
        a = im.getchannel("A")
        a.paste(ImageChopsMul(a.crop((0, h - fade, im.width, h)), g), (0, h - fade))
        im.putalpha(a)
        return im
    except Exception:
        return None


def _player(name, team, w, h, flip=False, fetch=True):
    img, real = PL.photo_or_card(name, team, fetch=fetch)
    if not real:
        return None, None            # no real photo: leave the side to the team colours
    img = ImageOps.fit(img, (w, h), centering=(0.5, 0.25))
    img = ImageEnhance.Contrast(ImageEnhance.Color(img).enhance(1.15)).enhance(1.08)
    # fade the inner edge and the top so the photo melts into the background
    m = Image.new("L", (w, h), 255)
    md = ImageDraw.Draw(m)
    fade = 200
    for i in range(fade):
        a = int(255 * (1 - i / fade))
        x = w - fade + i if not flip else fade - 1 - i
        md.line((x, 0, x, h), fill=a)
    top = Image.linear_gradient("L").resize((w, 80))
    m.paste(ImageChopsMul(m.crop((0, 0, w, 80)), top), (0, 0))
    return img.convert("RGBA"), m


def ImageChopsMul(a, b):
    from PIL import ImageChops
    return ImageChops.multiply(a, b)


def _logo(url, size, name=""):
    """Team / tournament logo (own file in assets/logos, the score feed's, or Wikipedia's), fitted in size x size."""
    import re
    from live import logos as LG
    name = re.sub(r"\s*\b(19|20)\d\d(/\d+)?\b.*$", "", name or "").strip()
    try:
        im = LG.get(url or None, name) if (url or name) else None
    except Exception:
        im = None
    if im is None:
        return None
    im = im.copy()
    im.thumbnail((size, size), Image.LANCZOS)
    if im.width < size and im.height < size:        # small file: scale up to the box
        k = size / max(im.width, im.height)
        im = im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS)
    return im


def _crest(code, color, size=250):
    """A shield in the team colour with the team code, for a team whose logo we do not have."""
    im = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = size * 0.82
    x0, x1 = (size - w) / 2, (size + w) / 2
    shield = [(x0, 8), (x1, 8), (x1, size * 0.55), (size / 2, size - 8), (x0, size * 0.55)]
    d.polygon(shield, fill=YELLOW)
    inner = [(x0 + 14, 22), (x1 - 14, 22), (x1 - 14, size * 0.53), (size / 2, size - 30), (x0 + 14, size * 0.53)]
    d.polygon(inner, fill=tuple(color))
    f = _fit(d, code, "anton", 110, w - 50)
    _text(d, (size / 2, size * 0.42), code, f, WHITE, 5, (0, 0, 0), "mm")
    return im


def _glow(im, color=(255, 255, 255), r=14):
    """The logo on a soft light halo so dark logos still show on a dark background."""
    pad = r * 3
    out = Image.new("RGBA", (im.width + 2 * pad, im.height + 2 * pad), (0, 0, 0, 0))
    a = Image.new("L", out.size, 0)
    a.paste(im.split()[3], (pad, pad))
    a = a.filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(r))
    out.paste(Image.new("RGBA", out.size, color + (255,)), (0, 0), a.point(lambda v: int(v * 0.85)))
    out.alpha_composite(im, (pad, pad))
    return out


def _pkt(iso):
    """'TODAY 7:30 PM PKT' style start time for the Pakistani audience."""
    import datetime as dt
    try:
        t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(dt.timezone(dt.timedelta(hours=5)))
    except Exception:
        return ""
    return t.strftime("%a %d %b  %I:%M %p PKT").upper().replace(" 0", " ")


def make(info, score_line, players, out_path, label=None, channel="AH CRICKET", fetch=True, sub=None):
    """Thumbnail in the style set by THUMB_STYLE (v4 default: big cut-out faces, giant LIVE; v3: the old one)."""
    style = os.environ.get("THUMB_STYLE", "v5")
    if style == "v5":
        try:
            return make_v5(info, score_line, players, out_path, label, channel, fetch, sub)
        except Exception as e:
            print(f"thumb v5 failed ({e}), using v4")
    if style in ("v4", "v5"):
        try:
            return make_v4(info, score_line, players, out_path, label, channel, fetch, sub)
        except Exception as e:
            print(f"thumb v4 failed ({e}), using v3")
    return make_v3(info, score_line, players, out_path, label, channel, fetch)


def _bg(c1, c2):
    try:
        bg = Image.open(os.path.join(ASSETS, "venues", "night-crowd.jpg")).convert("RGB")
        bg = ImageOps.fit(bg, (W, H)).filter(ImageFilter.GaussianBlur(4))
        bg = ImageEnhance.Brightness(bg).enhance(0.6)
    except Exception:
        bg = Image.new("RGB", (W, H), (10, 15, 30))
    left = Image.new("RGB", (W, H), c1)
    right = Image.new("RGB", (W, H), c2)
    m = Image.new("L", (W, H), 0)
    ImageDraw.Draw(m).polygon([(W * 0.56, 0), (W, 0), (W, H), (W * 0.44, H)], fill=255)
    tint = Image.composite(right, left, m)
    canvas = Image.blend(bg, tint, 0.55)
    # light in the middle, darker at the edges
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse((-W * 0.1, -H * 0.3, W * 1.1, H * 1.2), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(150))
    return Image.composite(canvas, Image.new("RGB", (W, H), (0, 0, 0)), vig).convert("RGBA")


def _rim(im, color=(255, 255, 255), r=7):
    """White outline + soft glow round a cut-out so it pops off the background."""
    a = im.getchannel("A")
    big = a.filter(ImageFilter.MaxFilter(r * 2 + 1))
    out = Image.new("RGBA", (im.width, im.height), (0, 0, 0, 0))
    glow = Image.new("RGBA", im.size, color + (0,))
    glow.putalpha(big.filter(ImageFilter.GaussianBlur(r * 2)).point(lambda v: int(v * 0.7)))
    out.alpha_composite(glow)
    rim = Image.new("RGBA", im.size, color + (0,))
    rim.putalpha(big)
    out.alpha_composite(rim)
    out.alpha_composite(im)
    return out


def _figure(team_rgb, h, bowler=False):
    """No photo: the 3D player figure from the live screen, as a team-colour silhouette."""
    p = os.path.join(os.path.dirname(ASSETS), "assets", "figures", "bowler.png" if bowler else "batter_shot.png")
    if not os.path.exists(p):
        p = os.path.join(ASSETS, "figures", "bowler.png" if bowler else "batter_shot.png")
    fig = Image.open(p).convert("RGBA")
    fig = fig.resize((int(fig.width * h / fig.height), h), Image.LANCZOS)
    a = fig.getchannel("A")
    lum = ImageOps.autocontrast(ImageOps.grayscale(fig.convert("RGB")), cutoff=2)
    dark = tuple(int(c * 0.22) for c in team_rgb)
    mid = tuple(min(255, int(c * 0.85 + 30)) for c in team_rgb)
    body = ImageOps.colorize(lum, black=dark, mid=mid, white=(255, 250, 235), midpoint=110).convert("RGBA")
    body.putalpha(a)
    return body


def _burst(size, color, rays=18):
    """Soft light rays from the centre (behind the players)."""
    w, h = size
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    import math
    cx, cy = w // 2, int(h * 0.42)
    for i in range(rays):
        a0 = 2 * math.pi * i / rays
        a1 = a0 + math.pi / rays * 0.55
        R = w
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1), cy + R * math.sin(a1))], fill=70)
    m = m.filter(ImageFilter.GaussianBlur(6))
    glow = Image.new("L", (w, h), 0)
    ImageDraw.Draw(glow).ellipse((cx - 520, cy - 420, cx + 520, cy + 420), fill=200)
    glow = glow.filter(ImageFilter.GaussianBlur(160))
    from PIL import ImageChops
    m = ImageChops.add(m, glow)
    out = Image.new("RGBA", (w, h), color + (0,))
    out.putalpha(m)
    return out


def make_v5(info, score_line, players, out_path, label=None, channel="AH CRICKET", fetch=True, sub=None):
    """1920x1080, built to stop the scroll on a phone: two huge players with glowing team-colour rims facing off,
    a light burst between them, one giant line "PAK vs IND", a red LIVE badge and one short label. No clutter,
    no local time (international audience)."""
    teams = info.get("teams", [])[:2]
    c1, c2 = _rgb(teams[0]), _rgb(teams[1])
    if sum(abs(a - b) for a, b in zip(c1, c2)) < 120:
        c2 = SECOND.get((teams[1].get("name") or "").lower(), (200, 30, 50))
    a1 = (teams[0].get("abbr") or teams[0]["name"][:3]).upper()
    a2 = (teams[1].get("abbr") or teams[1]["name"][:3]).upper()
    canvas = _bg(c1, c2)
    canvas = Image.alpha_composite(canvas, Image.new("RGBA", (W, H), (0, 0, 0, 70)))
    canvas.alpha_composite(_burst((W, H), (255, 236, 170)))
    # a lightning seam between the two colours
    d = ImageDraw.Draw(canvas)
    seam = [(W * 0.56, 0), (W * 0.505, H * 0.38), (W * 0.535, H * 0.40), (W * 0.47, H * 0.75), (W * 0.50, H * 0.76), (W * 0.44, H)]
    lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(lay).line(seam, fill=(255, 255, 255, 255), width=10, joint="curve")
    gl = lay.filter(ImageFilter.GaussianBlur(18))
    canvas.alpha_composite(gl); canvas.alpha_composite(gl); canvas.alpha_composite(lay)

    tags = []
    for i, pl in enumerate(players[:2]):
        name, team = pl[0], pl[1]
        side = 0 if team == teams[0].get("name") else 1 if team == teams[1].get("name") else i
        col = c1 if side == 0 else c2
        cut = _cutout(name, team, 1000, fetch=fetch)
        if cut is None:
            cut = _figure(col, 980, bowler=(side == 1))
        if cut.width > 900:
            cut = cut.crop(((cut.width - 900) // 2, 0, (cut.width + 900) // 2, cut.height))
        glowc = tuple(min(255, int(v * 0.4 + 160)) for v in col)
        cut = _rim(cut, glowc, 10)
        x = -40 if side == 0 else W - cut.width + 40
        canvas.alpha_composite(cut, (x, H - cut.height + 10))
        tags.append((side, name.split()[-1].upper(), (pl[2] if len(pl) > 2 else "") or ""))
    d = ImageDraw.Draw(canvas)
    cx = W // 2
    # LIVE badge, top centre
    f = font("anton", 120)
    tw = d.textlength("LIVE", font=f)
    bw, bh = tw + 150, 150
    x0, y0 = cx - bw / 2, 40
    badge = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    bd = ImageDraw.Draw(badge)
    bd.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 30, fill=(230, 20, 40, 255))
    canvas.alpha_composite(badge.filter(ImageFilter.GaussianBlur(22)))
    canvas.alpha_composite(badge)
    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle((x0, y0, x0 + bw, y0 + bh), 30, outline=WHITE, width=6)
    d.ellipse((x0 + 34, y0 + bh / 2 - 24, x0 + 82, y0 + bh / 2 + 24), fill=WHITE)
    _text(d, (x0 + 105 + tw / 2, y0 + bh / 2 + 4), "LIVE", f, WHITE, anchor="mm")
    # the one big line
    big = f"{a1} vs {a2}"
    fb = _fit(d, big, "anton", 300, 1250)
    yb = H - 210
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((cx + 12, yb + 16), big, font=fb, fill=(0, 0, 0, 220), anchor="mm")
    canvas.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)))
    d = ImageDraw.Draw(canvas)
    _text(d, (cx, yb), big, fb, YELLOW, 16, (0, 0, 0), "mm")
    # short label above it (match / state), white pill
    lab = ((sub or score_line or label or info.get("description") or info.get("format") or "") + "").upper().strip()
    if lab:
        fl = _fit(d, lab, "anton", 70, 900)
        lw = d.textlength(lab, font=fl) + 70
        yl = yb - 205
        d.rounded_rectangle((cx - lw / 2, yl - 50, cx + lw / 2, yl + 50), 50, fill=WHITE)
        _text(d, (cx, yl + 2), lab, fl, (10, 10, 10), anchor="mm")
    # player tags: small angled badges near the shoulders
    for side, nm, tg in tags:
        if not tg:
            continue
        txt = tg.upper()
        ft = font("anton", 70)
        tw = d.textlength(txt, font=ft) + 60
        tag = Image.new("RGBA", (int(tw) + 20, 120), (0, 0, 0, 0))
        td = ImageDraw.Draw(tag)
        td.rounded_rectangle((10, 10, tw + 10, 110), 18, fill=YELLOW, outline=(0, 0, 0), width=6)
        td.text(((tw + 20) / 2, 62), txt, font=ft, fill=(10, 10, 10), anchor="mm")
        tag = tag.rotate(6 if side == 0 else -6, expand=True, resample=Image.BICUBIC)
        canvas.alpha_composite(tag, (60 if side == 0 else W - tag.width - 60, 300))
    d = ImageDraw.Draw(canvas)
    _text(d, (W - 30, 50), channel, font("bold", 38), WHITE, 5, (0, 0, 0), "ra")
    canvas.convert("RGB").save(out_path, quality=90, subsampling=0)
    if os.path.getsize(out_path) > 1_900_000:
        canvas.convert("RGB").save(out_path, quality=80)
    return out_path


def make_v4(info, score_line, players, out_path, label=None, channel="AH CRICKET", fetch=True, sub=None):
    """1920x1080: two huge cut-out players on their team colours, giant LIVE, team codes and logos in the centre,
    match label, start time or score, a team-colour name bar under each player. Reads at phone size."""
    teams = info.get("teams", [])[:2]
    c1, c2 = _rgb(teams[0]), _rgb(teams[1])
    if sum(abs(a - b) for a, b in zip(c1, c2)) < 120:
        c2 = SECOND.get((teams[1].get("name") or "").lower(), (200, 30, 50))
    canvas = _bg(c1, c2)
    d = ImageDraw.Draw(canvas)
    a1 = (teams[0].get("abbr") or teams[0]["name"][:3]).upper()
    a2 = (teams[1].get("abbr") or teams[1]["name"][:3]).upper()

    plates = []
    for i, pl in enumerate(players[:2]):
        name, team = pl[0], pl[1]
        side = 0 if team == teams[0].get("name") else 1 if team == teams[1].get("name") else i
        cut = _cutout(name, team, 900, fetch=fetch)
        if cut is not None:
            if cut.width > 820:
                cut = cut.crop(((cut.width - 820) // 2, 0, (cut.width + 820) // 2, cut.height))
            cut = _rim(cut)          # never mirrored: shirt sponsors and logos would read backwards
            x = 10 if side == 0 else W - cut.width - 10
            canvas.alpha_composite(cut, (x + (-30 if side == 0 else 30), H - cut.height - 70))
        else:
            img, mask = _player(name, team, 700, 930, flip=(side == 1), fetch=fetch)
            if img is not None:
                canvas.paste(img, (-20 if side == 0 else W - 680, H - 930 - 150), mask)
            else:
                continue
        plates.append((side, name.split()[-1].upper(), (pl[2] if len(pl) > 2 else "") or ""))
    d = ImageDraw.Draw(canvas)

    cx = W // 2
    # giant LIVE
    f = font("anton", 230)
    _text(d, (cx + 40, 150), "LIVE", f, RED, 14, WHITE, "mm")
    tw = d.textlength("LIVE", font=f)
    r = 34
    d.ellipse((cx + 40 - tw / 2 - 30 - 2 * r, 150 - r, cx + 40 - tw / 2 - 30, 150 + r), fill=RED, outline=WHITE, width=8)

    # codes band in the two team colours
    y0, y1 = 290, 420
    d.rectangle((cx - 380, y0, cx, y1), fill=c1)
    d.rectangle((cx, y0, cx + 380, y1), fill=c2)
    d.rectangle((cx - 380, y0, cx + 380, y1), outline=WHITE, width=6)
    fc = _fit(d, a1 if len(a1) > len(a2) else a2, "anton", 120, 280)
    _text(d, (cx - 190 - 20, (y0 + y1) // 2), a1, fc, WHITE, 6, (0, 0, 0), "mm")
    _text(d, (cx + 190 + 20, (y0 + y1) // 2), a2, fc, WHITE, 6, (0, 0, 0), "mm")
    _text(d, (cx, (y0 + y1) // 2), "V", font("anton", 110), YELLOW, 7, (0, 0, 0), "mm")

    # logos row on a dark panel
    y0, y1 = 430, 640
    d.rectangle((cx - 380, y0, cx + 380, y1), fill=(8, 14, 40))
    for i, t in enumerate(teams):
        lx = cx + (-250 if i == 0 else 250)
        im = _logo(t.get("logo"), 190, t.get("name", ""))
        if im is None:
            fl = PL.flag(t.get("name"))
            im = ImageOps.fit(fl, (200, 134)).convert("RGBA") if fl is not None else \
                _crest(a1 if i == 0 else a2, c1 if i == 0 else c2, 190)
        if im is not None:
            canvas.alpha_composite(im, (int(lx - im.width / 2), int((y0 + y1) / 2 - im.height / 2)))
    lg = _logo(info.get("league_logo"), 150, info.get("league", ""))
    d = ImageDraw.Draw(canvas)
    if lg is not None:
        bw, bh = lg.width + 30, lg.height + 30
        d.rounded_rectangle((cx - bw / 2, (y0 + y1) / 2 - bh / 2, cx + bw / 2, (y0 + y1) / 2 + bh / 2), 22, fill=WHITE)
        canvas.alpha_composite(lg, (int(cx - lg.width / 2), int((y0 + y1) / 2 - lg.height / 2)))
    else:
        _text(d, (cx, (y0 + y1) // 2), "VS", font("anton", 110), WHITE, 6, (0, 0, 0), "mm")
    d = ImageDraw.Draw(canvas)

    # match label (23RD MATCH / 1ST TEST DAY 2)
    label = (label or info.get("description") or info.get("format") or "").upper()
    y = 650
    if label:
        f = _fit(d, label, "anton", 100, 740)
        d.rectangle((cx - 380, y, cx + 380, y + 130), fill=WHITE)
        _text(d, (cx, y + 65), label, f, (10, 10, 10), anchor="mm")
        y += 145
    # big yellow line: innings / live score / start time
    line = (sub or "").upper() or score_line or _pkt(info.get("start", ""))
    if line:
        f = _fit(d, line, "anton", 120, 900)
        _text(d, (cx, y + 70), line, f, YELLOW, 9, (0, 0, 0), "mm")

    # team-colour name bars under the players
    for side, nm, tg in plates:
        top = tg.upper() or "KEY PLAYER"
        col = c1 if side == 0 else c2
        bw = 560
        x0 = 20 if side == 0 else W - 20 - bw
        yb = H - 175
        d.rectangle((x0, yb, x0 + bw, yb + 150), fill=col, outline=WHITE, width=6)
        _text(d, (x0 + bw / 2, yb + 30), top, font("anton", 42), YELLOW, 4, (0, 0, 0), "mm")
        _text(d, (x0 + bw / 2, yb + 95), nm, _fit(d, nm, "anton", 96, bw - 40), WHITE, 6, (0, 0, 0), "mm")
    _text(d, (cx, H - 16), channel, font("bold", 34), WHITE, 4, (0, 0, 0), "ms")
    canvas.convert("RGB").save(out_path, quality=90, subsampling=0)
    if os.path.getsize(out_path) > 1_900_000:
        canvas.convert("RGB").save(out_path, quality=80)
    return out_path


def make_v3(info, score_line, players, out_path, label=None, channel="AH CRICKET", fetch=True):
    """1920x1080 thumbnail: both team logos, the tournament logo, one player per side (captain before the match,
    the in-form player once it is on), team codes, LIVE badge, match number, start time or live score."""
    teams = info.get("teams", [])[:2]
    c1, c2 = _rgb(teams[0]), _rgb(teams[1])
    if sum(abs(a - b) for a, b in zip(c1, c2)) < 120:
        c2 = SECOND.get((teams[1].get("name") or "").lower(), (200, 30, 50))
    try:
        bg = Image.open(os.path.join(ASSETS, "venues", "night-crowd.jpg")).convert("RGB")
        bg = ImageOps.fit(bg, (W, H)).filter(ImageFilter.GaussianBlur(5))
        bg = ImageEnhance.Brightness(bg).enhance(0.5)
    except Exception:
        bg = Image.new("RGB", (W, H), (10, 15, 30))
    tint = Image.new("RGB", (W, H), c1)
    split = Image.new("L", (W, H), 0)
    ImageDraw.Draw(split).polygon([(W * 0.55, 0), (W, 0), (W, H), (W * 0.45, H)], fill=255)
    tint = Image.composite(Image.new("RGB", (W, H), c2), tint, split)
    canvas = Image.blend(bg, tint, 0.6).convert("RGBA")
    # vignette: darker edges and bottom, so the text pops
    vig = Image.new("L", (W, H), 0)
    ImageDraw.Draw(vig).ellipse((-W * 0.15, -H * 0.35, W * 1.15, H * 1.15), fill=255)
    vig = vig.filter(ImageFilter.GaussianBlur(160))
    canvas = Image.composite(canvas, Image.new("RGBA", (W, H), (0, 0, 0, 255)), vig)
    d = ImageDraw.Draw(canvas)
    d.line([(W * 0.55, 0), (W * 0.45, H)], fill=YELLOW, width=12)

    # players, big, at the two edges, facing the centre
    pw, ph = 760, 1000
    plates = []
    for i, pl in enumerate(players[:2]):
        name, team = pl[0], pl[1]
        img, mask = _player(name, team, pw, ph, flip=(i == 1), fetch=fetch)
        if img is None:
            continue
        side = 0 if team == teams[0].get("name") else 1 if team == teams[1].get("name") else i
        canvas.paste(img, (-40 if side == 0 else W - pw + 40, H - ph), mask)
        plates.append((side, name.split()[-1].upper(), (pl[2] if len(pl) > 2 else "") or ""))
    d = ImageDraw.Draw(canvas)

    # centre panel
    panel = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(panel).rounded_rectangle((W / 2 - 430, 180, W / 2 + 430, 860), 44, fill=(0, 0, 0, 165))
    canvas = Image.alpha_composite(canvas, panel)
    d = ImageDraw.Draw(canvas)
    lg = _logo(info.get("league_logo"), 140, info.get("league", ""))
    if lg is not None:            # tournament logo on a white badge, top centre
        bw, bh = lg.width + 60, lg.height + 30
        badge = Image.new("RGBA", (bw, bh), (0, 0, 0, 0))
        ImageDraw.Draw(badge).rounded_rectangle((0, 0, bw - 1, bh - 1), 28, fill=(255, 255, 255, 245))
        badge.alpha_composite(lg, (30, 15))
        canvas.alpha_composite(badge, (int(W / 2 - bw / 2), 205))
    y_logo = 400
    a1 = (teams[0].get("abbr") or teams[0]["name"][:3]).upper()
    a2 = (teams[1].get("abbr") or teams[1]["name"][:3]).upper()
    for i, t in enumerate(teams):
        cx = W / 2 + (-215 if i == 0 else 215)
        im = _logo(t.get("logo"), 250, t.get("name", ""))
        if im is None:
            fl = PL.flag(t.get("name"))
            im = ImageOps.fit(fl, (240, 160)).convert("RGBA") if fl is not None else \
                _crest(a1 if i == 0 else a2, c1 if i == 0 else c2)
        if im is not None:
            g = _glow(im, r=12)
            canvas.alpha_composite(g, (int(cx - g.width / 2), int(y_logo + 125 - g.height / 2)))
    d = ImageDraw.Draw(canvas)
    _text(d, (W / 2, y_logo + 125), "VS", font("anton", 96), YELLOW, 7, (0, 0, 0), "mm")
    codes = f"{a1}  vs  {a2}"
    _text(d, (W / 2, 745), codes, _fit(d, codes, "anton", 130, 800), WHITE, 8, (0, 0, 0), "mm")

    # LIVE badge, top left
    d.rounded_rectangle((50, 44, 400, 176), 30, fill=RED, outline=WHITE, width=7)
    d.ellipse((86, 82, 142, 138), fill=WHITE)
    _text(d, (166, 112), "LIVE", font("anton", 100), anchor="lm")
    # match label, top right
    label = (label or info.get("description") or info.get("format") or "").upper()
    if label:
        f = _fit(d, label, "anton", 92, 700)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle((W - 100 - tw, 50, W - 46, 170), 26, fill=YELLOW, outline=(0, 0, 0), width=6)
        _text(d, (W - 73 - tw, 110), label, f, (10, 10, 10), anchor="lm")

    # bottom: live score, or the start time before the match
    line = score_line or _pkt(info.get("start", ""))
    if line:
        f = _fit(d, line, "anton", 120 if score_line else 84, 1100)
        tw = d.textlength(line, font=f)
        d.rounded_rectangle((W / 2 - tw / 2 - 56, H - 200, W / 2 + tw / 2 + 56, H - 60), 34,
                            fill=YELLOW if score_line else (255, 255, 255), outline=(0, 0, 0), width=7)
        _text(d, (W / 2, H - 130), line, f, (10, 10, 10), anchor="mm")
    # name plate under each player: CAPTAIN / BABAR, or NAIM / 102 RUNS
    for side, nm, tg in plates:
        top = tg.upper() or "KEY PLAYER"
        fn, ft = _fit(d, nm, "anton", 84, 380), font("anton", 46)
        w = max(d.textlength(nm, font=fn), d.textlength(top, font=ft)) + 70
        x0 = 40 if side == 0 else W - 40 - w
        y0 = H - 250
        d.rounded_rectangle((x0, y0, x0 + w, y0 + 200), 26, fill=(0, 0, 0), outline=YELLOW, width=7)
        _text(d, (x0 + w / 2, y0 + 52), top, ft, YELLOW, anchor="mm")
        _text(d, (x0 + w / 2, y0 + 136), nm, fn, WHITE, anchor="mm")
    _text(d, (W / 2, H - 18), channel, font("bold", 34), WHITE, 4, (0, 0, 0), "ms")
    canvas.convert("RGB").save(out_path, quality=90, subsampling=0)
    if os.path.getsize(out_path) > 1_900_000:        # YouTube's limit is 2 MB
        canvas.convert("RGB").save(out_path, quality=80)
    return out_path


# ---------- for a live match: in-form player of each side, current score ----------
_STATS = ("runs", "wickets", "ballsFaced", "batted", "notouts", "conceded")


def match_stats(p):
    tot = {}
    for per in p.get("linescores") or []:
        for ls in per.get("linescores") or []:
            for c in ((ls.get("statistics") or {}).get("categories") or []):
                for s in c.get("stats") or []:
                    if s.get("name") in _STATS:
                        tot[s["name"]] = tot.get(s["name"], 0) + (s.get("value") or 0)
    return tot


def impact(st):
    """How much a player has done in this match: runs, wickets worth 20 each, a bonus for still batting."""
    return st.get("runs", 0) + 20 * st.get("wickets", 0) + (8 if st.get("batted") and st.get("notouts") else 0)


def tag(st):
    r, w = int(st.get("runs", 0)), int(st.get("wickets", 0))
    if w >= 2 and 20 * w >= r:
        return f"{w} WICKETS"
    if st.get("batted"):
        return f"{r}{'*' if st.get('notouts') else ''} RUNS"
    return ""


def photo_ok(name, team):
    """A real photo, in coloured (ODI / T20) kit of his own team, as far as the photo check can tell."""
    import re
    path, _ = PL.get(name, team, fetch=False)
    if not path:
        return False
    e = PL._index().get(PL.slug(name)) or {}
    if re.search(r"white kit|other kit", e.get("check", "")):
        return False
    wh, km = PL.saved_check(path, team)
    return wh <= 0.3 and not (km and km[0] >= 0.15 and km[1] < 0.2)


def stars(summary, info):
    out = []
    for r in summary.get("rosters") or []:
        team = (r.get("team") or {}).get("displayName", "")
        ro = [(impact(match_stats(p)), (p.get("athlete") or {}).get("displayName", ""), match_stats(p))
              for p in r.get("roster") or []]
        ro = [x for x in ro if x[1]]
        ro.sort(key=lambda x: -x[0])
        pick = next((x for x in ro[:3] if x[0] >= 25 and photo_ok(x[1], team)), None) \
            or next((x for x in ro if PL.get(x[1], team, fetch=False)[0]), None)
        if pick:
            out.append((pick[1], team, tag(pick[2]) if pick[0] else ""))
    names = [t["name"] for t in info.get("teams", [])]
    out.sort(key=lambda s: names.index(s[1]) if s[1] in names else 9)
    return out


def short_score(t):
    import re
    sc = t.get("score") or ""
    ov = re.search(r"\((\d+(?:\.\d)?)/\d+ ov", sc)
    sc = re.sub(r"\s*\(.*?\)", "", sc).strip()
    return f"{t.get('abbr') or t['name'][:3].upper()} {sc}" + (f" ({ov.group(1)} OV)" if ov else "")


def _captain(roster_entries, team):
    caps = [p for p in roster_entries if p.get("captain")]
    return ((caps or [None])[0] or {}).get("athlete", {}).get("displayName", "")


def captains(league, event, summary, info, look_back=14):
    """{team name: captain} from this match's squad, or else from each team's last match in the same tournament."""
    import datetime as dt
    from live import espn
    from bot.util import log
    out = {}
    for r in summary.get("rosters") or []:
        team = (r.get("team") or {}).get("displayName", "")
        nm = _captain(r.get("roster") or [], team)
        if nm:
            out[team] = nm
    need = [t["name"] for t in info.get("teams", []) if t["name"] not in out]
    today = dt.datetime.now(dt.timezone.utc).date()
    for k in range(1, look_back + 1):
        if not need:
            break
        try:
            j = espn._get(espn.SCOREBOARD.format(league=league), dates=f"{today - dt.timedelta(days=k):%Y%m%d}")
        except Exception:
            continue
        for ev in j.get("events") or []:
            names = [((c.get("team") or {}).get("displayName") or "") for comp in ev.get("competitions") or []
                     for c in comp.get("competitors") or []]
            hit = [t for t in need if t in names]
            if not hit or str(ev.get("id")) == str(event):
                continue
            try:
                sm = espn._get(espn.SUMMARY.format(league=league), event=ev["id"])
            except Exception:
                continue
            for r in sm.get("rosters") or []:
                team = (r.get("team") or {}).get("displayName", "")
                if team in hit:
                    PL.register_ids({(p.get("athlete") or {}).get("displayName", ""): (p.get("athlete") or {}).get("id")
                                     for p in r.get("roster") or []})
                    nm = _captain(r.get("roster") or [], team)
                    if nm:
                        out[team] = nm
                        need.remove(team)
    if need:          # not named by ESPN yet: ask an AI model with web search (kept for a week)
        try:
            from live import captains as CP
            for team, nm in CP.ask(info).items():
                if team in need:
                    out[team] = nm
                    need.remove(team)
        except Exception as e:
            log(f"captain lookup failed: {e}")
    return out


def for_match(league, event, info, out_path, fetch=False):
    """Thumbnail for this match now. Before the start: the two captains; once on: the in-form player of each side.
    fetch=True may search the web for a missing photo (fine when scheduling, too slow during a stream)."""
    from live import espn
    from bot.util import log
    try:
        summary = espn._get(espn.SUMMARY.format(league=league), event=event)
        score = "  |  ".join(short_score(t) for t in info.get("teams", []) if t.get("score"))
        label = (info.get("description") or info.get("format") or "").split(",")[0].split("(")[0].strip()
        from live import seo
        full, short, _ = seo._league(info)
        ctx = seo._fmt(info) if seo._bilateral(info) else (short or full)   # e.g. ILT20, or ODI for a series
        pl = stars(summary, info) if score else []
        if len(pl) < 2:
            have = {p[1] for p in pl}
            for team, nm in captains(league, event, summary, info).items():
                if team not in have and (PL.get(nm, team, fetch=fetch, ctx=ctx if fetch else None)[0]):
                    pl.append((nm, team, "CAPTAIN"))
            have = {p[1] for p in pl}
            squads = {}
            try:
                import json
                with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "data", "squads.json")) as f:
                    squads = json.load(f)
            except Exception:
                pass
            for t in info.get("teams", []):       # no captain known yet: a player of the squad we have a photo of
                if t["name"] in have:
                    continue
                for nm in (info.get("rosters") or {}).get(t["name"]) or squads.get(t["name"], []):
                    if PL.get(nm, t["name"], fetch=False)[0]:
                        pl.append((nm, t["name"], "STAR PLAYER"))
                        break
            names = [t["name"] for t in info.get("teams", [])]
            pl.sort(key=lambda s: names.index(s[1]) if s[1] in names else 9)
        log(f"Thumbnail players: {pl}")
        return make(info, score, pl, out_path, label=label, fetch=False)
    except Exception as e:
        log(f"Thumbnail failed: {e}")
        return None
