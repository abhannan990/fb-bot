"""Uploads every reel to YouTube Shorts too (YouTube Data API, no extra library).

Needs 3 GitHub secrets (see guides/6-youtube.md): YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN.
If they are missing, YouTube is simply skipped.
"""
import json
import os
import re

import requests

from .util import log, strip_emoji


def enabled(cfg):
    yc = cfg.get("youtube") or {}
    keys = all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))
    return yc.get("enabled", True) and keys


def _token():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    if r.status_code != 200:
        raise RuntimeError(f"YouTube sign-in failed ({r.status_code}): {r.text[:200]}")
    return r.json()["access_token"]


def _title(data, story):
    t = strip_emoji(data.get("image_headline") or story.get("title", "")).strip()
    t = t.title() if t.isupper() else t
    t = re.sub(r"\s+", " ", t)[:85].strip()
    return f"{t} #Shorts"


def upload_short(cfg, video_path, data, story, caption):
    """Returns the YouTube video id."""
    yc = cfg.get("youtube") or {}
    tags = [h.lstrip("#") for h in (data.get("hashtags") or [])][:8] + ["cricket", "shorts"]
    desc = re.sub(r"[<>]", "", caption)[:4500]
    meta = {
        "snippet": {"title": _title(data, story), "description": desc, "tags": tags,
                    "categoryId": "17"},  # 17 = Sports
        "status": {"privacyStatus": yc.get("privacy", "public"), "selfDeclaredMadeForKids": False},
    }
    token = _token()
    size = os.path.getsize(video_path)
    start = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
        data=json.dumps(meta), timeout=60)
    if start.status_code != 200 or "Location" not in start.headers:
        raise RuntimeError(f"YouTube upload refused ({start.status_code}): {start.text[:300]}")
    with open(video_path, "rb") as f:
        put = requests.put(start.headers["Location"], data=f, timeout=600,
                           headers={"Authorization": f"Bearer {token}", "Content-Type": "video/mp4"})
    if put.status_code not in (200, 201):
        raise RuntimeError(f"YouTube upload failed ({put.status_code}): {put.text[:300]}")
    vid = put.json().get("id")
    log(f"Posted to YouTube Shorts: https://youtube.com/shorts/{vid}")
    return vid
