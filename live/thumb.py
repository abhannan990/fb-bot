"""YouTube thumbnail for a live match (1280x720): two star players, BIG team codes, LIVE badge and the live score.

    make(info, score_line, players, out_path)
info: the match info from espn.Match.load_info()
score_line: e.g. "BAN 245/6 (45 ov)" or "" before the start
players: [(name, team[, tag]), ...], one star per side (left = first team); tag e.g. "102 RUNS" or "3 WKTS"
"""
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageOps

from bot import players as PL
from bot.util import ASSETS, font

W, H = 1280, 720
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


def make(info, score_line, players, out_path, label=None, channel="AH CRICKET", fetch=True):
    teams = info.get("teams", [])[:2]
    c1, c2 = _rgb(teams[0]), _rgb(teams[1])
    if sum(abs(a - b) for a, b in zip(c1, c2)) < 120:   # two green teams: use the second team's other colour
        c2 = SECOND.get((teams[1].get("name") or "").lower(), (200, 30, 50))
    # background: stadium at night, darkened, with a diagonal split in the two team colours
    try:
        bg = Image.open(os.path.join(ASSETS, "venues", "night-crowd.jpg")).convert("RGB")
        bg = ImageOps.fit(bg, (W, H)).filter(ImageFilter.GaussianBlur(6))
        bg = ImageEnhance.Brightness(bg).enhance(0.45)
    except Exception:
        bg = Image.new("RGB", (W, H), (10, 15, 30))
    tint = Image.new("RGB", (W, H), c1)
    t2 = Image.new("RGB", (W, H), c2)
    split = Image.new("L", (W, H), 0)
    ImageDraw.Draw(split).polygon([(W * 0.56, 0), (W, 0), (W, H), (W * 0.44, H)], fill=255)
    tint = Image.composite(t2, tint, split)
    canvas = Image.blend(bg, tint, 0.55)
    d = ImageDraw.Draw(canvas)
    d.line([(W * 0.56, 0), (W * 0.44, H)], fill=WHITE, width=10)

    # the two stars, big, facing each other
    pw, ph = 520, 650
    tags = []
    for i, pl in enumerate(players[:2]):
        name, team = pl[0], pl[1]
        img, mask = _player(name, team, pw, ph, flip=(i == 1), fetch=fetch)
        if img is None:
            continue
        x = -20 if i == 0 else W - pw + 20
        canvas.paste(img, (x, H - ph), mask)
        if len(pl) > 2 and pl[2]:
            tags.append((i, name.split()[-1].upper(), pl[2].upper()))
    d = ImageDraw.Draw(canvas)

    # dark band behind the centre text
    band = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(band).rounded_rectangle((W / 2 - 310, 120, W / 2 + 310, 500), 30, fill=(0, 0, 0, 150))
    canvas = Image.alpha_composite(canvas.convert("RGBA"), band)
    d = ImageDraw.Draw(canvas)

    a1 = (teams[0].get("abbr") or teams[0]["name"][:3]).upper()
    a2 = (teams[1].get("abbr") or teams[1]["name"][:3]).upper()
    big = font("anton", 128)
    _text(d, (W / 2 + 50, 205), a1, big, WHITE, 8, (0, 0, 0), "mm")
    _text(d, (W / 2 + 50, 312), "VS", font("anton", 56), YELLOW, 5, (0, 0, 0), "mm")
    _text(d, (W / 2 + 50, 418), a2, big, WHITE, 8, (0, 0, 0), "mm")
    # flags beside the codes
    for i, t in enumerate(teams):
        fl = PL.flag(t.get("name"))
        if fl is not None:
            fl = ImageOps.fit(fl, (110, 74))
            y = 168 if i == 0 else 381
            canvas.paste(fl, (int(W / 2 - 290), y))
            ImageDraw.Draw(canvas).rectangle((W / 2 - 290, y, W / 2 - 180, y + 74), outline=WHITE, width=4)
    d = ImageDraw.Draw(canvas)

    # LIVE badge
    d.rounded_rectangle((36, 30, 266, 118), 22, fill=RED, outline=WHITE, width=5)
    d.ellipse((60, 56, 96, 92), fill=WHITE)
    _text(d, (112, 76), "LIVE", font("anton", 66), anchor="lm")
    # format label top right
    label = (label or info.get("description") or info.get("format") or "").upper()
    if label:
        f = _fit(d, label, "anton", 64, 520)
        tw = d.textlength(label, font=f)
        d.rounded_rectangle((W - 60 - tw, 34, W - 30, 114), 18, fill=(0, 0, 0, 200))
        _text(d, (W - 45 - tw, 74), label, f, YELLOW, anchor="lm")

    # live score bar
    if score_line:
        f = _fit(d, score_line, "anton", 96, 600 if tags else 880)
        tw = d.textlength(score_line, font=f)
        x0 = W / 2 - tw / 2 - 40
        d.rounded_rectangle((x0, H - 196, W / 2 + tw / 2 + 40, H - 60), 26, fill=YELLOW, outline=(0, 0, 0), width=6)
        _text(d, (W / 2, H - 125), score_line, f, (10, 10, 10), anchor="mm")
    # the star's number of the match, on his side: e.g. NAIM / 102 RUNS
    for i, nm, tag in tags:
        fn, ft = font("anton", 38), _fit(d, tag, "anton", 58, 250)
        w = max(d.textlength(nm, font=fn), d.textlength(tag, font=ft)) + 40
        x0 = 20 if i == 0 else W - 20 - w
        y0 = H - 196
        d.rounded_rectangle((x0, y0, x0 + w, y0 + 136), 18, fill=(0, 0, 0), outline=YELLOW, width=5)
        _text(d, (x0 + w / 2, y0 + 36), nm, fn, WHITE, anchor="mm")
        _text(d, (x0 + w / 2, y0 + 94), tag, ft, YELLOW, anchor="mm")
    _text(d, (W / 2, H - 22), channel, font("bold", 26), WHITE, 3, (0, 0, 0), "ms")
    canvas.convert("RGB").save(out_path, quality=92)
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


def for_match(league, event, info, out_path):
    """Thumbnail for this match now (used when the live video starts). Returns the path, or None."""
    from live import espn
    try:
        summary = espn._get(espn.SUMMARY.format(league=league), event=event)
        score = "  |  ".join(short_score(t) for t in info.get("teams", []) if t.get("score"))
        label = (info.get("description") or info.get("format") or "").split(",")[0].split("(")[0].strip()
        return make(info, score, stars(summary, info), out_path, label=label, fetch=False)
    except Exception as e:
        from bot.util import log
        log(f"Thumbnail failed: {e}")
        return None
