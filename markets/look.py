"""Shared look for the markets stream: colours, fonts, number formats, small drawing helpers."""
import hashlib
import os
import colorsys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
W, H = 1920, 1080
BRAND = os.environ.get("MARKETS_BRAND", "AH MARKETS")

BG = (5, 9, 22)
TEXT = (255, 255, 255)
MUTED = (140, 152, 190)
DIM = (70, 82, 120)
LINE = (38, 50, 92)
UP = (22, 224, 138)
DOWN = (255, 77, 94)
GOLD = (255, 196, 58)
CYAN = (0, 200, 255)
BTC_C = (247, 147, 26)
NEUTRAL = (44, 52, 82)

_F = {}


def F(name, size):
    k = (name, size)
    if k not in _F:
        _F[k] = ImageFont.truetype(os.path.join(FONTS, {"K": "Inter-Black.otf", "B": "Inter-Bold.otf", "M": "Inter-Medium.otf",
                                                        "A": "Anton-Regular.ttf", "E": "BebasNeue-Regular.ttf"}[name]), size)
    return _F[k]


NUM = {"features": ["tnum"]}     # digits all the same width: prices don't wobble as they tick


_TXT = {}


def text(d, xy, s, font, fill, anchor="la", num=False):
    """Draw text through a sprite cache: the same words in the same font and colour are rendered once (font
    rendering is the slowest part of a frame)."""
    if not s:
        return
    fill = tuple(int(v) for v in fill)
    if len(fill) == 4 and fill[3] <= 0:
        return
    key = (s, id(font), fill, anchor, num)
    sp = _TXT.get(key)
    if sp is None:
        kw = NUM if num else {}
        x0, y0, x1, y1 = font.getbbox(s, anchor=anchor, **kw)
        im = Image.new("RGBA", (max(1, x1 - x0 + 4), max(1, y1 - y0 + 4)), fill[:3] + (0,))
        ImageDraw.Draw(im).text((2 - x0, 2 - y0), s, font=font, fill=fill[:3] + (fill[3] if len(fill) == 4 else 255,),
                                anchor=anchor, **kw)
        if len(_TXT) > 6000:
            _TXT.clear()
        sp = _TXT[key] = (im, x0 - 2, y0 - 2)
    im, ox, oy = sp
    base = getattr(d, "_image", None)
    if base is None:
        d.text(xy, s, font=font, fill=fill, anchor=anchor, **(NUM if num else {}))
        return
    pos = (int(round(xy[0] + ox)), int(round(xy[1] + oy)))
    if base.mode == "RGBA":
        base.alpha_composite(im, (max(0, pos[0]), max(0, pos[1]))) if pos[0] >= 0 and pos[1] >= 0 else base.paste(im, pos, im)
    else:
        base.paste(im, pos, im)


_LEN = {}


def width(s, font, num=False):
    k = (s, id(font), num)
    if k not in _LEN:
        if len(_LEN) > 20000:
            _LEN.clear()
        _LEN[k] = font.getlength(s, **(NUM if num else {}))
    return _LEN[k]


def fit(s, name, size, maxw, minsize=14):
    while size > minsize and width(s, F(name, size)) > maxw:
        size -= 2
    return F(name, size)


def mix(a, b, k):
    k = max(0.0, min(1.0, k))
    return tuple(int(a[i] + (b[i] - a[i]) * k) for i in range(3))


def ease(x):
    x = max(0.0, min(1.0, x))
    return 1 - (1 - x) ** 3


def back(x):
    """Ease out with a small overshoot (things pop into place)."""
    x = max(0.0, min(1.0, x))
    c = 1.7
    return 1 + (c + 1) * (x - 1) ** 3 + c * (x - 1) ** 2


def price(p):
    if p is None:
        return "—"
    if p >= 1000:
        return f"${p:,.2f}"
    if p >= 1:
        return f"${p:,.3f}" if p < 10 else f"${p:,.2f}"
    if p >= 0.01:
        return f"${p:.4f}"
    import math
    dec = -int(math.floor(math.log10(p))) + 3       # 4 significant digits for tiny prices: 0.000008310
    return f"${p:.{dec}f}"


def short_price(p):
    if p is None:
        return "—"
    if p >= 10000:
        return f"${p:,.0f}"
    return price(p)


def pct(x, plus=True):
    if x is None:
        return "—"
    return f"{'+' if x >= 0 and plus else ''}{x:.2f}%"


def big_money(x):
    for v, s in ((1e12, "T"), (1e9, "B"), (1e6, "M")):
        if x >= v:
            return f"${x / v:.2f}{s}"
    return f"${x:,.0f}"


def tone(ch, full=6.0):
    """Colour for a % change: grey near zero, full green/red at `full` %."""
    if ch is None:
        return NEUTRAL
    return mix(NEUTRAL, UP if ch >= 0 else DOWN, min(1.0, abs(ch) / full) ** 0.7)


def coin_colour(sym):
    fixed = {"BTC": BTC_C, "ETH": (130, 140, 255), "SOL": (170, 90, 255), "XRP": (60, 170, 255), "DOGE": (225, 185, 70),
             "BNB": (240, 185, 11), "ADA": (40, 120, 255), "PAXG": GOLD}
    if sym in fixed:
        return fixed[sym]
    h = int(hashlib.md5(sym.encode()).hexdigest()[:4], 16) / 65535
    r, g, b = colorsys.hsv_to_rgb(h, 0.62, 0.95)
    return int(r * 255), int(g * 255), int(b * 255)


def arrow(d, x, y, up, size, fill):
    """A small solid triangle (▲/▼) with its centre at x, y."""
    s = size / 2
    if up:
        d.polygon([(x - s, y + s * 0.8), (x + s, y + s * 0.8), (x, y - s * 0.8)], fill=fill)
    else:
        d.polygon([(x - s, y - s * 0.8), (x + s, y - s * 0.8), (x, y + s * 0.8)], fill=fill)


def chip(d, x, y, ch, size=28, anchor="l", h=None):
    """A rounded % change chip with an arrow. Returns its width."""
    s = pct(abs(ch) if ch is not None else None, plus=False)
    f = F("K", size)
    w = int(width(s, f, True) + size * 1.6)
    h = h or int(size * 1.45)
    if anchor == "r":
        x -= w
    col = UP if (ch or 0) >= 0 else DOWN
    d.rounded_rectangle((x, y, x + w, y + h), h // 2, fill=col + (48,), outline=col + (200,), width=2)
    arrow(d, x + size * 0.62, y + h / 2, (ch or 0) >= 0, size * 0.5, col)
    text(d, (x + size * 1.05, y + h / 2), s, f, col, "lm", True)
    return w


def coin_badge(img, d, cx, cy, r, sym):
    c = coin_colour(sym)
    d.ellipse((cx - r, cy - r, cx + r, cy + r), fill=mix(c, BG, 0.25), outline=mix(c, TEXT, 0.35), width=max(2, r // 10))
    s = sym[:4]
    f = fit(s, "K", int(r * (0.9 if len(s) <= 3 else 0.72)), r * 1.6, 8)
    text(d, (cx, cy + 1), s, f, TEXT, "mm")


_GL = {}


def glass(w, h, r=24, top=(22, 30, 62), bottom=(9, 13, 30), border=(54, 70, 128), alpha=238):
    key = (w, h, r, top, bottom, border, alpha)
    if key not in _GL:
        grad = Image.new("RGBA", (1, h))
        for y in range(h):
            k = y / max(1, h - 1)
            grad.putpixel((0, y), mix(top, bottom, k ** 0.8) + (alpha,))
        im = grad.resize((w, h))
        m = Image.new("L", (w, h), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, w - 1, h - 1), r, fill=255)
        out = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        out.paste(im, (0, 0), m)
        g = ImageDraw.Draw(out)
        g.rounded_rectangle((0, 0, w - 1, h - 1), r, outline=tuple(border) + (255,), width=2)
        g.line((r, 2, w - r, 2), fill=(255, 255, 255, 60), width=2)
        _GL[key] = out
    return _GL[key]


def wrap(s, font, maxw, lines=3):
    words, out, cur = s.split(), [], ""
    for w_ in words:
        t = (cur + " " + w_).strip()
        if font.getlength(t) <= maxw:
            cur = t
        else:
            if cur:
                out.append(cur)
            cur = w_
            if len(out) == lines:
                break
    if cur and len(out) < lines:
        out.append(cur)
    if len(out) == lines and " ".join(out) != s:
        last = out[-1]
        while last and font.getlength(last + "…") > maxw:
            last = last[:-1]
        out[-1] = last.rstrip() + "…"
    return out
