#!/usr/bin/env python3
"""Post the next cooking reel to a Facebook page as a Reel (My Daily Life, 18 Dec).

Queue = story4/post/cricket.json on claude/explainer-shorts (the AH CRICKET cooking queue), in order.
A reel is skipped once a reel with the same title is on the page. Posts only when the page's last
reel is at least GAP_H hours old. Never prints a token.

env: FB_USER_TOKEN (user token with pages_manage_posts; the page token is fetched from it),
     FB_PAGE (page id), QUEUE, GAP_H (default 4), DRY=1 (list only, post nothing)
usage: python3 fb_reels.py  (run from the explainer-shorts checkout so queue file paths resolve)
"""
import datetime as dt, json, os, re, sys, time, urllib.parse, urllib.request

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
tags = " ".join("#" + re.sub(r"\W+", "", t) for t in (m.get("tags") or [])[:4] if 2 < len(re.sub(r"\W+", "", t)) <= 20)
desc = (m.get("description") or "").split("\n\n")[0].replace("#shorts", "").strip()
caption = "\n\n".join(x for x in (title, desc if desc and norm(desc) != norm(title) else "", (tags + " #reels #food #cooking").strip()) if x)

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
print("POSTED", m["title"], "-> https://www.facebook.com/reel/" + vid)
