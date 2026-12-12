"""The goal's 3D replay as a vertical YouTube Short (1080x1920): the goal, then the shot again in slow motion,
with the real facts and clear labels (3D animation from live data, not match video). Uploaded at a safe pace:
at most FOOTBALL_SHORTS_MAX a day (default 3), at least FOOTBALL_SHORTS_GAP minutes apart (default 60), never twice
for the same goal.

    python -m football.replay3d.short SPEC.json FRAMES_DIR OUT.mp4 [--upload]
"""
import datetime as dt
import json
import os
import subprocess
import sys

from PIL import Image, ImageDraw

from football.replay3d.choreo import FPS
from football.replay3d.compose import A, B, M_, CYAN, GOLD, GREEN, NAVY, WHITE, Clip, cl, proj, surname

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
VW, VH = 1080, 1920
TOP, SQ = 360, 1080          # the 3D square sits from y=360 to y=1440
END = int(1.6 * FPS)


def _timeline(c):
    """[(source frame, time in the play, slow?)]: the whole move, then the shot again at half speed."""
    p = c.p
    out = [(i, i / FPS, False) for i in range(p.nframes)]
    a, b = int(max(0, p.t_shot - 1.0) * FPS), min(p.nframes - 1, int((p.t_goal + 0.8) * FPS))
    for i in range(a, b + 1):
        out += [(i, i / FPS, True), (i, i / FPS, True)]
    return out


def _centres(c, frames):
    """Where the square crop sits (follows the ball, smoothed)."""
    xs = []
    for i in range(c.p.nframes):
        j = os.path.join(frames, f"f{i:04d}.json")
        if os.path.exists(j):
            info = json.load(open(j))
            xs.append(proj(info)(*info["ball"])[0])
        else:
            xs.append(xs[-1] if xs else 960)
    sm = []
    for i in range(len(xs)):
        w = xs[max(0, i - 10):i + 11]
        sm.append(min(max(sum(w) / len(w), 540), 1380))
    return sm


def _header(d, c, t, slow):
    s = c.s
    sc = s["score_after"] if t >= c.p.t_goal + 0.5 or slow else s["score_before"]
    d.rectangle((0, 0, VW, TOP), fill=NAVY)
    d.rounded_rectangle((60, 60, 470, 112), 12, fill=(30, 40, 80), outline=CYAN, width=2)
    d.text((265, 86), "3D GOAL REPLAY", font=A(34), fill=CYAN, anchor="mm")
    d.rounded_rectangle((490, 60, 1020, 112), 12, fill=GREEN)
    d.text((755, 86), "REAL MATCH · LIVE DATA · 3D ANIMATION", font=A(25), fill=WHITE, anchor="mm")
    name = surname(s.get("scorer")) or "GOAL"
    f = A(118 if len(name) <= 9 else 92)
    d.text((VW / 2, 200), name, font=f, fill=c.acol if sum(c.acol) > 200 else WHITE, anchor="mm",
           stroke_width=3, stroke_fill=(0, 0, 0))
    line = f"{s['home']['name'].upper()}  {sc[0]}-{sc[1]}  {s['away']['name'].upper()}  ·  {s.get('minute', '')}"
    d.text((VW / 2, 312), line, font=B(40), fill=GOLD, anchor="mm")


def _footer(d, c, t, slow):
    s = c.s
    d.rectangle((0, TOP + SQ, VW, VH), fill=NAVY)
    y = TOP + SQ + 30
    for t0, kind, txt, col in c.events:
        if t0 > t and not slow:
            continue
        d.rounded_rectangle((50, y, VW - 50, y + 92), 14, fill=(18, 26, 56))
        d.rectangle((50, y, 60, y + 92), fill=col)
        d.text((84, y + 26), s.get("minute") or "", font=A(30), fill=CYAN, anchor="lm")
        d.text((180, y + 26), kind, font=A(30), fill=col, anchor="lm")
        d.rounded_rectangle((VW - 300, y + 10, VW - 66, y + 42), 9, fill=GREEN)
        d.text((VW - 183, y + 26), "REAL EVENT · FEED", font=M_(18), fill=WHITE, anchor="mm")
        f = M_(30) if M_(30).getlength(txt) < VW - 180 else M_(24)
        d.text((84, y + 66), txt, font=f, fill=WHITE, anchor="lm")
        y += 106
    d.text((VW / 2, VH - 58), "3D animation from the live data feed · not match video", font=M_(26), fill=(200, 210, 230), anchor="mm")
    d.text((VW / 2, VH - 22), "AH FOOTBALL", font=A(26), fill=CYAN, anchor="mm")


def make(spec, frames, out):
    c = Clip(spec)
    tl = _timeline(c)
    cx = _centres(c, frames)
    tmp = out + ".video.mp4"
    enc = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{VW}x{VH}",
                            "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", tmp],
                           stdin=subprocess.PIPE)
    last = None
    slow_start = None
    for k, (i, t, slow) in enumerate(tl + [(c.p.nframes - 1, c.p.dur, True)] * END):
        png = os.path.join(frames, f"f{i:04d}.png")
        if os.path.exists(png):
            last = (Image.open(png).convert("RGB").resize((1920, 1080), Image.LANCZOS), json.load(open(png[:-4] + ".json")))
        if last is None:
            continue
        if slow and slow_start is None:
            slow_start = k
        img, info = last
        big = img.convert("RGBA")
        ov = Image.new("RGBA", big.size)
        d = ImageDraw.Draw(ov)
        P = proj(info)
        c.trail(d, P, t)
        if not slow:
            c.nametag(d, P, info["players"].get(c.p.scorer["id"]) or [0, 0], t)
        if c.p.t_goal <= t < c.p.t_goal + 0.12 and not slow:
            big = Image.blend(big, Image.new("RGBA", big.size, (255, 255, 255, 255)), 0.5)
        big = Image.alpha_composite(big, ov)
        x0 = int(cx[i] - SQ / 2)
        sq = big.crop((x0, 0, x0 + SQ, SQ))
        if k >= len(tl):   # end card over the last frame
            sq = Image.blend(sq, Image.new("RGBA", sq.size, NAVY + (255,)), 0.6)
        canvas = Image.new("RGBA", (VW, VH), NAVY + (255,))
        canvas.paste(sq, (0, TOP))
        g = ImageDraw.Draw(canvas)
        _header(g, c, t, slow)
        _footer(g, c, t, slow)
        if slow and k < len(tl):
            g.rounded_rectangle((VW - 330, TOP + 24, VW - 30, TOP + 84), 12, fill=(0, 0, 0, 170))
            g.text((VW - 180, TOP + 54), "SLOW MOTION", font=A(36), fill=GOLD, anchor="mm")
        if not slow and t >= c.p.t_goal + 0.15:
            dt_ = t - c.p.t_goal - 0.15
            a = cl(dt_ / 0.3) * cl((2.4 - dt_) / 0.3)
            if a > 0:
                g.rectangle((0, TOP + 380, VW, TOP + 640), fill=GOLD + (int(240 * a),))
                g.text((VW / 2, TOP + 505), "GOAL!", font=A(int(200 * (1 + 0.2 * (1 - cl(dt_ / 0.3))))), fill=NAVY + (int(255 * a),), anchor="mm")
        if k >= len(tl):
            g.text((VW / 2, TOP + 470), "EVERY GOAL IN 3D", font=A(84), fill=WHITE, anchor="mm")
            g.text((VW / 2, TOP + 580), "from the live data · AH FOOTBALL", font=B(40), fill=CYAN, anchor="mm")
        enc.stdin.write(canvas.convert("RGB").tobytes())
    enc.stdin.close()
    enc.wait()
    dur = (len(tl) + END) / FPS
    goal1 = c.p.t_goal
    goal2 = (slow_start or len(tl)) / FPS + 2 * (c.p.t_goal - max(0, c.p.t_shot - 1.0))
    C = os.path.join(ROOT, "assets", "crowd")
    d1, d2 = int(goal1 * 1000), int(goal2 * 1000)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", tmp,
                    "-stream_loop", "-1", "-i", os.path.join(C, "360703-eguobyte-large-crowd-medium-distance-stereo.ogg"),
                    "-i", os.path.join(C, "211146-unfa-another-crowd.ogg"), "-i", os.path.join(C, "applause-i.ogg"),
                    "-filter_complex",
                    f"[1:a]atrim=0:{dur},volume=0.45[bed];[2:a]atrim=0:5,adelay={d1}|{d1},volume=1.2[r1];"
                    f"[2:a]atrim=0:4,asetrate=44100*0.85,aresample=48000,adelay={d2}|{d2},volume=0.8[r2];"
                    f"[3:a]atrim=0:5,adelay={d1 + 400}|{d1 + 400},volume=0.7[ap];"
                    f"[bed][r1][r2][ap]amix=inputs=4:normalize=0,atrim=0:{dur},afade=t=out:st={dur - 1}:d=1,loudnorm=I=-14:TP=-1.5[a]",
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "160k", "-shortest",
                    "-movflags", "+faststart", out], check=True)
    os.remove(tmp)
    return dur


# ---------------- upload ----------------
def _yt(method, path, tok, **kw):
    import requests
    r = requests.request(method, f"https://www.googleapis.com/youtube/v3/{path}", headers={"Authorization": f"Bearer {tok}"},
                         timeout=30, **kw)
    r.raise_for_status()
    return r.json() if r.text else {}


def recent_shorts(tok):
    """Our 3D goal Shorts from the channel's latest uploads: [(published datetime, description)]."""
    ch = _yt("GET", "channels?part=contentDetails&mine=true", tok)
    up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    items = _yt("GET", f"playlistItems?part=snippet&maxResults=50&playlistId={up}", tok).get("items") or []
    out = []
    for it in items:
        sn = it.get("snippet") or {}
        if "3D replay" in (sn.get("title") or ""):
            when = dt.datetime.fromisoformat(sn["publishedAt"].replace("Z", "+00:00"))
            out.append((when, sn.get("description") or ""))
    return out


def allowed(spec, recent, now=None):
    now = now or dt.datetime.now(dt.timezone.utc)
    mx = int(os.environ.get("FOOTBALL_SHORTS_MAX", "3"))
    gap = int(os.environ.get("FOOTBALL_SHORTS_GAP", "60"))
    if any(f"Replay ID: {spec['id']}" in d for _, d in recent):
        return False, "this goal already has a Short"
    today = [w for w, _ in recent if now - w < dt.timedelta(hours=24)]
    if len(today) >= mx:
        return False, f"{mx} Shorts in the last 24 hours already"
    if today and min(now - w for w in today) < dt.timedelta(minutes=gap):
        return False, f"last Short less than {gap} min ago"
    return True, ""


def meta(spec):
    s = spec
    scorer = s.get("scorer") or "Goal"
    att = s["home"] if s["att_side"] == "home" else s["away"]
    opp = s["away"] if s["att_side"] == "home" else s["home"]
    how = "penalty" if s["kind"] == "penalty_goal" else "header" if s.get("header") else "goal"
    title = f"{scorer} {how} for {att['name']} against {opp['name']} · 3D replay from live data #Shorts"
    if len(title) > 100:
        title = f"{scorer} {how} · {att['name']} · 3D replay from live data #Shorts"[:100]
    sc = s["score_after"]
    facts = " · ".join(x for x in (s.get("minute"), s.get("foot"), s.get("where"), s.get("corner")) if x)
    desc = (f"{scorer} scores for {att['name']} ({s['home']['name']} {sc[0]}-{sc[1]} {s['away']['name']}, {s.get('league', '')}).\n"
            f"{facts}\n"
            + (f"Assist: {s['assist']}\n" if s.get("assist") else "")
            + "\nThis is NOT match video. It is a 3D animation made by AH FOOTBALL from the live data feed: the line-ups, "
              "the spot of the shot, the scorer, the corner of the goal and the score are real; the player movement is animated.\n"
              "We follow matches live with our own graphics and commentary.\n\n"
              f"Replay ID: {s['id']}\n#football #{''.join(ch for ch in att['name'] if ch.isalnum())} #Shorts")
    tags = ["football", "goal", "3D replay", att["name"], opp["name"], scorer, s.get("league") or "football", "shorts"]
    return title, desc, [t for t in tags if t]


def upload(spec, path):
    import requests
    from bot.youtube import _token
    tok = _token()
    recent = recent_shorts(tok)
    ok, why = allowed(spec, recent)
    if not ok:
        print(f"No Short for this goal: {why}")
        return None
    title, desc, tags = meta(spec)
    body = {"snippet": {"title": title, "description": desc, "tags": tags, "categoryId": "17"},
            "status": {"privacyStatus": os.environ.get("FOOTBALL_SHORTS_PRIVACY") or "public", "selfDeclaredMadeForKids": False,
                       "containsSyntheticMedia": True}}
    size = os.path.getsize(path)
    start = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                          data=json.dumps(body), timeout=60)
    if start.status_code != 200 or "Location" not in start.headers:
        raise RuntimeError(f"YouTube upload refused ({start.status_code}): {start.text[:300]}")
    with open(path, "rb") as f:
        put = requests.put(start.headers["Location"], data=f, timeout=600,
                           headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    if put.status_code not in (200, 201):
        raise RuntimeError(f"YouTube upload failed ({put.status_code}): {put.text[:300]}")
    vid = put.json().get("id")
    print(f"Short posted: https://youtube.com/shorts/{vid}")
    return vid


if __name__ == "__main__":
    spec = json.load(open(sys.argv[1]))
    print("Short:", round(make(spec, sys.argv[2], sys.argv[3]), 1), "s")
    if "--upload" in sys.argv:
        upload(spec, sys.argv[3])
