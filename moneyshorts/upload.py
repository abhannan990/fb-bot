"""Upload money Shorts to the AH MARKETS channel (YouTube Data API, the channel's own refresh token) and list what
is already there, so the same Short is never posted twice."""
import json
import os
import re

import requests

from bot.util import log

API = "https://www.googleapis.com/youtube/v3"


def _token():
    from bot.youtube import _token as tok
    return tok()


def posted_titles(tok=None):
    """Titles of the channel's latest uploads (about 1-3 quota units)."""
    tok = tok or _token()
    h = {"Authorization": f"Bearer {tok}"}
    ch = requests.get(f"{API}/channels", params={"part": "contentDetails", "mine": "true"}, headers=h, timeout=30).json()
    up = ch["items"][0]["contentDetails"]["relatedPlaylists"]["uploads"]
    out, page = set(), None
    for _ in range(4):
        j = requests.get(f"{API}/playlistItems", params={"part": "snippet", "playlistId": up, "maxResults": 50,
                                                         **({"pageToken": page} if page else {})},
                         headers=h, timeout=30).json()
        for it in j.get("items", []):
            out.add(norm(it["snippet"]["title"]))
        page = j.get("nextPageToken")
        if not page:
            break
    return out


def norm(t):
    return re.sub(r"[^a-z0-9]+", " ", t.lower().replace("#shorts", "")).strip()


def upload(path, meta, privacy=None):
    tok = _token()
    privacy = privacy or os.environ.get("MONEY_PRIVACY") or "public"
    body = {"snippet": {"title": meta["title"][:100], "description": re.sub(r"[<>]", "", meta["description"])[:4900],
                        "tags": meta["tags"], "categoryId": "27", "defaultLanguage": "en", "defaultAudioLanguage": "en"},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True}}
    size = os.path.getsize(path)
    start = requests.post("https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status",
                          headers={"Authorization": f"Bearer {tok}", "Content-Type": "application/json; charset=UTF-8",
                                   "X-Upload-Content-Type": "video/mp4", "X-Upload-Content-Length": str(size)},
                          data=json.dumps(body), timeout=60)
    if start.status_code != 200 or "Location" not in start.headers:
        raise RuntimeError(f"YouTube upload refused ({start.status_code}): {start.text[:300]}")
    with open(path, "rb") as f:
        put = requests.put(start.headers["Location"], data=f, timeout=900,
                           headers={"Authorization": f"Bearer {tok}", "Content-Type": "video/mp4"})
    if put.status_code not in (200, 201):
        raise RuntimeError(f"YouTube upload failed ({put.status_code}): {put.text[:300]}")
    vid = put.json().get("id")
    log(f"Uploaded ({privacy}): https://youtube.com/shorts/{vid} · {meta['title']}")
    return vid
