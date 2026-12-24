"""Uploads a finished Short to the explainer channel and reads back what the channel already has.

Uses the YouTube Data API with the 3 secrets YT_CLIENT_ID, YT_CLIENT_SECRET and YT_REFRESH_TOKEN (the workflow puts
the explainer channel's own token, YT_EXPLAINER_REFRESH_TOKEN, into YT_REFRESH_TOKEN). Every video is marked
"altered or synthetic content" because the narration voice is AI, and as not made for kids.

Note: Google keeps videos uploaded through an API project that has not passed YouTube's free API audit PRIVATE.
Until the audit is approved, the videos arrive as private and must be made public in YouTube Studio by hand.
"""
import datetime as dt
import json
import os
import re

import requests

from bot.util import log

API = "https://www.googleapis.com/youtube/v3"
MARK = "Map ID:"           # last line of every description: tells our videos and their topics apart


def token():
    from bot.youtube import _token
    return _token()


def _get(path, tok):
    r = requests.get(f"{API}/{path}", headers={"Authorization": f"Bearer {tok}"}, timeout=30)
    if r.status_code >= 300:
        raise RuntimeError(f"YouTube {path.split('?')[0]} failed ({r.status_code}): {r.text[:300]}")
    return r.json()


def _time(s):
    return dt.datetime.fromisoformat(s.replace("Z", "+00:00")) if s else None


def history(tok, pages=4):
    """Our uploads, newest first: dicts with id, title, topic ("AAA-BBB" or None), uploaded, publish_at, privacy."""
    ch = _get("channels?part=contentDetails,snippet&mine=true", tok)["items"][0]
    log(f"Channel: {ch['snippet']['title']}")
    pl = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    items, page = [], ""
    for _ in range(pages):
        j = _get(f"playlistItems?part=snippet&maxResults=50&playlistId={pl}" + (f"&pageToken={page}" if page else ""), tok)
        items += j.get("items", [])
        page = j.get("nextPageToken")
        if not page:
            break
    out = []
    for i in range(0, len(items), 50):
        ids = ",".join(x["snippet"]["resourceId"]["videoId"] for x in items[i:i + 50])
        for v in _get(f"videos?part=snippet,status&id={ids}", tok).get("items", []):
            m = re.search(MARK + r"\s*([A-Z]{3})-([A-Z]{3})", v["snippet"].get("description", ""))
            out.append(dict(id=v["id"], title=v["snippet"]["title"], topic=m.groups() if m else None,
                            uploaded=_time(v["snippet"].get("publishedAt")),
                            publish_at=_time(v["status"].get("publishAt")),
                            privacy=v["status"].get("privacyStatus")))
    out.sort(key=lambda x: x["uploaded"] or dt.datetime.min.replace(tzinfo=dt.timezone.utc), reverse=True)
    return out


def upload(video, meta, cover=None, publish_at=None, tok=None):
    """Upload `video` with title/description/tags from `meta`. publish_at (aware datetime) schedules it: the video
    stays private until then. Returns (video id, status dict as YouTube saved it)."""
    tok = tok or token()
    clean = lambda t, n: re.sub(r"[<>]", "", t or "")[:n]
    status = {"privacyStatus": os.environ.get("EXPLAINER_PRIVACY") or "public", "selfDeclaredMadeForKids": False,
              "containsSyntheticMedia": True, "embeddable": True}
    if publish_at:
        status["privacyStatus"] = "private"
        status["publishAt"] = publish_at.astimezone(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    tags, n = [], 0
    for t in meta.get("tags") or []:
        t = clean(t, 60).strip()
        if t and t.lower() not in (x.lower() for x in tags) and n + len(t) + 3 < 480:
            tags.append(t)
            n += len(t) + 3
    body = {"snippet": {"title": clean(meta["title"], 100), "description": clean(meta["description"], 4900),
                        "tags": tags, "categoryId": str(meta.get("category") or "27"),   # 27 = Education; a queue entry can set another one (24 = Entertainment)
                        "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": status}
    size = os.path.getsize(video)
    start = requests.post(
        "https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
        headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                 "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
        data=json.dumps(body), timeout=60)
    if start.status_code != 200 or "Location" not in start.headers:
        raise RuntimeError(f"YouTube upload refused ({start.status_code}): {start.text[:300]}")
    with open(video, "rb") as f:
        put = requests.put(start.headers["Location"], data=f, timeout=900,
                           headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    if put.status_code not in (200, 201):
        raise RuntimeError(f"YouTube upload failed ({put.status_code}): {put.text[:300]}")
    j = put.json()
    vid, saved = j["id"], j.get("status", {})
    when = f", goes public {status['publishAt']}" if publish_at else ""
    log(f"Uploaded https://youtube.com/shorts/{vid} ({saved.get('privacyStatus')}{when})")
    if publish_at and not saved.get("publishAt") or (not publish_at and saved.get("privacyStatus") != status["privacyStatus"]):
        log("WARNING: YouTube kept this video private. The Google Cloud project has not passed the YouTube API audit "
            "yet (https://support.google.com/youtube/contact/yt_api_form): publish it in YouTube Studio for now.")
    if cover and os.path.exists(cover):
        with open(cover, "rb") as f:
            r = requests.post(f"https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId={vid}",
                              headers={"Authorization": f"Bearer {tok}", "Content-Type": "image/jpeg"},
                              data=f.read(), timeout=60)
        log("Cover set" if r.status_code < 300 else f"(cover not set {r.status_code}: {r.text[:150]})")
    return vid, saved
