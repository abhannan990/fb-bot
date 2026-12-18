#!/usr/bin/env python3
"""Post the next cooking reel to a Facebook page as a Reel (My Daily Life, 18 Dec).

Queue = story4/post/cricket.json on claude/explainer-shorts (the AH CRICKET cooking queue), in order.
A reel is skipped once a reel with the same title is on the page. Posts only when the page's last
reel is at least GAP_H hours old. Never prints a token.

env: FB_USER_TOKEN (user token with pages_manage_posts; the page token is fetched from it),
     FB_PAGE (page id), QUEUE, GAP_H (default 4), DRY=1 (list only, post nothing)
usage: python3 fb_reels.py  (run from the explainer-shorts checkout so queue file paths resolve)
"""
import datetime as dt, json, os, re, subprocess, sys, tempfile, textwrap, time, urllib.parse, urllib.request

V = "v21.0"
G = f"https://graph.facebook.com/{V}/"


def call(url, data=None, headers=None, method=None):
    body = urllib.parse.urlencode(data).encode() if isinstance(data, dict) else data
    req = urllib.request.Request(url, data=body, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return json.load(r)
    except urllib.error.HTTPError as e:
        msg = e.read().decode(errors="replace")
        for t in SECRETS:
            msg = msg.replace(t, "***")
        raise SystemExit(f"Facebook error {e.code}: {msg[:800]}")


def gget(path, tok, **p):
    p["access_token"] = tok
    return call(G + path + "?" + urllib.parse.urlencode(p))


# 18 Dec: the first bot reel got 2 views vs 73-90 for hand-posted ones. Facebook picked its LAST frame ("So chop it up")
# as the cover, and the caption was a long paragraph. Hand-posted reels have a hook cover and a short caption.
# Cover = one frame (second, hook text). Older reels open without a title sticker, so they get a big hook here.
COVERS = {
    "mwegg-v1": (20.0, "EGG EXPLODES?"),
    "onion-v1": (2.5, "WHY ONIONS MAKE YOU CRY"),
    "chicken-v1": (3.2, "WASHING RAW CHICKEN?"),
    "popcorn-v1": (17.5, "WHAT'S INSIDE POPCORN?"),
    "grease-v1": (12.0, "NEVER USE WATER!"),
    "spicy-v2": (2.0, "NEVER DRINK WATER"),
}
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"


def make_cover(path):
    key = os.path.splitext(os.path.basename(path))[0]
    t, hook = COVERS.get(key, (0.5, ""))
    out = tempfile.mktemp(suffix=".jpg")
    vf = "scale=1080:1920"
    if hook:
        tf = tempfile.mktemp(suffix=".txt")
        open(tf, "w").write("\n".join(textwrap.wrap(hook, 12)))
        vf += (f",drawtext=fontfile={FONT}:textfile={tf}:fontsize=96:fontcolor=0xFFD21F:line_spacing=18"
               ":box=1:boxcolor=black@0.82:boxborderw=34:x=(w-text_w)/2:y=h*0.07:borderw=4:bordercolor=black")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-ss", str(t), "-i", path, "-frames:v", "1", "-vf", vf, "-q:v", "2", out], check=True)
    return out


def set_cover(vid, path, ptok):
    img = make_cover(path)
    r = subprocess.run(["curl", "-sS", "-X", "POST", f"{G}{vid}/thumbnails", "-F", f"source=@{img};type=image/jpeg",
                        "--form-string", "is_preferred=true", "--form-string", "access_token=" + ptok],
                       capture_output=True, text=True)
    print("cover:", (r.stdout + r.stderr).replace(ptok, "***")[:300])


def done(msg):
    print(msg)
    sys.exit(0)


norm = lambda s: re.sub(r"\W+", " ", re.sub(r"#\w+", " ", s.lower())).strip()

user = os.environ["FB_USER_TOKEN"]
SECRETS = [user]
page = os.environ.get("FB_PAGE", "").strip()
pages = gget("me/accounts", user, fields="id,name,access_token", limit=100).get("data", [])
pg = next((p for p in pages if p["id"] == page), None)
if not pg:
    raise SystemExit(f"Token can't reach page {page}. Pages it reaches: {[p['name'] for p in pages]}")
ptok = pg["access_token"]
SECRETS.append(ptok)
print("Page:", pg["name"], pg["id"])
if os.environ.get("COVER_FIX"):          # "VIDEO_ID path/to/reel.mp4": set the cover of a reel already on the page
    vid, f = os.environ["COVER_FIX"].split()
    set_cover(vid, f, ptok)
    sys.exit(0)

# reels already on the page
posted, last = [], None
url = G + f"{page}/video_reels?" + urllib.parse.urlencode({"fields": "id,description,created_time", "limit": 100, "access_token": ptok})
for _ in range(10):
    r = call(url)
    for v in r.get("data", []):
        posted.append(norm(v.get("description") or ""))
        t = dt.datetime.strptime(v["created_time"], "%Y-%m-%dT%H:%M:%S%z")
        last = max(last, t) if last else t
    url = (r.get("paging") or {}).get("next")
    if not url:
        break
print("Reels on page:", len(posted), "| last:", last)

q = json.load(open(os.environ.get("QUEUE", "story4/post/cricket.json")))
todo = [m for m in q if os.path.exists(m["file"]) and not any(d.startswith(norm(m["title"])) for d in posted)]
print("Waiting to post:", len(todo))
for m in todo:
    print("  ", m["title"])
if not todo:
    done("Nothing new to post.")
now = dt.datetime.now(dt.timezone.utc)
gap = float(os.environ.get("GAP_H", "4")) - 0.25
if last and (now - last).total_seconds() < gap * 3600:
    done(f"Last reel {last:%H:%M} UTC is under {os.environ.get('GAP_H', '4')} h old: wait.")
if os.environ.get("DRY") == "1":
    done("DRY=1: nothing posted.")

m = todo[0]
title = re.sub(r"\s*#shorts\b", "", m["title"], flags=re.I).strip()
tags = " ".join("#" + re.sub(r"\W+", "", t) for t in (m.get("tags") or [])[:2] if 2 < len(re.sub(r"\W+", "", t)) <= 20)
caption = title + "\n" + (tags + " #food #foodie").strip()     # short, like the hand-posted reels
size = os.path.getsize(m["file"])
s = call(G + f"{page}/video_reels", {"upload_phase": "start", "access_token": ptok})
vid = s["video_id"]
with open(m["file"], "rb") as f:
    u = call(f"https://rupload.facebook.com/video-upload/{V}/{vid}", f.read(),
             {"Authorization": "OAuth " + ptok, "offset": "0", "file_size": str(size), "Content-Type": "application/octet-stream"}, "POST")
print("upload:", u)
fin = call(G + f"{page}/video_reels", {"upload_phase": "finish", "video_id": vid, "video_state": "PUBLISHED",
                                      "description": caption, "access_token": ptok})
print("finish:", fin)
for _ in range(40):
    st = gget(vid, ptok, fields="status")
    ph = (st.get("status") or {})
    print("status:", ph.get("video_status"), (ph.get("publishing_phase") or {}).get("status"))
    if ph.get("video_status") in ("ready", "error") or (ph.get("publishing_phase") or {}).get("status") == "complete":
        break
    time.sleep(15)
set_cover(vid, m["file"], ptok)
print("POSTED", m["title"], "-> https://www.facebook.com/reel/" + vid)
