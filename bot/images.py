"""Makes the 1080x1080 post image: AI background + headline + logo + source credit."""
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


# ---------- the post image ----------

def make_post_image(cfg, data, story, bg, out_path, credit=None):
    W = H = 1080
    accent = hex_rgb(cfg["n"]["colors"][1])
    dark = hex_rgb(cfg["n"]["colors"][0])
    img = bg.convert("RGBA")
    img.alpha_composite(top_shade(W, H))
    img.alpha_composite(dark_gradient(W, H, 0.30, 245, tuple(int(c * 0.35) for c in dark)))
    d = ImageDraw.Draw(img)
    pad = 60

    # top: logo + page name (left), story tag (right)
    lg = logo(cfg, 92)
    img.alpha_composite(lg, (pad, pad - 10))
    d.text((pad + 108, pad + 36), cfg["page_name"].upper(), font=font("black", 34), fill="white", anchor="lm")
    label = story.get("label") or ("BREAKING" if story.get("breaking") else "LATEST")
    tag_label(d, W - pad, pad + 6, label, accent, right=True)

    # bottom block, built from the bottom up
    max_w = W - 2 * pad
    headline = strip_emoji(data["image_headline"]).upper()
    sub = strip_emoji(data.get("image_subline", ""))
    sf, slines, ssize = fit_text(d, sub, "medium", max_w, 100, 38, 28, 1.25) if sub else (None, [], 0)
    hf, hlines, hsize = fit_text(d, headline, "black", max_w, 330, 118, 60, 1.02)
    stat = data.get("stat")

    footer_h = 64
    y_sub = H - footer_h - 26 - int(len(slines) * ssize * 1.25)
    y_head = y_sub - 18 - int(len(hlines) * hsize * 1.02)
    if stat:
        vf, lf = font("black", 96), font("bold", 28)
        val, lab = strip_emoji(str(stat["value"]))[:10], strip_emoji(stat.get("label", "")).upper()[:28]
        vw = d.textlength(val, font=vf)
        by = y_head - 130
        d.rectangle((pad, by + 8, pad + 10, by + 100), fill=accent)
        d.text((pad + 28, by + 104), val, font=vf, fill=accent, anchor="ls")
        d.text((pad + 28 + vw + 22, by + 60), lab, font=lf, fill="white", anchor="ls")
    else:
        d.rectangle((pad, y_head - 30, pad + 130, y_head - 20), fill=accent)
    rich_lines(d, hlines, hf, pad, y_head, hsize, data.get("highlight"), accent)
    y = y_sub
    for line in slines:
        d.text((pad, y), line, font=sf, fill=(230, 230, 230))
        y += int(ssize * 1.25)

    # footer bar: source + photo credit
    d.rectangle((0, H - footer_h, W, H), fill=tuple(int(c * 0.6) for c in dark) + (235,))
    d.rectangle((0, H - footer_h, W, H - footer_h + 5), fill=accent)
    ff = font("medium", 21)
    left = f"Source: {story['source']}" if story.get("url") else cfg["page_name"]
    d.text((pad, H - footer_h / 2 + 2), left, font=ff, fill=(235, 235, 235), anchor="lm")
    right = f"Photo: {credit}" if credit else "AI-generated image"
    while d.textlength(right, font=ff) > W - 2 * pad - d.textlength(left, font=ff) - 40 and len(right) > 20:
        right = right[:-2]
    d.text((W - pad, H - footer_h / 2 + 2), right, font=ff, fill=(185, 185, 185), anchor="rm")

    img.convert("RGB").save(out_path, quality=93)
    return out_path
