"""Picks a strong colour scheme for each post: team colours first, then the photo's own colours."""
import colorsys
import re

from PIL import Image

from .util import hex_rgb


def _valid(h):
    return isinstance(h, str) and re.fullmatch(r"#?[0-9a-fA-F]{6}", h.strip() or "x")


def _hls(rgb):
    return colorsys.rgb_to_hls(*(c / 255 for c in rgb))


def _rgb(h, l, s):
    return tuple(int(round(c * 255)) for c in colorsys.hls_to_rgb(h, l, s))


def to_hex(rgb):
    return "#%02X%02X%02X" % rgb


def photo_accent(img):
    """Most colourful strong colour in the photo (ignores grey, black, white and grass green)."""
    small = img.convert("RGB").resize((80, 80))
    q = small.quantize(colors=10, method=Image.Quantize.MEDIANCUT)
    pal = q.getpalette()[:30]
    counts = sorted(q.getcolors(), reverse=True)
    best, score = None, 0
    for n, idx in counts:
        rgb = tuple(pal[idx * 3: idx * 3 + 3])
        h, l, s = _hls(rgb)
        if s < 0.35 or l < 0.15 or l > 0.85:
            continue
        if 0.22 < h < 0.42 and s < 0.7:  # pitch / grass
            continue
        sc = n * s
        if sc > score:
            best, score = rgb, sc
    return best


def make_palette(cfg, data, photo=None, result=None):
    """Return (dark_hex, accent_hex)."""
    cands = []
    if result:
        winner = next((x for x in result["sides"] if x.get("winner")), result["sides"][0])
        cands += [winner.get("color"), winner.get("alt")]
    cands += list(data.get("team_colors") or [])
    accent = None
    for c in cands:
        if not _valid(c):
            continue
        h, l, s = _hls(hex_rgb(c.strip().lstrip("#")))
        if s < 0.25 or l < 0.12 or l > 0.92:  # white / black / grey kits are no good as an accent
            continue
        accent = (h, l, s)
        break
    if not accent and photo is not None:
        p = photo_accent(photo)
        if p:
            accent = _hls(p)
    if not accent:
        dark, acc = cfg["n"]["colors"][:2]
        return dark, acc
    h, l, s = accent
    acc = _rgb(h, min(max(l, 0.42), 0.56), min(max(s, 0.6), 0.85))  # bright and punchy, not neon
    dark = _rgb(h, 0.07, min(0.6, s))                          # very deep version of the same colour
    return to_hex(dark), to_hex(acc)


def text_on(rgb):
    """Black or white text, whichever is easier to read on this colour."""
    r, g, b = rgb
    return (15, 15, 15) if (0.299 * r + 0.587 * g + 0.114 * b) > 160 else (255, 255, 255)
