"""Step 3: upload the Reel to the Facebook Page with the Graph API (Reels Publishing API)."""
import datetime as dt
import os
import time
from pathlib import Path

import requests


def _next_slot(post_times):
    now = dt.datetime.now()
    for day in range(0, 30):
        for hhmm in sorted(post_times):
            h, m = map(int, hhmm.split(":"))
            slot = (now + dt.timedelta(days=day)).replace(hour=h, minute=m, second=0, microsecond=0)
            if slot > now + dt.timedelta(minutes=15):
                return int(slot.timestamp())
    raise RuntimeError("no schedule slot found")


def _token():
    token = os.environ.get("FB_PAGE_TOKEN")
    if not token:
        raise SystemExit("Set the FB_PAGE_TOKEN environment variable (a Page token, or a user/system-user token "
                         "that manages the Page).")
    return token


def page_token(cfg):
    """Accepts a Page token, or a user / system-user (bot) token that manages the Page and swaps it
    for that Page's own token."""
    fb = cfg["facebook"]
    g = f"https://graph.facebook.com/{fb['graph_version']}"
    token = _token()
    r = requests.get(f"{g}/{fb['page_id']}", params={"fields": "access_token,name", "access_token": token}, timeout=30)
    data = r.json()
    return data.get("access_token") or token


def list_pages(cfg):
    """Print the Pages this token can manage, with their ids and tasks (read-only)."""
    g = f"https://graph.facebook.com/{cfg['facebook']['graph_version']}"
    r = requests.get(f"{g}/me/accounts", params={"fields": "id,name,tasks", "limit": 100,
                                                  "access_token": _token()}, timeout=30)
    data = r.json()
    if "error" in data:
        print("Facebook said:", data["error"].get("message"))
        return
    for pg in data.get("data", []):
        print(f"{pg['id']:>20}  {pg['name']}  tasks: {','.join(pg.get('tasks', []))}")
    print("Copy the id of your restoration Page into config.yaml -> facebook -> page_id.")


def post_reel(video_path, description, cfg):
    fb = cfg["facebook"]
    g = f"https://graph.facebook.com/{fb['graph_version']}"
    page = fb["page_id"]
    token = page_token(cfg)

    r = requests.post(f"{g}/{page}/video_reels", data={"upload_phase": "start", "access_token": token}, timeout=60)
    r.raise_for_status()
    video_id = r.json()["video_id"]

    size = Path(video_path).stat().st_size
    with open(video_path, "rb") as f:
        r = requests.post(f"https://rupload.facebook.com/video-upload/{fb['graph_version']}/{video_id}",
                          headers={"Authorization": f"OAuth {token}", "offset": "0", "file_size": str(size)},
                          data=f, timeout=600)
    r.raise_for_status()

    mode = fb.get("mode", "draft")
    finish = {"upload_phase": "finish", "video_id": video_id, "description": description,
              "access_token": token}
    if mode == "publish":
        finish["video_state"] = "PUBLISHED"
    elif mode == "schedule":
        finish["video_state"] = "SCHEDULED"
        finish["scheduled_publish_time"] = _next_slot(fb["post_times"])
    else:
        finish["video_state"] = "DRAFT"
    r = requests.post(f"{g}/{page}/video_reels", data=finish, timeout=60)
    r.raise_for_status()

    # wait for Facebook to finish processing so errors show up in the log
    for _ in range(30):
        s = requests.get(f"{g}/{video_id}", params={"fields": "status", "access_token": token}, timeout=30).json()
        status = s.get("status", {}).get("video_status")
        if status in ("ready", "error"):
            break
        time.sleep(10)
    return {"fb_video_id": video_id, "mode": mode, "fb_status": status}
