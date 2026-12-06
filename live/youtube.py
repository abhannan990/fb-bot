"""YouTube Live, fully automatic: a new live broadcast for every match, started and ended by the bot.

Needs three GitHub secrets (one-time setup in Google Cloud + OAuth Playground):
  YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN   (scope https://www.googleapis.com/auth/youtube)
Optional: YOUTUBE_STREAM_KEY. When it matches one of the channel's stream keys, that key is reused;
otherwise the bot makes its own reusable stream ("fb-bot") and uses that key.
Without the three secrets nothing here runs, and a plain YOUTUBE_STREAM_KEY works as before
(YouTube Studio then needs Auto-start turned on).
"""
import datetime as dt
import os

import requests

from bot.util import log

API = "https://www.googleapis.com/youtube/v3"
INGEST = "rtmp://a.rtmp.youtube.com/live2/"


def enabled():
    return all(os.environ.get(k) for k in ("YT_CLIENT_ID", "YT_CLIENT_SECRET", "YT_REFRESH_TOKEN"))


def _token():
    r = requests.post("https://oauth2.googleapis.com/token", timeout=30, data={
        "client_id": os.environ["YT_CLIENT_ID"], "client_secret": os.environ["YT_CLIENT_SECRET"],
        "refresh_token": os.environ["YT_REFRESH_TOKEN"], "grant_type": "refresh_token"})
    j = r.json()
    if "access_token" not in j:
        raise RuntimeError(f"YouTube sign-in failed: {j.get('error_description') or j.get('error') or r.status_code}")
    return j["access_token"]


def _call(method, path, token, params=None, body=None):
    r = requests.request(method, f"{API}/{path}", timeout=30, params=params, json=body,
                         headers={"Authorization": f"Bearer {token}"})
    if r.status_code >= 400:
        try:
            msg = r.json()["error"]["message"]
        except Exception:
            msg = r.text[:200]
        raise RuntimeError(f"YouTube {path}: {r.status_code} {msg}")
    return r.json() if r.text else {}


def _stream(token):
    """(stream id, key): the channel's stream whose key is YOUTUBE_STREAM_KEY, else our own reusable one."""
    want = os.environ.get("YOUTUBE_STREAM_KEY", "").strip()
    items = _call("GET", "liveStreams", token, {"part": "id,snippet,cdn", "mine": "true", "maxResults": 50}).get("items", [])
    for s in items:
        key = ((s.get("cdn") or {}).get("ingestionInfo") or {}).get("streamName", "")
        if want and key == want:
            return s["id"], key
    for s in items:
        if (s.get("snippet") or {}).get("title") == "fb-bot":
            return s["id"], s["cdn"]["ingestionInfo"]["streamName"]
    s = _call("POST", "liveStreams", token, {"part": "snippet,cdn,contentDetails"}, {
        "snippet": {"title": "fb-bot"},
        "cdn": {"ingestionType": "rtmp", "resolution": "variable", "frameRate": "variable"},
        "contentDetails": {"isReusable": True}})
    return s["id"], s["cdn"]["ingestionInfo"]["streamName"]


def start(title, description, privacy="public"):
    """Makes a live broadcast that starts by itself when our video arrives and ends when it stops.
    Returns (broadcast id, rtmp url) or (None, None)."""
    if not enabled():
        return None, None
    try:
        token = _token()
        sid, key = _stream(token)
        now = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        b = _call("POST", "liveBroadcasts", token, {"part": "snippet,status,contentDetails"}, {
            "snippet": {"title": title[:100], "description": description[:4900], "scheduledStartTime": now},
            "status": {"privacyStatus": privacy, "selfDeclaredMadeForKids": False},
            "contentDetails": {"enableAutoStart": True, "enableAutoStop": True, "enableDvr": True,
                               "latencyPreference": "normal", "monitorStream": {"enableMonitorStream": False}}})
        _call("POST", "liveBroadcasts/bind", token, {"part": "id,contentDetails", "id": b["id"], "streamId": sid})
        log(f"YouTube live broadcast created ({b['id']}), https://youtube.com/watch?v={b['id']}")
        return b["id"], INGEST + key
    except Exception as e:
        log(f"YouTube live not started: {e}")
        return None, None


def end(broadcast_id):
    if not (broadcast_id and enabled()):
        return
    try:
        _call("POST", "liveBroadcasts/transition", _token(),
              {"part": "status", "id": broadcast_id, "broadcastStatus": "complete"})
        log("YouTube live broadcast ended")
    except Exception as e:   # auto-stop ends it anyway when the video stops
        log(f"YouTube end: {e}")


def check():
    """python -m live.youtube : checks the three secrets work, without going live."""
    if not enabled():
        print("YouTube API secrets not set yet (YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN)")
        return
    token = _token()
    ch = _call("GET", "channels", token, {"part": "snippet", "mine": "true"}).get("items", [])
    print("Signed in to channel:", ch[0]["snippet"]["title"] if ch else "(none found)")
    sid, _ = _stream(token)
    print("Stream ready:", sid)


if __name__ == "__main__":
    check()
