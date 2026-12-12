"""Cricket Shorts for AH CRICKET: small vertical videos that bring new people to the lives.

Two kinds, both from real ESPN match data (no match video, no made-up numbers):
  preview  1-5 hours before a big match we stream: the two sides face off, "who wins?", comment poll,
           "watch it live with Jack & Ollie" (the description links the live video).
  result   after a big match: who won and how, the star batter, the star bowler, next live.
Jack (caller) and Ollie (expert) speak with the same Kokoro voices as the lives.

    python -m live.shorts render LEAGUE EVENT [preview|result] OUT.mp4   # one Short (sample)
    python -m live.shorts auto [--upload]                                 # pick what is due, make it, post it

Safe pace (new channel, spam rules): at most SHORTS_MAX a day (default 4), SHORTS_GAP minutes apart
(default 90), never two Shorts for the same match and kind. CRICKET_SHORTS=0 turns posting off.
"""
import datetime as dt
import json
import math
import os
import random
import re
import subprocess
import sys
import tempfile
import time

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

from bot import players as PL
from bot.util import log
from live import auto, espn, thumb as TH

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "assets", "fonts")
LOG = os.path.join(ROOT, "data", "shorts-posted.json")
VW, VH, FPS = 1080, 1920, 30
YELLOW, WHITE, RED, NAVY = (255, 210, 0), (255, 255, 255), (230, 30, 45), (8, 12, 30)
CALLER, EXPERT = "bm_george", "bm_lewis"   # Jack and Ollie on the lives
MAX_DAY = int(os.environ.get("SHORTS_MAX", "4"))
GAP = int(os.environ.get("SHORTS_GAP", "90")) * 60


def F(size, name="Anton-Regular.ttf"):
    try:
        return ImageFont.truetype(os.path.join(FONTS, name), size)
    except Exception:
        return ImageFont.truetype(os.path.join(FONTS, "FreeSansBold.ttf"), size)


def ease(t):
    t = max(0.0, min(1.0, t))
    return 1 - (1 - t) ** 3


def pop(t):
    """0 -> 1 with a small overshoot (text slams in)."""
    t = max(0.0, min(1.0, t))
    return 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2 if t < 1 else 1.0


# ---------------------------------------------------------------- data

def _abbr(t):
    return (t.get("abbr") or t["name"][:3]).upper()


def _players(summary):
    """Every player's match figures: [(name, team, stats)]."""
    out = []
    for r in summary.get("rosters") or []:
        team = (r.get("team") or {}).get("displayName", "")
        for p in r.get("roster") or []:
            nm = (p.get("athlete") or {}).get("displayName", "")
            if nm:
                out.append((nm, team, TH.match_stats(p)))
    return out


def _runs(score):
    """'170/6 (19.2/20 ov, target 167)' -> (170, 6, chased?)  ('166' = all out -> wickets 10)."""
    m = re.match(r"\s*(\d+)(?:/(\d+))?", score or "")
    if not m:
        return None
    return int(m.group(1)), int(m.group(2)) if m.group(2) else 10, "target" in (score or "").lower()


def _from_scores(teams, fallback):
    """(winner team, 'X won by N wickets/runs') from the two final scores of a limited-overs match."""
    r = [_runs(t.get("score")) for t in teams]
    if len(teams) < 2 or not all(r) or r[0][0] == r[1][0]:
        return None, fallback
    wi = 0 if r[0][0] > r[1][0] else 1
    w, l = teams[wi], teams[1 - wi]
    if r[wi][2]:   # the side that chased won: by the wickets left
        n = 10 - r[wi][1]
        return w, f"{w['name']} won by {n} wicket{'s' if n != 1 else ''}"
    n = r[wi][0] - r[1 - wi][0]
    return w, f"{w['name']} won by {n} run{'s' if n != 1 else ''}"


def facts(league, event):
    """Everything a Short needs, read from ESPN once."""
    m = espn.Match(league, event)
    info = m.load_info()
    PL.register_ids(info.get("roster_ids"))
    summary = espn._get(espn.SUMMARY.format(league=league), event=event)
    st = info.get("status") or {}
    f = {"league": league, "event": str(event), "info": info, "teams": info.get("teams", [])[:2],
         "state": st.get("state", ""), "result": (st.get("detail") or st.get("description") or "").strip(),
         "label": (info.get("description") or info.get("format") or "").split(",")[0].split("(")[0].strip()}
    from live import seo
    full, short, _ = seo._league(info)
    f["comp"] = seo._fmt(info) if seo._bilateral(info) else (short or full)
    f["comp_full"] = full or f["comp"]
    pl = _players(summary)
    bats = sorted([p for p in pl if p[2].get("batted")], key=lambda p: (-p[2].get("runs", 0), p[2].get("ballsFaced", 0)))
    bowls = sorted([p for p in pl if p[2].get("wickets", 0) > 0],
                   key=lambda p: (-p[2].get("wickets", 0), p[2].get("conceded", 0)))
    f["bat"] = bats[0] if bats else None
    f["bowl"] = bowls[0] if bowls else None
    # winner from the result line ("X won by 4 wickets"); ESPN often only says "Final", so work it out from the scores
    f["winner"] = next((t for t in f["teams"] if t["name"].lower() in f["result"].lower() and " won" in f["result"].lower()), None)
    if f["state"] == "post" and not f["winner"] and info.get("limited", True):
        f["winner"], f["result"] = _from_scores(f["teams"], f["result"])
    if f["state"] != "post":   # before the match: two faces (captains, else a squad player we have a photo of)
        faces = []
        try:
            caps = TH.captains(league, event, summary, info)
        except Exception:
            caps = {}
        for t in f["teams"]:
            nm = caps.get(t["name"])
            if not nm or not PL.get(nm, t["name"], fetch=False)[0]:
                nm = next((n for n in (info.get("rosters") or {}).get(t["name"], []) if PL.get(n, t["name"], fetch=False)[0]), nm)
            faces.append((nm, t["name"]))
        f["faces"] = faces
    return f


# ---------------------------------------------------------------- voice

def _kokoro():
    from live.voice_kokoro import model
    return model()


def speak(lines):
    """lines: [(expert?, text)] -> (float32 mono 24 kHz, [(start, end) per line])."""
    k = _kokoro()
    parts, spans, t, sr = [], [], 0.0, 24000
    for exp, text in lines:
        a, sr = k.create(text, voice=EXPERT if exp else CALLER, speed=1.0 if exp else 1.1, lang="en-gb")
        a = np.asarray(a, dtype=np.float32)
        spans.append((t, t + len(a) / sr))
        gap = np.zeros(int(sr * 0.25), dtype=np.float32)
        parts += [a, gap]
        t += len(a) / sr + 0.25
    return np.concatenate(parts), sr, spans


def _pick(rnd, *opts):
    return rnd.choice(opts)


def script(f):
    """[(scene, expert?, text)]: hand-written lines filled with real facts (varied, never AI-invented numbers)."""
    rnd = random.Random(f["event"] + f.get("kind", ""))
    a, b = f["teams"][0]["name"], f["teams"][1]["name"]
    out = []
    if f["kind"] == "result":
        w = f["winner"]
        lose = next((t["name"] for t in f["teams"] if w and t["name"] != w["name"]), b)
        res = re.sub(r"\s*\(.*?\)", "", f["result"]).strip().rstrip(".")
        if w:
            out.append(("hook", False, _pick(rnd, f"{w['name']} have done it!", f"What a finish. {w['name']} win it!",
                                             f"It's {w['name']}! They beat {lose}.")))
        else:
            out.append(("hook", False, _pick(rnd, f"{a} against {b}. Here's how it ended.", f"Full time in {a} versus {b}.")))
        out.append(("score", True, f"{res}." if res else "That's the match."))
        if f["bat"]:
            nm, team, s = f["bat"]
            r, bf = int(s.get("runs", 0)), int(s.get("ballsFaced", 0))
            out.append(("bat", False, _pick(rnd, f"Star with the bat: {nm}. {r} off {bf} balls.",
                                            f"{nm} was the man with the bat. {r} runs from {bf}.",
                                            f"Take a bow, {nm}. {r} off just {bf}.") if bf else f"{nm} top scored with {r}."))
        if f["bowl"]:
            nm, team, s = f["bowl"]
            wk, rc = int(s.get("wickets", 0)), int(s.get("conceded", 0))
            out.append(("bowl", True, _pick(rnd, f"And with the ball, {nm}. {wk} for {rc}.",
                                            f"{nm} did the damage with the ball. {wk} wickets for {rc} runs.",
                                            f"Don't forget {nm}. {wk} for {rc}, that changed the game.")))
        out.append(("end", False, _pick(rnd, "We call every big match live. Subscribe so you don't miss the next one.",
                                         "Watch the next one live with us. Hit subscribe.")))
    else:
        out.append(("hook", False, _pick(rnd, f"{a} against {b}. Who wins this one?", f"Big one today. {a} versus {b}.",
                                         f"{a} or {b}? Let's settle it.")))
        fa = [x for x in f.get("faces", []) if x[0]]
        if len(fa) == 2:
            out.append(("faces", True, _pick(rnd, f"{fa[0][0]} against {fa[1][0]}. Something has to give.",
                                             f"All eyes on {fa[0][0]} and {fa[1][0]}.")))
        out.append(("poll", False, f"Comment one for {a}, two for {b}."))
        out.append(("end", True, _pick(rnd, "We're live for every ball. The link is in the description.",
                                       "Join us live, every ball, the link is below.")))
    return out


# ---------------------------------------------------------------- drawing

_BG = {}


def _bg(c1, c2, t):
    """Deep navy with the teams' colours glowing in from the corners and slow light rays."""
    key = (c1, c2)
    if key not in _BG:
        base = Image.new("RGB", (VW, VH), NAVY)
        for col, (cx, cy) in ((c1, (0, 0)), (c2, (VW, VH))):
            m = Image.new("L", (VW, VH), 0)
            ImageDraw.Draw(m).ellipse((cx - 1100, cy - 1100, cx + 1100, cy + 1100), fill=200)
            m = m.filter(ImageFilter.GaussianBlur(220))
            base = Image.composite(Image.new("RGB", (VW, VH), col), base, m)
        glow = Image.new("L", (VW, VH), 0)
        ImageDraw.Draw(glow).ellipse((VW / 2 - 600, VH * 0.42 - 600, VW / 2 + 600, VH * 0.42 + 600), fill=90)
        base = Image.composite(Image.new("RGB", (VW, VH), (255, 240, 200)), base, glow.filter(ImageFilter.GaussianBlur(160)))
        _BG[key] = base
    im = _BG[key].copy()
    rays = Image.new("L", (VW // 4, VH // 4), 0)
    d = ImageDraw.Draw(rays)
    cx, cy = VW / 8, VH * 0.42 / 4
    for i in range(14):
        a0 = 2 * math.pi * i / 14 + t * 0.12
        a1 = a0 + 0.10
        d.polygon([(cx, cy), (cx + 700 * math.cos(a0), cy + 700 * math.sin(a0)),
                   (cx + 700 * math.cos(a1), cy + 700 * math.sin(a1))], fill=26)
    rays = rays.filter(ImageFilter.GaussianBlur(3)).resize((VW, VH), Image.BILINEAR)
    im = Image.composite(Image.new("RGB", (VW, VH), (255, 236, 170)), im, rays)
    return im.convert("RGBA")


def _text(im, xy, text, size, fill=WHITE, stroke=8, anchor="mm", scale=1.0, alpha=1.0, font="Anton-Regular.ttf", max_w=1000):
    if not text or alpha <= 0 or scale <= 0.01:
        return
    f = F(size, font)
    while f.getlength(text) > max_w and size > 30:
        size -= 6
        f = F(size, font)
    pad = stroke + 20
    w, h = int(f.getlength(text)) + 2 * pad, int(size * 1.5) + 2 * pad
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    ImageDraw.Draw(lay).text((w / 2, h / 2), text, font=f, fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=(0, 0, 0))
    if scale != 1.0:
        lay = lay.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.LANCZOS)
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    x, y = xy
    im.alpha_composite(lay, (int(x - lay.width / 2), int(y - lay.height / 2)))


def _pill(im, xy, text, size=44, bg=WHITE, fg=(10, 10, 10), alpha=1.0):
    if alpha <= 0:
        return
    f = F(size)
    w = int(f.getlength(text)) + 60
    h = int(size * 1.6)
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.rounded_rectangle((0, 0, w - 1, h - 1), h // 2, fill=bg)
    d.text((w / 2, h / 2), text, font=f, fill=fg, anchor="mm")
    if alpha < 1:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(lay, (int(xy[0] - w / 2), int(xy[1] - h / 2)))


_CUT = {}


def _person(name, team, h, bowler=False):
    """Player cut-out (or the 3D figure in team colours when there is no photo)."""
    key = (name, team, h)
    if key not in _CUT:
        im = TH._cutout(name, team, h, fetch=False) if name else None
        if im is None:
            col = TH._rgb({"name": team})
            im = TH._figure(col, h, bowler=bowler)
        _CUT[key] = TH._rim(im, (255, 255, 255), 6) if hasattr(TH, "_rim") else im
    return _CUT[key]


def _logo(t, size):
    try:
        return TH._logo(t.get("logo"), size, t["name"])
    except Exception:
        return None


def _brand(im, t):
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((40, 60, 330, 130), 14, fill=RED)
    d.text((185, 95), "AH CRICKET", font=F(44), fill=WHITE, anchor="mm")
    d.rounded_rectangle((VW - 330, 60, VW - 40, 130), 14, fill=(0, 0, 0, 170))
    d.text((VW - 185, 95), "REAL MATCH DATA", font=F(30), fill=YELLOW, anchor="mm")


def frame(f, scene, st, t, T):
    """One frame: scene name, seconds into the scene, seconds into the Short."""
    t1, t2 = f["teams"][0], f["teams"][1]
    c1, c2 = TH._rgb(t1), TH._rgb(t2)
    if f["kind"] == "result" and f.get("winner"):
        c1 = c2 = TH._rgb(f["winner"])
    im = _bg(c1, c2, T)
    a1, a2 = _abbr(t1), _abbr(t2)
    if scene == "hook":
        k = ease((st - 0.5) / 0.4)
        if k > 0:   # team badges fill the lower half
            show = [f["winner"]] if f["kind"] == "result" and f.get("winner") else [t1, t2]
            size = 420 if len(show) == 1 else 340
            for i, t in enumerate(show):
                lg = _logo(t, size)
                if lg is None:
                    continue
                lg = lg.convert("RGBA").resize((size, size))
                lg.putalpha(lg.getchannel("A").point(lambda v: int(v * k)))
                x = VW // 2 - size // 2 if len(show) == 1 else (110 if i == 0 else VW - 110 - size)
                im.alpha_composite(lg, (x, int(1250 + (1 - k) * 120)))
        if f["kind"] == "result" and f.get("winner"):
            _text(im, (VW / 2, 780), f"{_abbr(f['winner'])} WIN!", 260, YELLOW, 14, scale=pop(st / 0.45))
            _text(im, (VW / 2, 1010), f["comp"].upper(), 64, WHITE, 6, alpha=ease((st - 0.4) / 0.4))
        else:
            _text(im, (VW / 2, 700), f"{a1} vs {a2}", 230, YELLOW, 14, scale=pop(st / 0.45))
            _text(im, (VW / 2, 950), "WHO WINS?" if f["kind"] == "preview" else "FULL TIME", 140, WHITE, 10,
                  scale=pop((st - 0.35) / 0.4))
            _pill(im, (VW / 2, 1120), f["comp"].upper(), 46, alpha=ease((st - 0.6) / 0.3))
    elif scene == "score":
        for i, t in enumerate((t1, t2)):
            y = 640 + i * 330
            x = -1030 + 1050 * ease((st - i * 0.15) / 0.45)
            card = Image.new("RGBA", (980, 270), (0, 0, 0, 0))
            d = ImageDraw.Draw(card)
            d.rounded_rectangle((0, 0, 979, 269), 30, fill=(10, 14, 30, 225), outline=TH._rgb(t), width=8)
            lg = _logo(t, 190)
            if lg:
                card.alpha_composite(lg.convert("RGBA").resize((190, 190)), (30, 40))
            d.text((250, 70), t["name"].upper()[:20], font=F(56), fill=WHITE, anchor="lm")
            sc = re.sub(r"\s*\(.*?\)", "", t.get("score") or "").strip()
            ov = re.search(r"\((\d+(?:\.\d)?)/\d+ ov", t.get("score") or "")
            d.text((250, 175), sc or "-", font=F(96), fill=YELLOW, anchor="lm")
            if ov:
                d.text((950, 185), f"{ov.group(1)} OV", font=F(44), fill=(200, 205, 220), anchor="rm")
            im.alpha_composite(card, (int(x), y))
        res = re.sub(r"\s*\(.*?\)", "", f["result"]).strip()
        _text(im, (VW / 2, 1360), res.upper(), 70, WHITE, 6, alpha=ease((st - 0.6) / 0.4), max_w=980)
    elif scene in ("bat", "bowl"):
        who = f["bat"] if scene == "bat" else f["bowl"]
        nm, team, s = who
        p = _person(nm, team, 1050, bowler=scene == "bowl")
        k = ease(st / 0.5)
        x = int(VW / 2 - p.width / 2 + (1 - k) * 500)
        im.alpha_composite(p, (x, 330))
        g = Image.new("RGBA", (VW, 700), (0, 0, 0, 0))
        g.putalpha(Image.linear_gradient("L").resize((VW, 700)).point(lambda v: int(v * 0.85)))
        im.alpha_composite(g, (0, VH - 700))
        _pill(im, (VW / 2, 300), "STAR WITH THE BAT" if scene == "bat" else "STAR WITH THE BALL", 48,
              bg=YELLOW, alpha=ease(st / 0.3))
        _text(im, (VW / 2, 1430), nm.upper(), 110, WHITE, 8, alpha=ease((st - 0.2) / 0.3), max_w=1000)
        if scene == "bat":
            big = f"{int(s.get('runs', 0))}{'*' if s.get('notouts') else ''}"
            sub = f"OFF {int(s.get('ballsFaced', 0))} BALLS" if s.get("ballsFaced") else "RUNS"
        else:
            big = f"{int(s.get('wickets', 0))}/{int(s.get('conceded', 0))}"
            sub = "WICKETS / RUNS"
        _text(im, (VW / 2, 1620), big, 230, YELLOW, 12, scale=pop((st - 0.35) / 0.45))
        _text(im, (VW / 2, 1790), sub, 60, WHITE, 6, alpha=ease((st - 0.6) / 0.3))
    elif scene == "faces":
        fa = f.get("faces") or []
        for i, (nm, team) in enumerate(fa[:2]):
            p = _person(nm, team, 900, bowler=False)
            k = ease(st / 0.5)
            if i == 0:
                x = int(-p.width * 0.15 - (1 - k) * 600)
            else:
                p = p.transpose(Image.FLIP_LEFT_RIGHT)
                x = int(VW - p.width * 0.85 + (1 - k) * 600)
            im.alpha_composite(p, (x, 420 + i * 120))
            _text(im, (270 if i == 0 else VW - 270, 1420 + i * 0), (nm or team).split()[-1].upper(), 90, WHITE, 8,
                  alpha=ease((st - 0.3) / 0.3), max_w=480)
        _text(im, (VW / 2, 1000), "VS", 200, YELLOW, 12, scale=pop((st - 0.4) / 0.4))
    elif scene == "poll":
        _text(im, (VW / 2, 520), "YOUR PICK?", 160, WHITE, 10, scale=pop(st / 0.4))
        for i, t in enumerate((t1, t2)):
            y = 800 + i * 360
            k = ease((st - 0.2 - i * 0.15) / 0.4)
            card = Image.new("RGBA", (900, 280), (0, 0, 0, 0))
            d = ImageDraw.Draw(card)
            d.rounded_rectangle((0, 0, 899, 279), 40, fill=TH._rgb(t) + (240,), outline=WHITE, width=6)
            d.ellipse((30, 40, 230, 240), fill=WHITE)
            d.text((130, 140), str(i + 1), font=F(150), fill=(10, 10, 10), anchor="mm")
            d.text((270, 140), t["name"].upper()[:16], font=F(80), fill=WHITE, anchor="lm", stroke_width=4, stroke_fill=(0, 0, 0))
            card.putalpha(card.getchannel("A").point(lambda v: int(v * k)))
            im.alpha_composite(card, (90, y))
        _text(im, (VW / 2, 1600), "COMMENT 1 OR 2", 90, YELLOW, 8, alpha=ease((st - 0.6) / 0.3))
    elif scene == "end":
        _text(im, (VW / 2, 620), "EVERY BIG MATCH" if f["kind"] == "result" else "WATCH IT", 130, WHITE, 10, scale=pop(st / 0.4))
        _text(im, (VW / 2, 800), "LIVE" if f["kind"] == "result" else "LIVE WITH US", 200, YELLOW, 12, scale=pop((st - 0.25) / 0.4))
        if f.get("next"):
            _pill(im, (VW / 2, 1010), f"NEXT LIVE: {f['next']}", 52, alpha=ease((st - 0.5) / 0.3))
        elif f["kind"] == "preview":
            _pill(im, (VW / 2, 1010), "LINK IN THE DESCRIPTION", 52, alpha=ease((st - 0.5) / 0.3))
        k = 1 + 0.05 * math.sin(st * 6)
        b = Image.new("RGBA", (640, 150), (0, 0, 0, 0))
        d = ImageDraw.Draw(b)
        d.rounded_rectangle((0, 0, 639, 149), 75, fill=RED)
        d.text((320, 75), "SUBSCRIBE", font=F(80), fill=WHITE, anchor="mm")
        b = b.resize((int(640 * k), int(150 * k)))
        b.putalpha(b.getchannel("A").point(lambda v: int(v * ease((st - 0.7) / 0.3))))
        im.alpha_composite(b, (int(VW / 2 - b.width / 2), int(1300 - b.height / 2)))
    _brand(im, T)
    d = ImageDraw.Draw(im)   # honest label: graphics from real data, no match footage
    d.text((VW / 2, VH - 60), "Graphics from real match data · no match footage", font=F(30, "FreeSansBold.ttf"),
           fill=(220, 225, 235), anchor="mm")
    return im.convert("RGB")


def render(f, out):
    lines = script(f)
    audio, sr, spans = speak([(e, txt) for _, e, txt in lines])
    scenes = []   # (name, start, end) in seconds
    for (name, _, _), (s0, s1) in zip(lines, spans):
        if scenes and scenes[-1][0] == name:
            scenes[-1] = (name, scenes[-1][1], s1)
        else:
            scenes.append((name, s0, s1))
    scenes = [(n, s0, (scenes[i + 1][1] if i + 1 < len(scenes) else s1 + 1.2)) for i, (n, s0, s1) in enumerate(scenes)]
    total = scenes[-1][2]
    audio = np.concatenate([audio, np.zeros(max(0, int((total + 0.5) * sr) - len(audio)), dtype=np.float32)])
    wav = os.path.join(tempfile.gettempdir(), f"short-{f['event']}.wav")
    pcm = (np.clip(audio, -1, 1) * 32767).astype("<i2").tobytes()
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "-", wav],
                   input=pcm, check=True)
    n = int(total * FPS)
    crowd = f"anoisesrc=color=pink:amplitude=0.04:duration={total + 1}"
    cmd = ["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}", "-r", str(FPS),
           "-i", "-", "-i", wav, "-f", "lavfi", "-i", crowd,
           "-filter_complex", "[2]lowpass=f=1200,highpass=f=150,volume=0.5[c];[1][c]amix=inputs=2:duration=first:normalize=0[a]",
           "-map", "0:v", "-map", "[a]", "-c:v", "libx264", "-preset", "medium", "-crf", "20", "-pix_fmt", "yuv420p",
           "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i in range(n):
        T = i / FPS
        sc = next((s for s in scenes if s[1] <= T < s[2]), scenes[-1])
        p.stdin.write(frame(f, sc[0], T - sc[1], T, total).tobytes())
    p.stdin.close()
    p.wait()
    log(f"Short made: {out} ({total:.1f} s, {[s[0] for s in scenes]})")
    return out, lines


# ---------------------------------------------------------------- posting

def meta(f, live_url=None):
    a, b = f["teams"][0]["name"], f["teams"][1]["name"]
    comp = f["comp"]
    if f["kind"] == "result":
        w = f.get("winner")
        if w:
            lose = next(t["name"] for t in f["teams"] if t["name"] != w["name"])
            title = f"{w['name']} beat {lose}!"
        else:
            title = f"{a} vs {b}: how it ended"
        if f.get("bat"):
            nm, _, s = f["bat"]
            title += f" {nm} {int(s.get('runs', 0))}{'*' if s.get('notouts') else ''}"
        title = f"{title} | {comp} #shorts"
        desc = f"{f['result']}.\n"
    else:
        title = f"{a} vs {b}: who wins? | {comp} live today #shorts"
        desc = f"{a} vs {b}, {f['label'] or comp}. Comment 1 for {a}, 2 for {b}.\n"
    if live_url:
        desc += f"\nWatch live with Jack & Ollie: {live_url}\n"
    desc += ("\nLive score graphics and commentary from real match data. No match footage. "
             "Commentary voices are AI.\n#cricket #" + re.sub(r"\W", "", comp.lower()))
    return title[:100], desc


def _load_log():
    try:
        with open(LOG) as fh:
            return json.load(fh)
    except Exception:
        return []


def _save_log(rows):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "w") as fh:
        json.dump(rows[-300:], fh, indent=1)


def upload(path, title, desc):
    import requests
    from live import ytlive
    tok = ytlive._token()
    body = {"snippet": {"title": title, "description": desc, "categoryId": "17", "tags": ["cricket", "shorts"],
                        "defaultLanguage": "en"},
            "status": {"privacyStatus": os.environ.get("SHORTS_PRIVACY") or "public", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    r = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                      headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json",
                               "X-Upload-Content-Type": "video/mp4"}, json=body, timeout=60)
    r.raise_for_status()
    with open(path, "rb") as fh:
        up = requests.put(r.headers["Location"], data=fh, headers={"Content-Type": "video/mp4"}, timeout=600)
    up.raise_for_status()
    j = up.json()
    log(f"Uploaded ({j.get('status', {}).get('privacyStatus')}, upload status {j.get('status', {}).get('uploadStatus')}): "
        f"https://youtube.com/shorts/{j['id']} · {title}")
    return j["id"], j.get("status", {})


def _live_url(event):
    """Our live (upcoming, live now, or finished) video for this match, if we made one."""
    try:
        from live import ytlive
        tok = ytlive._token()
        for status in ("upcoming", "active", "completed"):
            j = ytlive._call("GET", f"liveBroadcasts?part=snippet&broadcastStatus={status}&maxResults=50", tok)
            for b in j.get("items", []):
                if ytlive.marker(event) in (b.get("snippet") or {}).get("description", ""):
                    return f"https://youtube.com/live/{b['id']}"
    except Exception as e:
        log(f"(live link lookup failed: {str(e)[:120]})")
    return None


def due(now=None):
    """[(kind, league, event, name, start)] worth a Short now, most important first."""
    now = now or time.time()
    done = {(r["kind"], str(r["event"])) for r in _load_log()}
    out = []
    for league, event, state, name, start in espn.matches(extra=True, keep=lambda n, ln: auto.priority(n, ln) is not None):
        pr = auto.priority(name, espn.LEAGUE_NAMES.get(league, ""))
        if pr is None:
            continue
        st = espn.start_time(start) or 0
        if state == "pre" and 3600 <= st - now <= 5 * 3600 and ("preview", str(event)) not in done:
            out.append((pr, "preview", league, event, name, start))
        elif state == "post" and now - st <= 16 * 3600 and ("result", str(event)) not in done:
            out.append((pr, "result", league, event, name, start))
    out.sort(key=lambda x: (x[0], x[1] != "result"))
    return [x[1:] for x in out]


def run_auto(upload_it=False, out_dir="previews/shorts"):
    if os.environ.get("CRICKET_SHORTS", "1") == "0":
        log("Cricket Shorts are off (CRICKET_SHORTS=0)")
        return
    rows = _load_log()
    now = time.time()
    today = [r for r in rows if r.get("posted") and now - r["at"] < 86400]
    if upload_it and len(today) >= MAX_DAY:
        log(f"{len(today)} Shorts in the last 24 h: none now")
        return
    if upload_it and today and now - max(r["at"] for r in today) < GAP:
        log("Last Short was less than the gap ago: none now")
        return
    todo = due(now)
    log(f"Shorts due: {[(k, n) for k, _, _, n, _ in todo]}")
    for kind, league, event, name, start in todo[:1]:   # one per run: keeps the pace slow and steady
        f = facts(league, event)
        f["kind"] = kind
        if kind == "result" and not (f.get("bat") or f.get("bowl")):
            log(f"No figures for {name}: skipped")
            rows.append({"kind": kind, "event": str(event), "at": now, "posted": False})
            continue
        os.makedirs(out_dir, exist_ok=True)
        path = os.path.join(out_dir, f"{kind}-{event}.mp4")
        render(f, path)
        url = _live_url(event)
        title, desc = meta(f, url)
        vid = None
        if upload_it:
            vid, _ = upload(path, title, desc)
        rows.append({"kind": kind, "event": str(event), "name": name, "at": now, "posted": bool(vid), "id": vid,
                     "title": title})
    _save_log(rows)


def main(argv):
    if argv and argv[0] == "render":
        league, event = argv[1], argv[2]
        f = facts(league, event)
        f["kind"] = argv[3] if len(argv) > 3 else ("result" if f["state"] == "post" else "preview")
        out = argv[4] if len(argv) > 4 else f"previews/shorts/{f['kind']}-{event}.mp4"
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        render(f, out)
        title, desc = meta(f, "https://youtube.com/live/EXAMPLE")
        with open(out.rsplit(".", 1)[0] + ".txt", "w") as fh:
            fh.write(title + "\n\n" + desc)
        print(title)
    elif argv and argv[0] == "auto":
        run_auto("--upload" in argv)
    else:
        print(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
