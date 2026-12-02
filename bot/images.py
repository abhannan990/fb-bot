"""Makes the 1080x1350 (4:5) post image: AI background + headline + logo + source credit."""
import io
import os
import random
import re
from urllib.parse import quote

import requests
from PIL import Image, ImageDraw, ImageFilter

from .util import ASSETS, font, hex_rgb, log, strip_emoji


# ---------- backgrounds ----------

def ai_background(prompt, style, w, h):
    """Free AI image from Pollinations.ai (no key needed). Returns None if it fails."""
    full = f"{prompt}, {style}, high quality, photorealistic, no text, no watermark, no people"
    url = (f"https://image.pollinations.ai/prompt/{quote(full)}?width={w}&height={h}"
           f"&nologo=true&seed={random.randint(1, 10**6)}")
    for attempt in range(2):
        try:
            r = requests.get(url, timeout=120)
            r.raise_for_status()
            img = Image.open(io.BytesIO(r.content)).convert("RGB")
            return cover(img, w, h)
        except Exception as e:
            log(f"AI image attempt {attempt + 1} failed: {e}")
    return None


def template_background(colors, w, h):
    """Backup background if AI image fails: colour gradient with light streaks."""
    c1, c2 = hex_rgb(colors[0]), hex_rgb(colors[1])
    img = Image.new("RGB", (w, h), c1)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / h
        d.line([(0, y), (w, y)], fill=tuple(int(c1[i] * (1 - t * 0.6)) for i in range(3)))
    glow = Image.new("RGB", (w, h), (0, 0, 0))
    g = ImageDraw.Draw(glow)
    for _ in range(7):
        x = random.randint(-w // 2, w)
        g.polygon([(x, 0), (x + w // 6, 0), (x + w // 2, h), (x + w // 3, h)], fill=c2)
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    return Image.blend(img, glow, 0.35)


def cover(img, w, h):
    s = max(w / img.width, h / img.height)
    img = img.resize((int(img.width * s) + 1, int(img.height * s) + 1), Image.LANCZOS)
    x, y = (img.width - w) // 2, (img.height - h) // 2
    return img.crop((x, y, x + w, y + h))


def background(cfg, prompt, w, h):
    n = cfg["n"]
    return ai_background(prompt, n["image_style"], w, h) or template_background(n["colors"], w, h)


# ---------- text helpers ----------

def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        test = (cur + " " + wd).strip()
        if draw.textlength(test, font=fnt) <= max_w:
            cur = test
        else:
            if cur:
                lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def fit_text(draw, text, weight, max_w, max_h, start, minimum=30, spacing=1.08):
    size = start
    while size >= minimum:
        f = font(weight, size)
        lines = wrap(draw, text, f, max_w)
        if len(lines) * size * spacing <= max_h and all(draw.textlength(l, font=f) <= max_w for l in lines):
            return f, lines, size
        size -= 4
    f = font(weight, minimum)
    return f, wrap(draw, text, f, max_w), minimum


def logo(cfg, size):
    """Uses assets/logo.png if you add one, otherwise draws a round badge with your initials."""
    path = os.path.join(ASSETS, "logo.png")
    if os.path.exists(path):
        lg = Image.open(path).convert("RGBA")
        lg.thumbnail((size, size), Image.LANCZOS)
        return lg
    accent = hex_rgb(cfg["n"]["colors"][1])
    lg = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(lg)
    d.ellipse((0, 0, size - 1, size - 1), fill=accent + (255,), outline=(255, 255, 255, 255), width=max(3, size // 30))
    initials = "".join(w[0] for w in cfg["page_name"].split()[:2]).upper()
    f = font("black", int(size * 0.42))
    d.text((size / 2, size / 2), initials, font=f, fill="white", anchor="mm")
    return lg


def dark_gradient(w, h, start=0.35, strength=235, color=(0, 0, 0)):
    """Fade from clear (top) to dark (bottom) so white text is easy to read."""
    grad = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, (y / h - start) / (1 - start))
        grad.putpixel((0, y), int(strength * min(1, t ** 0.8 * 1.15)))
    grad = grad.resize((w, h))
    layer = Image.new("RGBA", (w, h), color + (255,))
    layer.putalpha(grad)
    return layer


def top_shade(w, h, depth=0.22, strength=150):
    grad = Image.new("L", (1, h))
    for y in range(h):
        t = max(0.0, 1 - y / (h * depth))
        grad.putpixel((0, y), int(strength * t))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    layer.putalpha(grad.resize((w, h)))
    return layer


def rich_lines(draw, lines, fnt, x, y, size, highlight, accent, spacing=1.02, shadow=True):
    """Draw headline lines; the highlight word is drawn in the accent colour."""
    hl = re.sub(r"[^A-Z0-9]", "", (highlight or "").upper())
    space = draw.textlength(" ", font=fnt)
    for line in lines:
        cx = x
        for word in line.split():
            col = accent if hl and re.sub(r"[^A-Z0-9]", "", word.upper()) == hl else (255, 255, 255)
            if shadow:
                draw.text((cx + 3, y + 4), word, font=fnt, fill=(0, 0, 0, 140))
            draw.text((cx, y), word, font=fnt, fill=col)
            cx += draw.textlength(word, font=fnt) + space
        y += int(size * spacing)
    return y


def tag_label(draw, x, y, text, accent, right=False, size=28):
    f = font("black", size)
    tw = draw.textlength(text, font=f)
    w, h = tw + 36, size + 26
    if right:
        x -= w
    fill, col = (accent, (255, 255, 255)) if text != "LATEST" else ((255, 255, 255), (20, 20, 20))
    draw.rounded_rectangle((x, y, x + w, y + h), radius=8, fill=fill)
    draw.text((x + w / 2, y + h / 2 + 1), text, font=f, fill=col, anchor="mm")
    return w, h


def prepare_photo(img, w, h, focus=0.25):
    from .photos import grade, smart_crop
    return grade(smart_crop(img, w, h, focus))


# ---------- scoreboard (results) ----------

def _team_box(d, x, y, w, h, side, accent):
    from .colors import text_on
    col = hex_rgb(side["color"].lstrip("#")) if side.get("color") else accent
    d.rounded_rectangle((x, y, x + w, y + h), radius=14, fill=col + (255,))
    name = strip_emoji(side["short"] or side["name"]).upper()
    f, lines, size = fit_text(d, name, "black", w - 30, h - 20, 46, 22, 1.0)
    ty = y + (h - len(lines) * size) / 2
    for line in lines:
        d.text((x + w / 2, ty), line, font=f, fill=text_on(col), anchor="ma")
        ty += size


def league_pill(d, x, y, text, accent, size=24):
    f = font("black", size)
    text = strip_emoji(text).upper()
    w = d.textlength(text, font=f) + 30
    d.rounded_rectangle((x, y, x + w, y + size + 18), radius=8, fill=(255, 255, 255, 235))
    d.text((x + 15, y + (size + 18) / 2 + 1), text, font=f, fill=accent, anchor="lm")


def draw_scoreboard(img, result, y, accent, W):
    """Big 'HOME 2 - 1 AWAY' board. Returns the y below it."""
    d = ImageDraw.Draw(img)
    s = result["sides"]
    pad = 60
    if result["kind"] == "race":  # podium
        f = font("black", 46)
        for i, x in enumerate(s[:3]):
            d.rounded_rectangle((pad, y, W - pad, y + 70), radius=12, fill=(0, 0, 0, 150))
            d.rounded_rectangle((pad, y, pad + 80, y + 70), radius=12, fill=accent + (255,))
            d.text((pad + 40, y + 36), str(i + 1), font=f, fill="white", anchor="mm")
            d.text((pad + 110, y + 36), strip_emoji(x["name"]).upper(), font=font("black", 38), fill="white", anchor="lm")
            y += 84
        return y
    long_score = len(f"{s[0]['score']}{s[1]['score']}") > 3
    bw, bh = (290 if long_score else 330), 120
    d.rounded_rectangle((pad - 10, y - 10, W - pad + 10, y + bh + 10), radius=22, fill=(0, 0, 0, 165))
    _team_box(d, pad, y, bw, bh, s[0], accent)
    _team_box(d, W - pad - bw, y, bw, bh, s[1], accent)
    if result["kind"] == "fight":
        mid, mf = "DEF.", font("black", 64)
    else:
        mid = f"{s[0]['score']} - {s[1]['score']}"
        size = 92
        while size > 40 and d.textlength(mid, font=font("black", size)) > W - 2 * pad - 2 * bw - 30:
            size -= 4
        mf = font("black", size)
    d.text((W / 2, y + bh / 2 + 4), mid, font=mf, fill="white", anchor="mm")
    y += bh + 26
    if not result.get("details") and any(x.get("star_line") for x in s):
        ff = font("bold", 24)
        if s[0].get("star_line"):
            d.text((pad + 6, y), s[0]["star_line"], font=ff, fill=(235, 235, 235))
        if s[1].get("star_line"):
            d.text((W - pad - 6, y), s[1]["star_line"], font=ff, fill=(235, 235, 235), anchor="ra")
        y += 32
    if result.get("details"):
        ff = font("bold", 24)
        abbr = [x.get("abbr", "") for x in s]
        left = [g.rsplit(" (", 1)[0] for g in result["details"] if g.endswith(f"({abbr[0]})")][:4]
        right = [g.rsplit(" (", 1)[0] for g in result["details"] if g.endswith(f"({abbr[1]})")][:4]
        for i in range(max(len(left), len(right))):
            if i < len(left):
                d.text((pad + 6, y), left[i], font=ff, fill=(235, 235, 235))
            if i < len(right):
                d.text((W - pad - 6, y), right[i], font=ff, fill=(235, 235, 235), anchor="ra")
            y += 32
    return y


def vignette(w, h, strength=120):
    m = Image.new("L", (w, h), 0)
    d = ImageDraw.Draw(m)
    d.ellipse((-w * 0.25, -h * 0.2, w * 1.25, h * 1.15), fill=255)
    m = m.filter(ImageFilter.GaussianBlur(w // 8))
    layer = Image.new("RGBA", (w, h), (0, 0, 0, 255))
    layer.putalpha(m.point(lambda v: int((255 - v) * strength / 255)))
    return layer


# ---------- the post image ----------

def make_post_image(cfg, data, story, bg, out_path, credit=None):
    W, H = bg.size
    accent = hex_rgb(cfg["n"]["colors"][1])
    dark = hex_rgb(cfg["n"]["colors"][0])
    result = story.get("result")
    img = bg.convert("RGBA")
    img.alpha_composite(vignette(W, H))
    img.alpha_composite(top_shade(W, H, 0.2, 140))
    img.alpha_composite(dark_gradient(W, H, 0.42 if not result else 0.30, 248, dark))
    d = ImageDraw.Draw(img)
    pad = 60

    # top: logo + page name (left), story tag (right)
    lg = logo(cfg, 92)
    img.alpha_composite(lg, (pad, pad - 10))
    d.text((pad + 108, pad + 36), cfg["page_name"].upper(), font=font("black", 34), fill="white", anchor="lm")
    label = story.get("label") or ("BREAKING" if story.get("breaking") else "LATEST")
    tag_label(d, W - pad, pad + 6, label, accent, right=True)

    footer_h = 64
    max_w = W - 2 * pad
    headline = strip_emoji(data["image_headline"]).upper()

    if result:
        # headline, then the big scoreboard, then the competition
        board_h = 140 + 32 * min(4, max(1, len(result.get("details") or []))) if result["kind"] != "race" else 84 * 3
        hf, hlines, hsize = fit_text(d, headline, "black", max_w, 170, 84, 48, 1.02)
        y_board = H - footer_h - 40 - board_h
        y_head = y_board - 36 - int(len(hlines) * hsize * 1.02)
        league_pill(d, pad, y_head - 58, result["league_name"], accent)
        rich_lines(d, hlines, hf, pad, y_head, hsize, data.get("highlight"), accent, 1.02)
        draw_scoreboard(img, result, y_board, accent, W)
    else:
        sub = strip_emoji(data.get("image_subline", ""))
        sf, slines, ssize = fit_text(d, sub, "medium", max_w, 100, 38, 28, 1.25) if sub else (None, [], 0)
        hf, hlines, hsize = fit_text(d, headline, "black", max_w, 330, 118, 60, 1.02)
        stat = data.get("stat")
        y_sub = H - footer_h - 26 - int(len(slines) * ssize * 1.25)
        y_head = y_sub - 18 - int(len(hlines) * hsize * 1.02)
        if stat:
            vf, lf = font("black", 96), font("black", 30)
            val, lab = strip_emoji(str(stat["value"]))[:10], strip_emoji(stat.get("label", "")).upper()[:28]
            vw = d.textlength(val, font=vf)
            by = y_head - 130
            d.rounded_rectangle((pad - 6, by, pad + vw + 40 + d.textlength(lab, font=lf) + 30, by + 112),
                                radius=14, fill=(0, 0, 0, 150))
            d.rectangle((pad - 6, by, pad + 4, by + 112), fill=accent)
            d.text((pad + 22, by + 100), val, font=vf, fill=accent, anchor="ls")
            d.text((pad + 22 + vw + 20, by + 70), lab, font=lf, fill="white", anchor="ls")
        else:
            d.rectangle((pad, y_head - 30, pad + 130, y_head - 20), fill=accent)
        rich_lines(d, hlines, hf, pad, y_head, hsize, data.get("highlight"), accent)
        y = y_sub
        for line in slines:
            d.text((pad, y), line, font=sf, fill=(235, 235, 235))
            y += int(ssize * 1.25)

    # footer bar: source + photo credit
    d.rectangle((0, H - footer_h, W, H), fill=dark + (255,))
    d.rectangle((0, H - footer_h, W, H - footer_h + 6), fill=accent)
    ff = font("medium", 21)
    left = f"Source: {story['source']}" if story.get("url") else cfg["page_name"]
    d.text((pad, H - footer_h / 2 + 3), left, font=ff, fill=(235, 235, 235), anchor="lm")
    right = f"Photo: {credit}" if credit else ("AI-generated image" if data.get("used_ai_image") else "")
    while right and d.textlength(right, font=ff) > W - 2 * pad - d.textlength(left, font=ff) - 40 and len(right) > 20:
        right = right[:-2]
    d.text((W - pad, H - footer_h / 2 + 3), right, font=ff, fill=(190, 190, 190), anchor="rm")

    img.convert("RGB").save(out_path, quality=93)
    return out_path
