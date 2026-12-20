"""YouTube thumbnail for a markets live video (1280x720): big Bitcoin price on a glowing chart, LIVE badge, gold."""
import math

from PIL import Image, ImageDraw, ImageFilter

from markets.look import F, text, width, fit, mix, UP, DOWN, GOLD, BTC_C, TEXT, BRAND, short_price, pct, arrow

TW, TH = 1280, 720


def make(feed, out_path):
    img = Image.new("RGB", (TW, TH), (6, 10, 26))
    glow = Image.new("RGB", (TW, TH), (0, 0, 0))
    gg = ImageDraw.Draw(glow)
    gg.ellipse((700, 150, 1400, 850), fill=(0, 90, 60))
    gg.ellipse((-200, -250, 600, 400), fill=(70, 30, 120))
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(120)), 0.6)
    d = ImageDraw.Draw(img, "RGBA")
    # the chart: real BTC 5-minute closes over 24h when we have them
    closes = [c[4] for c in feed.btc_5m[-288:]] or [math.sin(i / 20) for i in range(200)]
    lo, hi = min(closes), max(closes)
    rng = (hi - lo) or 1
    pts = [(i / (len(closes) - 1) * TW, 700 - (v - lo) / rng * 190) for i, v in enumerate(closes)]
    up = closes[-1] >= closes[0]
    col = UP if up else DOWN
    d.polygon(pts + [(TW, TH), (0, TH)], fill=col + (40,))
    d.line(pts, fill=col + (90,), width=18)
    d.line(pts, fill=col, width=7)
    # LIVE + brand
    d.rounded_rectangle((40, 36, 250, 116), 18, fill=(225, 30, 50))
    d.ellipse((64, 62, 92, 90), fill=TEXT)
    text(d, (170, 77), "LIVE", F("A", 64), TEXT, "mm")
    text(d, (276, 78), "24/7", F("A", 60), GOLD, "lm")
    text(d, (TW - 40, 78), BRAND, F("A", 48), TEXT, "rm")
    # big price
    p = feed.px("BTC")
    text(d, (44, 200), "BITCOIN", F("A", 92), BTC_C, "lm")
    s = short_price(p)
    f = fit(s, "K", 170, TW - 100)
    for dx, dy in ((5, 5),):
        text(d, (44 + dx, 330 + dy), s, f, (0, 0, 0, 160), "lm", True)
    text(d, (44, 330), s, f, TEXT, "lm", True)
    ch = feed.ch24("BTC")
    if ch is not None:
        cc = UP if ch >= 0 else DOWN
        arrow(d, 80, 460, ch >= 0, 54, cc)
        text(d, (122, 462), pct(abs(ch), plus=False) + " TODAY", F("K", 54), cc, "lm", True)
    g = feed.px("PAXG")
    if g:
        text(d, (TW - 44, 462), f"GOLD {short_price(g)}", F("K", 50), GOLD, "rm", True)
    img.save(out_path, quality=92)
    return out_path
