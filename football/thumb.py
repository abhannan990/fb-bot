"""YouTube thumbnail for a football live video (1280x720): both club badges big on their team colours, a red LIVE
badge, the competition and the kick-off time in Pakistan time. Made only from our own graphics and the badges."""
import datetime as dt
import os

from PIL import Image, ImageDraw, ImageFilter

from football.screen import A, BB, IK, IB, WHITE, RED, GOLD, CYAN, BRAND, crest, fit, team_colours, mix, lum

TW, TH = 1280, 720
PKT = dt.timezone(dt.timedelta(hours=5))


def kickoff_pkt(iso, fmt="%a %d %b · %I:%M %p PKT"):
    try:
        t = dt.datetime.fromisoformat(iso.replace("Z", "+00:00")).astimezone(PKT)
        return t.strftime(fmt).replace(" 0", " ").upper()
    except Exception:
        return ""


def make(info, out_path, label=None):
    teams = info["teams"][:2]
    cols = team_colours(info, kit=False)
    img = Image.new("RGB", (TW, TH), (8, 10, 24))
    # two team-colour halves split by a slanted line, with depth
    for i, c in enumerate(cols):
        half = Image.new("RGB", (TW, TH), mix(c, (0, 0, 0), 0.35) if lum(c) > 60 else mix(c, (40, 40, 60), 0.3))
        sh = Image.new("L", (TW, TH), 0)
        sg = ImageDraw.Draw(sh)
        cx = 300 if i == 0 else TW - 300
        sg.ellipse((cx - 520, -260, cx + 520, TH + 260), fill=255)
        sh = sh.filter(ImageFilter.GaussianBlur(140))
        dark = Image.new("RGB", (TW, TH), mix(c, (0, 0, 0), 0.75))
        half = Image.composite(half, dark, sh)
        m = Image.new("L", (TW, TH), 0)
        poly = [(0, 0), (700, 0), (580, TH), (0, TH)] if i == 0 else [(700, 0), (TW, 0), (TW, TH), (580, TH)]
        ImageDraw.Draw(m).polygon(poly, fill=255)
        img.paste(half, (0, 0), m)
    g = ImageDraw.Draw(img)
    g.line((700, 0, 580, TH), fill=GOLD, width=10)
    # badges with a soft glow
    for i, t in enumerate(teams):
        c = crest(t, 330)
        cx = 300 if i == 0 else TW - 300
        cy = 330
        glow = Image.new("RGBA", (TW, TH), (0, 0, 0, 0))
        ImageDraw.Draw(glow).ellipse((cx - 190, cy - 190, cx + 190, cy + 190), fill=(255, 255, 255, 70))
        glow = glow.filter(ImageFilter.GaussianBlur(40))
        img.paste(glow, (0, 0), glow)
        img.paste(c, (int(cx - c.width / 2), int(cy - c.height / 2)), c)
    # VS
    g.ellipse((640 - 92, 330 - 92, 640 + 92, 330 + 92), fill=(10, 12, 26), outline=GOLD, width=8)
    g.text((640, 334), "VS", font=A(110), fill=WHITE, anchor="mm")
    # top: LIVE + competition
    g.rounded_rectangle((34, 30, 236, 108), 16, fill=RED)
    g.ellipse((56, 56, 82, 82), fill=WHITE)
    g.text((158, 70), "LIVE", font=A(62), fill=WHITE, anchor="mm")
    comp = (info.get("league") or "").upper()
    f = fit(comp, IK, 40, 560)
    w = f.getlength(comp) + 44
    g.rounded_rectangle((256, 38, 256 + w, 100), 14, fill=(10, 12, 26))
    g.text((278, 70), comp, font=f, fill=WHITE, anchor="lm")
    g.text((TW - 36, 70), BRAND, font=IK(34), fill=CYAN, anchor="rm", stroke_width=4, stroke_fill=(0, 0, 0))
    # bottom: the names
    g.rectangle((0, 548, TW, TH), fill=(8, 10, 24))
    g.rectangle((0, 548, TW, 556), fill=GOLD)
    names = f"{teams[0]['name']} vs {teams[1]['name']}".upper()
    if fit(names, A, 96, 1200, 40).size < 64:
        names = f"{teams[0].get('short') or teams[0]['name']} vs {teams[1].get('short') or teams[1]['name']}".upper()
    g.text((TW / 2, 618), names, font=fit(names, A, 96, 1220, 40), fill=WHITE, anchor="mm")
    sub = label or ("LIVE SCORE & COMMENTARY" + (f"  ·  {kickoff_pkt(info.get('date'))}" if info.get("date") else ""))
    g.text((TW / 2, 686), sub, font=fit(sub, IB, 34, 1200), fill=GOLD, anchor="mm")
    img.save(out_path, "JPEG", quality=90)
    return out_path
